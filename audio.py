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


def speak(text, voice_cfg):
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


def music(duration, n=None):
    """Musik latar sepanjang n sampel (n diberikan langsung supaya panjangnya selalu pas)."""
    loop = music_loop()
    n = int(round(SR * duration)) if n is None else int(n)
    reps = n // len(loop) + 1
    m = np.tile(loop, reps)[:n]
    fade = min(int(SR * 1.0), n)
    if fade:
        m[-fade:] *= np.linspace(1, 0, fade)
    return m
