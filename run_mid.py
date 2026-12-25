"""
Satu putaran VIDEO 3-4 MENIT: tulis naskah -> render -> 3 thumbnail -> kirim ke Telegram untuk dicek.
Tidak ada unggah otomatis ke YouTube.

Environment: OPENROUTER_API_KEY / GEMINI_API_KEY, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, MID_TOPIC (opsional), MID_FILE (render naskah yang sudah ada)
"""
import json
import os
import shutil
import subprocess

import generate_mid
import render_mid
from run_daily import telegram

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "output")


def make():
    path = os.environ.get("MID_FILE")
    if path:
        out = os.path.join(OUT, os.path.basename(path).replace(".json", ".mp4"))
        render_mid.render(path, out)
        return path, out
    for attempt in range(2):
        path = generate_mid.generate(os.environ.get("MID_TOPIC") or None)
        ep = json.load(open(path, encoding="utf-8"))
        if os.environ.get("MID_TEXT_ONLY") == "true" or not ep["review"]["lolos"]:      # naskah lemah tidak dirender: hemat biaya suara
            return path, None
        out = os.path.join(OUT, os.path.basename(path).replace(".json", ".mp4"))
        try:
            render_mid.render(path, out)
            return path, out
        except render_mid.StoryError as e:
            print(f"[mid] ditolak: {e}; menulis ulang...")
    raise RuntimeError("Dua naskah berturut-turut di luar durasi 2:45-4:20")


def main():
    os.makedirs(OUT, exist_ok=True)
    path, video = make()
    if video is None:
        rv = json.load(open(path, encoding="utf-8"))
        t, rv = rv["title"], rv["review"]
        telegram("sendMessage", {"text": f"📝 NASKAH {'LOLOS (mode naskah saja)' if rv['lolos'] else 'BELUM LOLOS, tidak dirender'}\n{t}\nSkor {rv['skor']}/10 · "
                                         f"bertahan {rv['bertahan']}/3 · biaya US${rv['biaya_naskah_usd']}\n\n{rv.get('ringkasan', '-')}\n\n"
                                         f"Untuk tetap merender: Run workflow, isi file = episodes_mid/{os.path.basename(path)}"})
        print("[mid] tidak dirender:", path, "lolos =", rv["lolos"])
        return
    ep = json.load(open(path, encoding="utf-8"))
    base = os.path.splitext(video)[0]
    shutil.copy(path, base + ".json")
    rv, yt = ep.get("review", {}), ep["youtube"]
    status = "✅ LAYAK TAYANG" if rv.get("lolos", True) else "⚠️ DI BAWAH STANDAR, jangan diunggah"
    telegram("sendMessage", {"text": (
        f"🎬 VIDEO 3-4 MENIT\n{status}\nSkor panel: {rv.get('skor', '-')}/10 · bertahan sampai akhir: {rv.get('bertahan', '-')}/3\n\n"
        f"JUDUL:\n{yt['title']}\nCadangan: {' | '.join(yt.get('alt_titles', [])) or '-'}\n\nDESKRIPSI:\n{yt['description']}\n\n"
        f"TAG:\n{', '.join(yt['tags'])}\n\n🇮🇩 {rv.get('ringkasan', ep['topic'])}\n\n😂 {rv.get('kenapa_lucu', '-')}\n\n⚠️ {rv.get('risiko', '-')}")[:4000]})
    for i in (1, 2, 3):
        t = f"{base}_thumb{i}.jpg"
        if os.path.exists(t):
            telegram("sendPhoto", {"caption": f"Thumbnail {i} (pakai Uji & bandingkan di YouTube Studio)"}, {"photo": t})
    kirim, ket = video, yt["title"]
    if os.path.getsize(video) / 1e6 >= 49:                # batas bot Telegram 50 MB -> kirim versi ringan untuk dicek
        kirim, ket = "/tmp/pratinjau.mp4", yt["title"] + "\n(Versi ringan untuk dicek. Untuk YouTube, unduh yang asli di GitHub Releases.)"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video, "-vf", "scale=1280:-2", "-c:v", "libx264", "-preset", "veryfast",
                        "-crf", "27", "-maxrate", "1200k", "-bufsize", "2400k", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", kirim], check=True)
    telegram("sendVideo", {"caption": ket, "supports_streaming": "true"}, {"video": kirim})
    print(f"[mid] selesai: {video}")


if __name__ == "__main__":
    main()
