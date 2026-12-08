"""
Satu putaran otomatis: buat cerita -> render video -> kirim ke Telegram untuk DICEK dulu.
Video TIDAK diunggah otomatis ke YouTube; Anda yang mengunggah setelah setuju.

Environment variable:
  GEMINI_API_KEY      (wajib untuk cerita baru; kalau kosong/gagal, pakai cerita cadangan di stories/bank)
  TELEGRAM_BOT_TOKEN  (opsional) token bot dari @BotFather
  TELEGRAM_CHAT_ID    (opsional) chat id Anda
  VIDEO_COUNT         (opsional) jumlah video per putaran, default 1
  STORY_TOPIC         (opsional) topik tertentu
"""
import glob
import json
import os
import traceback
import urllib.request
import uuid

import generate_story
import render

HERE = os.path.dirname(os.path.abspath(__file__))
USED_BANK = os.path.join(HERE, "used_bank.json")


def telegram(method, fields, files=None):
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not (token and chat):
        print("[telegram] token/chat id kosong, dilewati")
        return
    fields = {"chat_id": chat, **fields}
    boundary = uuid.uuid4().hex
    body = b""
    for k, v in fields.items():
        body += f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    for k, path in (files or {}).items():
        body += (f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"; filename="{os.path.basename(path)}"\r\n'
                 f'Content-Type: application/octet-stream\r\n\r\n').encode() + open(path, "rb").read() + b"\r\n"
    body += f"--{boundary}--\r\n".encode()
    req = urllib.request.Request(f"https://api.telegram.org/bot{token}/{method}", data=body,
                                 headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            print("[telegram]", method, r.status)
    except Exception as e:                      # Telegram error tidak boleh menggagalkan video
        print("[telegram] gagal:", e)


def backup_story():
    import bank
    used = json.load(open(USED_BANK)) if os.path.exists(USED_BANK) else []
    for name, story in bank.STORIES.items():
        if name not in used:
            used.append(name)
            json.dump(used, open(USED_BANK, "w"), indent=2)
            d = os.path.join(HERE, "stories", "auto")
            os.makedirs(d, exist_ok=True)
            path = os.path.join(d, "bank_" + name)
            json.dump(story, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
            return path
    return None


def one_video(i):
    story_path = None
    if os.environ.get("GEMINI_API_KEY") or os.environ.get("OPENROUTER_API_KEY"):
        for attempt in range(2):
            try:
                story_path = generate_story.generate(os.environ.get("STORY_TOPIC") or None)
                out = os.path.join(HERE, "output", os.path.basename(story_path).replace(".json", ".mp4"))
                try:
                    render.render(story_path, out)
                except render.StoryError:
                    raise
                except Exception:
                    traceback.print_exc()
                    print("[run] render gagal, coba sekali lagi...")
                    render.render(story_path, out)
                return story_path, out
            except render.StoryError as e:      # mis. durasi > 59 detik -> buat cerita baru
                print(f"[run] cerita ditolak saat render: {e}")
            except Exception:
                traceback.print_exc()
                break
    story_path = backup_story()
    if not story_path:
        raise RuntimeError("Gemini gagal dan cerita cadangan sudah habis")
    print(f"[run] memakai cerita cadangan {story_path}")
    out = os.path.join(HERE, "output", os.path.basename(story_path).replace(".json", ".mp4"))
    render.render(story_path, out)
    return story_path, out


def main():
    n = int(os.environ.get("VIDEO_COUNT", "1"))
    done = 0
    for i in range(n):
        try:
            story_path, video = one_video(i)
        except Exception:                       # satu video gagal -> video lain tetap diterbitkan
            traceback.print_exc()
            print(f"[run] video #{i + 1} gagal, dilewati")
            continue
        done += 1
        story = json.load(open(story_path, encoding="utf-8"))
        # salinan cerita di samping video (dipakai vidIQ untuk judul/deskripsi/tag)
        json.dump(story, open(os.path.splitext(video)[0] + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        yt = story.get("youtube", {})
        rv = story.get("review")
        if rv:
            sc = rv.get("scores", {})
            status = "✅ LAYAK TAYANG" if rv.get("lolos") else "⚠️ DI BAWAH STANDAR (sebaiknya jangan diunggah)"
            head = (f"{status}\nSkor AI juri: {rv['total']}/50\n"
                    f"Hook {sc.get('hook')} · Punchline {sc.get('punchline')} · Twist {sc.get('twist')} · "
                    f"Mudah dipahami {sc.get('clarity')} · Karakter {sc.get('characters')}")
        else:
            head = "📦 Cerita cadangan (sudah dicek manual)"
        caption = (f"🎬 VIDEO #{i + 1}\n{head}\n\n"
                   f"Judul YouTube:\n{yt.get('title', story['title'])}\n\n"
                   f"Deskripsi:\n{yt.get('description', '')}\n\n"
                   f"Tags: {', '.join(yt.get('tags', []))}")
        telegram("sendVideo", {"caption": caption[:1000], "supports_streaming": "true"}, {"video": video})
        if rv:
            detail = (f"🇮🇩 PENJELASAN VIDEO #{i + 1}: {story['title']}\n\n"
                      f"😂 Kenapa lucu:\n{rv.get('kenapa_lucu', '-')}\n\n"
                      f"⚠️ Risiko:\n{rv.get('risiko', '-')}\n\n"
                      f"💡 Saran juri:\n{rv.get('saran', '-')}\n\n"
                      f"📝 Terjemahan dialog:\n{rv.get('terjemahan', '-')}")
            telegram("sendMessage", {"text": detail[:4000]})
        print(f"[run] selesai: {video}")
    if done == 0:
        raise SystemExit("Tidak ada video yang berhasil dibuat hari ini")


if __name__ == "__main__":
    main()
