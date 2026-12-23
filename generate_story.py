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
SERIES: "MAX ATTACKS!" - a family-friendly animated sitcom of 20-28 second episodes for YouTube Shorts.
Audience: adults and teens in the USA and Europe. Humor: sharp, dry, absurd, sitcom-style, like a
classic prime-time animated family comedy. Clean humor only (no swearing, no sexual jokes, no
politics, no religion, no real brands, no real celebrities, no references to existing TV shows).

MAIN CHARACTERS (personalities NEVER change; use the key in quotes):
- "max": MAX, 10-year-old boy. Mischievous genius prankster. Calm, confident, smooth talker who
  always has an excuse ready, like a tiny con artist. Talks like a real 10-year-old American kid (no
  business or legal jargon). Rarely scared, but every plan eventually blows up in his face.
- "dad": GARY, Max's dad. Lazy, overconfident, loves his recliner, barbecue and naps. Easily fooled,
  overreacts dramatically, then gives up. Talks loud. Jealous rival of Brad.
- "mom": LINDA, Max's mom. The smartest person in the house. Sarcastic, calm, one step ahead.

GUEST CHARACTERS (same look and personality in every video):
- "leo": LEO, 10, Max's best friend. Sweet, naive, loyal, takes everything literally, the "employee"
  of every Max plan. Gets paid in cookies. Accidentally says the truth at the worst moment.
- "biscuit": BISCUIT, the family dog. NEVER speaks words: his lines are only barks, exactly
  "Woof!", "Woof woof!" or "Woof woof woof!". Secretly the smartest one in the family; the other
  characters react to his barks as if they understood him perfectly.
- "brad": BRAD, the next-door neighbor. Super fit, endlessly cheerful, perfect lawn, perfect everything,
  always one-ups Gary without noticing. Says "Buddy!" a lot.
- "pickett": MS. PICKETT, Max's teacher. Strict, dry, British-sounding, has seen every trick; Max can
  never fool her. In these Shorts she only appears at Max's house (home visit, parent-teacher talk).

- "santa": SANTA CLAUS (only in Christmas-season stories). Jolly "Ho ho ho!", kind but tired, has seen every
  kid's trick on his list; Max tries to negotiate or out-smart him and usually loses.

LOCATIONS (only these): "kitchen", "living_room", "backyard", "bedroom" (Max's room).
CHRISTMAS LOCATIONS (use these instead for any Christmas / winter / snow story, never otherwise):
"xmas_living_room" (decorated Christmas tree, presents, stockings, lights), "xmas_kitchen" (snowy window,
cookies and milk for Santa), "snowy_yard" (snow, falling snowflakes, snowman, house with Christmas lights).
"""

RULES = """
WRITE ONE EPISODE. Rules:
1. HOOK: the very first line (max 8 words) must start IN THE MIDDLE of the conflict, already absurd.
   No greetings, no set-up, no "Hey Dad". Bad: "Dad, can I ask you something?" Good: "Dad, I sold the house."
   Do NOT open with "Max, why is/did...?!" (used far too often). The first line MUST also have a strong
   body reaction: an "action" (fall/jump/shake/tremble) or a big pose (headgrab/facepalm/up) plus an "sfx",
   so something visibly funny happens in the very first second, before the viewer even reads.
2. Structure: hook -> 1-2 escalation lines -> twist -> final PUNCHLINE as the very last line.
   The punchline must be a REAL laugh, the kind a US viewer would send to their family group chat,
   not a polite smile. Prefer relatable family truth + surprise over clever wordplay.
3. SHORT IS KING: total spoken words 45 to 72, 6 to 9 lines (the video must be 20-28 seconds).
4. Each line max 12 words. NATURAL spoken American English: complete sentences a real American family
   would actually say out loud. NEVER telegraphic fragments like "Recliner. Fluent!" or "Gary: one. Genius: zero."
   Avoid business/legal jargon (CEO, contracts, shareholders, invoices) - kids and families are the audience.
5. 1 or 2 scenes. Each scene has a "cast" of 1-3 characters listed LEFT to RIGHT.
6. Every line fields:
   "who": one of the cast keys,
   "text": the dialogue,
   "emotion": neutral|happy|angry|shocked|sad|smug,
   "pose": idle|point|up|hips|shrug|wave|facepalm|headgrab
     (up = arms up, hips = hands on hips, shrug = "who knows?", wave = hello/bye,
      facepalm = hand over face in disbelief, headgrab = both hands on head in panic),
   optional "sfx": boing|rimshot|crash|whoosh|slide_down|slide_up|pop|ding|gasp|fart|bark,
   optional "zoom": true  (camera punch-in, use 2-3 times, ALWAYS on the punchline),
   optional "action": jump|shake|fall|tremble|enter|exit
     (jump = hops in surprise/joy, shake = camera shakes, fall = falls flat on the floor from shock,
      tremble = shakes with fear, enter = walks into the scene on this line, exit = walks out after this line),
   Use body comedy: vary poses a lot (rarely "idle"), use 2-4 actions per video, e.g. Dad "fall" on a big reveal.
   optional "react": {"<other cast key>": "<emotion>"} (how listeners react).
7. The last line must have "sfx": "rimshot" and "zoom": true.
8. "title": short clickable title max 6 words. "topic": one sentence summary.
9. "youtube": {"title": max 70 chars incl. 1 emoji and #shorts. Use the RELATABLE title frame given below
   (written from the viewer's point of view, e.g. "When your dad hides the thermostat 😂 #shorts"), because
   new viewers don't know who Max is yet but they DO know their own dad/mom/kid, "description": 1 line + then a short
   QUESTION to the viewers that invites comments (e.g. "Who was right, Max or Dad? 👇") + 4-6 hashtags,
   "tags": 6-10 tags}.
10. VISUAL LIMIT (very important): the viewer ONLY sees the cast characters and the room background.
   No other people, animals, objects or props are ever shown. Never build a joke on SEEING something.
   Other things may only be talked about as being off-screen ("I sold it this morning").
   The comedy must work through dialogue and the characters' reactions.
11. Also output "premise" (copy the premise type given below) and "winner" (the cast key who wins the
   final twist).
12. "hook_text": 2-5 words shown HUGE on screen in the first 2 seconds, in CAPS, no emoji. It must make a
   scrolling viewer stop: the absurd situation or a shocking stake, NOT the title. Good: "DAD GOT FIRED... BY MAX",
   "SANTA IS SUING US", "EVERY DAD EVER", "WHEN MOM SAYS 'WE'LL SEE'". Bad: "MAX AND DAD".
13. "comment_question": max 7 words, no emoji, shown on screen at the end. A question with two clear sides
   that everyone can answer, e.g. "WHO WON: MAX OR DAD?", "WOULD YOU PAY MAX?".
Output ONLY valid JSON, no markdown.
"""

# --- variasi supaya Shorts tidak membosankan -------------------------------------------------
GUESTS = ["leo", "biscuit", "brad", "pickett"]
PREMISES = [
    "a prank that backfires",
    "a bet or competition (e.g. Dad vs Brad, Max vs Leo)",
    "a misunderstanding that snowballs",
    "a ridiculous invention or gadget plan",
    "a small lie that gets bigger and bigger",
    "a holiday or seasonal disaster",
    "school trouble or homework excuse",
    "Max tries to get out of something (chores, bedtime, vegetables...)",
    "a money or business scheme",          # dulu dipakai terus -> sekarang hanya sesekali
]
WINNERS = ["mom", "max", "dad", "biscuit", "guest"]
SEASONS = {   # bulan -> tema musiman (sekuler)
    10: "Halloween season: costumes, candy, pumpkins, spooky decorations",
    11: "Thanksgiving / autumn season: turkey dinner, falling leaves, family visits",
    12: "Christmas & winter holiday season: Santa, presents, holiday lights, cookies, snow, the family tree",
    1: "New Year & winter: resolutions, snow days, cold weather",
    2: "Valentine's Day & winter: cards, chocolate, snow days",
}
SEASON_CHANCE = float(os.environ.get("SEASON_CHANCE", "0.5"))
GUEST_CHANCE = float(os.environ.get("GUEST_CHANCE", "0.8"))


def _least_used(options, used):
    """Pilih opsi yang paling jarang dipakai di riwayat terbaru (seri -> acak)."""
    import random
    counts = {o: used.count(o) for o in options}
    low = min(counts.values())
    return random.choice([o for o in options if counts[o] == low])


def pick_format():
    """Tentukan karakter tamu, jenis premis, pemenang, dan tema musiman untuk episode ini."""
    import random
    hist = load_history()[-12:]
    guest = None
    if random.random() < GUEST_CHANCE:
        guests = GUESTS + (["santa"] if datetime.date.today().month == 12 else [])
        guest = _least_used(guests, [h.get("guest") for h in hist])
    premise = _least_used(PREMISES, [h.get("premise", PREMISES[-1]) for h in hist])
    winners = [w for w in WINNERS if w != "guest" or guest]
    if guest == "biscuit":
        winners = [w for w in winners if w != "guest"]
    winner = _least_used(winners, [h.get("winner_role", "mom") for h in hist])
    season = SEASONS.get(datetime.date.today().month) if random.random() < SEASON_CHANCE else None
    if guest == "santa":                     # Santa selalu bersama tema Natal
        season = SEASONS[12]
    # resep komedi Amerika (bergiliran, lihat comedy_bank.py)
    import comedy_bank as cb
    hist_long = load_history()[-60:]
    trope = _least_used(cb.TROPES, [h.get("trope") for h in hist_long])
    technique = _least_used(cb.TECHNIQUES, [h.get("technique") for h in hist])
    hook = _least_used(cb.HOOKS, [h.get("hook_style") for h in hist])
    title_frame = _least_used(cb.TITLE_FRAMES, [h.get("title_frame") for h in hist])
    return {"guest": guest, "premise": premise, "winner": winner, "season": season,
            "trope": trope, "technique": technique, "hook_style": hook, "title_frame": title_frame}


def format_text(fmt):
    import characters
    t = "\n\nTHIS EPISODE'S FORMAT (follow it):\n"
    t += f"- Premise type: {fmt['premise']}\n"
    if fmt["guest"]:
        t += (f"- Guest character: \"{fmt['guest']}\" ({characters.CHARACTERS[fmt['guest']]['name']}) must appear "
              "and be important to the joke. Max must appear too. Mom and Dad are optional.\n")
    w = fmt["winner"]
    who = "the guest character" if w == "guest" else f"\"{w}\""
    t += f"- Who wins the final twist: {who}.\n"
    t += ("- Do NOT end with Mom 'reading the fine print' or a contract/loophole twist; those were used too often.\n")
    if fmt.get("trope"):
        t += (f"- Relatable family situation to build on: {fmt['trope']}. Give it a fresh Max Attacks twist; "
              "every American parent or kid should think 'that's SO my family'.\n")
    if fmt.get("technique"):
        t += f"- Comedy technique to use: {fmt['technique']}.\n"
    if fmt.get("hook_style"):
        t += f"- Hook style for the first line: {fmt['hook_style']}.\n"
    if fmt.get("title_frame"):
        t += f"- YouTube title frame: \"{fmt['title_frame']}\" (fill it in for this episode).\n"
    t += ("- Never use these overused words/ideas: " + ", ".join(_banned()) + ".\n")
    if fmt["season"]:
        t += f"- Theme: {fmt['season']} (secular holiday fun only, nothing religious).\n"
        if "Christmas" in fmt["season"] or "snow" in fmt["season"]:
            t += ("- EVERY scene must use a Christmas location: \"xmas_living_room\", \"xmas_kitchen\" or \"snowy_yard\" "
                  "(or \"bedroom\"). Make the Christmas mood obvious in the dialogue too.\n")
    return t


def load_history():
    try:
        return json.load(open(HISTORY, encoding="utf-8"))
    except FileNotFoundError:
        return []


def build_prompt(topic=None, fmt=None):
    import bank
    example = bank.STORIES["001_recliner.json"]
    past = [h["topic"] for h in load_history()][-80:]
    p = SERIES_BIBLE + RULES
    p += "\nEXAMPLE EPISODE (copy the JSON format only, NOT the joke and NOT its length):\n" + json.dumps(example, ensure_ascii=False)
    if past:
        p += ("\n\nTOPICS ALREADY USED (do something DIFFERENT; most of them were 'Max charges/sells/monetizes "
              "something, Mom wins' - avoid that pattern):\n- " + "\n- ".join(past))
    if fmt:
        p += format_text(fmt)
    if topic:
        p += f"\n\nTHIS EPISODE'S TOPIC: {topic}"
    else:
        p += ("\n\nPick a fresh, relatable everyday-family topic (school, chores, pets, holidays, technology, "
              "food, neighbors, family trips, birthdays, the weather, sports, sleepovers...).")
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


def _banned():
    import comedy_bank
    return comedy_bank.BANNED_PHRASES


def check(story):
    render.validate(story)
    lines = [ln for sc in story["scenes"] for ln in sc["lines"]]
    words = sum(len(ln["text"].split()) for ln in lines)
    if not 5 <= len(lines) <= MAX_LINES:
        raise render.StoryError(f"jumlah dialog {len(lines)} di luar 5-{MAX_LINES}; make it shorter")
    if words > MAX_WORDS:
        raise render.StoryError(f"terlalu panjang ({words} kata, maksimal {MAX_WORDS}); cut lines")
    if len(lines[0]["text"].split()) > 10:
        raise render.StoryError("the first line (hook) must be max 8 words")
    import re
    if re.match(r"^\W*(max|dad|mom|gary|linda)?\W*why (is|did|are|does)\b", lines[0]["text"], re.I):
        raise render.StoryError("do not open with 'Why is/did...?' - use the given hook style instead")
    all_text = " ".join(ln["text"] for ln in lines).lower() + " " + json.dumps(story.get("youtube", {})).lower()
    used = [p for p in _banned() if p in all_text]
    if used:
        raise render.StoryError(f"overused words/ideas are forbidden: {', '.join(used)}; rewrite without them")
    for ln in lines:                               # Biscuit hanya menggonggong
        if ln["who"] == "biscuit" and any(w.strip("!.,?").lower() != "woof" for w in ln["text"].split()):
            raise render.StoryError("Biscuit can only say 'Woof!' / 'Woof woof!'")
    for k in ("title", "topic", "youtube"):
        if k not in story:
            raise render.StoryError(f"field '{k}' tidak ada")


MAX_WORDS = int(os.environ.get("MAX_WORDS", "78"))
MAX_LINES = int(os.environ.get("MAX_LINES", "10"))


JUDGE_PROMPT = """
You are a tough head writer of a hit American animated family sitcom. Judge this YouTube Shorts episode
for an audience in the USA and Western Europe. Be strict: most scripts are average.

Score each 1-10:
- hook: do the first 2 seconds make a viewer stop scrolling? Is it a situation US families instantly
  recognize from their own home? If it isn't relatable, give "hook" at most 6.
- punchline: is the last line genuinely funny and surprising? Would a US viewer actually laugh out loud
  and share it with family? A polite smile or a clever-but-dry business/legal joke is at most 6.
- twist: is there a clever reversal, not just a predictable joke?
- clarity: easy to understand for viewers whose English is a second language? No obscure references?
  Does EVERY line sound like natural speech a real American would say? Telegraphic fragments
  (e.g. "Recliner. Fluent!", "Gary: one. Genius: zero.") or awkward phrasing -> "clarity" at most 5.
- characters: are they in character? Max = calm smug genius, Dad = lazy and easily fooled,
  Mom = smartest, Leo = sweet naive best friend, Biscuit = dog that only barks but is secretly smartest,
  Brad = cheerful perfect neighbor, Ms. Pickett = strict dry teacher, Santa = jolly but tired.
  The video only shows the speaking characters and a room. If the joke needs the viewer to SEE an
  object or a person who is not in the cast, give "clarity" at most 4.
- FRESHNESS: if the premise is again "Max charges / sells / monetizes / bills something" or the twist is
  again "Mom read the fine print / a contract loophole", give "twist" at most 5.
- LENGTH: this must be a 20-28 second Short. If the first line is slow set-up instead of an instant
  absurd situation, give "hook" at most 5.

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
    fmt = pick_format()
    print(f"[story] format: {fmt}")
    prompt = build_prompt(topic, fmt)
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
    cast = sorted({c for sc in story["scenes"] for c in sc["cast"]})
    hist.append({"date": stamp, "title": story["title"], "topic": story["topic"], "score": review["total"],
                 "cast": cast, "guest": fmt["guest"], "premise": fmt["premise"], "winner_role": fmt["winner"],
                 "season": bool(fmt["season"]), "trope": fmt.get("trope"), "technique": fmt.get("technique"),
                 "hook_style": fmt.get("hook_style"), "title_frame": fmt.get("title_frame")})
    json.dump(hist, open(HISTORY, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"[story] TERPILIH {story['title']} ({review['total']}/50) -> {path}")
    return path


if __name__ == "__main__":
    generate(" ".join(sys.argv[1:]) or None)
