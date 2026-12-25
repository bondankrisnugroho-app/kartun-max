# MAX ATTACKS! — Mesin Kartun Otomatis (Gratis)

Setiap hari pukul 06.00 WIB sistem ini otomatis:
1. **Menulis cerita lucu** berbahasa Inggris dengan Gemini (gratis), untuk penonton AS dan Eropa
2. **Menggambar & menganimasikan** karakter TETAP (Max, Dad, Mom). Karakter digambar oleh kode, bukan AI, jadi bentuknya tidak pernah berubah
3. **Mengisi suara** tiap karakter dengan suara yang selalu sama (Kokoro TTS, gratis), lalu menambahkan efek suara, musik, dan subtitle
4. **Mengirim video ke Telegram Anda**, lengkap dengan judul, deskripsi, dan tag YouTube. Anda cek dulu, baru unggah sendiri.

Biaya: **Rp0**. GitHub Actions (gratis untuk repo publik), Gemini API tier gratis, Telegram bot gratis.

---

## Langkah pemasangan (sekali saja, ±20 menit)

### 1. Buat repo GitHub
1. Daftar/masuk di https://github.com, lalu klik **New repository**. Beri nama `kartun-max` dan pilih **Public**.
   Repo harus publik supaya vidIQ bisa mengambil videonya. Repo publik juga mendapat menit GitHub Actions gratis tanpa batas.
   Kunci Gemini dan Telegram tetap aman karena disimpan di *Secrets*, bukan di kode.
2. Ekstrak file ZIP ini di komputer, lalu unggah seluruh isinya ke repo (**Add file → Upload files**).
   ⚠️ Folder `.github` tersembunyi. Pastikan file `.github/workflows/daily-cartoon.yml` ikut terunggah.
   Kalau tidak bisa di-drag, buat manual lewat **Add file → Create new file**, beri nama `.github/workflows/daily-cartoon.yml`, lalu tempel isinya.

### 2. Kunci Gemini (gratis)
1. Buka https://aistudio.google.com/apikey, lalu klik **Create API key** dan salin kuncinya.
2. Di repo GitHub: **Settings → Secrets and variables → Actions → New repository secret**
   - Name: `GEMINI_API_KEY`, Secret: (tempel kunci)

### 3. Bot Telegram untuk review
1. Di Telegram, chat **@BotFather**, kirim `/newbot`, lalu ikuti langkahnya. Anda akan menerima **token**.
2. Kirim pesan apa saja (misalnya "halo") ke bot baru Anda.
3. Buka di browser: `https://api.telegram.org/bot<TOKEN>/getUpdates`. Cari angka `"chat":{"id": 123456789`; itulah **chat id** Anda.
4. Tambahkan dua secret lagi di GitHub: `TELEGRAM_BOT_TOKEN` dan `TELEGRAM_CHAT_ID`.

### 4. Coba jalankan
1. Di repo, buka tab **Actions**, lalu klik **Kartun Harian → Run workflow**.
   Anda bisa mengisi topik (misalnya `Max starts a lemonade stand`) atau mengosongkannya.
2. Tunggu ±5 menit. Video akan masuk ke Telegram Anda.
   Videonya juga bisa diunduh di halaman run tersebut, bagian **Artifacts**.

Setelah itu workflow berjalan sendiri setiap hari.

---

## Alur harian Anda (±2 menit) — tidak perlu paham bahasa Inggris

Untuk setiap video, sistem menulis **3 naskah**, lalu **AI juri** (berperan sebagai penulis kepala sitcom Amerika) menilai
masing-masing dari 5 sisi: hook, punchline, twist, mudah dipahami, dan konsistensi karakter. Yang dirender hanya naskah terbaik.

Di Telegram Anda menerima 2 pesan per video:
1. **Video**, dengan status ✅ LAYAK TAYANG atau ⚠️ DI BAWAH STANDAR, skor juri, serta judul, deskripsi, dan tag YouTube
2. **Penjelasan dalam bahasa Indonesia**: kenapa leluconnya lucu bagi orang Barat, risiko (kalau ada), saran, dan terjemahan dialog

Aturan sederhana untuk Anda:
- ✅ dan risiko "-" → unggah.
- ⚠️ atau ada risiko yang tertulis → lewati, lalu Run workflow lagi kalau perlu.
- Cek visual saja: video tidak macet, suara ada, subtitle terbaca.

Setelah 2–3 minggu, hakim terbaik adalah **data penonton**. Lihat YouTube Studio → *Retensi penonton*.
Video dengan retensi tinggi menunjukkan topik yang disukai; pakai topik sejenis di kolom `topic` saat Run workflow.

> Kenapa tidak diunggah otomatis? YouTube menolak monetisasi untuk konten massal tanpa sentuhan manusia
> ("inauthentic content"). Keputusan unggah oleh Anda adalah sentuhan manusia itu.

## Posting ke YouTube lewat vidIQ
Setiap run, video dan cerita juga diterbitkan di tab **Releases** repo (link publik).
Tugas terjadwal di Claude mengambil video terbaru, lalu menyiapkan draf posting vidIQ:
judul, deskripsi, tag, setelan *bukan untuk anak-anak*, dan jam tayang:
- Video 1: 01.00 WIB (malam hari di Eropa)
- Video 2: 07.00 WIB (malam hari di AS bagian timur)

Anda cukup membalas **"ya, posting"** di Claude. vidIQ mewajibkan persetujuan Anda untuk setiap posting.

## Pengaturan

| Yang ingin diubah | Di mana |
|---|---|
| Jam tayang | `.github/workflows/daily-cartoon.yml`, baris `cron: "0 23 * * *"` (waktu UTC; 23 = 06.00 WIB) |
| Jumlah video per hari | Settings → Secrets and variables → Actions → tab **Variables** → New variable: `VIDEO_COUNT` = `2` atau `3`. Untuk sekali jalan manual: isi `count` saat Run workflow |
| Sifat karakter / gaya humor | `generate_story.py`, bagian `SERIES_BIBLE` |
| Suara karakter | `characters.py`, baris `@character(...)`, isian `voice`, `speed`, `pitch` |
| Model Gemini berganti nama | Settings → Variables → tambah `GEMINI_MODEL` (nama model gratis terbaru dari AI Studio) |
| Standar kelulusan juri | Variable `MIN_SCORE` (default `33` dari 50). Naikkan agar lebih ketat |
| Jumlah naskah per video | Variable `CANDIDATES` (default `3`) |
| Panjang Shorts | Variable `MAX_WORDS` (default `78` kata ≈ 20–28 detik) dan `MAX_LINES` (default `10`) |
| Seberapa sering karakter tamu (Leo, Biscuit, Brad, Ms. Pickett) muncul | Variable `GUEST_CHANCE` (default `0.8` = 8 dari 10 video) |
| Seberapa sering tema musiman (Natal, Halloween, dll.) | Variable `SEASON_CHANCE` (default `0.5`) |
| Jenis cerita & pemenang akhir | `generate_story.py`, daftar `PREMISES` dan `WINNERS` (dipilih bergiliran otomatis supaya tidak monoton) |
| Cerita cadangan | `stories/bank/` (dipakai kalau Gemini sedang error) |

**Jangan ubah bagian gambar di `characters.py` kalau ingin karakter tetap sama.**
Gambar karakter hanya ditentukan oleh kode itu.

## Menjalankan di komputer sendiri (opsional)
```
pip install -r requirements.txt
# unduh 2 file model ke folder models/ (lihat link di file workflow)
set GEMINI_API_KEY=xxxx        (Windows)   |   export GEMINI_API_KEY=xxxx   (Mac/Linux)
python run_daily.py
```
Hasilnya ada di folder `output/`. Butuh `ffmpeg` dan Python 3.10+.

## Video 3-4 menit (baru)
Terpisah dari Shorts dan episode 8-10 menit. Tokoh dan suaranya sama; `characters.py` tidak diubah.

Jalankan: GitHub > Actions > **Video 3-4 Menit** > Run workflow. Hasil dikirim ke Telegram dan Releases, tidak diunggah otomatis.
- Kolom `file` = `episodes_mid/contoh_thermostat.json` untuk merender naskah contoh dengan suara ElevenLabs.
- Kolom `file` kosong = AI menulis cerita baru.
- Jadwal Selasa/Kamis/Minggu belum aktif: hapus tanda `#` di `.github/workflows/video-3-menit.yml`.

| File | Fungsi |
|---|---|
| `comedy_bank.py` | Bank komedi lama. Tetap dipakai: situasi keluarga, teknik, kata terlarang |
| `viewer_bank.py` | Kebutuhan psikologis penonton, 10 mesin cerita, hook, ending, panel 3 penonton |
| `generate_mid.py` | Ide > kerangka > naskah > pemeriksaan otomatis > panel > tulis ulang > metadata |
| `render_mid.py` | Close-up, jeda reaksi, benda terlihat, tokoh lewat di belakang |
| `props.py` | 24 benda yang bisa tampil di layar |
| `thumbs_mid.py` | 3 thumbnail dengan tata letak berbeda per video |

Pengaturan (environment): `MIN_PANEL` skor minimal (7.3), `DRAFTS` naskah awal (2), `REWRITES` jumlah perbaikan (2), `MID_BUDGET` batas biaya penulisan per video (US$1).

## Isi folder
- `characters.py`: 3 karakter tetap + 6 ekspresi + 5 pose + lip-sync
- `backgrounds.py`: 4 latar: kitchen, living_room, backyard, bedroom
- `audio.py`: suara Kokoro, 10 efek suara, musik latar (dibuat sendiri, bebas hak cipta)
- `render.py`: animasi, zoom kamera, getar, lompat, subtitle kata per kata
- `generate_story.py`: penulis cerita (Gemini)
- `run_daily.py`: satu putaran lengkap + kirim Telegram
- Font: Luckiest Guy (lisensi Apache 2.0, boleh dipakai komersial)
