"""
Render EPISODE PANJANG (horizontal 1920x1080, 8-10 menit) dari cerita JSON.
Memakai karakter yang SAMA persis dengan Shorts (characters.py), ditambah latar lebar.

Pemakaian:
    python render_long.py episodes/contoh.json output/episode.mp4
Menghasilkan juga <nama>_thumb.png (1280x720).
"""
import json
import math
import os
import random
import re
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import audio
import backgrounds_wide as bgw
import characters
import motion
import xmas

FPS = 24
W, H = 1920, 1080
FEET_Y = 1035
GAP = 0.25
INTRO = 0.0     # tanpa kartu judul di awal: video langsung dibuka dengan cold open (retensi 30 detik pertama)
OUTRO = 6.0
TRANSITION = 0.7
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "fonts", "LuckiestGuy-Regular.ttf")
SCALES = {1: 1.0, 2: 0.95, 3: 0.88, 4: 0.8, 5: 0.74}
HEAD_Y = {"max": 385, "dad": 225, "mom": 270, "leo": 395, "biscuit": 545, "brad": 240, "pickett": 250, "santa": 238}
SPEAKING = [k for k, v in characters.CHARACTERS.items() if v["voice"]]


class StoryError(Exception):
    pass


# ----------------------------------------------------------------- validasi
XMAS_WORDS = re.compile(r"christmas|santa|x-?mas|sleigh|reindeer|snow|north pole|mistletoe|gingerbread|"
                        r"holiday lights|ornament|stocking|elves|\belf\b|jingle", re.I)


def is_christmas(story):
    """Cerita bertema Natal? (kata kunci di judul/topik/dialog, atau Santa ikut main)."""
    if os.environ.get("XMAS_MODE") in ("0", "1"):
        return os.environ["XMAS_MODE"] == "1"
    if any("santa" in sc.get("cast", []) for sc in story.get("scenes", [])):
        return True
    text = " ".join([story.get("title", ""), story.get("topic", "")] +
                    [ln.get("text", "") for sc in story.get("scenes", []) for ln in sc.get("lines", [])])
    return len(XMAS_WORDS.findall(text)) >= 2


def validate(ep):
    if not ep.get("scenes"):
        raise StoryError("episode tanpa scene")
    xmas_mode = is_christmas(ep)
    for si, sc in enumerate(ep["scenes"]):
        if xmas_mode:                       # cerita Natal -> latar dihias Natal / bersalju otomatis
            sc["bg"] = bgw.XMAS_SWAP.get(sc.get("bg"), sc.get("bg"))
        if sc.get("bg") not in bgw.BACKGROUNDS:
            raise StoryError(f"scene {si}: latar '{sc.get('bg')}' tidak dikenal")
        cast = sc.get("cast", [])
        if not 1 <= len(cast) <= 5 or any(c not in characters.CHARACTERS for c in cast):
            raise StoryError(f"scene {si}: cast tidak valid {cast}")
        if not sc.get("lines"):
            raise StoryError(f"scene {si}: tanpa dialog")
        for ln in sc["lines"]:
            if ln.get("who") not in cast:
                raise StoryError(f"scene {si}: '{ln.get('who')}' bicara tapi tidak ada di cast")
            if ln.get("emotion") not in characters.EXPRESSIONS:
                ln["emotion"] = "neutral"
            if ln.get("pose") not in motion.LINE_POSES:
                ln["pose"] = "idle"
            if ln.get("action") not in motion.ACTIONS:
                ln["action"] = None
            if ln.get("sfx") and ln["sfx"] not in audio.SFX_NAMES:
                ln["sfx"] = None
            ln["react"] = {k: v for k, v in (ln.get("react") or {}).items()
                           if k in cast and v in characters.EXPRESSIONS}
    return ep


# ----------------------------------------------------------------- timeline
def _levels(wav):
    hop = audio.SR // FPS
    n = max(1, int(math.ceil(len(wav) / hop)))
    rms = np.array([np.sqrt(np.mean(wav[i * hop:(i + 1) * hop] ** 2) + 1e-9) for i in range(n)])
    rms = rms / (rms.max() or 1)
    return np.digitize(rms, [0.12, 0.35, 0.62])


def build_timeline(ep):
    t = INTRO
    events, scene_starts = [], []
    for si, sc in enumerate(ep["scenes"]):
        scene_starts.append(t)
        t += TRANSITION if si > 0 else 0.3
        for ln in sc["lines"]:
            ch = characters.CHARACTERS[ln["who"]]
            if ch["voice"]:
                wav = audio.speak(ln["text"], ch["voice"], ln.get("emotion"))
            else:                                   # anjing: gonggongan sesuai jumlah kata
                n = max(1, min(4, len(ln["text"].split())))
                bark = audio.sfx("bark")
                wav = np.concatenate([bark] * n) / 0.6 * 0.85
            dur = len(wav) / audio.SR
            events.append({"scene": si, "start": t, "end": t + dur, "wav": wav, "levels": _levels(wav), **ln})
            t += dur + GAP
        t += 0.4
    return events, scene_starts, t + OUTRO


# ----------------------------------------------------------------- teks
def _font(size):
    return ImageFont.truetype(FONT, size)


class Captions:
    def __init__(self):
        self.cache = {}

    @staticmethod
    def chunks(text):
        words, out, cur = text.split(), [], []
        for w in words:
            if cur and (len(cur) >= 7 or len(" ".join(cur + [w])) > 38):
                out.append(cur)
                cur = []
            cur.append(w)
        if cur:
            out.append(cur)
        return out

    def word_index(self, ev, t):
        words = ev["text"].split()
        wts = np.array([len(w) + 2 for w in words], float)
        cum = np.cumsum(wts) / wts.sum() * (ev["end"] - ev["start"])
        return min(int(np.searchsorted(cum, t - ev["start"])), len(words) - 1)

    def layer(self, ev, wi):
        key = (id(ev), wi)
        if key in self.cache:
            return self.cache[key]
        chunks = self.chunks(ev["text"])
        acc = 0
        for words in chunks:
            if wi < acc + len(words):
                break
            acc += len(words)
        wci = wi - acc
        img = Image.new("RGBA", (W, 150), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        font, space = _font(62), 26
        name = characters.CHARACTERS[ev["who"]]["name"].upper()
        color = characters.CHARACTERS[ev["who"]]["color"]
        widths = [d.textlength(w.upper(), font=font) for w in words]
        total = sum(widths) + space * (len(words) - 1)
        if total > W - 160:
            font = _font(int(62 * (W - 160) / total))
            widths = [d.textlength(w.upper(), font=font) for w in words]
            total = sum(widths) + space * (len(words) - 1)
        x = (W - total) / 2
        d.text((W / 2, 22), name, font=_font(34), fill=color, stroke_width=6, stroke_fill="#111111", anchor="mm")
        for i, w in enumerate(words):
            d.text((x, 95), w.upper(), font=font, fill=color if i == wci else "#ffffff",
                   stroke_width=9, stroke_fill="#111111", anchor="lm")
            x += widths[i] + space
        if len(self.cache) > 300:
            self.cache.clear()
        self.cache[key] = img
        return img


def sunburst(w, h, c1, c2, rays=36):
    img = Image.new("RGBA", (w, h), c1)
    d = ImageDraw.Draw(img)
    R = max(w, h) * 1.5
    for i in range(0, rays, 2):
        a0, a1 = 2 * math.pi * i / rays, 2 * math.pi * (i + 1) / rays
        d.polygon([(w / 2, h / 2), (w / 2 + R * math.cos(a0), h / 2 + R * math.sin(a0)),
                   (w / 2 + R * math.cos(a1), h / 2 + R * math.sin(a1))], fill=c2)
    return img


def title_card(title):
    img = sunburst(W, H, "#ffd23f", "#ffc21a")
    d = ImageDraw.Draw(img)
    d.text((W / 2, 300), "MAX ATTACKS!", font=_font(170), fill="#ffffff", stroke_width=16, stroke_fill="#111111", anchor="mm")
    t = title.upper()
    size = 80 if len(t) < 28 else int(80 * 28 / len(t))
    d.rounded_rectangle((W / 2 - 760, 430, W / 2 + 760, 560), 40, fill="#ffffff", outline="#111111", width=8)
    d.text((W / 2, 497), t, font=_font(size), fill="#111111", anchor="mm")
    for key, ex, pose, x in (("dad", "shocked", "up", 560), ("max", "smug", "hips", 960), ("mom", "happy", "idle", 1360)):
        im = characters.render(key, ex, 0, False, pose, 0, 0.55)
        img.alpha_composite(im, (int(x - im.width / 2), int(1075 - 880 * 0.55)))
    return img


def end_card():
    img = sunburst(W, H, "#5cc8ff", "#4bb8f0")
    d = ImageDraw.Draw(img)
    d.text((W / 2, 250), "THANKS FOR WATCHING!", font=_font(120), fill="#ffd23f", stroke_width=14, stroke_fill="#111111", anchor="mm")
    d.rounded_rectangle((W / 2 - 420, 360, W / 2 + 420, 470), 40, fill="#e63946", outline="#111111", width=8)
    d.text((W / 2, 415), "SUBSCRIBE FOR MORE MAX!", font=_font(58), fill="#ffffff", anchor="mm")
    d.text((W / 2, 530), "NEW EPISODES EVERY TUESDAY & FRIDAY", font=_font(46), fill="#ffffff", stroke_width=7, stroke_fill="#111111", anchor="mm")
    cast = ["leo", "brad", "dad", "max", "mom", "pickett"]
    for i, key in enumerate(cast):
        im = characters.render(key, "happy", 0, False, "up" if key in ("max", "leo") else "idle", 0, 0.5)
        x = 300 + i * 264
        img.alpha_composite(im, (int(x - im.width / 2), int(1075 - 880 * 0.5)))
    dog = characters.render("biscuit", "happy", 0, False, "up", 0, 0.5)
    img.alpha_composite(dog, (int(1720 - dog.width / 2), int(1075 - 880 * 0.5)))
    return img


def thumbnail(ep, path):
    """Thumbnail 1280x720: latar adegan pertama + karakter besar + judul 3-5 kata."""
    sc0 = ep["scenes"][0]
    img = bgw.render(sc0["bg"]).copy()
    shade = Image.new("RGBA", img.size, (0, 0, 0, 70))
    img.alpha_composite(shade)
    mx = characters.render("max", "smug", 0, False, "point", 1, 1.05)
    dd = characters.render("dad", "shocked", 3, False, "up", -1, 1.0)
    img.alpha_composite(mx, (60, int(1140 - 880 * 1.05)))
    img.alpha_composite(dd, (W - dd.width - 20, int(1140 - 880 * 1.0)))
    words = (ep.get("thumbnail_text") or ep["title"]).upper().split()
    lines, cur = [], ""
    for w in words:
        if len(cur) + len(w) > 12 and cur:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    d = ImageDraw.Draw(img)
    for i, ln in enumerate(lines[:3]):
        d.text((W / 2, 200 + i * 150), ln, font=_font(150), fill="#ffd23f" if i == 0 else "#ffffff",
               stroke_width=16, stroke_fill="#111111", anchor="mm")
    img.convert("RGB").resize((1280, 720), Image.LANCZOS).save(path, quality=92)


# ----------------------------------------------------------------- frames
def _ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def slots(n):
    if n == 1:
        return [960]
    span = {2: 900, 3: 1250, 4: 1500, 5: 1620}[n]
    return [960 - span / 2 + span * i / (n - 1) for i in range(n)]


def render_frames(ep, events, scene_starts, total, pipe):
    caps = Captions()
    rng = random.Random(7)
    blinks = {}
    for k in characters.CHARACTERS:
        fr, t = set(), rng.uniform(0.5, 2.0)
        while t < total:
            f0 = int(t * FPS)
            fr.update({f0, f0 + 1, f0 + 2})
            t += rng.uniform(2.0, 4.5)
        blinks[k] = fr
    intro = title_card(ep["title"])
    outro = end_card()
    outro_start = total - OUTRO
    ei = 0
    mot = motion.Motion(ep["scenes"], events, [s + 0.2 for s in scene_starts], W,
                        lambda si: SCALES[len(ep["scenes"][si]["cast"])], walk_time=0.9, px=0.8)
    cur_scene, state = -1, {}
    for fi in range(int(total * FPS)):
        t = fi / FPS
        if t < INTRO:
            z = 1 + 0.05 * t / INTRO
            frame = intro.resize((W, H), Image.BILINEAR, box=(W * (1 - 1 / z) / 2, H * (1 - 1 / z) / 2,
                                                               W * (1 + 1 / z) / 2, H * (1 + 1 / z) / 2))
            pipe.write(frame.convert("RGB").tobytes())
            continue
        if t >= outro_start:
            pipe.write(outro.convert("RGB").tobytes())
            continue
        while ei + 1 < len(events) and events[ei + 1]["start"] <= t:
            ei += 1
        ev = events[ei] if events[ei]["start"] <= t else None
        si = max(i for i, s in enumerate(scene_starts) if s <= t)
        if si != cur_scene:
            cur_scene = si
            state = {c: {"expr": "neutral", "pose": "idle"} for c in ep["scenes"][si]["cast"]}
        if ev is not None and ev["scene"] != si:
            ev = None
        scene = ep["scenes"][si]
        cast = scene["cast"]
        xs, scale = slots(len(cast)), SCALES[len(cast)]
        speaking = ev is not None and ev["start"] <= t < ev["end"]
        if ev:
            state[ev["who"]] = {"expr": ev["emotion"], "pose": ev["pose"]}
            for k, v in ev.get("react", {}).items():
                state[k]["expr"] = v
        frame = bgw.render(scene["bg"]).copy()
        spk_x, spk_key = None, None
        for ci, key in enumerate(cast):
            cx, st = xs[ci], state[key]
            is_spk = ev is not None and ev["who"] == key
            pose = st["pose"]
            if not (is_spk and t < ev["end"] + 0.4) and pose not in ("idle", "hips"):
                pose = "idle"
            if pose == "point" and cx > 960:
                pose = "point_l"
            mouth = 0
            if is_spk:
                spk_x, spk_key = cx, key
                if speaking:
                    li = min(int((t - ev["start"]) * FPS), len(ev["levels"]) - 1)
                    mouth = int(ev["levels"][li])
            others = [x for x in xs if x != cx]
            if ev is None:
                look, listener = 0, None
            elif is_spk:
                listener = sum(others) / len(others) if others else None
                look = (1 if listener > cx else -1) if others else 0
            else:
                listener = xs[cast.index(ev["who"])]
                look = 1 if listener > cx else -1
            m = mot.compute(t, si, key, cx, scale, ev, st["expr"], pose, listener)
            if m is None:
                continue
            if m["look"] is not None:
                look = m["look"]
            img = characters.render(key, st["expr"], mouth, fi in blinks[key], m["pose"], look, scale, m["fx"])
            img, ax, ay = motion.apply(img, scale, m)
            frame.alpha_composite(img, (int(m["x"] - ax), int(FEET_Y - ay + m["dy"])))
        # kamera: zoom pelan sepanjang adegan + zoom cepat ke pembicara
        scene_t = t - scene_starts[si]
        z = 1.0 + 0.03 * min(scene_t / 20.0, 1.0)
        fx, fy = W / 2, H / 2
        if ev is not None and ev.get("zoom") and spk_x is not None and t < ev["end"] + GAP:
            z += 0.3 * _ease((t - ev["start"]) / 0.25)
            fx, fy = spk_x, FEET_Y - (880 - HEAD_Y.get(spk_key, 300)) * scale
        cw, chh = W / z, H / z
        x0 = min(max(fx - cw / 2, 0), W - cw)
        y0 = min(max(fy - chh * 0.5, 0), H - chh)
        if z > 1.001:
            frame = frame.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + chh))
        if ev is not None and ev.get("action") == "shake" and t - ev["start"] < 0.7:
            frame = frame.transform(frame.size, Image.AFFINE, (1, 0, rng.randint(-18, 18), 0, 1, rng.randint(-18, 18)))
        # transisi: tirai kuning menyapu dari kiri ke kanan
        if si > 0 and scene_t < TRANSITION:
            prog = scene_t / TRANSITION
            d = ImageDraw.Draw(frame)
            x1 = int(W * (prog * 2 - 1) * 1.1)
            d.rectangle((x1 - W, 0, x1, H), fill="#ffd23f")
            d.rectangle((x1 - 30, 0, x1, H), fill="#111111")
        if scene["bg"] in xmas.SNOWING:
            xmas.snow(frame, t)
        if speaking:
            frame.alpha_composite(caps.layer(ev, caps.word_index(ev, t)), (0, H - 170))
        pipe.write(frame.convert("RGB").tobytes())


# ----------------------------------------------------------------- audio
def mix(events, scene_starts, total):
    n = int(total * audio.SR) + audio.SR
    voice = np.zeros(n, np.float32)
    fx = np.zeros(n, np.float32)

    def put(buf, at, x):
        s = int(at * audio.SR)
        buf[s:s + len(x)] += x[: max(0, n - s)]

    for e in events:
        put(voice, e["start"], e["wav"])
        if e.get("sfx"):
            at = e["end"] if e["sfx"] in ("rimshot", "slide_down", "fart") else e["start"]
            put(fx, at, audio.sfx(e["sfx"]))
    for s in scene_starts[1:]:
        put(fx, s, audio.sfx("whoosh") * 0.7)
    put(fx, total - OUTRO, audio.sfx("ding"))
    mus = audio.music(n / audio.SR, n=n)
    env = np.convolve(np.abs(voice), np.ones(2400) / 2400, mode="same")
    duck = np.where(env > 0.02, 0.05, 0.13)
    t = np.arange(n) / audio.SR
    duck = np.convolve(duck, np.ones(4800) / 4800, mode="same")
    # jingle tema penuh (dengan melodi) di intro & outro; musik latar diam saat jingle main
    edge = (t < INTRO) | (t > total - OUTRO)
    duck[edge] = 0.0
    jing = np.zeros(n, np.float32)
    if INTRO > 0:
        put(jing, 0.0, audio.jingle("intro"))
    put(jing, total - OUTRO, audio.jingle("outro"))
    out = voice + fx * 0.8 + mus * duck + jing * 0.8
    out = out / max(1.0, np.max(np.abs(out)) / 0.95)
    return out[: int(total * audio.SR)]


def render(ep_path, out_path, min_minutes=7.5, max_minutes=12.5):
    characters.render.cache_clear()
    ep = validate(json.load(open(ep_path, encoding="utf-8")))
    events, scene_starts, total = build_timeline(ep)
    print(f"[episode] durasi {total/60:.1f} menit, {len(events)} dialog, {len(ep['scenes'])} adegan")
    if not min_minutes * 60 <= total <= max_minutes * 60:
        raise StoryError(f"durasi {total/60:.1f} menit di luar {min_minutes}-{max_minutes} menit")
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    wav_path = out_path + ".f32"
    mix(events, scene_starts, total).astype(np.float32).tofile(wav_path)
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "pipe:0", "-f", "f32le", "-ar", str(audio.SR), "-ac", "1", "-i", wav_path,
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out_path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    render_frames(ep, events, scene_starts, total, p.stdin)
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError("ffmpeg gagal")
    os.remove(wav_path)
    thumbnail(ep, os.path.splitext(out_path)[0] + "_thumb.jpg")
    print(f"OK {out_path} ({total/60:.1f} menit)")
    return total


if __name__ == "__main__":
    lo = float(os.environ.get("MIN_MINUTES", "7.5"))
    render(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "output/episode.mp4", min_minutes=lo)
