"""
Suara ElevenLabs (model Eleven v3) lewat OpenRouter - dipakai versi Amerika DAN Indonesia.

- Memakai OPENROUTER_API_KEY yang sudah ada (tidak perlu akun ElevenLabs terpisah).
- Suara DIKUNCI per karakter: karakter yang sama selalu memakai suara ElevenLabs yang sama.
- Emosi tiap baris dikirim sebagai tag ElevenLabs ([excited], [angry], ...), jadi suara tidak datar.
- Kalau gagal, audio.py otomatis kembali ke suara lama (Kokoro / Gemini / Edge), video tetap jadi.

Matikan sementara: isi repository variable / env TTS_ENGINE=kokoro.
Ganti suara satu karakter tanpa ubah kode: env ELEVEN_VOICE_MAX=liam (MAX, DAD, MOM, LEO, BRAD, PICKETT, SANTA).
"""
import json
import os
import subprocess
import time
import urllib.error
import urllib.request

import numpy as np

URL = "https://openrouter.ai/api/v1/audio/speech"
MODEL = os.environ.get("ELEVEN_MODEL") or "elevenlabs/eleven-v3"

# kunci = suara Kokoro karakter di characters.py -> (nama karakter, suara ElevenLabs, nada tambahan, kecepatan)
VOICES = {
    "af_sky":     ("MAX", "laura", 1.06, 1.05),      # Max: bocah licik & sok (anak di kartun biasa disuarakan wanita)
    "am_michael": ("DAD", "chris", 1.0, 1.0),        # Ayah/Dad: santai, gampang panik
    "af_bella":   ("MOM", "matilda", 1.0, 1.0),      # Ibu/Mom: kalem, sinis
    "af_nova":    ("LEO", "jessica", 1.10, 1.05),    # Leo: polos, semangat
    "am_eric":    ("BRAD", "liam", 1.0, 1.08),       # Brad: ceria berlebihan
    "bf_emma":    ("PICKETT", "alice", 1.0, 0.97),   # Ms./Bu Pickett: guru tegas (aksen Inggris)
    "am_santa":   ("SANTA", "bill", 0.95, 0.95),     # Santa: kakek hangat
}
TAGS = {"neutral": "", "happy": "[excited] ", "angry": "[angry] ", "shocked": "[surprised] ",
        "sad": "[sad] ", "smug": "[mischievously] "}


def enabled():
    return os.environ.get("TTS_ENGINE", "eleven") == "eleven" and bool(os.environ.get("OPENROUTER_API_KEY"))


def speak(text, voice_cfg, emotion=None, sr=24000):
    """Kembalikan float32 mono pada sample rate sr (belum dinormalkan, belum dipotong heningnya)."""
    name, voice, pitch, speed = VOICES.get(voice_cfg["voice"], ("X", "chris", 1.0, 1.0))
    voice = os.environ.get(f"ELEVEN_VOICE_{name}") or voice
    body = json.dumps({"model": MODEL, "input": TAGS.get(emotion or "neutral", "") + text, "voice": voice,
                       "response_format": "mp3", "speed": max(0.7, min(1.2, speed))}).encode()
    last = None
    for attempt in range(3):
        req = urllib.request.Request(URL, data=body, headers={
            "Content-Type": "application/json", "Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}",
            "X-Title": "Max Attacks cartoon"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                mp3 = r.read()
            if len(mp3) < 500:
                raise RuntimeError(f"audio terlalu kecil ({len(mp3)} byte)")
            p = subprocess.run(["ffmpeg", "-v", "error", "-i", "pipe:0", "-f", "f32le", "-ar", str(sr), "-ac", "1",
                                "pipe:1"], input=mp3, capture_output=True, check=True)
            x = np.frombuffer(p.stdout, dtype=np.float32).copy()
            if pitch != 1.0:
                import audio
                x = audio._pitch_shift(x, pitch).astype(np.float32)
            print(f"[tts] ElevenLabs {voice} {emotion or ''}: {text[:40]}")
            return x
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code} {e.read()[:200]!r}"
            if e.code in (401, 402, 403):
                break                                  # kunci salah / saldo habis -> jangan diulang
        except Exception as e:  # noqa
            last = str(e)
        print(f"[tts] ElevenLabs percobaan {attempt + 1} gagal: {last}")
        time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"ElevenLabs gagal: {last}")
