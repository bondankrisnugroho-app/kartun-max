"""
Satu putaran EPISODE PANJANG: tulis episode (Gemini) -> render 8-10 menit -> thumbnail -> kirim ke Telegram.
Kalau Gemini gagal, pakai episode cadangan di episodes/bank/.

Environment: GEMINI_API_KEY, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, EPISODE_TOPIC (opsional)
"""
import json
import os
import traceback

import generate_episode
import render_long
from run_daily import telegram

HERE = os.path.dirname(os.path.abspath(__file__))
USED = os.path.join(HERE, "used_episode_bank.json")
OUT = os.path.join(HERE, "output")


def backup_episode():
    import episode_bank
    used = json.load(open(USED)) if os.path.exists(USED) else []
    for name, ep in episode_bank.EPISODES.items():
        if name not in used:
            used.append(name)
            json.dump(used, open(USED, "w"), indent=2)
            os.makedirs(os.path.join(HERE, "episodes"), exist_ok=True)
            dst = os.path.join(HERE, "episodes", "bank_" + name)
            json.dump(ep, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
            return dst
    return None


def make():
    if os.environ.get("GEMINI_API_KEY") or os.environ.get("OPENROUTER_API_KEY"):
        for attempt in range(2):
            try:
                path = generate_episode.generate(os.environ.get("EPISODE_TOPIC") or None)
                out = os.path.join(OUT, os.path.basename(path).replace(".json", ".mp4"))
                render_long.render(path, out)
                return path, out
            except render_long.StoryError as e:          # mis. durasi kurang dari 7,5 menit
                print(f"[episode] ditolak: {e}; menulis ulang...")
            except Exception:
                traceback.print_exc()
                break
    path = backup_episode()
    if not path:
        raise RuntimeError("Gemini gagal dan episode cadangan habis")
    print(f"[episode] memakai episode cadangan {path}")
    out = os.path.join(OUT, os.path.basename(path).replace(".json", ".mp4"))
    render_long.render(path, out)
    return path, out


def main():
    os.makedirs(OUT, exist_ok=True)
    path, video = make()
    ep = json.load(open(path, encoding="utf-8"))
    json.dump(ep, open(os.path.splitext(video)[0] + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    thumb = os.path.splitext(video)[0] + "_thumb.jpg"
    rv, yt = ep.get("review", {}), ep.get("youtube", {})
    skor = f"{rv['total']}/50" if rv.get("total") is not None else "cadangan (dicek manual)"
    status = "✅ LAYAK TAYANG" if rv.get("lolos", True) else "⚠️ DI BAWAH STANDAR"
    size_mb = os.path.getsize(video) / 1e6
    caption = (f"📺 EPISODE PANJANG BARU\n{status} · Skor juri: {skor}\n\n"
               f"Judul YouTube:\n{yt.get('title', ep['title'])}\n\nUkuran video: {size_mb:.0f} MB "
               f"(unduh dari GitHub Releases)")
    telegram("sendPhoto", {"caption": caption[:1000]}, {"photo": thumb})
    telegram("sendMessage", {"text": (f"🇮🇩 RINGKASAN: {ep['title']}\n\n{rv.get('ringkasan', '-')}\n\n"
                                      f"😂 Kenapa lucu:\n{rv.get('kenapa_lucu', '-')}\n\n⚠️ Risiko:\n{rv.get('risiko', '-')}\n\n"
                                      f"💡 Saran juri:\n{rv.get('saran', '-')}")[:4000]})
    if size_mb < 49:                                  # batas kirim video bot Telegram 50 MB
        telegram("sendVideo", {"caption": ep["title"], "supports_streaming": "true"}, {"video": video})
    print(f"[episode] selesai: {video}")


if __name__ == "__main__":
    main()
