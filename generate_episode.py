"""
Penulis EPISODE PANJANG (8-10 menit) dengan Claude (OpenRouter) atau Gemini, bertahap supaya ceritanya rapi:
  1. Outline: judul, plot utama & sampingan, 3 babak x 3-4 adegan
  2. Tulis dialog per babak (3 panggilan, tiap babak melanjutkan babak sebelumnya)
  3. AI juri menilai + ringkasan bahasa Indonesia untuk pengguna

Butuh GEMINI_API_KEY. Pemakaian:  python generate_episode.py ["topik opsional"]
"""
import datetime
import json
import os
import sys

import generate_story as gs          # memakai call_gemini yang sama
import render_long

HERE = os.path.dirname(os.path.abspath(__file__))
HISTORY = os.path.join(HERE, "history_episodes.json")
TARGET_WORDS = (1500, 1950)          # ~8-10 menit bicara

BIBLE = """
SERIES: "MAX ATTACKS!" - a clean, family-friendly animated sitcom for YouTube (8-10 minute episodes).
Audience: adults and teens in the USA and Western Europe. Humor: sharp, dry, absurd prime-time family sitcom.
No swearing, no sexual jokes, no politics, no religion, no real brands, no real celebrities, no references to existing TV shows.

CHARACTERS (personalities NEVER change; use the key in quotes):
- "max": MAX, 10. Mischievous genius prankster and tiny CEO. Calm, smug, speaks like a corporate lawyer.
  Always has a "technically correct" excuse. Rarely scared.
- "dad": GARY, Max's dad. Lazy, overconfident, loves his recliner, barbecue and naps. Easily fooled, overreacts,
  then gives up. Jealous rival of Brad.
- "mom": LINDA, Max's mom. Smartest person in the house. Sarcastic, calm, secretly one step ahead of everyone.
- "leo": LEO, 10, Max's best friend. Sweet, naive, loyal, takes everything literally, the "employee" of every
  Max scheme. Gets paid in cookies. Accidentally says the truth at the worst moment.
- "biscuit": BISCUIT, the family dog. NEVER speaks words. His lines are only barks like "Woof!" or "Woof woof!"
  (1-4 words). He reacts to jokes, steals food off-screen, and is secretly the smartest in the family.
- "brad": BRAD, the next-door neighbor. Super fit, endlessly cheerful, perfect lawn, perfect everything,
  always one-ups Gary without noticing. Says "Buddy!" a lot.
- "pickett": MS. PICKETT, Max's teacher. Strict, dry, British-sounding, has seen every trick; Max can never fool her.
- "santa": SANTA CLAUS (ONLY in Christmas episodes). Jolly "Ho ho ho!", kind but tired, has seen every kid's trick.

LOCATIONS (only these keys; what the viewer can SEE there):
- "kitchen": counters, fridge, window          - "living_room": couch, Dad's brown recliner, lamp, rug
- "backyard": fence, barbecue grill, tree      - "bedroom": Max's room, bed, rocket poster, gadget shelf
- "classroom": chalkboard, student desks      - "front_yard": Max's house (left) + Brad's perfect house & greener lawn (right)
- "supermarket": shelves of colorful products  - "park": bench, trees, lamp post, path
CHRISTMAS LOCATIONS (use them for Christmas / winter / snow episodes, never otherwise):
- "xmas_living_room": decorated Christmas tree, presents, stockings, lights   - "xmas_kitchen": snowy window, cookies & milk
- "snowy_yard": both houses with Christmas lights, snowman, falling snow

VISUAL LIMIT: viewers only see the characters standing in the location. No props, other people or animals are
shown. Anything else must be talked about as off-screen. Comedy works through dialogue and reactions.
"""

OUTLINE_PROMPT = BIBLE + """
Write the OUTLINE of one new episode. Requirements:
- A-plot: one of Max's schemes that escalates; B-plot: a Dad-vs-Brad rivalry OR a Mom side mission; they collide in act 3.
- COLD OPEN: the FIRST scene of act 1 is a flash-forward to the most chaotic, funniest moment of the episode
  (the exact situation the YouTube title and thumbnail promise), dropped in mid-fight with no greeting or set-up.
  It ends with Max turning to the viewer: "Okay... let me explain how we got here." The next scene starts the story
  from the beginning. The cold open is short (6-10 lines) and loud.
- 3 acts. Act 1 = 3 scenes (cold open + setup), Act 2 = 4 scenes (escalation, things go wrong),
  Act 3 = 3 scenes (collision, twist, final punchline). Use at least 5 different locations.
- Each scene: "bg", "cast" (1-4 characters, listed LEFT to RIGHT, "biscuit" may be added as an extra 5th),
  "beat" (2-3 sentences: what happens and the main joke).
- A running gag that returns 3 times. Mom or Biscuit secretly wins at the end.
Answer ONLY JSON:
{"title": "max 6 words", "thumbnail_text": "2-4 shocking words", "topic": "one sentence",
 "running_gag": "...", "acts": [{"act": 1, "scenes": [{"bg": "...", "cast": ["..."], "beat": "..."}]}, ...],
 "youtube": {"title": "max 70 chars, 1 emoji, NO #shorts", "description": "3-4 lines + 5 hashtags", "tags": ["10-15 tags"]}}
"""

ACT_PROMPT = BIBLE + """
Now write the full dialogue for ACT {act} of this episode, following the outline exactly (same scenes, same order,
same "bg" and "cast").
OUTLINE: {outline}
{previous}
Rules:
- About {words} spoken words for this act ({n} scenes). Each line max 14 words, natural spoken American English.
- Every scene (except the cold open) starts with a quick line that tells the viewer where/why we are there.
- Jokes every 2-3 lines; end each scene on a button joke. {act_rule}
- Line fields: "who" (a cast key of that scene), "text", "emotion": neutral|happy|angry|shocked|sad|smug,
  "pose": idle|point|up|hips|shrug|wave|facepalm|headgrab (shrug = "who knows?", wave = hello/bye,
  facepalm = hand over face in disbelief, headgrab = both hands on head in panic),
  optional "sfx": boing|rimshot|crash|whoosh|slide_down|slide_up|pop|ding|gasp|fart|bark,
  optional "zoom": true (punchlines only), optional "react": {{"<cast key>": "<emotion>"}},
  optional "action": jump|shake|fall|tremble|enter|exit (jump = hops, shake = camera shakes, fall = falls flat on
  the floor from shock, tremble = shakes with fear, enter = walks into the scene on this line, exit = walks out after it).
- BODY COMEDY keeps viewers watching: vary poses constantly (rarely "idle"), give every scene 1-3 actions, let characters
  "enter" mid-scene and "exit" on a button joke, and use "fall" for the biggest reveals.
- "biscuit" lines are ONLY barks ("Woof!", "Woof woof!") with "sfx" omitted.
Answer ONLY JSON: {{"scenes": [{{"bg": "...", "cast": ["..."], "lines": [ ... ]}}]}}
"""

JUDGE_PROMPT = """
You are the head writer of a hit American animated sitcom. Judge this 8-10 minute episode script for
YouTube viewers in the USA and Western Europe. Be strict.
Score 1-10: "hook" (first 30 seconds: give 5 or less if the first line is not a loud conflict/reveal, if it opens
with greetings or set-up, or if it does not match the episode title), "story" (clear plot, escalation, payoff), "jokes" (density and quality),
"ending" (twist + final punchline), "clarity" (easy English for non-native speakers; nothing that needs to be SEEN
beyond the characters and the room).
Answer ONLY JSON:
{"scores": {"hook": n, "story": n, "jokes": n, "ending": n, "clarity": n}, "total": sum,
 "ringkasan": "4-6 sentences in Indonesian summarizing the story act by act",
 "kenapa_lucu": "2-3 sentences in Indonesian: the best jokes and why Western viewers would laugh",
 "risiko": "in Indonesian: anything offensive, confusing or against YouTube rules, or '-'",
 "saran": "in Indonesian: one suggestion"}
SCRIPT:
"""


def _json(raw):
    return gs.parse_json(raw)


def _ask(prompt, key, check=None, tries=3, temperature=1.0, role="writer"):
    err = None
    for _ in range(tries):
        raw = gs.call_gemini(prompt if not err else prompt + f"\n\nYour previous answer was rejected: {err}. Fix it.",
                             key, temperature=temperature, role=role)
        try:
            data = _json(raw)
            if check:
                check(data)
            return data
        except (json.JSONDecodeError, KeyError, TypeError, ValueError, render_long.StoryError) as e:
            err = str(e)
            print("[episode] ditolak:", err)
    raise RuntimeError(f"Gemini gagal memberi jawaban valid: {err}")


ALIASES = {"gary": "dad", "father": "dad", "linda": "mom", "mother": "mom", "ms. pickett": "pickett",
           "ms pickett": "pickett", "mrs. pickett": "pickett", "teacher": "pickett", "dog": "biscuit",
           "neighbor": "brad", "max's dad": "dad", "max's mom": "mom"}


def fix_names(scenes):
    """Ubah nama tokoh yang ditulis AI (mis. 'Gary') menjadi kode karakter ('dad')."""
    for sc in scenes:
        sc["cast"] = [ALIASES.get(str(c).strip().lower(), str(c).strip().lower()) for c in sc.get("cast", [])]
        for ln in sc.get("lines", []):
            w = str(ln.get("who", "")).strip().lower()
            ln["who"] = ALIASES.get(w, w)
            ln["react"] = {ALIASES.get(k.lower(), k.lower()): v for k, v in (ln.get("react") or {}).items()}


def check_outline(o):
    acts = o["acts"]
    for a in acts:
        fix_names(a["scenes"])
    if len(acts) != 3:
        raise ValueError("harus 3 babak")
    for a in acts:
        for sc in a["scenes"]:
            if sc["bg"] not in render_long.bgw.BACKGROUNDS:
                raise ValueError(f"latar {sc['bg']} tidak ada")
            bad = [c for c in sc["cast"] if c not in render_long.characters.CHARACTERS]
            if bad or not 1 <= len(sc["cast"]) <= 5:
                raise ValueError(f"cast tidak valid {sc['cast']}")
    for k in ("title", "topic", "youtube"):
        o[k]


def words_of(scenes):
    return sum(len(l["text"].split()) for sc in scenes for l in sc["lines"] if l.get("who") != "biscuit")


def load_history():
    try:
        return json.load(open(HISTORY, encoding="utf-8"))
    except FileNotFoundError:
        return []


def generate(topic=None, out_dir=None):
    key = os.environ.get("GEMINI_API_KEY")
    if not gs.has_ai_key():
        raise SystemExit("Isi OPENROUTER_API_KEY atau GEMINI_API_KEY.")
    out_dir = out_dir or os.path.join(HERE, "episodes")
    os.makedirs(out_dir, exist_ok=True)
    past = [h["topic"] for h in load_history()][-60:]
    prompt = OUTLINE_PROMPT
    if past:
        prompt += "\nEPISODES ALREADY MADE (do something DIFFERENT):\n- " + "\n- ".join(past)
    prompt += f"\nTHIS EPISODE'S TOPIC: {topic}" if topic else "\nPick a fresh, relatable everyday-family topic."
    today = datetime.date.today()
    if os.environ.get("EPISODE_SEASON", "1") != "0" and today.month == 12 and today.day <= 26:
        prompt += ("\nSEASON: it is Christmas time. Make this a CHRISTMAS episode (secular holiday fun only, nothing "
                   "religious): use the Christmas locations for most scenes, and Santa may appear as a guest.")
    outline = _ask(prompt, key, check_outline)
    print(f"[episode] outline: {outline['title']}")

    scenes, previous = [], ""
    per_act = [500, 700, 550]
    for i, act in enumerate(outline["acts"]):
        n = len(act["scenes"])
        rule = ("Scene 1 is the COLD OPEN from the outline: the very first line is a shout or a shocking reveal "
                "(emotion angry or shocked, a big action like shake/fall/jump, with sfx), the conflict is clear within "
                "5 seconds, NO hello/introductions/scene-setting, about 6-10 lines, and its last line is Max to the "
                "viewer: \"Okay... let me explain how we got here.\" Scene 2 then starts the story from the beginning."
                if i == 0 else
                "Act 3 must end with a twist and a final punchline line with \"sfx\": \"rimshot\" and \"zoom\": true."
                if i == 2 else "Things must get worse and funnier.")

        def check_act(d, n=n, act=act):
            sc = d["scenes"]
            fix_names(sc)
            if len(sc) != n:
                raise ValueError(f"harus {n} adegan, ada {len(sc)}")
            for got, want in zip(sc, act["scenes"]):
                got["bg"], got["cast"] = want["bg"], want["cast"]          # paksa sesuai outline
            render_long.validate({"scenes": sc})

        prev_txt = ""
        if previous:
            prev_txt = "STORY SO FAR (last lines of the previous act):\n" + previous
        data = _ask(ACT_PROMPT.format(act=i + 1, outline=json.dumps(outline, ensure_ascii=False), previous=prev_txt,
                                      words=per_act[i], n=n, act_rule=rule), key, check_act)
        scenes += data["scenes"]
        last = [l for sc in data["scenes"] for l in sc["lines"]][-8:]
        previous = "\n".join(f'{l["who"]}: {l["text"]}' for l in last)
        print(f"[episode] babak {i + 1}: {words_of(data['scenes'])} kata")

    total_words = words_of(scenes)
    print(f"[episode] total {total_words} kata")
    ep = {"title": outline["title"], "thumbnail_text": outline.get("thumbnail_text"), "topic": outline["topic"],
          "scenes": scenes, "youtube": outline["youtube"]}
    script = "\n".join(f'[{sc["bg"]}] ' + " / ".join(f'{l["who"]}: {l["text"]}' for l in sc["lines"]) for sc in scenes)
    try:
        review = _ask(JUDGE_PROMPT + script, key, temperature=0.3, tries=2, role="judge")
        sc = review["scores"]
        review["total"] = sum(int(sc[k]) for k in ("hook", "story", "jokes", "ending", "clarity"))
        review["lolos"] = review["total"] >= int(os.environ.get("MIN_SCORE_EPISODE", "32"))
    except Exception as e:  # noqa
        print("[episode] juri gagal:", e)
        review = {"total": None, "lolos": True, "ringkasan": outline["topic"], "kenapa_lucu": "-", "risiko": "-", "saran": "-"}
    review["kata"] = total_words
    ep["review"] = review
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    path = os.path.join(out_dir, f"ep_{stamp}.json")
    json.dump(ep, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    hist = load_history()
    hist.append({"date": stamp, "title": ep["title"], "topic": ep["topic"], "score": review.get("total")})
    json.dump(hist, open(HISTORY, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"[episode] {ep['title']} -> {path} (skor {review.get('total')})")
    return path


if __name__ == "__main__":
    generate(" ".join(sys.argv[1:]) or None)
