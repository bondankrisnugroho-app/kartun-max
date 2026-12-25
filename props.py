"""
Benda yang benar-benar TERLIHAT di layar (khusus video 3-4 menit).

Dulu lelucon hanya boleh lewat dialog karena tidak ada gambar benda. Sekarang benda bisa:
  - ditampilkan penuh layar sebentar (insert), - dipegang tokoh (hold), - ditaruh di ruangan (scene props).
Semua digambar sendiri, gaya garisnya sama dengan characters.py. Desain tokoh tidak disentuh.
"""
import io
from functools import lru_cache
from xml.sax.saxutils import escape

import cairosvg
from PIL import Image

O = "#1b1b1b"
S = f'stroke="{O}" stroke-width="8" stroke-linejoin="round" stroke-linecap="round"'


def _r(x, y, w, h, fill, rx=0, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" {S} {extra}/>'


def _c(x, y, r, fill):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" {S}/>'


def _p(d, fill="none", extra=""):
    return f'<path d="{d}" fill="{fill}" {S} {extra}/>'


def _t(txt, x, y, size, fill=O, w=None):
    """Teks pas di lebar w (otomatis mengecil)."""
    txt = str(txt or "")
    if w and len(txt) * size * 0.6 > w:
        size = w / (len(txt) * 0.6)
    return (f'<text x="{x}" y="{y + size * 0.36:.0f}" font-family="Luckiest Guy, DejaVu Sans, sans-serif" font-weight="bold" '
            f'font-size="{size:.0f}" fill="{fill}" text-anchor="middle">{escape(txt)}</text>')


def _bone(x, y, r):
    return (f'<g transform="translate({x} {y}) rotate({r})">' + _c(-88, -15, 18, "#fff8e7") + _c(-88, 15, 18, "#fff8e7") +
            _c(88, -15, 18, "#fff8e7") + _c(88, 15, 18, "#fff8e7") + _p("M-80 -12 H80 V12 H-80Z", "#fff8e7") +
            '<path d="M-90 -8 H90 V8 H-90Z" fill="#fff8e7"/></g>')


# nama -> (fungsi(teks) -> isi svg dalam kotak 600x600, apakah menerima teks)
def thermostat(t):
    return (_r(90, 90, 420, 420, "#f4f1ea", 60) + _c(300, 280, 150, "#2b3a42") +
            f'<circle cx="300" cy="280" r="118" fill="#ff8c42"/>' + _t(t or "74°", 300, 280, 104, "#ffffff", 220) +
            _r(200, 452, 70, 34, "#d8d3c6", 10) + _r(330, 452, 70, 34, "#d8d3c6", 10))


def clock(t):
    return _r(50, 170, 500, 260, "#3a3f58", 40) + _r(85, 205, 430, 190, "#10131f", 20) + _t(t or "2:00 AM", 300, 300, 110, "#ff5a5a", 400)


def sign(t):
    return _r(280, 300, 40, 280, "#8a5a33") + _r(40, 90, 520, 240, "#ffe066", 16) + _t(t or "KEEP OUT", 300, 210, 100, O, 470)


def note(t):
    return _p("M90 80 H510 V440 L430 520 H90Z", "#fff6a8") + _p("M430 520 V440 H510", "#e8d978") + _t(t or "SORRY", 300, 280, 90, "#c1272d", 370)


def report_card(t):
    lines = "".join(f'<line x1="150" y1="{y}" x2="400" y2="{y}" stroke="#9aa5b1" stroke-width="10"/>' for y in (330, 380, 430))
    return _r(110, 50, 380, 500, "#ffffff", 14) + _t("REPORT CARD", 300, 110, 46, "#33475b", 330) + lines + _t(t or "D-", 300, 220, 150, "#e63946", 300)


def price_tag(t):
    return _p("M40 300 L170 170 H560 V430 H170Z", "#e63946") + _c(165, 300, 24, "#ffffff") + _t(t or "$99", 375, 300, 130, "#ffffff", 320)


def phone(t):
    return _r(170, 30, 260, 540, "#22252e", 44) + _r(192, 90, 216, 410, "#8fd3ff", 10) + _t(t or "MOM", 300, 280, 74, O, 196) + _c(300, 535, 14, "#5b6070")


def tv(t):
    return _r(40, 110, 520, 330, "#22252e", 24) + _r(70, 140, 460, 270, "#8fd3ff", 10) + _t(t or "NO SIGNAL", 300, 275, 90, O, 420) + _p("M220 440 L190 520 M380 440 L410 520")


def box(t):
    return _p("M60 200 L300 130 L540 200 V500 H60Z", "#d8a25e") + _p("M60 200 H540", "none") + _p("M260 200 V280 H340 V200", "#f0d9a8") + _t(t or "DO NOT OPEN", 300, 390, 80, O, 430)


def trophy(t):
    return (_p("M190 90 H410 V230 C410 330 350 360 300 360 C250 360 190 330 190 230Z", "#ffd23f") + _p("M190 120 C90 110 100 250 200 250 M410 120 C510 110 500 250 400 250") +
            _r(275, 360, 50, 70, "#f0b429") + _r(180, 430, 240, 100, "#6b4226", 10) + _t(t or "#1 DAD", 300, 480, 56, "#ffe066", 215))


def cake(t):
    return (_r(120, 300, 360, 190, "#ff9ecb", 24) + _p("M120 340 q30 60 60 0 t60 0 t60 0 t60 0 t60 0 t60 0 V310 H120Z", "#fff6f0") + _r(280, 200, 36, 100, "#6ec1ff", 8) +
            _p("M298 195 C270 160 298 140 298 115 C330 150 322 170 298 195Z", "#ffb347") + _p("M80 500 H520") + _t(t or "", 300, 440, 60, O, 320))


def pizza(_):
    return _p("M300 540 L90 150 Q300 60 510 150Z", "#ffd166") + _p("M75 160 Q300 40 525 160 L505 205 Q300 105 95 205Z", "#c98544") + _c(260, 260, 36, "#d62828") + _c(370, 270, 34, "#d62828") + _c(305, 380, 32, "#d62828")


def pizza_box(t):
    return _p("M60 330 H540 V460 H60Z", "#e9d3ad") + _p("M60 330 L110 90 H490 L540 330Z", "#f5e4c3") + _t(t or "PIZZA", 300, 215, 100, "#d62828", 340)


def gift(_):
    return (_r(100, 250, 400, 290, "#7b2ff7", 8) + _r(75, 200, 450, 90, "#9b5cff", 10) + _r(265, 200, 70, 340, "#ffd23f") +
            _p("M300 200 C200 70 110 130 160 185 Q220 215 300 200 C400 70 490 130 440 185 Q380 215 300 200Z", "#ffd23f"))


def bones_plate(_):
    return f'<ellipse cx="300" cy="400" rx="270" ry="85" fill="#dfe7ee" {S}/><ellipse cx="300" cy="388" rx="185" ry="48" fill="#ffffff" {S}/>' + _bone(265, 340, -18) + _bone(345, 355, 14) + _bone(300, 285, 4)


def remote(_):
    b = "".join(_c(x, y, 17, c) for y, c in ((230, "#6ec1ff"), (290, "#ffffff"), (350, "#ffffff"), (410, "#ffffff")) for x in (255, 300, 345))
    return _r(200, 50, 200, 500, "#33384a", 46) + _c(300, 130, 30, "#e63946") + b


def flashlight(_):
    return _p("M40 170 L230 250 V350 L40 430Z", "#fff3b0") + _p("M230 230 L320 260 V340 L230 370Z", "#e63946") + _r(320, 262, 230, 76, "#33384a", 20) + _r(400, 246, 50, 20, "#ffd23f", 8)


def coffee(t):
    return _p("M130 200 H410 V460 C410 520 370 540 340 540 H200 C170 540 130 520 130 460Z", "#ffffff") + _p("M410 260 C520 250 520 430 410 420") + f'<ellipse cx="270" cy="202" rx="140" ry="30" fill="#6b4226" {S}/>' + _p("M220 150 q-25 -35 0 -70 M310 150 q-25 -35 0 -70") + _t(t or "", 270, 360, 60, "#c1272d", 230)


def key(_):
    return _c(170, 300, 105, "#ffd23f") + _c(170, 300, 45, "#ffffff") + _p("M275 275 H540 V325 H500 V385 H455 V325 H420 V370 H375 V325 H275Z", "#ffd23f")


def sock(_):
    return _p("M210 60 H390 V330 L510 430 C560 480 490 560 420 530 L230 420 C205 400 210 370 210 340Z", "#6ec1ff") + _p("M210 60 H390 V130 H210Z", "#ffffff") + _p("M420 530 C400 480 440 420 510 430", "#ffffff")


def broccoli(_):
    return _p("M255 330 L235 540 H365 L345 330Z", "#a7d676") + _c(200, 260, 85, "#3f9b46") + _c(400, 260, 85, "#3f9b46") + _c(300, 180, 105, "#4fb356") + _c(300, 310, 75, "#3f9b46")


def envelope(t):
    return _r(50, 150, 500, 330, "#fffaf0", 14) + _p("M50 160 L300 350 L550 160", "#f1e7d3") + _t(t or "", 300, 420, 60, "#c1272d", 420)


def money(_):
    one = lambda x, y, a: f'<g transform="translate({x} {y}) rotate({a})">' + _r(-190, -85, 380, 170, "#8fce86", 10) + _c(0, 0, 52, "#d9f2d3") + _t("$", 0, 0, 80, "#2d6a31") + "</g>"
    return one(290, 250, -10) + one(310, 360, 6)


def alarm(_):
    return _c(300, 320, 190, "#e63946") + _c(300, 320, 145, "#ffffff") + _p("M300 320 V220 M300 320 L365 355") + _c(165, 130, 60, "#ffd23f") + _c(435, 130, 60, "#ffd23f") + _p("M180 480 L140 550 M420 480 L460 550")


PROPS = {f.__name__: f for f in (thermostat, clock, sign, note, report_card, price_tag, phone, tv, box, trophy, cake, pizza, pizza_box,
                                gift, bones_plate, remote, flashlight, coffee, key, sock, broccoli, envelope, money, alarm)}
WITH_TEXT = {"thermostat", "clock", "sign", "note", "report_card", "price_tag", "phone", "tv", "box", "trophy", "cake", "pizza_box",
             "coffee", "envelope"}


@lru_cache(maxsize=128)
def render(name, text=None, size=600):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 600 600">'
           f'{PROPS[name](text)}</svg>')
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode()))).convert("RGBA")


if __name__ == "__main__":                       # lembar benda untuk dicek
    n = 8
    sheet = Image.new("RGB", (n * 240, -(-len(PROPS) // n) * 240), "#8fb7c9")
    for i, k in enumerate(PROPS):
        im = render(k, None, 230)
        sheet.paste(im, ((i % n) * 240 + 5, (i // n) * 240 + 5), im)
    sheet.save("props_sheet.png")
