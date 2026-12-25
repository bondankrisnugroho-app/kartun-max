"""
Penulis VIDEO 3-4 MENIT. Urutannya sengaja seperti ruang penulis sitkom:

  1. KEMASAN DULU : 8 ide (judul + thumbnail + hook), dipilih oleh AI yang berperan sebagai penonton
  2. KERANGKA     : 6-7 adegan, satu pertanyaan ditahan sampai akhir, satu petunjuk jujur di awal
  3. NASKAH       : ditulis dengan kamera, jeda, dan benda yang terlihat
  4. PEMERIKSAAN  : aturan pasti (panjang, hook, pola lama, petunjuk terbayar) dicek oleh kode, bukan AI
  5. PANEL        : tiga penonton (AS, Inggris, Jerman) menandai detik mereka akan pergi -> naskah ditulis ulang
  6. PILIH        : naskah terbaik disimpan + ringkasan bahasa Indonesia

Pemakaian:  python generate_mid.py ["topik opsional"]      Butuh OPENROUTER_API_KEY (atau GEMINI_API_KEY).
"""
import datetime
import json
import os
import re
import sys
import time
import urllib.error

import comedy_bank as cb
import generate_episode as ge
import generate_story as gs
import props
import render_mid
import viewer_bank as vb

HERE = os.path.dirname(os.path.abspath(__file__))
HISTORY = os.path.join(HERE, "history_mid.json")
WORDS = (410, 600)                 # suara ElevenLabs lebih pelan: 533 kata = 3:45. Batas bawah rendah supaya tidak ada kalimat pengisi
LINES = (50, 95)
MIN_PANEL = float(os.environ.get("MIN_PANEL", "7.3"))      # rata-rata 1-10
ROUNDS = int(os.environ.get("REWRITES", "2"))
DRAFTS = int(os.environ.get("DRAFTS", "2"))
NOTES = "Three viewers watched it. Fix every point, keep what they loved, do not add length: "
# Pola "Max membuka usaha" dipakai di hampir semua episode lama -> dilarang di judul & topik.
BUSINESS = re.compile(r"\b(sells?|selling|sold|charges?|charging|bills?|business|company|compan\w+|agency|inc|startup|launch\w*|customers?|"
                      r"subscription|fees?|rents? out|premium|package)\b", re.I)
STIFF = re.compile(r"\b(I am|you are|it is|that is|he is|she is|we are|they are|do not|does not|did not|is not|are not|cannot|can not|will not|I will|I have (?!a|to|the|two|no|my)|"
                   r"what is|who is|where is)\b(?=\s\w)", re.I)
SLOW = re.compile(r"let me explain|how we got here|^(hi|hey|hello|good morning|so,? today|guys)\b", re.I)

BIBLE = ge.BIBLE.replace("(8-10 minute episodes)", "(3-4 minute episodes)")
# sifat Max disamakan dengan versi Shorts: anak kecil sungguhan, bukan direktur perusahaan
BIBLE = BIBLE.replace("""- "max": MAX, 10. Mischievous genius prankster and tiny CEO. Calm, smug, speaks like a corporate lawyer.
  Always has a "technically correct" excuse. Rarely scared.""", """- "max": MAX, 10. Mischievous genius prankster. Calm, smug, talks like a real 10-year-old who is too smart.
  Always has an excuse ready. Rarely scared.""")
BIBLE = BIBLE[:BIBLE.index("VISUAL LIMIT:")] + f"""
WHAT CAN BE SEEN: the characters, the room, and these objects ONLY (use the exact key): {", ".join(sorted(props.PROPS))}.
Objects that can carry a short text (max 10 characters): {", ".join(sorted(props.WITH_TEXT))}.
Anything else must be talked about as off-screen.
"""
STYLE = """
VOICE: Max is a calm, polite, frighteningly reasonable 10-year-old. He asks simple questions that ruin adults. He does NOT talk like
a CEO or a lawyer. Dad is proud, dramatic and lovable. Mom says less than everyone and is always right. Leo tells the truth by
accident. Brad is sincerely nice, which is the problem.
LANGUAGE: short spoken American English a German teenager understands. No puns, no idioms that need explaining.
ALWAYS use contractions the way people talk: "I'm", "don't", "you're", "that's", "it's". "I am going" sounds like a robot.
REAL TALK: people interrupt, dodge the question, answer something else, repeat one word back. A line that only reports information is dead.
PLACES: kitchen, living_room, bedroom and backyard belong to Max's family ONLY. Brad's house can only be seen from outside (front_yard).
OBJECTS: show an object only when the dialogue is about exactly that object. Never use one as a stand-in for something else.
"""

_REF = json.load(open(os.path.join(HERE, "episodes_mid", "contoh_thermostat.json"), encoding="utf-8"))


def reference():
    """Naskah patokan mutu: dipakai penulis sebagai contoh ritme, dan juri sebagai ukuran nilai 8."""
    return "\n".join(f"[{s['bg']}]\n" + "\n".join(f"{l['who']}: {l['text']}" + (f" <silence {l['beat']}s>" if l.get("beat") else "") for l in s["lines"])
                     for s in _REF["scenes"])



MAX_TOKENS = int(os.environ.get("MID_MAX_TOKENS", "30000"))      # termasuk token "berpikir" model
BUDGET = float(os.environ.get("MID_BUDGET", "1.0"))              # batas biaya penulisan per video (US$)
SPENT = {"usd": 0.0, "reasoning": True}


def call(prompt, role, temperature, effort="low"):
    """Penulis: Claude lewat OpenRouter, berpikir seperlunya. Juri: tetap jalur lama (Gemini dulu)."""
    key = os.environ.get("OPENROUTER_API_KEY")
    if role not in ("writer", "panel") or not key:
        return gs.call_gemini(prompt, os.environ.get("GEMINI_API_KEY"), temperature=temperature, role=role)
    if SPENT["usd"] >= BUDGET and not SPENT.get("wajib"):
        raise RuntimeError(f"batas biaya US${BUDGET} per video tercapai")
    body = {"model": gs.OPENROUTER_MODEL, "temperature": min(temperature, 1.0), "max_tokens": MAX_TOKENS, "usage": {"include": True},
            "messages": [{"role": "system", "content": "You are a sitcom writer. Reply with valid JSON only, no markdown."},
                         {"role": "user", "content": prompt}]}
    if SPENT["reasoning"]:
        body["reasoning"] = {"effort": effort}
    try:
        d = gs._post("https://openrouter.ai/api/v1/chat/completions", body, {"Authorization": f"Bearer {key}", "X-Title": "Max Attacks cartoon"})
    except urllib.error.HTTPError as e:
        if e.code == 400 and SPENT["reasoning"]:                 # model tidak mengenal pengaturan ini -> ulangi tanpa itu
            SPENT["reasoning"] = False
            print("[mid] pengaturan reasoning ditolak, dilepas:", e.read()[:200])
            return call(prompt, role, temperature, effort)
        raise
    c, u = d["choices"][0], d.get("usage") or {}
    SPENT["usd"] += float(u.get("cost") or 0)
    think = (u.get("completion_tokens_details") or {}).get("reasoning_tokens")
    print(f"[mid] {gs.OPENROUTER_MODEL}: {u.get('completion_tokens')} token (berpikir {think}), selesai={c.get('finish_reason')}, "
          f"biaya sejauh ini US${SPENT['usd']:.2f}")
    return c["message"].get("content")


def ask(prompt, check=None, role="writer", temperature=1.0, tries=3, effort="low"):
    err = None
    for i in range(tries):
        try:
            raw = call(prompt if not err else prompt + f"\n\nYour previous answer was rejected: {err}. Fix it.", role, temperature, effort)
            if not raw:
                raise ValueError("empty answer; answer with the JSON only")
            d = gs.parse_json(raw)
            if check:
                check(d)
            return d
        except urllib.error.HTTPError as e:
            msg = e.read()[:200]
            print(f"[mid] OpenRouter HTTP {e.code} {msg!r}")
            if e.code in (401, 402, 403):
                raise RuntimeError(f"OpenRouter menolak (HTTP {e.code}): cek kunci atau saldo")
            time.sleep(15)
        except (ValueError, KeyError, TypeError, AttributeError, IndexError, OSError, render_mid.StoryError) as e:
            err = str(e)[:1200]
            print(f"[mid] percobaan {i + 1} ditolak: {err}")
    raise RuntimeError(f"AI gagal memberi jawaban valid: {err}")


def load_history():
    try:
        return json.load(open(HISTORY, encoding="utf-8"))
    except FileNotFoundError:
        return []


def pick_recipe():
    """Resep bergiliran: yang paling jarang dipakai keluar dulu."""
    h = load_history()[-40:]
    eng = gs._least_used([e[0] for e in vb.ENGINES], [x.get("engine") for x in h[-9:]])
    e = next(x for x in vb.ENGINES if x[0] == eng)
    tropes, used = [], [x.get("trope") for x in h]
    for _ in range(4):
        t = gs._least_used([x for x in cb.TROPES if x not in tropes], used)
        tropes.append(t)
    return {"engine": e[0], "engine_text": e[1], "question": e[2], "tropes": tropes,
            "technique": gs._least_used(cb.TECHNIQUES, [x.get("technique") for x in h[-7:]]),
            "hook": gs._least_used(vb.HOOKS_MID, [x.get("hook") for x in h[-5:]]),
            "ending": gs._least_used(vb.ENDINGS, [x.get("ending") for x in h[-5:]])}


# --------------------------------------------------------------- 1. kemasan
def pitch(rec, topic):
    past = [h["title"] + ": " + h["topic"] for h in (ge.load_history() + load_history())][-60:]
    p = BIBLE + STYLE + vb.VIEWER_NEEDS + f"""
Pitch 8 different episodes. PACKAGING FIRST: if the title and one picture do not make a stranger curious, the episode is worthless.
RECIPE: story engine = {rec['engine_text']}
Family truths to build on (use a different one for each pitch when possible): {json.dumps(rec['tropes'])}
Hook shape: {rec['hook']}
FORBIDDEN: Max selling, charging, renting, launching or running anything. No company, agency, fee or package.
FORBIDDEN words: {", ".join(cb.BANNED_PHRASES)}.
Title: 3-8 words, max 50 characters, no emoji, does not start with "Max", understandable to someone who never saw the show.
Title style examples (style only): {json.dumps(vb.TITLE_SHAPES)}
Thumbnail text: 2-4 words that ADD to the title and never repeat it.
ALREADY MADE, do something different: {json.dumps(past, ensure_ascii=False)}
{"THIS EPISODE'S TOPIC (all 8 pitches): " + topic if topic else ""}
Answer ONLY JSON: {{"pitches": [{{"title": "...", "thumbnail_text": "...", "thumbnail_picture": "one face + one object",
"first_line": "max 8 words", "trope": "...", "open_question": "...", "secret_answer": "the surprising final reveal",
"topic": "one sentence"}}]}}"""

    def ok(d):
        old = {_norm(t) for t in vb.TITLE_SHAPES} | {_norm(h["title"]) for h in load_history() + ge.load_history()}
        good = [x for x in d["pitches"] if _norm(x["title"]) not in old and not BUSINESS.search(x["title"] + " " + x["topic"]) and len(x["title"]) <= 55
                and not x["title"].lower().startswith("max") and len(x["first_line"].split()) <= 9]
        if len(good) < 3:
            raise ValueError("need at least 3 pitches with NEW titles (never copy the style examples), without business schemes, title max 50 characters, first line max 8 words")
        d["pitches"] = good
    ps = ask(p, ok)["pitches"]
    q = "You are three strangers:\n" + "\n".join(f"- {n}: {d}" for n, d in vb.PANEL) + """
Your home feed shows these 8 videos from a channel you have never heard of. Score every pitch 1-10 on:
click (would you really tap it?), home (is it exactly like a house you know?), guess (10 = you cannot guess the reveal, but it is fair).
Be harsh; most videos get ignored. Answer ONLY JSON: {"ranking": [{"index": 0, "click": n, "home": n, "guess": n, "why": "..."}]}
PITCHES: """ + json.dumps(list(enumerate(ps)), ensure_ascii=False)
    try:
        rk = ask(q, lambda d: [ps[int(r["index"])] for r in d["ranking"]], role="judge", temperature=0.4)["ranking"]
        best = max(rk, key=lambda r: 2 * float(r["click"]) + float(r["home"]) + float(r["guess"]))
        print("[mid] ide terpilih:", ps[int(best["index"])]["title"], best)
        return ps[int(best["index"])]
    except Exception as e:  # noqa
        print("[mid] pemilihan ide gagal, pakai ide pertama:", e)
        return ps[0]


# --------------------------------------------------------------- 2. kerangka
def outline(rec, idea):
    p = BIBLE + STYLE + vb.VIEWER_NEEDS + f"""
IDEA: {json.dumps(idea, ensure_ascii=False)}
STORY ENGINE: {rec['engine_text']}
COMEDY TECHNIQUE: {rec['technique']}
ENDING SHAPE: {rec['ending']}
Write the beat outline: 6 or 7 scenes, about 25-35 seconds each, at least 3 different locations, 2-4 characters per scene.
- Scene 1 starts inside the problem. No flash-forward and no flashback.
- Every scene changes the situation: new suspect, new object, new lie or a reversal. Never the same joke twice.
- The viewer must NOT know the answer early. No scene before the reveal may state or show it.
- "plant": one innocent, TRUE sentence spoken in scene 1-4 that sounds like it means something else and only makes sense after the reveal. "payoff": the line in the last two scenes that
  makes the viewer remember it.
- "answer_line": the line that answers the open question. It comes in the second-to-last scene or later.
- The last scene is a very short tag (3-5 lines) with one extra laugh.
Answer ONLY JSON: {{"open_question": "...", "plant": "...", "payoff": "...", "answer_line": "...",
"scenes": [{{"bg": "...", "night": false, "cast": ["left to right"], "beat": "2 sentences", "new": "what changes", "objects": ["..."]}}]}}"""

    def ok(o):
        ge.fix_names(o["scenes"])
        if not 5 <= len(o["scenes"]) <= 8:
            raise ValueError("6 or 7 scenes")
        if len({s["bg"] for s in o["scenes"]}) < 3:
            raise ValueError("at least 3 different locations")
        for s in o["scenes"]:
            if s["bg"] not in render_mid.bgw.BACKGROUNDS or not 1 <= len(s["cast"]) <= 4:
                raise ValueError(f"bad location or cast: {s['bg']} {s['cast']}")
        [o[k] for k in ("open_question", "plant", "payoff", "answer_line")]
    return ask(p, ok, effort="medium")


# --------------------------------------------------------------- 3. naskah
FORMAT = """
LINE FIELDS
"who", "text" (max 16 words), "emotion": neutral|happy|angry|shocked|sad|smug,
"pose": idle|point|up|hips|shrug|wave|facepalm|headgrab, "react": {"<cast key>": "<emotion>"},
"shot": close|two|wide  (close = the default for jokes, wide only for entrances and falls),
"beat": seconds of silence AFTER the line, 0.4-1.7, and "beat_look": "<cast key>" = whose face we see in that silence.
   Use 7-14 beats in the whole episode. The biggest one (1.3-1.7) comes right after the answer line.
"insert": {"prop": "...", "text": "..."} = the object fills the screen after the line. 3-8 times in the whole episode.
"hold": {"prop": "...", "text": "..."} = the speaker holds it for the rest of the scene.
"gag": {"who": "biscuit", "prop": "pizza"} = someone NOT in the cast walks past behind the talk, ignored by everyone. 1-2 times.
"action": jump|shake|fall|tremble|enter|exit (4-9 in the whole episode; "fall" max 2),
"sfx": boing|rimshot|crash|whoosh|slide_down|slide_up|pop|ding|gasp|bark (max 1 rimshot in the whole episode),
"zoom": true (max 5).
SCENE FIELDS: "bg", "night": true|false, "cast", "props": [{"prop": "...", "text": "...", "x": 1330, "y": 250, "size": 150}] (on the wall,
x 200-1750, y 150-420; optional, only if the story needs it), "lines".
"biscuit" only says "Woof." or "Woof woof."
Leave out every optional field you do not use (no nulls, no empty objects).
"""


def words_of(ep):
    return sum(len(l["text"].split()) for s in ep["scenes"] for l in s["lines"] if l["who"] != "biscuit")


def _norm(s):
    return re.sub(r"[^a-z0-9 ]", "", s.lower()).strip()


def check(ep):
    """Aturan yang dicek KODE. Pesan error dikirim balik ke penulis."""
    ge.fix_names(ep["scenes"])
    render_mid.validate(ep)
    ls = [l for s in ep["scenes"] for l in s["lines"]]
    n, w = len(ls), words_of(ep)
    err = []
    if not WORDS[0] <= w <= WORDS[1]:
        err.append(f"{w} spoken words; must be {WORDS[0]}-{WORDS[1]}")
    if not LINES[0] <= n <= LINES[1]:
        err.append(f"{n} lines; must be {LINES[0]}-{LINES[1]}")
    if len(ls[0]["text"].split()) > 8:
        err.append("the first line must be max 8 words")
    if any(SLOW.search(l["text"]) for l in ls[:4]) or any("let me explain" in l["text"].lower() for l in ls):
        err.append("no greeting, no set-up, no 'let me explain' flashback")
    long = [l["text"] for l in ls if len(l["text"].split()) > 19]
    if long:
        err.append(f"too long to say in one breath: {long[:2]}")
    text = [_norm(l["text"]) for l in ls]

    def where(key):
        k = _norm(ep.get(key, ""))
        return next((i / n for i, t in enumerate(text) if k and (k in t or t in k and len(t) > 12)), None)
    a, pl, pay = where("answer_line"), where("plant"), where("payoff")
    if a is None or a < 0.68:
        err.append("answer_line must appear word for word in the last third")
    if pl is None or pl > 0.55:
        err.append("plant must appear word for word in the first half")
    if pay is None or pay < 0.65:
        err.append("payoff must appear word for word near the end")
    loud = sum(l["emotion"] in ("angry", "shocked") for l in ls) / n
    if loud > 0.48:
        err.append(f"{loud:.0%} of the lines are angry or shocked; keep it under 45% and let calm lines land")
    for key, lo, hi in (("beat", 5, 26), ("insert", 2, 10)):
        c = sum(bool(l.get(key)) for l in ls)
        if not lo <= c <= hi:
            err.append(f"{c} lines have '{key}'; use {lo}-{hi}")
    if sum(l.get("sfx") == "rimshot" for l in ls) > 1:
        err.append("only one rimshot")
    dull = run = 0
    for l in ls:                                       # terlalu lama tanpa perubahan gambar
        run = 0 if any(l.get(k) for k in ("beat", "insert", "action", "gag", "zoom")) else run + 1
        dull = max(dull, run)
    if dull > 8:
        err.append(f"{dull} lines in a row without a beat, object, action or zoom; max 7")
    blob = " ".join(l["text"] for l in ls).lower()
    stiff = [l["text"] for l in ls if STIFF.search(l["text"])]
    if len(stiff) > 4:
        err.append(f"{len(stiff)} lines sound like a robot because they have no contractions; use I'm, don't, it's, you're. Fix all of: {stiff}")
    brad_in = [i + 1 for i, s in enumerate(ep["scenes"]) if s["bg"] in ("living_room", "kitchen", "bedroom") and set(s["cast"]) & {"brad"} and
               not set(s["cast"]) & {"dad", "mom"}]
    if brad_in:
        err.append(f"scene {brad_in}: this room is in Max's house, not Brad's; move it to front_yard or add Dad or Mom")
    bad = [b for b in cb.BANNED_PHRASES if b in blob]
    if bad:
        err.append("overused words: " + ", ".join(bad))
    if len(BUSINESS.findall(blob)) > 2:
        err.append("this turned into a business scheme again; keep it about the family")
    for l in ls:
        if l["who"] == "biscuit" and any(x.strip("!.,?").lower() != "woof" for x in l["text"].split()):
            err.append("Biscuit only says Woof")
            break
    if err:
        raise ValueError("; ".join(err))


def compact(ep):
    """Buang kolom kosong supaya hemat token."""
    out = {k: ep.get(k) for k in ("plant", "payoff", "answer_line", "comment_question")}
    out["scenes"] = [{**{k: v for k, v in s.items() if k != "lines" and v}, "lines": [{k: v for k, v in l.items() if v not in (None, "", 0, 0.0, {}, [])}
                                                                                    for l in s["lines"]]} for s in ep["scenes"]]
    return out


def write(rec, idea, out):
    p = BIBLE + STYLE + vb.VIEWER_NEEDS + FORMAT + f"""
IDEA: {json.dumps(idea, ensure_ascii=False)}
OUTLINE (keep scene order, bg and cast): {json.dumps(out, ensure_ascii=False)}
COMEDY TECHNIQUE: {rec['technique']}
FORBIDDEN words: {", ".join(cb.BANNED_PHRASES)}.
QUALITY REFERENCE. Copy its rhythm, dodging, silences and how the clue pays off. Do NOT copy its topic, jokes or structure:
{reference()}

Write the full script: {WORDS[0] + 40}-{WORDS[1] - 60} spoken words, {LINES[0] + 5}-{LINES[1] - 15} lines. First line: "{idea['first_line']}" (you may improve it, max 8 words).
Write "plant", "payoff" and "answer_line" word for word as they are spoken in your script.
"comment_question": max 5 words, two clear sides.
Answer ONLY JSON: {{"plant": "...", "payoff": "...", "answer_line": "...", "comment_question": "...", "scenes": [...]}}"""

    def shape(d):
        if len(d["scenes"]) < 5 or not all(l["who"] and l["text"] for s in d["scenes"] for l in s["lines"]):
            raise ValueError("every scene needs lines with who and text")
        [d[k] for k in ("plant", "payoff", "answer_line")]
    return repair(ask(p, shape))


def rewrite(rec, idea, ep, notes):
    """Kepala penulis menulis ulang penuh berdasarkan keluhan penonton (lebih baik daripada menambal belasan baris)."""
    p = BIBLE + STYLE + vb.VIEWER_NEEDS + FORMAT + f"""
You are the head writer. Rewrite this script so all three viewers stay. {notes}
HOW: cut every line that explains a joke. Cut every joke whose object or event was never set up on screen. Keep the 3-4 best running
ideas and let them build. Never add filler to reach a length; {WORDS[0] + 20}-{WORDS[1] - 60} spoken words is the range, shorter is fine.
IDEA: {json.dumps(idea, ensure_ascii=False)}
QUALITY REFERENCE (rhythm only, do not copy content):
{reference()}
CURRENT SCRIPT: {json.dumps(compact(ep), ensure_ascii=False)}
FORBIDDEN words: {", ".join(cb.BANNED_PHRASES)}.
Answer ONLY JSON: {{"plant": "...", "payoff": "...", "answer_line": "...", "comment_question": "...", "scenes": [...]}}"""

    def shape(d):
        if len(d["scenes"]) < 5 or not all(l["who"] and l["text"] for s in d["scenes"] for l in s["lines"]):
            raise ValueError("every scene needs lines with who and text")
        [d[k] for k in ("plant", "payoff", "answer_line")]
    return repair(ask(p, shape, effort="medium"))


def revise(ep, problems):
    """Minta AI mengganti baris yang bermasalah saja (murah), bukan menulis ulang semuanya."""
    c, n = compact(ep), 0
    listing = []
    for si, s in enumerate(c["scenes"]):
        listing.append(f"SCENE {si + 1} {json.dumps({k: v for k, v in s.items() if k != 'lines'}, ensure_ascii=False)}")
        for l in s["lines"]:
            n += 1
            listing.append(f"{n}. {json.dumps(l, ensure_ascii=False)}")
    p = BIBLE + STYLE + vb.VIEWER_NEEDS + FORMAT + f"""
CURRENT SCRIPT ({words_of(ep)} spoken words, {n} lines). plant: {ep.get('plant')} | payoff: {ep.get('payoff')} | answer_line: {ep.get('answer_line')}
{chr(10).join(listing)}

FIX THIS, keep everything that works, change as few lines as possible (never more than 30):
{problems}
FORBIDDEN words: {", ".join(cb.BANNED_PHRASES)}. Keep the total between {WORDS[0]} and {WORDS[1]} spoken words.
Answer ONLY JSON. Numbers refer to the list above. Every new line is a complete line object:
{{"replace": [{{"n": 12, "line": {{...}}}}], "delete": [40], "insert_after": [{{"n": 20, "line": {{...}}}}],
"plant": "...", "payoff": "...", "answer_line": "...", "comment_question": "max 5 words"}}"""

    def ok(d):
        for r in (d.get("replace") or []) + (d.get("insert_after") or []):
            int(r["n"]), r["line"]["who"], r["line"]["text"]
    d = ask(p, ok)
    rep = {int(r["n"]): r["line"] for r in d.get("replace") or []}
    ins, gone, n, new = {}, {int(x) for x in d.get("delete") or []}, 0, json.loads(json.dumps(c))
    for r in d.get("insert_after") or []:
        ins.setdefault(int(r["n"]), []).append(r["line"])
    for s in new["scenes"]:
        lines = []
        for l in s["lines"]:
            n += 1
            if n not in gone:
                lines.append(rep.get(n, l))
            lines += ins.get(n, [])
        s["lines"] = lines
    new["scenes"] = [s for s in new["scenes"] if s["lines"]]
    for k in ("plant", "payoff", "answer_line", "comment_question"):
        new[k] = d.get(k) or new.get(k)
    print(f"[mid] perbaikan: ganti {len(rep)}, hapus {len(gone)}, tambah {sum(map(len, ins.values()))} baris")
    return new


def repair(ep, tries=4):
    for i in range(tries + 1):
        try:
            check(ep)
            return ep
        except (ValueError, KeyError, TypeError, AttributeError, render_mid.StoryError) as e:
            print(f"[mid] pemeriksaan: {e}")
            if i == tries:
                raise RuntimeError(f"naskah belum lolos setelah {tries} perbaikan: {e}")
            ep = revise(ep, str(e))


# --------------------------------------------------------------- 5. panel penonton
def panel(ep, idea):
    num = "\n".join(f"{i + 1}. [{s['bg']}] {l['who']} ({l['emotion']}): {l['text']}" + (f"  <silence {l['beat']}s>" if l.get("beat") else "") +
                    (f"  <object: {l['insert']['prop']} {l['insert'].get('text') or ''}>" if l.get("insert") else "")
                    for i, (s, l) in enumerate((s, l) for s in ep["scenes"] for l in s["lines"]))
    p = "You are three real viewers, not writers and not polite:\n" + "\n".join(f"- {n}: {d}" for n, d in vb.PANEL) + vb.VIEWER_NEEDS + f"""
You clicked "{idea['title']}". Watch the script line by line. For EACH viewer report the exact line where your thumb moves to leave
(or 0 if you stay to the end), the one line that made you laugh out loud, and anything confusing, repeated, cruel or fake-sounding.
Also report "guessed_line": the first line where you already knew the final answer (0 = you were surprised at the reveal).
CALIBRATION: the script below called REFERENCE is an 8. Most scripts are a 5 or 6. Give 8 only if this one is as good, line by line.
Give "real" 5 or less if the dialogue sounds translated or like characters reporting facts to each other.
REFERENCE:
{reference()}
END OF REFERENCE
Scores 1-10, 7 = I would watch another one, 9 = I send it to my family.
Answer ONLY JSON: {{"viewers": [{{"name": "...", "leave_line": 0, "leave_why": "...", "guessed_line": 0, "best_line": 0, "problems": ["line N: ..."],
"hook": n, "laugh": n, "real": n, "ending": n}}],
"fixes": ["max 6 concrete rewrites, with line numbers"],
"ringkasan": "4-5 kalimat bahasa Indonesia: alur cerita", "kenapa_lucu": "2-3 kalimat bahasa Indonesia",
"risiko": "bahasa Indonesia: hal yang bisa menyinggung/membingungkan, atau '-'"}}
SCRIPT:
{num}"""

    def ok(d):
        if len(d["viewers"]) < 3:
            raise ValueError("need all three viewers")
        [float(v[k]) for v in d["viewers"] for k in ("hook", "laugh", "real", "ending")]
    r = ask(p, ok, role="panel", temperature=0.4)
    vs = r["viewers"]
    r["skor"] = round(sum(float(v[k]) for v in vs for k in ("hook", "laugh", "real", "ending")) / (4 * len(vs)), 1)
    n = sum(len(s["lines"]) for s in ep["scenes"])
    early = sum(0 < int(v.get("guessed_line") or 0) < 0.55 * n for v in vs)
    if early >= 2:                                               # jawaban ketahuan terlalu cepat -> nilai dipotong
        r["skor"] = round(r["skor"] - 1.5, 1)
        r.setdefault("fixes", []).insert(0, "Two or more viewers knew the answer before the middle. Hide it: rewrite the lines that give it away.")
    r["bertahan"] = sum(int(v.get("leave_line") or 0) == 0 for v in vs)
    return r


# --------------------------------------------------------------- 6. metadata
def metadata(ep, idea):
    chars = [k for k in render_mid.characters.CHARACTERS]
    p = f"""You package YouTube videos for the USA and Europe. Episode idea: {json.dumps(idea, ensure_ascii=False)}
Script answer (NEVER reveal it): {ep['answer_line']}
Write:
- "titles": 3 options, 3-8 words, max 50 characters, no emoji, no clickbait the episode does not deliver, not starting with "Max". Best first.
- "description": line 1 = the situation in one sentence a stranger understands (this shows in search). Line 2 = one teasing sentence.
  Line 3 = the comment question. Then exactly 3 hashtags. No list of characters.
- "tags": 8-12 real search phrases.
- "thumbnails": 3 DIFFERENT designs. "layout": face_left|face_right|tiny|duel (use 3 different ones), "hero" and "side" from {chars}
  ("side" may be null, required for duel), "hero_expr"/"side_expr": neutral|happy|angry|shocked|sad|smug, "prop" from {sorted(props.PROPS)},
  "prop_text" (max 6 characters or null), "text": 2-4 words that add to the title and never repeat it,
  "color": blue|red|green|purple|orange|teal, "bg": a location key used in the episode ({sorted({s['bg'] for s in ep['scenes']})}).
Answer ONLY JSON with those keys."""

    def ok(d):
        d["titles"] = [t for t in d["titles"] if len(t) <= 60 and not BUSINESS.search(t)]
        if not d["titles"] or not d["thumbnails"]:
            raise ValueError("titles max 50 characters without business words; 3 thumbnails")
        for t in d["thumbnails"]:
            if t.get("hero") not in chars or (t.get("side") and t["side"] not in chars) or (t.get("prop") and t["prop"] not in props.PROPS):
                raise ValueError(f"unknown hero/side/prop in {t}")
            if t.get("layout") == "duel" and not t.get("side"):
                raise ValueError("duel needs a side character")
            if len(t["text"].split()) > 4:
                raise ValueError("thumbnail text max 4 words")
            for k in ("hero_expr", "side_expr"):
                if t.get(k) not in render_mid.characters.EXPRESSIONS:
                    t[k] = "shocked"
    return ask(p, ok)


def generate(topic=None, out_dir=None):
    if not gs.has_ai_key():
        raise SystemExit("Isi OPENROUTER_API_KEY atau GEMINI_API_KEY.")
    out_dir = out_dir or os.path.join(HERE, "episodes_mid")
    os.makedirs(out_dir, exist_ok=True)
    SPENT["usd"] = 0.0
    rec = pick_recipe()
    print("[mid] resep:", {k: rec[k] for k in ("engine", "technique", "hook", "ending")})
    idea = pitch(rec, topic)
    out = outline(rec, idea)
    best = None
    ep, notes = None, ""
    try:                                                         # dua naskah berbeda, lanjutkan yang lebih baik
        cand = []
        for i in range(DRAFTS):
            e = write(rec, idea, out)
            v = panel(e, idea)
            print(f"[mid] naskah awal {i + 1}: {words_of(e)} kata, skor {v['skor']}/10, {v['bertahan']}/3 bertahan")
            cand.append((e, v))
    except RuntimeError as e:
        if not cand:
            raise
        print("[mid] hanya satu naskah awal:", e)
    best = max(cand, key=lambda x: (x[1]["skor"], x[1]["bertahan"]))
    ep = best[0]
    notes = NOTES + json.dumps({"fixes": best[1].get("fixes"), "viewers": best[1]["viewers"]}, ensure_ascii=False)
    for rnd in range(ROUNDS if best[1]["skor"] < 8.0 or best[1]["bertahan"] < 3 else 0):
        try:
            ep = rewrite(rec, idea, best[0], notes)
            rv = panel(ep, idea)
        except RuntimeError as e:
            if best is None:
                raise
            print(f"[mid] tulis ulang gagal ({e}); pakai naskah terbaik sejauh ini")
            break
        print(f"[mid] perbaikan {rnd + 1}: {words_of(ep)} kata, skor {rv['skor']}/10, {rv['bertahan']}/3 penonton bertahan")
        if best is None or (rv["skor"], rv["bertahan"]) > (best[1]["skor"], best[1]["bertahan"]):
            best = (json.loads(json.dumps(ep)), rv)
        if rv["skor"] >= 8.0 and rv["bertahan"] == 3:
            break
        notes = NOTES + json.dumps({"fixes": best[1].get("fixes"), "viewers": best[1]["viewers"]}, ensure_ascii=False)
    ep, rv = best
    SPENT["wajib"] = True                                        # judul & thumbnail tetap dibuat walau batas biaya tercapai
    try:
        meta = metadata(ep, idea)
    except RuntimeError as e:
        print("[mid] metadata gagal, pakai bahan dari ide:", e)
        meta = {"titles": [idea["title"]], "description": idea["topic"] + "\n\n#cartoon #comedy #family", "tags": ["family cartoon", "funny cartoon", "animated comedy"],
                "thumbnails": [{"layout": "face_left", "hero": "dad", "hero_expr": "shocked", "text": idea["thumbnail_text"], "color": "blue"},
                               {"layout": "face_right", "hero": "max", "hero_expr": "smug", "side": "dad", "side_expr": "sad", "text": idea["thumbnail_text"], "color": "red"}]}
    SPENT["wajib"] = False
    rv["lolos"] = rv["skor"] >= MIN_PANEL and rv["bertahan"] >= 2
    rv["kata"], rv["biaya_naskah_usd"] = words_of(ep), round(SPENT["usd"], 2)
    ep = {"title": meta["titles"][0], "topic": idea["topic"], "open_question": out["open_question"], **ep, "recipe": rec, "review": rv,
          "thumbnail_text": idea["thumbnail_text"], "thumbnails": meta["thumbnails"][:3],
          "youtube": {"title": meta["titles"][0], "alt_titles": meta["titles"][1:], "description": meta["description"], "tags": meta["tags"]}}
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    path = os.path.join(out_dir, f"mid_{stamp}.json")
    json.dump(ep, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    h = load_history()
    h.append({"date": stamp, "title": ep["title"], "topic": ep["topic"], "score": rv["skor"], "engine": rec["engine"], "trope": idea.get("trope"),
              "technique": rec["technique"], "hook": rec["hook"], "ending": rec["ending"]})
    json.dump(h, open(HISTORY, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"[mid] {ep['title']} -> {path} (biaya penulisan US${SPENT['usd']:.2f})")
    return path


if __name__ == "__main__":
    generate(" ".join(sys.argv[1:]) or None)
