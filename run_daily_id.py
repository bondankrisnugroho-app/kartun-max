"""
Satu putaran otomatis MAX ATTACKS! versi INDONESIA:
tulis cerita (bahasa Indonesia) -> render video -> kirim ke Telegram -> (workflow menerbitkan Release).
Tidak mengubah apa pun dari versi Amerika; memakai karakter, latar, gerakan dan jingle yang sama.

Environment variable sama seperti run_daily.py (OPENROUTER_API_KEY / GEMINI_API_KEY, TELEGRAM_*, VIDEO_COUNT).
"""
import json
import os
import traceback

import lang_id

lang_id.aktifkan()                       # harus sebelum modul lain memakai generate_story/audio

import generate_story  # noqa: E402
import render  # noqa: E402
from run_daily import telegram  # noqa: E402  (fungsi kirim Telegram yang sama)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_STORIES = os.path.join(HERE, "stories", "auto_id")


def one_video():
    for attempt in range(2):
        try:
            story_path = generate_story.generate(os.environ.get("STORY_TOPIC") or None, out_dir=OUT_STORIES)
            out = os.path.join(HERE, "output", "id_" + os.path.basename(story_path).replace(".json", ".mp4"))
            try:
                render.render(story_path, out)
            except render.StoryError:
                raise
            except Exception:
                traceback.print_exc()
                print("[run-id] render gagal, coba sekali lagi...")
                render.render(story_path, out)
            return story_path, out
        except render.StoryError as e:
            print(f"[run-id] cerita ditolak saat render: {e}")
    raise RuntimeError("cerita Indonesia gagal dibuat")


def main():
    n = int(os.environ.get("VIDEO_COUNT", "2"))
    done = 0
    for i in range(n):
        try:
            story_path, video = one_video()
        except Exception:
            traceback.print_exc()
            print(f"[run-id] video #{i + 1} gagal, dilewati")
            continue
        done += 1
        story = json.load(open(story_path, encoding="utf-8"))
        json.dump(story, open(os.path.splitext(video)[0] + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        yt, rv = story.get("youtube", {}), story.get("review", {})
        status = "✅ LAYAK TAYANG" if rv.get("lolos") else "⚠️ DI BAWAH STANDAR"
        caption = (f"🇮🇩 VIDEO INDONESIA #{i + 1}\n{status} · Skor juri: {rv.get('total')}/50\n\n"
                   f"Judul:\n{yt.get('title', story['title'])}\n\nDeskripsi:\n{yt.get('description', '')}\n\n"
                   f"Tags: {', '.join(yt.get('tags', []))}")
        telegram("sendVideo", {"caption": caption[:1000], "supports_streaming": "true"}, {"video": video})
        telegram("sendMessage", {"text": (f"🇮🇩 #{i + 1}: {story['title']}\n\n😂 Kenapa lucu:\n{rv.get('kenapa_lucu', '-')}"
                                          f"\n\n⚠️ Risiko:\n{rv.get('risiko', '-')}\n\n💡 Saran:\n{rv.get('saran', '-')}")[:4000]})
        print(f"[run-id] selesai: {video}")
    if done == 0:
        raise SystemExit("Tidak ada video Indonesia yang berhasil dibuat hari ini")


if __name__ == "__main__":
    main()
