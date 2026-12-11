"""
Hiasan musim Natal & salju (dipakai backgrounds.py dan backgrounds_wide.py) + salju turun animasi.
Semua digambar kode dengan gaya garis tebal yang sama dengan latar lain.
"""
import math
import random

from PIL import ImageDraw

O = "#1b1b1b"
BULBS = ["#ff4757", "#ffd23f", "#2ed573", "#1e90ff", "#ff9ff3"]


def _c(cx, cy, r, fill, sw=5):
    return f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r:.0f}" fill="{fill}" stroke="{O}" stroke-width="{sw}"/>'


def _p(d, fill, sw=6):
    return f'<path d="{d}" fill="{fill}" stroke="{O}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"/>'


def _r(x, y, w, h, fill, sw=6, rx=0):
    return f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" rx="{rx}" fill="{fill}" stroke="{O}" stroke-width="{sw}"/>'


def light_string(x0, x1, y, sag=40, n=None, r=11):
    """Untaian lampu warna-warni yang melengkung."""
    n = n or max(4, int((x1 - x0) / 70))
    s = [f'<path d="M {x0},{y} Q {(x0+x1)/2},{y+sag*2} {x1},{y}" fill="none" stroke="#2d5a27" stroke-width="6"/>']
    for i in range(1, n):
        t = i / n
        x = x0 + (x1 - x0) * t
        yy = (1 - t) ** 2 * y + 2 * (1 - t) * t * (y + sag * 2) + t ** 2 * y
        s.append(f'<ellipse cx="{x:.0f}" cy="{yy + r:.0f}" rx="{r * 0.75:.0f}" ry="{r:.0f}" fill="{BULBS[i % len(BULBS)]}" stroke="{O}" stroke-width="4"/>')
    return "".join(s)


def garland(x0, x1, y, swags=4):
    """Garland daun cemara + lampu sepanjang dinding atas."""
    s = []
    w = (x1 - x0) / swags
    for k in range(swags):
        a, b = x0 + k * w, x0 + (k + 1) * w
        s.append(f'<path d="M {a:.0f},{y} Q {(a+b)/2:.0f},{y+70} {b:.0f},{y}" fill="none" stroke="{O}" stroke-width="30" stroke-linecap="round"/>')
        s.append(f'<path d="M {a:.0f},{y} Q {(a+b)/2:.0f},{y+70} {b:.0f},{y}" fill="none" stroke="#2f8a3a" stroke-width="20" stroke-linecap="round"/>')
        s.append(light_string(a + 10, b - 10, y + 4, 30, 4, 9))
        s.append(_bow(a, y - 6, 0.7))
    s.append(_bow(x1, y - 6, 0.7))
    return "".join(s)


def _bow(x, y, s=1.0):
    return (_p(f"M {x},{y} L {x-34*s},{y-20*s} L {x-34*s},{y+20*s} Z", "#e63946", 4) +
            _p(f"M {x},{y} L {x+34*s},{y-20*s} L {x+34*s},{y+20*s} Z", "#e63946", 4) + _c(x, y, 9 * s, "#c1121f", 4))


def tree(x, base, s=1.0):
    """Pohon Natal: cemara 3 tingkat, bintang, bola hias, lampu."""
    out = [_r(x - 28 * s, base - 90 * s, 56 * s, 90 * s, "#7a4a24", 6)]
    tiers = [(base - 70 * s, 260 * s, 230 * s), (base - 250 * s, 210 * s, 210 * s), (base - 410 * s, 150 * s, 190 * s)]
    for i, (yb, half, hgt) in enumerate(tiers):
        out.append(_p(f"M {x - half},{yb} Q {x},{yb + 30 * s} {x + half},{yb} L {x},{yb - hgt} Z", "#2f8a3a", 7))
    rng = random.Random(int(x))
    for i, (yb, half, hgt) in enumerate(tiers):          # bola hias + lampu kecil
        for k in range(6 - i):
            t = rng.uniform(0.15, 0.85)
            yy = yb - hgt * rng.uniform(0.12, 0.55)
            w = half * (1 - (yb - yy) / hgt)
            xx = x - w + 2 * w * t
            out.append(_c(xx, yy, (16 if k % 2 else 12) * s, BULBS[(k + i) % len(BULBS)], 4))
    top = base - 600 * s
    pts = " ".join(f"{x + (44 if j % 2 == 0 else 18) * s * math.sin(j * math.pi / 5):.0f},"
                   f"{top - (44 if j % 2 == 0 else 18) * s * math.cos(j * math.pi / 5):.0f}" for j in range(10))
    out.append(f'<polygon points="{pts}" fill="#ffd23f" stroke="{O}" stroke-width="5" stroke-linejoin="round"/>')
    return "".join(out)


def presents(x, base, s=1.0):
    out = []
    for dx, w, h, col, rib in ((-150, 120, 95, "#e63946", "#ffd23f"), (-20, 100, 130, "#1e90ff", "#ffffff"),
                               (100, 130, 80, "#2ed573", "#e63946")):
        xx, ww, hh = x + dx * s, w * s, h * s
        out.append(_r(xx, base - hh, ww, hh, col, 5, 6))
        out.append(f'<rect x="{xx + ww/2 - 8*s:.0f}" y="{base - hh:.0f}" width="{16*s:.0f}" height="{hh:.0f}" fill="{rib}" stroke="{O}" stroke-width="3"/>')
        out.append(_bow(xx + ww / 2, base - hh - 6 * s, 0.6 * s))
    return "".join(out)


def stocking(x, y, col="#e63946", s=1.0):
    return (_p(f"M {x},{y} L {x+60*s},{y} L {x+60*s},{y+110*s} Q {x+60*s},{y+150*s} {x+20*s},{y+150*s} "
               f"L {x-30*s},{y+150*s} Q {x-50*s},{y+120*s} {x-10*s},{y+105*s} L {x},{y+100*s} Z", col, 5) +
            _r(x - 6 * s, y - 14 * s, 72 * s, 30 * s, "#ffffff", 5, 10))


def wreath(x, y, s=1.0):
    out = [f'<circle cx="{x}" cy="{y}" r="{60*s:.0f}" fill="none" stroke="{O}" stroke-width="{38*s:.0f}"/>',
           f'<circle cx="{x}" cy="{y}" r="{60*s:.0f}" fill="none" stroke="#2f8a3a" stroke-width="{26*s:.0f}"/>']
    for k in range(8):
        a = k * math.pi / 4
        out.append(_c(x + 60 * s * math.cos(a), y + 60 * s * math.sin(a), 8 * s, "#e63946", 3))
    out.append(_bow(x, y + 62 * s, 0.8 * s))
    return "".join(out)


def snowy_window(x, y, w, h):
    """Jendela dengan pemandangan bersalju (menutup isi jendela lama)."""
    out = [_r(x, y, w, h, "#cfe3f2", 8, 10),
           f'<path d="M {x+4},{y+h*0.72:.0f} Q {x+w*0.3:.0f},{y+h*0.6:.0f} {x+w*0.6:.0f},{y+h*0.7:.0f} Q {x+w*0.85:.0f},{y+h*0.62:.0f} {x+w-4},{y+h*0.68:.0f} '
           f'L {x+w-4},{y+h-4} L {x+4},{y+h-4} Z" fill="#ffffff"/>']
    rng = random.Random(x + y)
    for _ in range(int(w * h / 3500)):
        out.append(f'<circle cx="{rng.uniform(x+10, x+w-10):.0f}" cy="{rng.uniform(y+10, y+h*0.7):.0f}" r="{rng.choice((4, 5, 7))}" fill="#ffffff"/>')
    out.append(f'<line x1="{x+w/2:.0f}" y1="{y}" x2="{x+w/2:.0f}" y2="{y+h}" stroke="{O}" stroke-width="8"/>')
    out.append(f'<line x1="{x}" y1="{y+h/2:.0f}" x2="{x+w}" y2="{y+h/2:.0f}" stroke="{O}" stroke-width="8"/>')
    out.append(_r(x - 10, y + h - 6, w + 20, 26, "#ffffff", 6, 10))        # salju di bingkai
    return "".join(out)


def cookies(x, y, s=1.0):
    """Piring kue jahe + segelas susu (untuk Santa)."""
    out = [f'<ellipse cx="{x}" cy="{y}" rx="{95*s:.0f}" ry="{22*s:.0f}" fill="#ffffff" stroke="{O}" stroke-width="5"/>']
    for dx in (-45, 0, 45):
        out.append(_c(x + dx * s, y - 14 * s, 26 * s, "#c68642", 4))
        out.append(f'<circle cx="{x + dx*s - 7*s:.0f}" cy="{y - 18*s:.0f}" r="{4*s:.0f}" fill="{O}"/>'
                   f'<circle cx="{x + dx*s + 8*s:.0f}" cy="{y - 10*s:.0f}" r="{4*s:.0f}" fill="{O}"/>')
    out.append(_r(x + 120 * s, y - 95 * s, 55 * s, 95 * s, "#ffffff", 5, 6))
    return "".join(out)


def snowman(x, base, s=1.0):
    out = [_c(x, base - 85 * s, 90 * s, "#ffffff", 7), _c(x, base - 235 * s, 68 * s, "#ffffff", 7),
           _c(x, base - 350 * s, 52 * s, "#ffffff", 7)]
    out.append(_r(x - 50 * s, base - 412 * s, 100 * s, 14 * s, "#222222", 5))                 # topi
    out.append(_r(x - 32 * s, base - 480 * s, 64 * s, 70 * s, "#222222", 5))
    out.append(f'<circle cx="{x-18*s:.0f}" cy="{base-362*s:.0f}" r="{7*s:.0f}" fill="{O}"/><circle cx="{x+18*s:.0f}" cy="{base-362*s:.0f}" r="{7*s:.0f}" fill="{O}"/>')
    out.append(_p(f"M {x},{base-345*s} L {x+60*s},{base-335*s} L {x},{base-328*s} Z", "#ff8c2a", 4))  # hidung wortel
    out.append(_p(f"M {x-60*s},{base-300*s} Q {x},{base-270*s} {x+60*s},{base-300*s} L {x+60*s},{base-280*s} "
                  f"Q {x},{base-250*s} {x-60*s},{base-280*s} Z", "#e63946", 5))              # syal
    out.append(_p(f"M {x+30*s},{base-285*s} L {x+45*s},{base-200*s} L {x+15*s},{base-200*s} Z", "#e63946", 5))
    for k in range(3):
        out.append(f'<circle cx="{x}" cy="{base-(200+30*k)*s:.0f}" r="{7*s:.0f}" fill="{O}"/>')
    out.append(f'<path d="M {x-60*s},{base-240*s} L {x-150*s},{base-300*s} M {x+60*s},{base-240*s} L {x+150*s},{base-290*s}" '
               f'stroke="#7a4a24" stroke-width="{10*s:.0f}" stroke-linecap="round"/>')
    return "".join(out)


def snowy_pine(x, base, s=1.0):
    out = [_r(x - 20 * s, base - 70 * s, 40 * s, 70 * s, "#7a4a24", 6)]
    for yb, half, hgt in ((base - 60 * s, 170 * s, 170 * s), (base - 180 * s, 135 * s, 160 * s), (base - 290 * s, 95 * s, 150 * s)):
        out.append(_p(f"M {x-half},{yb} L {x},{yb-hgt} L {x+half},{yb} Z", "#1f6b3a", 7))
        out.append(_p(f"M {x-half*0.45},{yb-hgt*0.55} L {x},{yb-hgt} L {x+half*0.45},{yb-hgt*0.55} "
                      f"Q {x+half*0.2},{yb-hgt*0.45} {x},{yb-hgt*0.55} Q {x-half*0.2},{yb-hgt*0.45} {x-half*0.45},{yb-hgt*0.55} Z", "#ffffff", 5))
    return "".join(out)


def snow_ground(y, w, h):
    out = [f'<path d="M 0,{y} Q {w*0.25:.0f},{y-30} {w*0.5:.0f},{y} Q {w*0.75:.0f},{y+25} {w},{y-10} L {w},{h} L 0,{h} Z" '
           f'fill="#ffffff" stroke="{O}" stroke-width="8"/>']
    rng = random.Random(w)
    for _ in range(18):
        xx, yy = rng.uniform(0, w), rng.uniform(y + 60, h - 20)
        out.append(f'<path d="M {xx-30:.0f},{yy:.0f} Q {xx:.0f},{yy-14:.0f} {xx+30:.0f},{yy:.0f}" fill="none" stroke="#c9dcec" stroke-width="5"/>')
    return "".join(out)


def winter_sky(w, h):
    return ('<defs><linearGradient id="wsky" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="#7f9fc4"/><stop offset="1" stop-color="#dfe9f3"/></linearGradient></defs>'
            f'<rect width="{w}" height="{h}" fill="url(#wsky)"/>')


def house_with_lights(x, y, w, h, wall="#f2c879", roof="#b5523b"):
    out = [_r(x, y, w, h, wall, 8), _p(f"M {x-30},{y+20} L {x+w/2},{y-h*0.45} L {x+w+30},{y+20} Z", roof, 8)]
    out.append(_p(f"M {x-30},{y+20} L {x+w/2},{y-h*0.45} L {x+w+30},{y+20} L {x+w+10},{y+20} L {x+w/2},{y-h*0.45+22} L {x-10},{y+20} Z", "#ffffff", 5))
    out.append(light_string(x - 20, x + w + 20, y + 26, 18, int(w / 55), 10))
    out.append(_r(x + w * 0.42, y + h * 0.45, w * 0.18, h * 0.55, "#8d5a3b", 7, 6))
    out.append(wreath(x + w * 0.51, y + h * 0.62, 0.45))
    for wx in (x + w * 0.1, x + w * 0.7):
        out.append(_r(wx, y + h * 0.3, w * 0.2, h * 0.25, "#ffe9a8", 7))
    return "".join(out)


# ------------------------------------------------------------- salju turun
SNOWING = {"snowy_yard"}           # latar yang diberi salju turun animasi


def snow(frame, t, density=1.0):
    """Gambar salju turun di atas frame (PIL RGBA). Posisi pasti (sama di setiap render)."""
    w, h = frame.size
    d = ImageDraw.Draw(frame)
    rng = random.Random(11)
    for i in range(int(110 * density * (w * h) / (1080 * 1920))):
        x0, y0 = rng.uniform(0, w), rng.uniform(0, h)
        sp = rng.uniform(60, 160)
        r = rng.choice((4, 5, 6, 8))
        y = (y0 + sp * t) % (h + 20) - 10
        x = (x0 + 25 * math.sin(t * rng.uniform(0.6, 1.4) + i)) % w
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 235))
    return frame
