"""Latar HORIZONTAL (1920 x 1080) untuk episode panjang. Digambar kode -> selalu sama."""
from functools import lru_cache
import io

import cairosvg
from PIL import Image

import xmas

W, H = 1920, 1080
FLOOR = 760          # garis lantai/tanah
O = "#1b1b1b"


def r(x, y, w, h, fill, sw=6, rx=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{O}" stroke-width="{sw}"/>'


def c(cx, cy, rad, fill, sw=6):
    return f'<circle cx="{cx}" cy="{cy}" r="{rad}" fill="{fill}" stroke="{O}" stroke-width="{sw}"/>'


def p(d, fill, sw=6):
    return f'<path d="{d}" fill="{fill}" stroke="{O}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"/>'


def floor_line(y=FLOOR):
    return f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="{O}" stroke-width="8"/>'


def sky(top="#5cc8ff", bottom="#bfeaff"):
    return ('<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient></defs>'
            f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')


def cloud(cx, cy, s=1.0):
    return p(f"M {cx-110*s},{cy+40*s} Q {cx-120*s},{cy-20*s} {cx-50*s},{cy-20*s} Q {cx-30*s},{cy-80*s} {cx+30*s},{cy-50*s} "
             f"Q {cx+110*s},{cy-60*s} {cx+110*s},{cy+40*s} Z", "#ffffff")


def grass(y=FLOOR):
    s = [f'<rect x="0" y="{y}" width="{W}" height="{H-y}" fill="#69c35a"/>', floor_line(y)]
    for i in range(45):
        x, yy = (i * 167) % W, y + 40 + (i * 89) % (H - y - 60)
        s.append(f'<path d="M {x},{yy} l 10,-26 l 10,26 l 10,-20 l 8,20" fill="none" stroke="#4fa544" stroke-width="5"/>')
    return "".join(s)


def tree(x, base=FLOOR, s=1.0):
    return (r(x - 35 * s, base - 380 * s, 70 * s, 380 * s, "#7a4a24", 7) +
            c(x, base - 440 * s, 150 * s, "#3f9e4d", 7) + c(x - 110 * s, base - 360 * s, 105 * s, "#3f9e4d", 7) +
            c(x + 110 * s, base - 360 * s, 105 * s, "#3f9e4d", 7))


# ------------------------------------------------------------------ RUMAH
def kitchen():
    s = [f'<rect width="{W}" height="{H}" fill="#f6e3b4"/>', f'<rect width="{W}" height="90" fill="#e9cf96"/>']
    s.append(r(140, 170, 380, 280, "#9fd8ff", 8, 10) + c(450, 240, 38, "#ffe066"))
    s.append(f'<line x1="330" y1="170" x2="330" y2="450" stroke="{O}" stroke-width="8"/><line x1="140" y1="310" x2="520" y2="310" stroke="{O}" stroke-width="8"/>')
    s.append(p("M 120,160 Q 210,240 200,470 L 120,470 Z", "#e85d75") + p("M 540,160 Q 450,240 460,470 L 540,470 Z", "#e85d75"))
    s.append(c(900, 230, 62, "#ffffff", 8) + f'<path d="M 900,230 L 900,186 M 900,230 L 932,248" stroke="{O}" stroke-width="7" stroke-linecap="round"/>')
    s.append(r(620, 380, 760, 100, "#c8553d") + r(620, 480, 760, 36, "#e7e7e7") + r(620, 516, 760, 244, "#d9774f"))
    for x in (650, 900, 1150):
        s.append(r(x, 540, 200, 200, "#c8553d", 5, 8) + c(x + 170, 640, 9, "#ffd23f", 4))
    s.append(r(940, 330, 130, 80, "#9aa5b1", 6, 10))
    s.append(r(1500, 200, 300, 560, "#dfe9f0", 8, 22) + f'<line x1="1500" y1="420" x2="1800" y2="420" stroke="{O}" stroke-width="7"/>')
    s.append(r(1530, 300, 22, 90, "#9aa5b1", 5, 8) + r(1530, 450, 22, 130, "#9aa5b1", 5, 8) + r(1620, 250, 90, 100, "#fff59d", 4))
    s.append(f'<rect x="0" y="{FLOOR}" width="{W}" height="{H-FLOOR}" fill="#ffffff"/>')
    for row in range(4):
        for col in range(17):
            if (row + col) % 2:
                s.append(f'<rect x="{col*120}" y="{FLOOR+row*90}" width="120" height="90" fill="#e3e3e3"/>')
    s.append(floor_line())
    return "".join(s)


def living_room():
    s = [f'<rect width="{W}" height="{H}" fill="#b9d7c9"/>']
    for x in range(0, W, 90):
        s.append(f'<rect x="{x}" y="0" width="40" height="{FLOOR}" fill="#aacbbc"/>')
    s.append(r(760, 120, 420, 250, "#fff4d6", 10, 4) + p("M 780,350 L 900,210 L 990,300 L 1050,250 L 1160,350 Z", "#4caf7a", 5))
    s.append(f'<line x1="200" y1="330" x2="200" y2="760" stroke="{O}" stroke-width="12"/>' + p("M 130,330 L 270,330 L 240,220 L 160,220 Z", "#ffe066", 7))
    s.append(r(560, 470, 800, 240, "#e07a3f", 8, 40) + r(600, 420, 360, 140, "#f08d52", 7, 30) + r(990, 420, 330, 140, "#f08d52", 7, 30))
    s.append(r(520, 520, 110, 220, "#d0692f", 8, 40) + r(1290, 520, 110, 220, "#d0692f", 8, 40))
    # kursi malas Dad (recliner) + TV
    s.append(r(1500, 470, 260, 250, "#6b4226", 8, 40) + r(1530, 400, 200, 160, "#7e522f", 7, 30))
    s.append(r(1580, 650, 180, 90, "#5b3a1e", 6, 10))
    s.append(f'<rect x="0" y="{FLOOR}" width="{W}" height="{H-FLOOR}" fill="#b07b45"/>')
    for y in range(FLOOR + 50, H, 70):
        s.append(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="#946234" stroke-width="5"/>')
    s.append(floor_line() + f'<ellipse cx="960" cy="930" rx="760" ry="120" fill="#c94f6d" stroke="{O}" stroke-width="7"/>')
    return "".join(s)


def backyard():
    s = [sky(), c(1700, 160, 80, "#ffe066"), cloud(420, 200), cloud(1150, 260, 0.9)]
    for x in range(380, W + 60, 95):
        s.append(p(f"M {x},{FLOOR} L {x},460 L {x+40},420 L {x+80},460 L {x+80},{FLOOR} Z", "#fff6e0"))
    s.append(r(370, 510, W, 30, "#fff6e0") + r(370, 670, W, 30, "#fff6e0"))
    s.append(tree(180))
    s.append(p("M 1300,520 L 1520,520 Q 1515,640 1410,650 Q 1305,640 1300,520 Z", "#333333", 7))
    s.append(f'<path d="M 1340,650 L 1310,{FLOOR} M 1480,650 L 1510,{FLOOR}" stroke="{O}" stroke-width="10"/>')
    s.append(grass())
    return "".join(s)


def bedroom():
    s = [f'<rect width="{W}" height="{H}" fill="#9fc3e8"/>']
    for i in range(30):
        s.append(f'<circle cx="{(i*173)%W}" cy="{60+(i*97)%640}" r="7" fill="#e8f2ff"/>')
    s.append(r(140, 150, 240, 320, "#273c75", 8, 6) + p("M 260,200 Q 305,270 296,370 L 224,370 Q 215,270 260,200 Z", "#e8e8e8") + c(260, 285, 20, "#5cc8ff", 5))
    s.append(r(560, 300, 420, 24, "#8d5a3b") + r(590, 220, 80, 80, "#ff6b6b", 5, 8) + c(740, 260, 38, "#ffd23f", 5))
    s.append(f'<path d="M 830,300 L 830,220 L 890,220" fill="none" stroke="{O}" stroke-width="8"/>' + c(900, 220, 16, "#69c35a", 5))
    s.append(r(1260, 470, 600, 230, "#2f5fb3", 8, 20) + r(1260, 430, 170, 90, "#ffffff", 7, 30) + r(1230, 330, 40, 420, "#8d5a3b", 7, 8))
    s.append(p("M 1430,470 Q 1640,430 1860,470 L 1860,650 L 1430,650 Z", "#e63946", 7))
    s.append(f'<rect x="0" y="{FLOOR}" width="{W}" height="{H-FLOOR}" fill="#d9b48a"/>' + floor_line())
    s.append(c(160, 1000, 45, "#ff6b6b") + r(1700, 960, 100, 80, "#ffd23f", 6, 8))
    return "".join(s)


# ------------------------------------------------------------- LUAR RUMAH
def classroom():
    s = [f'<rect width="{W}" height="{H}" fill="#f3e6c4"/>']
    s.append(r(300, 110, 1100, 420, "#2f5d43", 14, 6))
    s.append('<text x="360" y="230" font-family="Comic Sans MS, sans-serif" font-size="64" fill="#f5f5f5">2 + 2 = 4</text>')
    s.append('<text x="360" y="330" font-family="Comic Sans MS, sans-serif" font-size="52" fill="#f5f5f5">Homework: page 42</text>')
    s.append(r(300, 530, 1100, 24, "#8d5a3b", 6))
    s.append(c(1640, 200, 70, "#ffffff", 8) + f'<path d="M 1640,200 L 1640,150 M 1640,200 L 1675,220" stroke="{O}" stroke-width="7" stroke-linecap="round"/>')
    s.append(r(1530, 330, 240, 300, "#9fd8ff", 8, 8) + f'<line x1="1650" y1="330" x2="1650" y2="630" stroke="{O}" stroke-width="7"/>')
    s.append(f'<rect x="0" y="{FLOOR}" width="{W}" height="{H-FLOOR}" fill="#c9a77c"/>' + floor_line())
    for x in (120, 760, 1400):                                       # meja siswa
        s.append(r(x, 700, 360, 40, "#d9a066", 6, 6) + r(x + 20, 740, 24, 120, "#8d5a3b", 5) + r(x + 316, 740, 24, 120, "#8d5a3b", 5))
    s.append(f'<path d="M 140,720 L 140,690 M 180,720 Q 200,680 220,720" stroke="#e63946" stroke-width="10" fill="none"/>')
    return "".join(s)


def front_yard():
    """Halaman depan: rumah keluarga Max (kiri) dan rumah Brad yang sempurna (kanan)."""
    s = [sky(), cloud(900, 150, 0.8)]
    s.append(r(-20, 260, 760, 500, "#f2c879", 8) + p("M -40,280 L 360,80 L 760,280 Z", "#b5523b", 8))
    s.append(r(300, 520, 140, 240, "#8d5a3b", 7, 6) + r(90, 380, 150, 120, "#9fd8ff", 7) + r(500, 380, 150, 120, "#9fd8ff", 7))
    s.append(r(1180, 240, 760, 520, "#ffffff", 8) + p("M 1160,260 L 1560,60 L 1960,260 Z", "#2f5fb3", 8))
    s.append(r(1480, 500, 150, 260, "#e63946", 7, 6) + r(1260, 360, 160, 120, "#bfeaff", 7) + r(1700, 360, 160, 120, "#bfeaff", 7))
    for x in range(1180, W, 60):                                     # pagar putih Brad
        s.append(p(f"M {x},{FLOOR} L {x},640 L {x+20},615 L {x+40},640 L {x+40},{FLOOR} Z", "#ffffff", 5))
    s.append(f'<rect x="0" y="{FLOOR}" width="{W}" height="{H-FLOOR}" fill="#69c35a"/>')
    s.append(f'<rect x="1100" y="{FLOOR}" width="{W-1100}" height="{H-FLOOR}" fill="#3fbf4f"/>')  # rumput Brad lebih hijau
    s.append(floor_line() + f'<line x1="1100" y1="{FLOOR}" x2="1100" y2="{H}" stroke="{O}" stroke-width="6" stroke-dasharray="20 14"/>')
    for i in range(14):                                              # rumput liar di sisi Max
        x, y = 60 + (i * 137) % 980, FLOOR + 50 + (i * 71) % 230
        s.append(f'<path d="M {x},{y} l 8,-34 l 10,34 l 12,-28 l 8,28" fill="none" stroke="#3f8f37" stroke-width="6"/>')
    return "".join(s)


def supermarket():
    s = [f'<rect width="{W}" height="{H}" fill="#eef4f7"/>', f'<rect width="{W}" height="110" fill="#e63946"/>']
    s.append('<text x="960" y="78" text-anchor="middle" font-family="Arial Black, sans-serif" font-size="60" fill="#ffffff">SUPER SAVE MART</text>')
    colors = ["#ff6b6b", "#ffd23f", "#69c35a", "#5cc8ff", "#ff9f43", "#c8a2ff"]
    for sx in (60, 700, 1340):                                       # rak
        s.append(r(sx, 180, 520, 560, "#cfd8dc", 7, 6))
        for row in range(4):
            y = 200 + row * 135
            s.append(r(sx + 10, y + 105, 500, 16, "#90a4ae", 4))
            for k in range(7):
                col = colors[(k + row + sx // 100) % len(colors)]
                s.append(r(sx + 25 + k * 70, y + 30, 52, 75, col, 4, 6))
    s.append(f'<rect x="0" y="{FLOOR}" width="{W}" height="{H-FLOOR}" fill="#dfe6e9"/>' + floor_line())
    s.append(r(1650, 120, 200, 56, "#ffd23f", 5, 8) + '<text x="1750" y="160" text-anchor="middle" font-family="Arial Black" font-size="34">SALE!</text>')
    return "".join(s)


def park():
    s = [sky("#7fd3ff", "#d8f3ff"), c(300, 170, 75, "#ffe066"), cloud(900, 180), cloud(1500, 240, 0.8)]
    s.append(p(f"M 0,{FLOOR} Q 480,560 960,{FLOOR} Q 1440,560 1920,{FLOOR} Z", "#58b04b"))
    s.append(tree(1700, s=0.9) + tree(220, s=0.8))
    s.append(r(760, 640, 420, 26, "#a86b32", 6) + r(760, 600, 420, 26, "#a86b32", 6))   # bangku taman
    s.append(r(790, 666, 22, 94, "#5b3a1e", 5) + r(1128, 666, 22, 94, "#5b3a1e", 5))
    s.append(r(1350, 540, 40, 220, "#5b3a1e", 5) + c(1370, 520, 34, "#fff59d", 6))       # lampu taman
    s.append(grass())
    s.append(f'<ellipse cx="960" cy="930" rx="520" ry="60" fill="#d9c08a" stroke="{O}" stroke-width="5"/>')  # jalan setapak
    return "".join(s)


# ------------------------------------------------------- MUSIM NATAL
def xmas_living_room():
    s = [living_room()]
    s.append(xmas.garland(0, W, 70, 6))
    for i, x in enumerate((590, 670, 1230, 1310)):
        s.append(xmas.stocking(x, 230, ["#e63946", "#2ed573", "#1e90ff", "#e63946"][i], 0.65))
    s.append(xmas.tree(210, FLOOR + 2, 0.95))
    s.append(xmas.presents(210, FLOOR + 40, 0.85))
    return "".join(s)


def xmas_kitchen():
    s = [kitchen()]
    s.append(xmas.snowy_window(140, 170, 380, 280))
    s.append(xmas.garland(0, W, 95, 5))
    s.append(xmas.cookies(760, 470, 0.85))
    s.append(xmas.wreath(900, 230, 0.75))
    return "".join(s)


def snowy_yard():
    s = [xmas.winter_sky(W, H)]
    s.append(xmas.house_with_lights(-20, 300, 760, 460))
    s.append(xmas.house_with_lights(1180, 280, 760, 480, "#ffffff", "#2f5fb3"))   # rumah Brad (lebih banyak lampu)
    s.append(xmas.light_string(1150, 1920, 250, 25, 14, 10))
    s.append(xmas.snowy_pine(950, FLOOR + 10, 0.9))
    s.append(xmas.snow_ground(FLOOR, W, H))
    s.append(xmas.snowman(1660, FLOOR + 230, 0.6))
    return "".join(s)


BACKGROUNDS = {"kitchen": kitchen, "living_room": living_room, "backyard": backyard, "bedroom": bedroom,
               "classroom": classroom, "front_yard": front_yard, "supermarket": supermarket, "park": park,
               "xmas_living_room": xmas_living_room, "xmas_kitchen": xmas_kitchen, "snowy_yard": snowy_yard}
XMAS_SWAP = {"living_room": "xmas_living_room", "kitchen": "xmas_kitchen", "backyard": "snowy_yard",
             "front_yard": "snowy_yard", "park": "snowy_yard"}


@lru_cache(maxsize=16)
def render(name):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">{BACKGROUNDS[name]()}</svg>'
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode()))).convert("RGBA")


if __name__ == "__main__":
    sheet = Image.new("RGB", (W * 2, H * ((len(BACKGROUNDS) + 1) // 2)), "white")
    for i, n in enumerate(BACKGROUNDS):
        sheet.paste(render(n).convert("RGB"), ((i % 2) * W, (i // 2) * H))
    sheet.resize((W, H * ((len(BACKGROUNDS) + 1) // 2) // 2)).save("backgrounds_wide_sheet.png")
    print("ok")
