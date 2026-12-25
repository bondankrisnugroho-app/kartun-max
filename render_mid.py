"""
Render VIDEO 3-4 MENIT (1920x1080). Memakai tokoh, suara, dan latar yang SAMA dengan Shorts & episode panjang.

Bedanya dengan render_long.py:
  - kamera seperti sitkom: close-up bergantian, dua orang, lebar, potongan ke wajah yang bereaksi
  - benda terlihat (props.py): insert penuh layar, dipegang tokoh, ditaruh di ruangan
  - jeda reaksi (beat): musik berhenti, wajah bengong, baru lelucon berikutnya
  - tanpa kartu judul dan tanpa tirai transisi; adegan langsung potong

Pemakaian:  python render_mid.py episodes_mid/contoh.json output/contoh.mp4
Uji cepat:  FRAME_AT=1.0,5.2 python render_mid.py cerita.json output/x.mp4   (hanya simpan gambar pada detik itu)
"""
import hashlib
import json
import os
import random
import subprocess
import sys
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

import audio
import backgrounds_wide as bgw
import characters
import motion
import props
import render_long as rl
import thumbs_mid
import xmas

FPS, W, H, FEET_Y = rl.FPS, rl.W, rl.H, rl.FEET_Y
GAP = 0.14                 # jeda antar dialog (lebih rapat dari episode lama)
INSERT = 1.15              # lama benda tampil penuh layar
OUTRO = 5.0                # YouTube butuh minimal 5 detik untuk layar akhir
MIN_S, MAX_S = 165, 260    # 2:45 - 4:20
SHOTS = ("wide", "two", "close")
StoryError = rl.StoryError


# ------------------------------------------------------------------ validasi
def _prop(d, where):
    if d is None:
        return None
    if isinstance(d, str):
        d = {"prop": d}
    if d.get("prop") not in props.PROPS:
        raise StoryError(f"{where}: benda '{d.get('prop')}' tidak ada")
    if d.get("text") and d["prop"] not in props.WITH_TEXT:
        d["text"] = None
    return d


def validate(ep):
    rl.validate(ep)
    for si, sc in enumerate(ep["scenes"]):
        sc["props"] = [_prop(p, f"scene {si}") for p in sc.get("props") or []]
        for li, ln in enumerate(sc["lines"]):
            w = f"scene {si} line {li}"
            ln["insert"], ln["hold"] = _prop(ln.get("insert"), w), _prop(ln.get("hold"), w)
            if ln.get("shot") not in SHOTS:
                ln["shot"] = None
            ln["beat"] = max(0.0, min(2.0, float(ln.get("beat") or 0)))
            if ln.get("beat_look") not in sc["cast"]:
                ln["beat_look"] = None
            g = ln.get("gag")
            if g:
                if g.get("who") not in characters.CHARACTERS or g["who"] in sc["cast"]:
                    ln["gag"] = None
                elif g.get("prop"):
                    _prop(g, w)
    return ep


# ------------------------------------------------------------------ waktu
def _speak(text, voice, emotion):
    """audio.speak + simpanan di disk, supaya render ulang tidak membayar suara dua kali."""
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output", ".suara")
    os.makedirs(d, exist_ok=True)
    eng = "eleven" if os.environ.get("OPENROUTER_API_KEY") and os.environ.get("TTS_ENGINE", "eleven") == "eleven" else "kokoro"
    f = os.path.join(d, hashlib.md5(repr((eng, text, sorted(voice.items()), emotion)).encode()).hexdigest() + ".npy")
    if os.path.exists(f):
        return np.load(f)
    wav = audio.speak(text, voice, emotion)
    np.save(f, wav)
    return wav


def build_timeline(ep):
    t, events, starts = 0.0, [], []
    for si, sc in enumerate(ep["scenes"]):
        starts.append(t)
        t += 0.10 if si == 0 else 0.28
        for ln in sc["lines"]:
            v = characters.CHARACTERS[ln["who"]]["voice"]
            if v:
                wav = _speak(ln["text"], v, ln.get("emotion"))
            else:
                b = audio.sfx("bark")
                wav = np.concatenate([b] * max(1, min(3, len(ln["text"].split())))) * 1.3
            e = {"scene": si, "start": t, "end": t + len(wav) / audio.SR, "wav": wav, "levels": rl._levels(wav), **ln}
            t = e["end"]
            e["ins"] = (t, t + INSERT) if ln["insert"] else None
            t += INSERT if ln["insert"] else 0
            e["rea"] = (t, t + ln["beat"]) if ln["beat"] else None
            t += ln["beat"] + GAP
            e["until"] = t
            events.append(e)
        t += 0.12
    direct(ep, events)
    return events, starts, t + OUTRO


def direct(ep, events):
    """Sutradara otomatis: pilih ukuran gambar per dialog. Aturan: tidak lebih dari 2 gambar sama berturut-turut."""
    prev, run, seen = None, 0, set()
    for i, e in enumerate(events):
        n = len(ep["scenes"][e["scene"]]["cast"])
        s = e.get("shot")
        if e.get("gag") or e.get("action") in ("fall", "enter", "exit", "jump"):
            s = "wide"
        elif not s:
            if i == 0 or e.get("zoom") or e.get("emotion") == "shocked":
                s = "close"
            elif e["scene"] not in seen:
                s = "wide"
            else:
                s = {"wide": "close", "close": "two" if n > 1 else "wide", "two": "close"}.get(prev, "two")
            if s == prev and run >= 2:
                s = "two" if s == "close" else "close"
        run = run + 1 if s == prev else 1
        prev, e["shot"] = s, s
        seen.add(e["scene"])


# ------------------------------------------------------------------ gambar
@lru_cache(maxsize=70)
def _char(key, expr, mouth, blink, pose, look, scale, fx):
    im = characters.render.__wrapped__(key, expr, mouth, blink, pose, look, scale, fx)
    pad = int(90 * scale)                                             # ruang kiri-kanan supaya tangan tidak terpotong saat badan miring
    out = Image.new("RGBA", (im.width + 2 * pad, im.height), (0, 0, 0, 0))
    out.paste(im, (pad, 0))
    return out


@lru_cache(maxsize=24)
def _bg(name, night, soft):
    im = bgw.render(name).convert("RGB")
    if soft:
        im = im.filter(ImageFilter.GaussianBlur(3.2))
    if night:
        im = Image.blend(im, Image.new("RGB", im.size, "#10163f"), 0.52)
    return im


@lru_cache(maxsize=12)
def _insert_bg(name, night):
    im = _bg(name, night, False).filter(ImageFilter.GaussianBlur(16))
    return ImageEnhance.Brightness(im).enhance(0.72)


def _head_y(key, scale):
    return FEET_Y - (880 - rl.HEAD_Y.get(key, 300)) * scale


def _camera(shot, target, other, xs, cast, scale):
    """-> (zoom, titik tengah x, y) dalam koordinat dunia."""
    if shot == "close" and target:
        z = 1.75 if target in ("dad", "brad", "santa", "mom", "pickett") else 2.0
        return z / (scale ** 0.5), xs[cast.index(target)], _head_y(target, scale) + 62 * scale
    if shot == "two" and target and other:
        a, b = xs[cast.index(target)], xs[cast.index(other)]
        z = min(1.45, 1500 / (abs(a - b) + 420))
        if z > 1.12:
            return z, (a + b) / 2, (_head_y(target, scale) + _head_y(other, scale)) / 2 + 170 * scale
    return 1.0, W / 2, H / 2


def _paste(frame, im, x, y):
    x, y = int(x), int(y)
    box = (max(0, -x), max(0, -y), min(im.width, W - x), min(im.height, H - y))
    if box[2] > box[0] and box[3] > box[1]:
        part = im.crop(box)
        frame.paste(part, (x + box[0], y + box[1]), part)


class Renderer:
    def __init__(self, ep, events, starts, total):
        self.ep, self.ev, self.starts, self.total = ep, events, starts, total
        self.caps = rl.Captions()
        rng = random.Random(7)
        self.blinks = {}
        for k in characters.CHARACTERS:
            fr, t = set(), rng.uniform(0.5, 2.0)
            while t < total:
                f0 = int(t * FPS)
                fr.update({f0, f0 + 1, f0 + 2})
                t += rng.uniform(2.0, 4.5)
            self.blinks[k] = fr
        self.rng = rng
        self.scale_of = lambda si: rl.SCALES[len(ep["scenes"][si]["cast"])]
        self.mot = motion.Motion(ep["scenes"], events, [s - 5 for s in starts], W, self.scale_of, walk_time=0.7, px=0.8)
        self.outro_img = None

    def outro(self, fi):
        if self.outro_img is None:
            self.outro_img = thumbs_mid.end_card(self.ep)
        return self.outro_img

    def insert(self, sc, d, p):
        f = _insert_bg(sc["bg"], bool(sc.get("night"))).copy()
        k = min(1.0, p / 0.12)
        size = int(760 * (0.72 + 0.28 * k) * (1 + 0.05 * p))
        im = props.render(d["prop"], d.get("text"), 900).resize((size, size), Image.BILINEAR)
        _paste(f, im, W / 2 - size / 2, H / 2 - size / 2)
        return f

    def frame(self, fi):
        t = fi / FPS
        if t >= self.total - OUTRO:
            return self.outro(fi)
        si = max(i for i, s in enumerate(self.starts) if s <= t)
        sc, cast = self.ep["scenes"][si], self.ep["scenes"][si]["cast"]
        xs, scale, night = rl.slots(len(cast)), self.scale_of(si), bool(sc.get("night"))
        done = [e for e in self.ev if e["scene"] == si and e["start"] <= t]
        ev = done[-1] if done else next(e for e in self.ev if e["scene"] == si)
        if ev["ins"] and ev["ins"][0] <= t < ev["ins"][1]:
            return self.insert(sc, ev["insert"], t - ev["ins"][0])

        # keadaan tokoh setelah semua dialog sejauh ini
        st = {c: ["neutral", "idle", None] for c in cast}
        ptext = {}
        for e in done or [ev]:
            st[e["who"]][:2] = [e["emotion"], e["pose"]]
            for k, v in e.get("react", {}).items():
                st[k][0] = v
            if e.get("hold"):
                st[e["who"]][2] = e["hold"]
            ptext.update(e.get("set") or {})
        speaking = ev["start"] <= t < ev["end"]
        reacting = ev["rea"] and ev["rea"][0] <= t < ev["rea"][1]

        # kamera
        others = [c for c in cast if c != ev["who"]]
        lis = next((e["who"] for e in reversed(self.ev[:self.ev.index(ev)]) if e["scene"] == si and e["who"] in others), others[0] if others else None)
        shot, target, t0 = ev["shot"], ev["who"], ev["start"]
        if reacting:
            target = ev.get("beat_look") or lis or ev["who"]
            shot, t0 = ("wide" if ev.get("beat_wide") else "close"), ev["rea"][0]
        z, fx, fy = _camera(shot, target, lis if target != lis else ev["who"], xs, cast, scale)
        z *= 1 + 0.022 * min(max(t - t0, 0), 4)                    # dorongan kamera pelan
        if ev.get("zoom") and speaking:
            z *= 1 + 0.16 * rl._ease((t - ev["start"]) / 0.22)
        cw, ch = W / z, H / z
        x0, y0 = min(max(fx - cw / 2, 0), W - cw), min(max(fy - ch / 2, 0), H - ch)
        if ev.get("action") == "shake" and 0 <= t - ev["start"] < 0.55:
            r = random.Random(fi)
            x0, y0 = min(max(x0 + r.randint(-14, 14), 0), W - cw), min(max(y0 + r.randint(-14, 14), 0), H - ch)
        sx = lambda x: (x - x0) * z
        sy = lambda y: (y - y0) * z

        frame = _bg(sc["bg"], night, z > 1.3)
        frame = frame.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch)) if z > 1.001 else frame.copy()
        for p in sc["props"]:
            sz = p.get("size", 170)
            im = props.render(p["prop"], ptext.get(p["prop"], p.get("text")), max(40, int(sz * round(z * 8) / 8)))
            _paste(frame, im, sx(p.get("x", 960) - sz / 2), sy(p.get("y", 400) - sz / 2))

        qs = round(scale * z * 14) / 14                               # skala dibulatkan supaya cache terpakai
        for ci, key in enumerate(cast):
            cx = xs[ci]
            expr, pose, hold = st[key]
            is_spk = ev["who"] == key
            if not (is_spk and t < ev["until"]) and pose not in ("idle", "hips", "headgrab", "facepalm"):
                pose = "idle"
            if hold and pose in ("up", "headgrab", "facepalm", "wave"):
                hold = None                                          # tangan dipakai -> benda disimpan dulu
            elif hold:
                pose = "idle"
            if pose == "point" and cx > 960:
                pose = "point_l"
            mouth = int(ev["levels"][min(int((t - ev["start"]) * FPS), len(ev["levels"]) - 1)]) if is_spk and speaking else 0
            foc = xs[cast.index(ev["who"])] if not is_spk else (xs[cast.index(lis)] if lis else None)
            look = 0 if foc is None or (reacting and key == target and ev.get("to_viewer")) else (1 if foc > cx else -1)
            m = self.mot.compute(t, si, key, cx, scale, ev, expr, pose, foc)
            if m is None:
                continue
            look = m["look"] if m["look"] is not None else look
            im = _char(key, expr, mouth, fi in self.blinks[key], m["pose"], look, qs, m["fx"])
            im, ax, ay = motion.apply(im, qs, m)
            _paste(frame, im, sx(m["x"]) - ax, sy(FEET_Y + m["dy"]) - ay)
            if hold and abs(m["ang"]) < 15:
                kid = key in ("max", "leo")
                hs = int((150 if kid else 190) * scale * z)
                _paste(frame, props.render(hold["prop"], hold.get("text"), max(40, round(hs / 12) * 12)),
                       sx(m["x"] + (118 if kid else 150) * scale) - hs / 2, sy(FEET_Y - (235 if kid else 395) * scale + m["dy"]) - hs / 2)
        g = ev.get("gag")
        if g and t >= ev["start"]:
            p = (t - ev["start"]) / max(2.4, ev["until"] - ev["start"])
            if p < 1:
                gx = -260 + (W + 520) * p
                hop = abs(np.sin(t * 9)) * 18
                im = _char(g["who"], "happy", 0, False, "idle", 1, round(0.78 * z * 14) / 14, "")
                _paste(frame, im, sx(gx) - im.width / 2, sy(FEET_Y + 20 - hop) - 880 * round(0.78 * z * 14) / 14)
                if g.get("prop"):
                    hs = int(170 * z)
                    _paste(frame, props.render(g["prop"], g.get("text"), hs), sx(gx + 120) - hs / 2, sy(FEET_Y - 330 - hop) - hs / 2)
        if night:
            frame = Image.blend(frame, Image.new("RGB", frame.size, "#0b1240"), 0.10)
        if sc["bg"] in xmas.SNOWING:
            fr = frame.convert("RGBA"); xmas.snow(fr, t); frame = fr.convert("RGB")
        if speaking and ev["who"] != "biscuit":
            lay = self.caps.layer(ev, self.caps.word_index(ev, t))
            _paste(frame, lay, 0, H - 168)
        return frame


# ------------------------------------------------------------------ suara
def mix(events, starts, total):
    n = int(total * audio.SR) + audio.SR
    voice, fx, stop = np.zeros(n, np.float32), np.zeros(n, np.float32), np.ones(n, np.float32)

    def put(buf, at, x):
        s = int(at * audio.SR)
        x = x[: max(0, n - s)]
        buf[s:s + len(x)] += x

    for e in events:
        put(voice, e["start"], e["wav"])
        if e.get("sfx"):
            put(fx, e["end"] if e["sfx"] in ("rimshot", "slide_down", "fart") else e["start"], audio.sfx(e["sfx"]))
        if e["ins"]:
            put(fx, e["ins"][0], audio.sfx(e["insert"].get("sfx") or "pop"))
        if e["rea"] and e["rea"][1] - e["rea"][0] >= 0.7:            # musik berhenti saat jeda -> lelucon terasa
            stop[int(e["rea"][0] * audio.SR): int((e["rea"][1] + 0.1) * audio.SR)] = 0
    for s in starts[1:]:
        put(fx, s, audio.sfx("whoosh") * 0.45)
    put(fx, total - OUTRO, audio.sfx("ding") * 0.6)
    mus = audio.music(n / audio.SR, n=n)
    env = np.convolve(np.abs(voice), np.ones(2400) / 2400, mode="same")
    duck = np.convolve(np.where(env > 0.02, 0.04, 0.10) * stop, np.ones(2400) / 2400, mode="same")
    duck[int((total - OUTRO) * audio.SR):] = 0
    jing = np.zeros(n, np.float32)
    put(jing, total - OUTRO, audio.jingle("outro"))
    out = voice + fx * 0.65 + mus * duck + jing * 0.7
    out = out / max(1.0, np.max(np.abs(out)) / 0.95)
    return out[: int(total * audio.SR)].astype(np.float32)


# ------------------------------------------------------------------ utama
def render(ep_path, out_path, check_length=True):
    ep = validate(json.load(open(ep_path, encoding="utf-8")))
    events, starts, total = build_timeline(ep)
    print(f"[mid] durasi {int(total // 60)}:{int(total % 60):02d}, {len(events)} dialog, {len(ep['scenes'])} adegan")
    if check_length and not MIN_S <= total <= MAX_S:
        raise StoryError(f"durasi {total:.0f} detik di luar {MIN_S}-{MAX_S} detik")
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    base = os.path.splitext(out_path)[0]
    r = Renderer(ep, events, starts, total)
    if os.environ.get("FRAME_AT"):
        for s in os.environ["FRAME_AT"].split(","):
            r.frame(int(float(s) * FPS)).convert("RGB").save(f"{base}_{float(s):06.1f}.jpg", quality=88)
        return total
    wav_path = out_path + ".f32"
    mix(events, starts, total).tofile(wav_path)
    p = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
         "-f", "f32le", "-ar", str(audio.SR), "-ac", "1", "-i", wav_path, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
         "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-15:TP=-1.5:LRA=9", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-shortest",
         "-movflags", "+faststart", out_path], stdin=subprocess.PIPE)
    last, data = None, None
    for fi in range(int(total * FPS)):
        f = r.frame(fi)
        if f is not last:
            last, data = f, f.convert("RGB").tobytes()
        p.stdin.write(data)
        if fi % 480 == 0:
            print(f"[mid] {fi / FPS:.0f}/{total:.0f} detik", flush=True)
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError("ffmpeg gagal")
    os.remove(wav_path)
    for i, spec in enumerate(ep.get("thumbnails") or [{}], 1):
        thumbs_mid.thumbnail(ep, spec, f"{base}_thumb{i}.jpg")
    print(f"OK {out_path}")
    return total


if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "output/mid.mp4", check_length=os.environ.get("CHECK", "1") != "0")
