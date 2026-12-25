"""
Thumbnail & kartu akhir untuk video 3-4 menit.

Aturan: satu wajah besar, satu benda yang bercerita, maksimal 3-4 kata, dan tata letak yang berganti
(thumbnail lama selalu Max kiri + Dad kanan dengan pose sama, sehingga semua video terlihat seperti satu video).
Tokoh tetap diambil dari characters.py tanpa diubah.
"""
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

import backgrounds_wide as bgw
import characters
import props

W, H = 1920, 1080
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "LuckiestGuy-Regular.ttf")
LAYOUTS = ("face_left", "face_right", "tiny", "duel")
COLORS = {"blue": "#0b4f8a", "red": "#8a1c0b", "green": "#0a6b4b", "purple": "#4a1d8a", "orange": "#b3540a", "teal": "#0b6f7a"}
HEAD = {"max": 385, "dad": 225, "mom": 270, "leo": 395, "biscuit": 545, "brad": 240, "pickett": 250, "santa": 238}
BIG = {"max": 2.3, "leo": 2.3, "biscuit": 2.3, "dad": 2.05, "mom": 2.05, "brad": 2.05, "pickett": 2.05, "santa": 2.0}


def _font(s):
    return ImageFont.truetype(FONT, s)


def _bg(name, color, cx, cy):
    im = bgw.render(name).convert("RGB").filter(ImageFilter.GaussianBlur(9))
    im = Image.blend(im, Image.new("RGB", (W, H), color), 0.55).convert("RGBA")
    g = Image.radial_gradient("L").resize((2600, 2600)).point(lambda v: max(0, 150 - v))
    glow = Image.new("L", (W, H), 0)
    glow.paste(g, (cx - 1300, cy - 1300))
    im.paste(Image.new("RGBA", (W, H), "#fff6c8"), (0, 0), glow)
    return im


def _sticker(im, w=14):
    p = w * 2
    c = Image.new("RGBA", (im.width + p * 2, im.height + p * 2))
    c.alpha_composite(im, (p, p))
    a = c.split()[3].resize((c.width // 2, c.height // 2)).filter(ImageFilter.MaxFilter(w | 1)).filter(ImageFilter.GaussianBlur(1)).resize(c.size)
    o = Image.new("RGBA", c.size, "#ffffff")
    o.putalpha(a)
    o.alpha_composite(c)
    return o


def _put(b, im, cx, top, rot=0):
    if rot:
        im = im.rotate(rot, Image.BICUBIC, expand=True)
    lay = Image.new("RGBA", b.size)
    lay.paste(im, (int(cx - im.width / 2), int(top)))
    b.alpha_composite(lay)


def _face(b, key, expr, cx, head_y, scale, look, pose="idle", fx=""):
    """Tempelkan tokoh dengan kepala tepat di (cx, head_y)."""
    im = _sticker(characters.render(key, expr, 3 if expr in ("shocked", "angry", "sad") else 0, False, pose, look, scale, fx))
    _put(b, im, cx, head_y - HEAD[key] * scale - 28)


def _text(b, txt, cx, cy, maxw, rot=-3, size=200):
    words, lines, cur = txt.upper().split(), [], ""
    for w in words:
        if cur and len(cur) + len(w) > 10:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    lines = (lines + [cur])[:3]
    size = min(size, 440 // len(lines))                 # jangan menimpa benda di bawahnya
    while max(_font(size).getlength(x) for x in lines) > maxw:
        size -= 6
    for i, ln in enumerate(lines):
        lay = Image.new("RGBA", (W * 2, 600))
        ImageDraw.Draw(lay).text((W, 300), ln, font=_font(size), fill="#ffffff" if i == 0 and len(lines) > 1 else "#ffd23f",
                                 stroke_width=int(size * 0.11), stroke_fill="#111111", anchor="mm")
        lay = lay.crop(lay.getbbox())
        _put(b, lay, cx, cy + i * size * 0.98 - lay.height / 2, rot)
    return len(lines) * size


def thumbnail(ep, spec, path):
    s = {"layout": "face_left", "hero": "max", "hero_expr": "smug", "side": None, "side_expr": "shocked", "prop": None,
         "prop_text": None, "text": ep.get("thumbnail_text") or ep["title"], "color": "blue", "bg": ep["scenes"][0]["bg"], **{k: v for k, v in (spec or {}).items() if v}}
    lay = s["layout"] if s["layout"] in LAYOUTS else "face_left"
    left = lay != "face_right"
    fx = 560 if left else 1360
    ox = 1400 if left else 520
    b = _bg(s["bg"] if s["bg"] in bgw.BACKGROUNDS else "living_room", COLORS.get(s["color"], COLORS["blue"]), fx + (80 if left else -80), 480)
    look = 1 if left else -1
    tears = "tears" if s["hero_expr"] == "sad" else ""
    if lay == "duel" and s["side"]:
        _face(b, s["side"], s["side_expr"], 1420, 560, BIG[s["side"]] * 0.86, -1)
        _face(b, s["hero"], s["hero_expr"], 500, 560, BIG[s["hero"]] * 0.86, 1)
        if s["prop"]:
            _put(b, _sticker(props.render(s["prop"], s["prop_text"], 460)), 960, 560, 0)
        _text(b, s["text"], 960, 140, 1500, 0, 190)
    else:
        if s["prop"]:
            size = 520 if s["side"] else 700
            _put(b, _sticker(props.render(s["prop"], s["prop_text"], size)), ox + (230 if s["side"] and left else -230 if s["side"] else 0), H - size + (30 if s["side"] else -10), 6 if left else -6)
        if s["side"]:
            _face(b, s["side"], s["side_expr"], ox - (230 if left else -230), 700, 1.0, -look, "headgrab" if s["side_expr"] in ("shocked", "sad") else "idle")
        _face(b, s["hero"], s["hero_expr"], fx, 500, BIG[s["hero"]], look, fx=tears)
        _text(b, s["text"], ox, 135, 900, -3 if left else 3)
    b.convert("RGB").resize((1280, 720), Image.LANCZOS).save(path, quality=92)


def end_card(ep):
    """5 detik terakhir: pertanyaan untuk komentar. Sisi kanan sengaja kosong untuk elemen 'video berikutnya'."""
    b = _bg(ep["scenes"][-1]["bg"], COLORS["purple"], 520, 480)
    q = (ep.get("comment_question") or "WHO WAS RIGHT?").upper()
    _text(b, q, 520, 130, 860, -2, 130)
    for k, x in (("dad", 330), ("max", 690)):
        _face(b, k, "sad" if k == "dad" else "smug", x, 760, 1.0, 1)
    return b.convert("RGB")
