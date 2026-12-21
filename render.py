"""
Render cerita JSON -> video MP4 vertikal (1080x1920, maks 59 detik).

Pemakaian:
    python render.py stories/001_recliner.json output/video.mp4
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
import backgrounds
import characters
import motion
import xmas

FPS = 30
W, H = 1080, 1920
FEET_Y = 1730
MAX_SECONDS = 59.0
GAP = 0.22          # jeda antar dialog (detik)
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "fonts", "LuckiestGuy-Regular.ttf")

SLOTS = {1: ([540], 1.35), 2: ([290, 790], 1.22), 3: ([185, 540, 895], 1.02)}
# tinggi kepala tiap karakter di gambar 900 px (sama dengan render_long) -> titik zoom kamera
HEAD_Y = {"max": 385, "dad": 225, "mom": 270, "leo": 395, "biscuit": 545, "brad": 240, "pickett": 250, "santa": 238}


class StoryError(Exception):
    pass


# --------------------------------------------------------------- validasi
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


def validate(story):
    if not story.get("scenes"):
        raise StoryError("cerita tidak punya scene")
    xmas_mode = is_christmas(story)
    for si, sc in enumerate(story["scenes"]):
        if xmas_mode:                       # cerita Natal -> latar dihias Natal / bersalju otomatis
            sc["bg"] = backgrounds.XMAS_SWAP.get(sc.get("bg"), sc.get("bg"))
        if sc.get("bg") not in backgrounds.BACKGROUNDS:
            raise StoryError(f"scene {si}: latar '{sc.get('bg')}' tidak dikenal")
        cast = sc.get("cast", [])
        if not 1 <= len(cast) <= 3 or any(c not in characters.CHARACTERS for c in cast):
            raise StoryError(f"scene {si}: cast tidak valid {cast}")
        for li, ln in enumerate(sc.get("lines", [])):
            if ln.get("who") not in cast:
                raise StoryError(f"scene {si} line {li}: '{ln.get('who')}' tidak ada di cast")
            ln.setdefault("emotion", "neutral")
            if ln["emotion"] not in characters.EXPRESSIONS:
                ln["emotion"] = "neutral"
            if ln.get("pose") not in motion.LINE_POSES:
                ln["pose"] = "idle"
            if ln.get("action") not in motion.ACTIONS:
                ln["action"] = None
            if ln.get("sfx") and ln["sfx"] not in audio.SFX_NAMES:
                ln["sfx"] = None
            for k, v in list(ln.get("react", {}).items()):
                if k not in cast or v not in characters.EXPRESSIONS:
                    ln["react"].pop(k)
    return story


# --------------------------------------------------------------- timeline
def build_timeline(story):
    t = 0.3
    events = []
    for si, sc in enumerate(story["scenes"]):
        if si > 0:
            t += 0.25
        for ln in sc["lines"]:
            ch = characters.CHARACTERS[ln["who"]]
            if ch["voice"]:
                wav = audio.speak(ln["text"], ch["voice"], ln.get("emotion"))
            else:                                   # Biscuit: gonggongan sesuai jumlah "woof"
                n = max(1, min(4, len(ln["text"].split())))
                wav = (np.concatenate([audio.sfx("bark")] * n) / 0.6 * 0.85).astype(np.float32)
            dur = len(wav) / audio.SR
            # amplitudo per frame -> bukaan mulut
            hop = audio.SR // FPS
            n = int(math.ceil(dur * FPS))
            rms = np.array([np.sqrt(np.mean(wav[i * hop:(i + 1) * hop] ** 2) + 1e-9) for i in range(n)])
            rms = rms / (rms.max() or 1)
            levels = np.digitize(rms, [0.12, 0.35, 0.62])
            events.append({"scene": si, "start": t, "end": t + dur, "wav": wav, "levels": levels, **ln})
            t += dur + GAP
    total = t + 1.9                     # ruang untuk jingle "ta-da" di akhir
    return events, total


# --------------------------------------------------------------- caption
def _chunks(text):
    words = text.split()
    chunks, cur = [], []
    for w in words:
        if cur and (len(cur) >= 4 or len(" ".join(cur + [w])) > 22):
            chunks.append(cur)
            cur = []
        cur.append(w)
    if cur:
        chunks.append(cur)
    return chunks


class Captioner:
    def __init__(self):
        self.font = ImageFont.truetype(FONT, 92)
        self.title_font = ImageFont.truetype(FONT, 70)
        self.cache = {}

    def word_index(self, ev, t):
        words = ev["text"].split()
        weights = np.array([len(w) + 2 for w in words], float)
        cum = np.cumsum(weights) / weights.sum() * (ev["end"] - ev["start"])
        k = int(np.searchsorted(cum, t - ev["start"]))
        return min(k, len(words) - 1)

    def layer(self, ev, wi):
        key = (id(ev), wi)
        if key in self.cache:
            return self.cache[key]
        chunks = _chunks(ev["text"])
        acc, ci, wci = 0, 0, 0
        for i, c in enumerate(chunks):
            if wi < acc + len(c):
                ci, wci = i, wi - acc
                break
            acc += len(c)
        words = chunks[ci]
        img = Image.new("RGBA", (W, 260), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        font = self.font
        space = 40
        widths = [d.textlength(w.upper(), font=font) for w in words]
        full = sum(widths) + space * (len(words) - 1)
        if full > W - 70:                       # kecilkan otomatis bila terlalu lebar
            font = ImageFont.truetype(FONT, int(92 * (W - 70) / full))
            space = 32
            widths = [d.textlength(w.upper(), font=font) for w in words]
        x = (W - (sum(widths) + space * (len(words) - 1))) / 2
        color = characters.CHARACTERS[ev["who"]]["color"]
        for i, w in enumerate(words):
            fill = color if i == wci else "#ffffff"
            d.text((x, 130), w.upper(), font=font, fill=fill, stroke_width=11, stroke_fill="#111111", anchor="lm")
            x += widths[i] + space
        self.cache[key] = img
        return img

    def _block(self, text, size, max_w, fill, stroke=12, spacing=12):
        """Teks besar rata tengah, dipecah otomatis jadi beberapa baris."""
        font = ImageFont.truetype(FONT, size)
        d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
        lines, cur = [], ""
        for w in text.split():
            test = (cur + " " + w).strip()
            if cur and d0.textlength(test, font=font) > max_w:
                lines.append(cur)
                cur = w
            else:
                cur = test
        if cur:
            lines.append(cur)
        lh = size + spacing
        img = Image.new("RGBA", (W, lh * len(lines) + 2 * stroke + 10), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        for i, ln in enumerate(lines):
            d.text((W / 2, stroke + 5 + i * lh + size / 2), ln, font=font, fill=fill, stroke_width=stroke,
                   stroke_fill="#111111", anchor="mm")
        return img

    def hook(self, text):
        if "hook" not in self.cache:
            self.cache["hook"] = self._block(text, 112, W - 90, "#ffd23f", 14)
        return self.cache["hook"]

    def question(self, text):
        if "question" not in self.cache:
            q = self._block(text, 96, W - 200, "#111111", 0, 14)
            c = self._block("COMMENT BELOW!", 70, W - 200, "#e63946", 0)
            pad = 40
            h = q.height + c.height + 2 * pad
            img = Image.new("RGBA", (W, h + 20), (0, 0, 0, 0))
            d = ImageDraw.Draw(img)
            d.rounded_rectangle((60, 10, W - 60, 10 + h), 46, fill="#ffffff", outline="#111111", width=10)
            img.alpha_composite(q, (0, 10 + pad))
            img.alpha_composite(c, (0, 10 + pad + q.height))
            self.cache["question"] = img
        return self.cache["question"]

    def title(self, text):
        if "title" in self.cache:
            return self.cache["title"]
        img = Image.new("RGBA", (W, 200), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        tw = d.textlength(text.upper(), font=self.title_font)
        pad = 34
        d.rounded_rectangle(((W - tw) / 2 - pad, 40, (W + tw) / 2 + pad, 160), 30, fill="#ffd23f", outline="#111111", width=8)
        d.text((W / 2, 102), text.upper(), font=self.title_font, fill="#111111", anchor="mm")
        self.cache["title"] = img
        return img


# --------------------------------------------------------------- hook & pertanyaan
def _ascii(text):
    """Font tidak punya emoji -> buang emoji, hashtag, dan spasi ganda."""
    text = re.sub(r"#\w+", "", text)
    text = "".join(ch for ch in text if ord(ch) < 128)
    return re.sub(r"\s+", " ", text).strip()


def hook_text(story):
    """Teks besar 2 detik pertama: 'hook_text' dari AI, kalau tidak ada pakai judul YouTube."""
    t = story.get("hook_text") or story.get("youtube", {}).get("title") or story.get("title", "")
    t = _ascii(t).upper().strip(" .")
    return t if 0 < len(t) <= 60 else t[:60]


def comment_question(story):
    """Pertanyaan untuk kartu akhir: 'comment_question' dari AI, kalau tidak ada dari deskripsi."""
    q = story.get("comment_question")
    if not q:
        for line in story.get("youtube", {}).get("description", "").splitlines():
            if "?" in line:
                q = line
                break
    q = _ascii(q or "WHO WON THIS ROUND?").upper()
    return q if len(q) <= 70 else "WHO WON THIS ROUND?"


# --------------------------------------------------------------- frames
def _ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def render_frames(story, events, total, pipe):
    cap = Captioner()
    rng = random.Random(42)
    # jadwal kedip mata per karakter
    blinks = {}
    for k in characters.CHARACTERS:
        s, tt = set(), rng.uniform(0.5, 2.0)
        while tt < total:
            f0 = int(tt * FPS)
            s.update({f0, f0 + 1, f0 + 2})
            tt += rng.uniform(2.0, 4.5)
        blinks[k] = s

    nframes = int(total * FPS)
    starts = []
    for si in range(len(story["scenes"])):
        first = min((e["start"] for e in events if e["scene"] == si), default=0.0)
        starts.append(-5.0 if si == 0 else max(0.0, first - 0.25))   # adegan 1: karakter sudah berdiri di frame pertama
    mot = motion.Motion(story["scenes"], events, starts, W, lambda si: SLOTS[len(story["scenes"][si]["cast"])][1],
                        walk_time=0.55, px=1.0)
    state = {}          # ekspresi/pose bertahan per karakter
    cur_scene = -1
    hook = hook_text(story)
    question = comment_question(story)
    q_start = events[-1]["end"] + 0.15
    for fi in range(nframes):
        t = fi / FPS
        # event aktif = event terakhir yang sudah mulai
        ev = None
        for e in events:
            if e["start"] <= t:
                ev = e
            else:
                break
        si = ev["scene"] if ev else 0
        if si != cur_scene:
            cur_scene = si
            state = {}
            for c in story["scenes"][si]["cast"]:     # langsung pakai ekspresi baris pertama tiap karakter
                first = next((e for e in events if e["scene"] == si and e["who"] == c), None)
                state[c] = {"expr": first["emotion"] if first else "neutral",
                            "pose": first["pose"] if first and first["pose"] in ("hips", "idle") else "idle"}
        scene = story["scenes"][si]
        cast = scene["cast"]
        xs, scale = SLOTS[len(cast)]
        speaking = ev is not None and ev["start"] <= t < ev["end"]

        if ev:
            state[ev["who"]] = {"expr": ev["emotion"], "pose": ev["pose"]}
            for k, v in ev.get("react", {}).items():
                state[k]["expr"] = v

        frame = backgrounds.render(scene["bg"]).copy()
        spk_x, spk_key = None, None
        for ci, key in enumerate(cast):
            cx = xs[ci]
            st = state[key]
            pose = st["pose"]
            is_spk = ev is not None and ev["who"] == key
            if not (is_spk and t < ev["end"] + 0.4) and pose not in ("idle", "hips"):
                pose = "idle"                   # tangan turun lagi setelah selesai bicara
            if pose == "point" and cx > 540:
                pose = "point_l"
            mouth = 0
            if is_spk:
                spk_x, spk_key = cx, key
                if speaking:
                    li = min(int((t - ev["start"]) * FPS), len(ev["levels"]) - 1)
                    mouth = int(ev["levels"][li])
            # arah pandang: ke pembicara, pembicara melihat ke tengah / lawan bicara
            if is_spk or ev is None:
                look = 1 if cx < 540 else (-1 if cx > 540 else 0)
                others = [x for x in xs if x != cx]
                listener = sum(others) / len(others) if others else None
            else:
                listener = xs[cast.index(ev["who"])]
                look = 1 if listener > cx else -1
            m = mot.compute(t, si, key, cx, scale, ev, st["expr"], pose, listener)
            if m is None:
                continue
            if m["look"] is not None:
                look = m["look"]
            blink = fi in blinks[key]
            img = characters.render(key, st["expr"], mouth, blink, m["pose"], look, scale, m["fx"])
            img, ax, ay = motion.apply(img, scale, m)
            frame.alpha_composite(img, (int(m["x"] - ax), int(FEET_Y - ay + m["dy"])))

        # kamera zoom ke pembicara
        if ev is not None and ev.get("zoom") and t < ev["end"] + GAP:
            z = 1 + 0.32 * _ease((t - ev["start"]) / 0.25)
            fx = spk_x
            fy = FEET_Y - (880 - HEAD_Y.get(spk_key, 260)) * scale   # zoom ke wajah (anjing lebih pendek)
            cw, chh = W / z, H / z
            x0 = min(max(fx - cw / 2, 0), W - cw)
            y0 = min(max(fy - chh * 0.55, 0), H - chh)
            frame = frame.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + chh))
        # getar layar
        if ev is not None and ev.get("action") == "shake" and t - ev["start"] < 0.7:
            ox, oy = rng.randint(-22, 22), rng.randint(-22, 22)
            frame = Image.Image.transform(frame, frame.size, Image.AFFINE, (1, 0, ox, 0, 1, oy), fillcolor="#000000")

        if scene["bg"] in xmas.SNOWING:
            xmas.snow(frame, t)
        # teks HOOK besar di 2,2 detik pertama (pengganti banner judul)
        if t < 2.2 and hook:
            img = cap.hook(hook)
            k = min(1.0, t / 0.18)
            sc_ = 0.88 + 0.12 * _ease(k) + 0.06 * math.sin(math.pi * min(1.0, t / 0.35))   # frame 1 sudah terbaca jelas
            im2 = img.resize((int(img.width * sc_), int(img.height * sc_)), Image.BILINEAR)
            frame.alpha_composite(im2, (int((W - im2.width) / 2), int(200 + (img.height - im2.height) / 2)))
        if speaking:
            frame.alpha_composite(cap.layer(ev, cap.word_index(ev, t)), (0, 430))
        # kartu pertanyaan di akhir (memancing komentar)
        if question and t >= q_start:
            img = cap.question(question)
            k = _ease((t - q_start) / 0.2)
            im2 = img.resize((max(1, int(img.width * (0.5 + 0.5 * k))), max(1, int(img.height * (0.5 + 0.5 * k)))), Image.BILINEAR)
            frame.alpha_composite(im2, (int((W - im2.width) / 2), int(470 + (img.height - im2.height) / 2)))
        pipe.write(frame.convert("RGB").tobytes())


# --------------------------------------------------------------- audio mix
def mix_audio(events, total):
    n = int(total * audio.SR) + audio.SR
    voice = np.zeros(n, np.float32)
    fx = np.zeros(n, np.float32)
    for e in events:
        s = int(e["start"] * audio.SR)
        voice[s:s + len(e["wav"])] += e["wav"]
        if e.get("sfx"):
            x = audio.sfx(e["sfx"])
            at = e["end"] if e["sfx"] in ("rimshot", "slide_down", "fart") else e["start"]
            s2 = int(at * audio.SR)
            fx[s2:s2 + len(x)] += x[: max(0, n - s2)]
    mus = audio.music(n / audio.SR, n=n)
    # ducking: musik mengecil saat ada suara
    env = np.convolve(np.abs(voice), np.ones(2400) / 2400, mode="same")
    duck = np.where(env > 0.02, 0.07, 0.16)
    duck = np.convolve(duck, np.ones(4800) / 4800, mode="same")
    # jingle tema: 1 bar pembuka (musik latar masuk setelahnya) + "ta-da!" setelah punchline
    sting = audio.jingle("sting")
    end = audio.jingle("end")
    end_at = int((events[-1]["end"] + 0.15) * audio.SR)
    ramp = np.ones(n)
    a = len(sting) - int(0.4 * audio.SR)
    ramp[:a] = 0
    ramp[a:a + int(0.4 * audio.SR)] = np.linspace(0, 1, int(0.4 * audio.SR))
    ramp[max(0, end_at - int(0.3 * audio.SR)):] = 0
    jing = np.zeros(n, np.float32)
    jing[:len(sting)] += sting[:n]
    tada = np.zeros(n, np.float32)
    tada[end_at:end_at + len(end)] += end[: max(0, n - end_at)]
    out = voice + fx * 0.8 + mus * duck * ramp + jing * np.clip(duck * 2.2, 0, 0.35) + tada * 0.75
    out = out / max(1.0, np.max(np.abs(out)) / 0.95)
    return out[: int(total * audio.SR)]


def render(story_path, out_path):
    characters.render.cache_clear()       # bersihkan memori dari video sebelumnya
    backgrounds.render.cache_clear()
    import gc; gc.collect()
    story = validate(json.load(open(story_path, encoding="utf-8")))
    events, total = build_timeline(story)
    if total > MAX_SECONDS:
        raise StoryError(f"durasi {total:.1f} detik > {MAX_SECONDS} detik, cerita terlalu panjang")
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    wav_path = out_path + ".wav.f32"
    mix_audio(events, total).astype(np.float32).tofile(wav_path)
    cmd = ["ffmpeg", "-y", "-v", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
           "-f", "f32le", "-ar", str(audio.SR), "-ac", "1", "-i", wav_path,
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out_path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    render_frames(story, events, total, p.stdin)
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError("ffmpeg gagal")
    os.remove(wav_path)
    print(f"OK {out_path}  ({total:.1f} detik)")
    return total


if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "output/video.mp4")
