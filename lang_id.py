"""
MAX ATTACKS! versi INDONESIA (Shorts).

File ini TIDAK mengubah file lain. Saat aktifkan() dipanggil (oleh run_daily_id.py), beberapa
pengaturan di generate_story.py dan audio.py diganti sementara, HANYA untuk proses yang sedang jalan:
  - naskah ditulis dalam bahasa Indonesia sehari-hari, untuk penonton Indonesia
  - juri AI menilai untuk penonton Indonesia
  - suara memakai Microsoft Edge TTS (suara Indonesia: Ardi & Gadis), nada dibedakan per karakter
  - riwayat cerita disimpan terpisah (history_id.json, stories/auto_id)
Karakter, latar, gerakan, jingle: sama persis dengan versi Amerika.
"""
import asyncio
import datetime
import io
import os
import random
import subprocess

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ SUARA
# kunci = suara Kokoro karakter di characters.py -> (suara Edge, kecepatan, nada)
VOICES = {
    "af_sky":     ("id-ID-ArdiNeural", "+8%", 1.30),    # Max: anak laki-laki, percaya diri
    "am_michael": ("id-ID-ArdiNeural", "+0%", 0.90),    # Ayah: suara berat, heboh
    "af_bella":   ("id-ID-GadisNeural", "+4%", 1.00),   # Ibu: tenang, sinis
    "af_nova":    ("id-ID-ArdiNeural", "+10%", 1.42),   # Leo: anak polos
    "am_eric":    ("id-ID-ArdiNeural", "+12%", 1.06),   # Om Brad: ceria, cepat
    "bf_emma":    ("id-ID-GadisNeural", "-6%", 0.90),   # Bu Pickett: guru tegas
    "am_santa":   ("id-ID-ArdiNeural", "-8%", 0.84),    # Sinterklas
}


def _edge(text, voice, rate):
    import edge_tts

    async def run():
        buf = bytearray()
        async for chunk in edge_tts.Communicate(text, voice, rate=rate).stream():
            if chunk["type"] == "audio":
                buf.extend(chunk["data"])
        return bytes(buf)

    for attempt in range(4):
        try:
            mp3 = asyncio.run(run())
            if mp3:
                return mp3
        except Exception as e:  # noqa
            print(f"[tts-id] percobaan {attempt + 1} gagal: {e}")
        import time
        time.sleep(3 + 3 * attempt)
    raise RuntimeError("Edge TTS gagal 4 kali")


def speak(text, voice_cfg):
    """Pengganti audio.speak: suara Indonesia, keluaran sama (float32, 24 kHz, dinormalkan)."""
    import audio
    voice, rate, pitch = VOICES.get(voice_cfg["voice"], ("id-ID-ArdiNeural", "+0%", 1.0))
    mp3 = _edge(text, voice, rate)
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", "pipe:0", "-f", "f32le", "-ar", str(audio.SR), "-ac", "1",
                        "pipe:1"], input=mp3, capture_output=True, check=True)
    x = np.frombuffer(p.stdout, dtype=np.float32).copy()
    x = audio._pitch_shift(x, pitch).astype(np.float32)
    nz = np.where(np.abs(x) > 0.01)[0]
    if len(nz):
        x = x[max(0, nz[0] - 600): nz[-1] + 1200]
    peak = np.max(np.abs(x)) or 1.0
    return x / peak * 0.9


# ------------------------------------------------------------------ NASKAH
SERIES_BIBLE = """
SERIES: "MAX ATTACKS!" - kartun sitkom keluarga, video YouTube Shorts 20-28 detik, untuk penonton INDONESIA
(remaja dan orang tua). Humor: konyol, cerdas, relatable dengan kehidupan keluarga Indonesia sehari-hari.
Bersih: tanpa kata kasar, tanpa jokes jorok, tanpa politik, tanpa SARA/agama, tanpa merek asli, tanpa artis asli.

BAHASA: bahasa Indonesia lisan sehari-hari yang santai dan natural (pakai "aku/kamu", boleh "dong", "sih", "kok",
"lho", "deh", "kan"), seperti obrolan keluarga di kota besar. BUKAN bahasa baku/buku. Tanpa kata bahasa Inggris
kecuali yang memang biasa dipakai orang Indonesia (WiFi, HP, game, online).

KARAKTER UTAMA (sifat TIDAK PERNAH berubah; pakai kunci dalam tanda kutip):
- "max": MAX, anak laki-laki 10 tahun. Jenius usil dan licik. Tenang, pede, bicara seperti bos atau pengacara.
  Selalu punya alasan yang "secara teknis benar". Jarang takut.
- "dad": AYAH. Malas, sok yakin, cinta kursi malasnya, bakar-bakaran dan tidur siang. Gampang dikibuli,
  heboh berlebihan lalu menyerah. Suka iri sama Om Brad.
- "mom": IBU. Orang paling pintar di rumah. Santai, sinis, selalu selangkah lebih maju.

KARAKTER TAMU (wujud dan sifat selalu sama):
- "leo": LEO, 10 tahun, sahabat Max. Polos, setia, menganggap semua omongan serius, jadi "karyawan" semua
  rencana Max. Dibayar pakai kue. Suka keceplosan bilang yang sebenarnya di saat paling buruk.
- "biscuit": BISCUIT, anjing keluarga. TIDAK PERNAH bicara: dialognya hanya gonggongan, persis
  "Guk!", "Guk guk!" atau "Guk guk guk!". Diam-diam paling pintar; semua bereaksi seolah paham gonggongannya.
- "brad": OM BRAD, tetangga sebelah. Atletis, selalu ceria, rumah dan halamannya sempurna, selalu
  mengalahkan Ayah tanpa sadar. Sering bilang "Bro!".
- "pickett": BU PICKETT, guru Max. Tegas, datar, sudah hafal semua trik; Max tidak pernah bisa menipunya.
  Di Shorts ini dia hanya muncul di rumah Max (kunjungan rumah, ambil rapor).

LOKASI (hanya ini): "kitchen" (dapur), "living_room" (ruang keluarga), "backyard" (halaman belakang),
"bedroom" (kamar Max).
"""

RULES = """
TULIS SATU EPISODE. Aturan:
1. HOOK: kalimat pertama (maks 8 kata) langsung DI TENGAH konflik, sudah absurd. Tanpa salam, tanpa basa-basi.
   Jelek: "Yah, aku boleh nanya sesuatu?" Bagus: "Yah, rumah kita udah aku jual."
2. Struktur: hook -> 1-2 kalimat makin kacau -> twist -> PUNCHLINE lucu sebagai kalimat paling akhir.
3. PENDEK: total 45 sampai 70 kata, 6 sampai 9 kalimat (video harus 20-28 detik).
4. Tiap kalimat maks 10 kata. Bahasa lisan sehari-hari, kalimat pendek dan nendang.
5. 1 atau 2 adegan. Tiap adegan punya "cast" 1-3 karakter, urut dari KIRI ke KANAN.
6. Setiap kalimat berisi field (nama field dan nilainya TETAP bahasa Inggris seperti ini):
   "who": salah satu kunci cast,
   "text": dialognya (bahasa Indonesia),
   "emotion": neutral|happy|angry|shocked|sad|smug,
   "pose": idle|point|up|hips|shrug|wave|facepalm|headgrab,
   opsional "sfx": boing|rimshot|crash|whoosh|slide_down|slide_up|pop|ding|gasp|fart|bark,
   opsional "zoom": true (kamera mendekat, 2-3 kali, SELALU di punchline),
   opsional "action": jump|shake|fall|tremble|enter|exit,
   opsional "react": {"<kunci cast lain>": "<emotion>"}.
   Pakai komedi gerak badan: pose bervariasi (jarang "idle"), 2-4 action per video.
7. Kalimat terakhir wajib punya "sfx": "rimshot" dan "zoom": true.
8. "title": judul pendek maks 6 kata (Indonesia). "topic": ringkasan satu kalimat.
9. "youtube": {"title": maks 70 karakter, bahasa Indonesia, 1 emoji, diakhiri #shorts,
   "description": 1 kalimat + 1 PERTANYAAN untuk penonton yang memancing komentar
   (mis. "Tim Max atau tim Ayah? 👇") + 4-6 hashtag Indonesia (#kartunlucu #kartun #lucu #keluarga #shorts),
   "tags": 6-10 tag bahasa Indonesia}.
10. BATAS VISUAL: penonton HANYA melihat karakter dalam cast dan latar ruangan. Tidak ada orang lain,
   hewan lain, benda atau properti. Jangan bikin lelucon yang perlu MELIHAT sesuatu; benda lain cukup
   dibicarakan ("tadi pagi udah aku jual").
11. "premise" (salin jenis premis di bawah) dan "winner" (kunci cast yang menang di twist akhir).
12. "hook_text": 2-5 kata HURUF BESAR tanpa emoji, tampil besar di 2 detik pertama, bikin orang berhenti
   scroll: situasi absurdnya, BUKAN judul. Bagus: "AYAH DIPECAT SAMA ANAKNYA", "MAX JUAL KULKAS".
13. "comment_question": maks 6 kata HURUF BESAR tanpa emoji, tampil di akhir. Pertanyaan dua pilihan yang
   gampang dijawab, mis. "TIM MAX ATAU TIM AYAH?", "KAMU MAU BAYAR MAX?".
Jawab HANYA JSON valid, tanpa markdown.
"""

JUDGE_PROMPT = """
Kamu kepala penulis kartun komedi keluarga yang sukses di YouTube Indonesia. Nilai episode Shorts ini
untuk penonton INDONESIA. Tegas: kebanyakan naskah biasa-biasa saja.

Nilai 1-10:
- hook: apakah 2 detik pertama bikin orang berhenti scroll?
- punchline: apakah kalimat terakhir benar-benar lucu dan mengejutkan?
- twist: ada pembalikan cerdas, bukan lelucon yang ketebak?
- clarity: bahasanya natural seperti orang Indonesia ngobrol (bukan terjemahan kaku)? gampang dimengerti?
  Kalau leluconnya perlu MELIHAT benda/orang yang tidak ada di cast, beri "clarity" maks 4.
- characters: sesuai karakter? Max = jenius licik tenang, Ayah = malas & gampang dikibuli, Ibu = paling pintar,
  Leo = polos, Biscuit = anjing yang cuma menggonggong tapi paling pintar, Om Brad = tetangga sempurna, Bu Pickett = guru tegas.
- RELATABLE: kalau situasinya tidak terasa seperti keluarga Indonesia, beri "twist" maks 6.
- PANJANG: harus 20-28 detik. Kalau kalimat pertama pembukaan lambat, beri "hook" maks 5.

Jawab HANYA JSON:
{
 "scores": {"hook": n, "punchline": n, "twist": n, "clarity": n, "characters": n},
 "total": jumlah (maks 50),
 "verdict": "LAYAK" atau "TIDAK LAYAK",
 "terjemahan": "-",
 "kenapa_lucu": "2-3 kalimat: kenapa penonton Indonesia akan merasa lucu",
 "risiko": "hal yang bisa menyinggung, membingungkan, atau melanggar aturan YouTube; atau '-' kalau tidak ada",
 "saran": "satu saran singkat supaya lebih lucu"
}

EPISODE:
"""

PREMISES = [
    "prank yang jadi bumerang",
    "taruhan atau lomba (mis. Ayah vs Om Brad, Max vs Leo)",
    "salah paham yang makin parah",
    "penemuan atau rencana gadget yang konyol",
    "bohong kecil yang makin besar",
    "masalah sekolah: PR, ulangan, rapor, alasan bolos",
    "Max cari cara kabur dari tugas (cuci piring, mandi, tidur siang, makan sayur)",
    "uang jajan, token listrik, kuota internet, atau WiFi rumah",
    "urusan tetangga dan kompleks perumahan",
]
SEASONS = {
    12: "libur akhir tahun & tahun baru: liburan sekolah, musim hujan, kembang api, resolusi tahun baru",
    1: "tahun baru & musim hujan: resolusi, hujan deras, genangan, masuk sekolah lagi",
    6: "libur kenaikan kelas: rapor, liburan sekolah",
    7: "masuk sekolah baru: seragam baru, MPLS, buku baru",
    8: "17 Agustus: lomba tujuh belasan, panjat pinang, balap karung, makan kerupuk",
}
GUESTS = ["leo", "biscuit", "brad", "pickett"]
NAMES = {"max": "Max", "dad": "Ayah", "mom": "Ibu", "leo": "Leo", "biscuit": "Biscuit", "brad": "Om Brad",
         "pickett": "Bu Pickett", "santa": "Sinterklas"}


def aktifkan():
    """Ganti pengaturan generate_story & audio untuk proses ini saja (file aslinya tidak berubah)."""
    import audio
    import generate_story as gs
    import render

    audio.speak = speak
    gs.SERIES_BIBLE, gs.RULES, gs.JUDGE_PROMPT = SERIES_BIBLE, RULES, JUDGE_PROMPT
    gs.HISTORY = os.path.join(HERE, "history_id.json")
    gs.PREMISES = PREMISES

    def pick_format():
        hist = gs.load_history()[-12:]
        guest = None
        if random.random() < gs.GUEST_CHANCE:
            guest = gs._least_used(GUESTS, [h.get("guest") for h in hist])
        premise = gs._least_used(PREMISES, [h.get("premise", PREMISES[-1]) for h in hist])
        winners = [w for w in gs.WINNERS if w != "guest" or guest]
        if guest == "biscuit":
            winners = [w for w in winners if w != "guest"]
        winner = gs._least_used(winners, [h.get("winner_role", "mom") for h in hist])
        season = SEASONS.get(datetime.date.today().month) if random.random() < gs.SEASON_CHANCE else None
        return {"guest": guest, "premise": premise, "winner": winner, "season": season}

    gs.pick_format = pick_format
    gs.characters_name = lambda key: NAMES.get(key, key)

    orig_check = gs.check

    def check(story):
        # Biscuit menggonggong "Guk" (bukan "Woof"): ganti sementara untuk pemeriksaan bawaan
        saved = []
        for sc in story.get("scenes", []):
            for ln in sc.get("lines", []):
                if ln.get("who") == "biscuit":
                    words = [w.strip("!.,?").lower() for w in ln.get("text", "").split()]
                    if not words or any(w not in ("guk", "woof") for w in words):
                        raise render.StoryError("Biscuit hanya boleh bilang 'Guk!' / 'Guk guk!'")
                    saved.append((ln, ln["text"]))
                    ln["text"] = " ".join("Woof!" for _ in words)
        try:
            orig_check(story)
        finally:
            for ln, txt in saved:
                ln["text"] = txt
        for k in ("hook_text", "comment_question"):
            if not story.get(k):
                raise render.StoryError(f"field '{k}' wajib diisi")

    gs.check = check
    # kata contoh di prompt bawaan berbahasa Inggris: beri tahu AI bahwa contoh hanya format
    orig_build = gs.build_prompt

    def build_prompt(topic=None, fmt=None):
        p = orig_build(topic, fmt)
        p = p.replace("TOPICS ALREADY USED", "TOPIK YANG SUDAH DIPAKAI (buat yang BEDA)")
        p += ("\n\nPENTING: contoh episode di atas berbahasa Inggris HANYA untuk contoh format JSON. Tulis semua "
              "dialog, judul, deskripsi, tag, hook_text dan comment_question dalam BAHASA INDONESIA sehari-hari. "
              "Pilih topik yang sangat dekat dengan keluarga Indonesia.")
        return p

    gs.build_prompt = build_prompt

    # kartu pertanyaan di akhir video: tulisan "COMMENT BELOW!" diganti bahasa Indonesia
    from PIL import Image, ImageDraw

    def question(self, text):
        if "question" not in self.cache:
            q = self._block(text, 96, render.W - 200, "#111111", 0, 14)
            c = self._block("JAWAB DI KOMENTAR!", 66, render.W - 200, "#e63946", 0)
            pad = 40
            h = q.height + c.height + 2 * pad
            img = Image.new("RGBA", (render.W, h + 20), (0, 0, 0, 0))
            d = ImageDraw.Draw(img)
            d.rounded_rectangle((60, 10, render.W - 60, 10 + h), 46, fill="#ffffff", outline="#111111", width=10)
            img.alpha_composite(q, (0, 10 + pad))
            img.alpha_composite(c, (0, 10 + pad + q.height))
            self.cache["question"] = img
        return self.cache["question"]

    render.Captioner.question = question
    print("[id] mode Indonesia aktif")
