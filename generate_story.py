"""
Membuat cerita lucu baru dengan Gemini API (tier gratis) dalam format JSON yang dimengerti render.py.

Butuh environment variable GEMINI_API_KEY (gratis dari https://aistudio.google.com/apikey).
Opsional: GEMINI_MODEL (kalau model default sudah tidak tersedia).

Pemakaian:
    python generate_story.py                 # topik dipilih AI
    python generate_story.py "Max vs diet"   # topik ditentukan sendiri
"""
import datetime
import json
import os
import sys
import time
import urllib.error
import urllib.request

import render

HERE = os.path.dirname(os.path.abspath(__file__))
HISTORY = os.path.join(HERE, "history.json")

# Urutan model dicoba satu per satu. Nama model Gemini sering berganti; kalau semuanya
# gagal, isi GEMINI_MODEL dengan nama model gratis terbaru dari Google AI Studio.
MODELS = [m for m in [os.environ.get("GEMINI_MODEL"), "gemini-flash-latest", "gemini-flash-lite-latest",
                      "gemini-3.5-flash-lite"] if m]

SERIES_BIBLE = """
SERIES: "MAX ATTACKS!" - a family-friendly animated sitcom of 30-50 second episodes for YouTube Shorts.
Audience: adults and teens in the USA and Europe. Humor: sharp, dry, absurd, sitcom-style, like a
classic prime-time animated family comedy. Clean humor only (no swearing, no sexual jokes, no
politics, no religion, no real brands, no real celebrities, no references to existing TV shows).

CHARACTERS (personalities NEVER change):
- "max": MAX, 10-year-old boy. Mischievous genius prankster and tiny businessman. Calm, confident,
  speaks like a corporate CEO or a lawyer. Always has a "technically correct" excuse.
  Emotions he uses most: smug, happy, neutral. Rarely scared.
- "dad": GARY, Max's dad. Lazy, overconfident, loves his recliner, barbecue and naps. Easily fooled,
  overreacts dramatically, then gives up. Talks loud. Emotions: shocked, angry, sad.
- "mom": LINDA, Max's mom. The smartest person in the house. Sarcastic, calm, always one step ahead
  of both Max and Gary. Often secretly wins in the end. Emotions: smug, happy, neutral.

LOCATIONS (only these): "kitchen", "living_room", "backyard", "bedroom" (Max's room).
"""

RULES = """
WRITE ONE EPISODE. Rules:
1. First line = a strong HOOK in the first 2 seconds (a shocking question or statement).
2. Structure: hook -> escalation -> twist -> final PUNCHLINE as the very last line.
   The twist often reveals Mom was ahead of everyone, or Max's logic is "technically" right.
3. Total spoken words: 70 to 115 (the video must be under 50 seconds). 8 to 13 lines.
4. Each line max 12 words. Simple spoken American English. Short punchy sentences.
5. 1 or 2 scenes. Each scene has a "cast" of 1-3 characters listed LEFT to RIGHT.
6. Every line fields:
   "who": one of the cast keys,
   "text": the dialogue,
   "emotion": neutral|happy|angry|shocked|sad|smug,
   "pose": idle|point|up|hips|shrug|wave|facepalm|headgrab
     (up = arms up, hips = hands on hips, shrug = "who knows?", wave = hello/bye,
      facepalm = hand over face in disbelief, headgrab = both hands on head in panic),
   optional "sfx": boing|rimshot|crash|whoosh|slide_down|slide_up|pop|ding|gasp|fart,
   optional "zoom": true  (camera punch-in, use 2-3 times, ALWAYS on the punchline),
   optional "action": jump|shake|fall|tremble|enter|exit
     (jump = hops in surprise/joy, shake = camera shakes, fall = falls flat on the floor from shock,
      tremble = shakes with fear, enter = walks into the scene on this line, exit = walks out after this line),
   Use body comedy: vary poses a lot (rarely "idle"), use 2-4 actions per video, e.g. Dad "fall" on a big reveal.
   optional "react": {"<other cast key>": "<emotion>"} (how listeners react).
7. The last line must have "sfx": "rimshot" and "zoom": true.
8. "title": short clickable title max 6 words. "topic": one sentence summary.
9. "youtube": {"title": max 70 chars incl. 1 emoji and #shorts, "description": 1-2 lines + 4-6 hashtags,
   "tags": 6-10 tags}.
10. VISUAL LIMIT (very important): the viewer ONLY sees Max, Dad, Mom and the room background.
   No other people, animals, objects or props are ever shown. Never build a joke on SEEING something.
   Other things may only be talked about as being off-screen ("the dog is in the garage",
   "I sold it this morning"). The comedy must work through dialogue and the characters' reactions.
Output ONLY valid JSON, no markdown.
"""


def load_history():
    try:
        return json.load(open(HISTORY, encoding="utf-8"))
    except FileNotFoundError:
        return []


def build_prompt(topic=None):
    import bank
    example = bank.STORIES["001_recliner.json"]
    past = [h["topic"] for h in load_history()][-80:]
    p = SERIES_BIBLE + RULES
    p += "\nEXAMPLE EPISODE (copy the format, NOT the joke):\n" + json.dumps(example, ensure_ascii=False)
    if past:
        p += "\n\nTOPICS ALREADY USED (do something DIFFERENT):\n- " + "\n- ".join(past)
    if topic:
        p += f"\n\nTHIS EPISODE'S TOPIC: {topic}"
    else:
        p += ("\n\nPick a fresh, relatable everyday-family topic (school, chores, money, pets, holidays, "
              "technology, food, neighbors, family trips, birthdays, the weather...).")
    return p


OPENROUTER_MODEL = os.environ.get("OPENROUTER_MODEL") or "anthropic/claude-sonnet-5.5"


def _post(url, body, headers):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json", **headers})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.load(r)


def call_openrouter(prompt, key, temperature=1.0):
    """Claude lewat OpenRouter (berbayar per pemakaian)."""
    body = {"model": OPENROUTER_MODEL, "temperature": min(temperature, 1.0), "max_tokens": 9000,
            "messages": [{"role": "system", "content": "You are a sitcom writer. Reply with valid JSON only, no markdown."},
                         {"role": "user", "content": prompt}]}
    for attempt in range(3):
        try:
            data = _post("https://openrouter.ai/api/v1/chat/completions", body,
                         {"Authorization": f"Bearer {key}", "X-Title": "Max Attacks cartoon"})
            text = data["choices"][0]["message"]["content"]
            print(f"[story] model: {OPENROUTER_MODEL}")
            return text
        except urllib.error.HTTPError as e:
            msg = e.read()[:300]
            print(f"[story] OpenRouter HTTP {e.code} {msg!r}")
            if e.code in (401, 402, 403):          # kunci salah / saldo habis -> jangan diulang
                raise RuntimeError(f"OpenRouter menolak (HTTP {e.code}): cek kunci atau saldo")
            time.sleep(15)
    raise RuntimeError("OpenRouter gagal 3 kali")


def _call_gemini_only(prompt, key, temperature=1.0):
    body = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": temperature, "responseMimeType": "application/json"},
    }).encode()
    last_err = None
    for model in MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json",
                                                              "x-goog-api-key": key})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                data = json.load(r)
            text = data["candidates"][0]["content"]["parts"][0]["text"]
            print(f"[story] model: {model}")
            return text
        except urllib.error.HTTPError as e:
            last_err = f"{model}: HTTP {e.code} {e.read()[:300]!r}"
            print("[story] gagal", last_err)
            if e.code in (429, 500, 503):        # sibuk / kuota: tunggu sebentar
                time.sleep(20)
        except Exception as e:  # noqa
            last_err = f"{model}: {e}"
            print("[story] gagal", last_err)
    raise RuntimeError(f"Semua model Gemini gagal. Terakhir: {last_err}")


def has_ai_key():
    return bool(os.environ.get("OPENROUTER_API_KEY") or os.environ.get("GEMINI_API_KEY"))


def call_gemini(prompt, key=None, temperature=1.0, role="writer"):
    """Pilih AI otomatis.
    - Penulis (writer): Claude lewat OpenRouter kalau OPENROUTER_API_KEY ada, kalau tidak Gemini.
    - Juri (judge): Gemini kalau GEMINI_API_KEY ada (gratis & independen), kalau tidak Claude."""
    orkey, gkey = os.environ.get("OPENROUTER_API_KEY"), os.environ.get("GEMINI_API_KEY")
    use_or = bool(orkey) and (role == "writer" or not gkey)
    if use_or:
        try:
            return call_openrouter(prompt, orkey, temperature)
        except Exception as e:  # noqa
            if not gkey:
                raise
            print(f"[story] Claude gagal ({e}), pindah ke Gemini")
        return _call_gemini_only(prompt, gkey, temperature)
    try:
        return _call_gemini_only(prompt, gkey, temperature)
    except Exception as e:  # noqa
        if not orkey:
            raise
        print(f"[story] Gemini gagal ({e}), juri pindah ke Claude")
        return call_openrouter(prompt, orkey, temperature)


def parse_json(raw):
    raw = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return json.loads(raw[raw.index("{"): raw.rindex("}") + 1])


def check(story):
    render.validate(story)
    lines = [ln for sc in story["scenes"] for ln in sc["lines"]]
    words = sum(len(ln["text"].split()) for ln in lines)
    if not 6 <= len(lines) <= 16:
        raise render.StoryError(f"jumlah dialog {len(lines)} di luar 6-16")
    if words > 135:
        raise render.StoryError(f"terlalu panjang ({words} kata)")
    for k in ("title", "topic", "youtube"):
        if k not in story:
            raise render.StoryError(f"field '{k}' tidak ada")


JUDGE_PROMPT = """
You are a tough head writer of a hit American animated family sitcom. Judge this YouTube Shorts episode
for an audience in the USA and Western Europe. Be strict: most scripts are average.

Score each 1-10:
- hook: do the first 2 seconds make a viewer stop scrolling?
- punchline: is the last line genuinely funny and surprising?
- twist: is there a clever reversal, not just a predictable joke?
- clarity: easy to understand for viewers whose English is a second language? No obscure references?
- characters: Max = calm smug genius, Dad = lazy and easily fooled, Mom = smartest, wins in the end?
  The video only shows these 3 characters and a room. If the joke needs the viewer to SEE an animal,
  object or another person, give "clarity" at most 4.

Answer ONLY JSON:
{
 "scores": {"hook": n, "punchline": n, "twist": n, "clarity": n, "characters": n},
 "total": sum (max 50),
 "verdict": "LAYAK" or "TIDAK LAYAK",
 "terjemahan": "the full dialogue translated into natural Indonesian, one line per dialogue, format 'Nama: kalimat'",
 "kenapa_lucu": "2-3 sentences in Indonesian explaining the joke and why Western viewers would find it funny",
 "risiko": "in Indonesian: anything that could offend, confuse, or break YouTube rules; or '-' if none",
 "saran": "in Indonesian: one short suggestion to make it funnier"
}

EPISODE:
"""

MIN_SCORE = int(os.environ.get("MIN_SCORE", "33"))       # dari 50
CANDIDATES = int(os.environ.get("CANDIDATES", "3"))      # jumlah naskah yang ditulis per video


def write_one(prompt, key):
    err = None
    for attempt in range(4):
        raw = call_gemini(prompt if not err else prompt + f"\n\nYour previous answer was rejected: {err}. Fix it.", key)
        try:
            story = parse_json(raw)
            check(story)
            return story
        except (json.JSONDecodeError, render.StoryError, KeyError, TypeError, AttributeError) as e:
            err = str(e)
            print(f"[story] percobaan {attempt + 1} ditolak: {err}")
    return None


def judge(story, key):
    """AI juri: beri skor + terjemahan & penjelasan lelucon dalam bahasa Indonesia."""
    script = "\n".join(f'{characters_name(ln["who"])}: {ln["text"]}' for sc in story["scenes"] for ln in sc["lines"])
    for _ in range(2):
        try:
            r = parse_json(call_gemini(JUDGE_PROMPT + script, key, temperature=0.3, role="judge"))
            sc = r["scores"]
            r["total"] = sum(int(sc[k]) for k in ("hook", "punchline", "twist", "clarity", "characters"))
            return r
        except (json.JSONDecodeError, KeyError, TypeError, ValueError) as e:
            print("[judge] jawaban juri tidak valid:", e)
    return None


def characters_name(key):
    import characters
    return characters.CHARACTERS[key]["name"]


def generate(topic=None, out_dir=None):
    """Tulis beberapa naskah, nilai dengan AI juri, simpan yang terbaik."""
    key = os.environ.get("GEMINI_API_KEY")
    if not has_ai_key():
        raise SystemExit("Isi OPENROUTER_API_KEY atau GEMINI_API_KEY.")
    out_dir = out_dir or os.path.join(HERE, "stories", "auto")
    os.makedirs(out_dir, exist_ok=True)
    prompt = build_prompt(topic)
    best = None
    for rnd in range(2):                          # maksimal 2 putaran kalau semua di bawah standar
        for c in range(CANDIDATES):
            story = write_one(prompt, key)
            if not story:
                continue
            review = judge(story, key)
            if not review:
                continue
            print(f"[judge] kandidat {c + 1}: {story['title']!r} skor {review['total']}/50 ({review.get('verdict')})")
            if best is None or review["total"] > best[1]["total"]:
                best = (story, review)
        if best and best[1]["total"] >= MIN_SCORE:
            break
        print(f"[judge] belum ada yang mencapai {MIN_SCORE}/50, tulis ulang...")
    if not best:
        raise RuntimeError("Gagal membuat cerita yang valid")
    story, review = best
    review["lolos"] = review["total"] >= MIN_SCORE
    story["review"] = review
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    path = os.path.join(out_dir, f"{stamp}.json")
    json.dump(story, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    hist = load_history()
    hist.append({"date": stamp, "title": story["title"], "topic": story["topic"], "score": review["total"]})
    json.dump(hist, open(HISTORY, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"[story] TERPILIH {story['title']} ({review['total']}/50) -> {path}")
    return path


if __name__ == "__main__":
    generate(" ".join(sys.argv[1:]) or None)
