"""Suara: TTS Kokoro (gratis, offline), efek suara & musik latar dibuat dari nol (bebas hak cipta)."""
import os
from functools import lru_cache

import numpy as np

SR = 24000
MODEL_DIR = os.environ.get("KOKORO_DIR", os.path.join(os.path.dirname(__file__), "models"))


@lru_cache(maxsize=1)
def _kokoro():
    from kokoro_onnx import Kokoro
    return Kokoro(os.path.join(MODEL_DIR, "kokoro-v1.0.onnx"), os.path.join(MODEL_DIR, "voices-v1.0.bin"))


def _pitch_shift(x, factor):
    """Ubah nada tanpa mengubah durasi (ffmpeg asetrate + atempo, kualitas bagus)."""
    if abs(factor - 1.0) < 1e-3:
        return x
    import subprocess
    filt = f"asetrate={int(SR * factor)},aresample={SR},atempo={1 / factor:.5f}"
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "pipe:0",
                        "-af", filt, "-f", "f32le", "-ar", str(SR), "-ac", "1", "pipe:1"],
                       input=x.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, dtype=np.float32)


def speak(text, voice_cfg, emotion=None):
    x = None
    try:                                     # utama: ElevenLabs lewat OpenRouter (lihat tts_eleven.py)
        import tts_eleven
        if tts_eleven.enabled():
            x = tts_eleven.speak(text, voice_cfg, emotion, SR)
    except Exception as e:  # noqa
        print(f"[tts] ElevenLabs gagal, pakai Kokoro: {e}")
        x = None
    if x is None:                            # cadangan: Kokoro (gratis, offline)
        samples, sr = _kokoro().create(text, voice=voice_cfg["voice"], speed=voice_cfg.get("speed", 1.0), lang="en-us")
        x = np.asarray(samples, dtype=np.float32)
        assert sr == SR
        x = _pitch_shift(x, voice_cfg.get("pitch", 1.0)).astype(np.float32)
    # rapikan hening di awal/akhir
    nz = np.where(np.abs(x) > 0.01)[0]
    if len(nz):
        x = x[max(0, nz[0] - 600): nz[-1] + 1200]
    peak = np.max(np.abs(x)) or 1.0
    return x / peak * 0.9


# ------------------------------------------------------------------ SFX
def _t(d):
    return np.arange(int(SR * d)) / SR


def _env(n, a=0.005, r=None):
    e = np.ones(n)
    na = max(1, int(SR * a))
    e[:na] = np.linspace(0, 1, na)
    if r:
        e *= np.exp(-np.arange(n) / (SR * r))
    return e


def sfx(name):
    rng = np.random.default_rng(7)
    if name == "boing":
        t = _t(0.6)
        f = 180 + 120 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 4)
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(len(t), r=0.25)
    elif name == "rimshot":           # ba-dum-tss
        parts = []
        for f0, d in ((120, 0.14), (90, 0.2)):
            t = _t(d)
            parts.append(np.sin(2 * np.pi * f0 * t * (1 - t)) * _env(len(t), r=0.06))
        t = _t(0.7)
        cym = rng.standard_normal(len(t)) * _env(len(t), r=0.2)
        cym = np.diff(cym, prepend=0)          # high-pass sederhana
        x = np.concatenate(parts + [cym * 0.5])
    elif name == "crash":
        t = _t(1.0)
        noise = rng.standard_normal(len(t))
        x = noise * _env(len(t), r=0.25)
        for f0 in (220, 330, 510, 780):       # bunyi logam/piring
            x += 0.4 * np.sin(2 * np.pi * f0 * t) * _env(len(t), r=0.3)
    elif name == "whoosh":
        t = _t(0.5)
        noise = rng.standard_normal(len(t))
        k = np.convolve(noise, np.ones(30) / 30, mode="same")
        x = (noise - k) * np.sin(np.pi * t / t[-1]) ** 2
    elif name == "slide_down":        # peluit turun (gagal)
        t = _t(0.9)
        f = np.linspace(1400, 300, len(t))
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / t[-1])
    elif name == "slide_up":
        t = _t(0.6)
        f = np.linspace(300, 1400, len(t))
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / t[-1])
    elif name == "pop":
        t = _t(0.12)
        x = np.sin(2 * np.pi * 600 * t * (1 + 4 * t)) * _env(len(t), r=0.03)
    elif name == "ding":
        t = _t(1.2)
        x = (np.sin(2 * np.pi * 1320 * t) + 0.5 * np.sin(2 * np.pi * 2640 * t)) * _env(len(t), r=0.35)
    elif name == "gasp":              # "dun dun DUN" dramatis
        parts = []
        for f0, d in ((147, 0.28), (139, 0.28), (110, 1.0)):
            t = _t(d)
            tone = sum(np.sign(np.sin(2 * np.pi * f0 * h * t)) / h for h in (1, 2, 3))
            parts.append(tone * _env(len(t), r=d * 0.6) * 0.5)
        x = np.concatenate(parts)
    elif name == "bark":             # gonggongan anjing (dibuat dari nol)
        parts = []
        for f0 in (520, 470):
            t = _t(0.17)
            f = f0 * np.exp(-t * 4)
            tone = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.6 + np.sin(2 * np.pi * np.cumsum(f * 2) / SR) * 0.4
            noise = rng.standard_normal(len(t)) * 0.35
            parts.append((tone + noise) * _env(len(t), 0.004, 0.06))
            parts.append(np.zeros(int(SR * 0.09)))
        x = np.concatenate(parts)
    elif name == "fart":
        t = _t(0.7)
        f = 70 + 25 * np.sin(2 * np.pi * 7 * t) + rng.standard_normal(len(t)) * 8
        x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.sin(np.pi * t / t[-1]) * 0.5
    else:
        return np.zeros(1, dtype=np.float32)
    x = x / (np.max(np.abs(x)) or 1)
    return (x * 0.6).astype(np.float32)


SFX_NAMES = ["boing", "rimshot", "crash", "whoosh", "slide_down", "slide_up", "pop", "ding", "gasp", "fart", "bark"]


# ---------------------------------------------------------------- MUSIK
def _pluck(freq, dur, decay=0.996):
    """Karplus-Strong: suara petikan seperti ukulele."""
    n = int(SR * dur)
    period = max(2, int(SR / freq))
    buf = np.random.default_rng(int(freq)).uniform(-1, 1, period)
    out = np.empty(n)
    for i in range(n):
        out[i] = buf[i % period]
        buf[i % period] = decay * 0.5 * (buf[i % period] + buf[(i + 1) % period])
    return out


@lru_cache(maxsize=1)
def music_loop():
    """Loop 8 bar ceria (C - Am - F - G), 112 bpm. Dibuat sendiri, bebas hak cipta."""
    bpm = 112
    beat = 60 / bpm
    chords = [(261.6, 329.6, 392.0), (220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (196.0, 246.9, 293.7)] * 2
    bass = [130.8, 110.0, 87.3, 98.0] * 2
    total = int(SR * beat * 4 * len(chords))
    x = np.zeros(total + SR)
    pattern = [0, 1, 1.5, 2, 3, 3.5]                 # strum pattern
    for bi, ch in enumerate(chords):
        bar0 = bi * 4 * beat
        for p in pattern:
            start = int(SR * (bar0 + p * beat))
            for k, f in enumerate(ch):
                s = _pluck(f * 2, 0.6) * 0.18
                st = start + k * 120
                x[st:st + len(s)] += s
        b0 = int(SR * bar0)
        for p in (0, 2):
            t = _t(beat * 1.6)
            s = np.sin(2 * np.pi * bass[bi] * t) * _env(len(t), r=0.5) * 0.35
            st = b0 + int(SR * p * beat)
            x[st:st + len(s)] += s
    x = x[:total]
    return (x / np.max(np.abs(x)) * 0.5).astype(np.float32)


# ------------------------------------------------- JINGLE "MAX ATTACKS!"
# Lagu tema sendiri (bebas hak cipta): gaya kartun jenaka, 126 bpm, swing,
# bass tuba "oom-pah", petikan pizzicato, drum + tepuk tangan, melodi xylofon + kazoo.
# Akor: F | D7 | Gm | C7 | F | D7 | Gm C7 | F   (progresi klasik kartun)
BPM = 126
BEAT = 60 / BPM
_CHORDS = [[53, 57, 60], [50, 54, 57, 60], [55, 58, 62], [48, 52, 55, 58],
           [53, 57, 60], [50, 54, 57, 60], [55, 58, 62], [53, 57, 60]]
_ROOT = [41, 38, 43, 36, 41, 38, 43, 41]
_ROOT2 = {6: (2, 36)}                       # bar 7 ketukan 3 pindah ke C
# melodi: (ketukan, nada MIDI, durasi ketukan) per bar
_MELODY = [
    [(0, 72, .5), (.5, 69, .25), (.75, 72, .25), (1, 77, .5), (1.5, 76, .25), (2, 72, .5), (3, 74, .25), (3.5, 76, .5)],
    [(0, 78, .5), (.5, 74, .25), (1, 72, .5), (1.5, 69, .5), (2, 66, .5), (3, 69, .5), (3.5, 72, .5)],
    [(0, 74, .5), (.5, 70, .25), (1, 67, .5), (2, 70, .25), (2.5, 74, .25), (3, 79, .75)],
    [(0, 76, .75), (1, 72, .25), (1.5, 70, .5), (2, 67, .5), (3, 64, .25), (3.5, 67, .25)],
    [(0, 72, .5), (.5, 69, .25), (.75, 72, .25), (1, 77, .5), (1.5, 76, .25), (2, 72, .5), (3, 74, .25), (3.5, 76, .5)],
    [(0, 78, .5), (.5, 74, .25), (1, 72, .5), (1.5, 69, .5), (2, 66, .5), (3, 69, .5), (3.5, 72, .5)],
    [(0, 74, .5), (1, 70, .5), (2, 76, .5), (3, 72, .5)],
    [(0, 77, 1.0), (2, 72, .25), (2.5, 77, 1.0)],
]


def _hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def _swing(b):
    """Ketukan offbeat (x.5) digeser sedikit -> terasa 'bouncy'."""
    frac = b % 1
    return b + (1 / 6 if abs(frac - 0.5) < 1e-6 else 0)


def _tone(freq, dur, harm, decay, vib=0.0, att=0.004):
    t = _t(dur)
    ph = 2 * np.pi * freq * t
    if vib:
        ph += vib * np.sin(2 * np.pi * 5.5 * t) * (t > 0.08)
    x = sum(a * np.sin(ph * k) for k, a in harm)
    e = _env(len(t), att, decay)
    rel = min(len(t), int(SR * 0.03))
    e[-rel:] *= np.linspace(1, 0, rel)
    return x * e


def _marimba(m, dur):
    return _tone(_hz(m), max(dur * BEAT, 0.35), [(1, 1.0), (4, 0.35), (10, 0.08)], 0.22)


def _kazoo(m, dur):
    """Kazoo/terompet mainan: gergaji lembut + getar -> suara jenaka."""
    f = _hz(m)
    t = _t(dur * BEAT * 0.95)
    ph = 2 * np.pi * f * t + 0.35 * np.sin(2 * np.pi * 6 * t)
    x = sum(np.sin(ph * k) / k ** 1.1 for k in range(1, 9))
    buzz = 1 + 0.15 * np.sign(np.sin(ph * 2))
    e = _env(len(t), 0.02)
    rel = min(len(t), int(SR * 0.05))
    e[-rel:] *= np.linspace(1, 0, rel)
    return x * buzz * e * 0.5


def _tuba(m, dur):
    return _tone(_hz(m), dur * BEAT, [(1, 1.0), (2, 0.5), (3, 0.25), (4, 0.1)], 0.35, att=0.015)


def _pizz(m):
    return _tone(_hz(m), 0.35, [(1, 1.0), (2, 0.3), (3, 0.12)], 0.08, att=0.002)


def _kick():
    t = _t(0.3)
    f = 45 + 80 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 12)


def _snare(rng):
    t = _t(0.18)
    n = rng.standard_normal(len(t))
    n = n - np.concatenate([[0], n[:-1]]) * 0.6
    return (n * 0.5 + np.sin(2 * np.pi * 190 * t) * 0.6) * np.exp(-t * 28)


def _clap(rng):
    out = np.zeros(int(SR * 0.2))
    for d in (0, 0.011, 0.022):
        s = int(SR * d)
        n = rng.standard_normal(int(SR * 0.15))
        n = n - np.concatenate([[0], n[:-1]])
        out[s:s + len(n)] += n * np.exp(-np.arange(len(n)) / (SR * (0.012 if d < 0.02 else 0.05)))
    return out * 0.35


def _hat(rng):
    n = rng.standard_normal(int(SR * 0.05))
    n = n - np.concatenate([[0], n[:-1]])
    return n * np.exp(-np.arange(len(n)) / (SR * 0.01)) * 0.25


@lru_cache(maxsize=4)
def theme(bars=(0, 8), lead=True):
    """Render bar tertentu dari lagu tema. lead=False -> versi latar (tanpa melodi) untuk di bawah dialog."""
    rng = np.random.default_rng(3)
    b0, b1 = bars
    nb = b1 - b0
    bar_s = 4 * BEAT
    x = np.zeros(int(SR * (bar_s * nb + 2.0)))

    def put(sig, beat_pos, gain):
        s = int(SR * beat_pos * BEAT)
        x[s:s + len(sig)] += sig[: max(0, len(x) - s)] * gain

    for i, bi in enumerate(range(b0, b1)):
        o = i * 4
        last = bi == 7
        ch = _CHORDS[bi]
        # bass "oom-pah"
        for b in ((0, 2) if not last else (0,)):
            root = _ROOT[bi]
            if bi in _ROOT2 and b >= _ROOT2[bi][0]:
                root = _ROOT2[bi][1]
            put(_tuba(root, 0.9), o + b, 0.55)
            put(_tuba(root + 7, 0.5), o + b + 1, 0.3) if not last else None
        # pizzicato akor di ketukan 2 & 4 (+ offbeat swing)
        if not last:
            for b in (1, 3, 3.5):
                for k, m in enumerate(ch):
                    mm = m + 12 if bi not in _ROOT2 or b < 2 else [48, 52, 55, 58][k % 4] + 12
                    put(_pizz(mm), _swing(o + b) + k * 0.015, 0.16)
        else:                                               # akhir: "ta-da!"
            for k, m in enumerate(ch + [ch[0] + 12]):
                put(_tone(_hz(m + 12), 1.6, [(1, 1), (2, .3), (3, .15)], 0.6), o + 2.5, 0.14)
        # drum
        if not last:
            put(_kick(), o + 0, 0.7)
            put(_kick(), o + 2, 0.6)
            put(_snare(rng), o + 1, 0.35)
            put(_clap(rng), o + 3, 0.6)
            for b in range(8):
                put(_hat(rng), _swing(o + b / 2), 0.5 if b % 2 else 0.3)
        else:
            put(_kick(), o + 0, 0.7)
            put(_snare(rng), o + 2, 0.4)
            put(_kick(), o + 2.5, 0.8)
            put(_clap(rng), o + 2.5, 0.8)
        # melodi
        if lead:
            for b, m, d in _MELODY[bi]:
                put(_marimba(m, d), _swing(o + b), 0.32)
                if bi % 4 in (0, 1) or last:                # kazoo ikut di bar "hook"
                    put(_kazoo(m, d), _swing(o + b), 0.13)
    x = x[: int(SR * (bar_s * nb + (1.8 if b1 == 8 else 0)))]
    return (x / (np.max(np.abs(x)) or 1) * 0.6).astype(np.float32)


def jingle(kind):
    """'intro' = hook 2 bar dengan melodi, 'sting' = 1 bar pembuka (Shorts), 'outro' = 4 bar penutup + ta-da."""
    if kind == "sting":
        return theme((0, 1), True)
    if kind == "intro":
        return theme((0, 2), True)
    if kind == "end":                       # "ta-DAA!" setelah punchline Shorts
        return theme((7, 8), True)[int(SR * 2 * BEAT):]
    return theme((6, 8), True)              # penutup episode panjang


def music(duration, n=None):
    """Musik latar (versi tanpa melodi supaya dialog tetap jelas) sepanjang n sampel."""
    loop = theme((0, 7), False)[: int(SR * 4 * BEAT * 7)]
    n = int(round(SR * duration)) if n is None else int(n)
    reps = n // len(loop) + 1
    m = np.tile(loop, reps)[:n]
    fade = min(int(SR * 1.0), n)
    if fade:
        m[-fade:] *= np.linspace(1, 0, fade)
    return m
