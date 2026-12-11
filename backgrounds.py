"""Latar tetap (1080 x 1920, vertikal). Sama seperti karakter: digambar kode, tidak pernah berubah."""
from functools import lru_cache
import io

import cairosvg
from PIL import Image

import xmas

W, H = 1080, 1920
O = "#1b1b1b"


def _r(x, y, w, h, fill, sw=6, rx=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{O}" stroke-width="{sw}"/>'


def _floor_checker(y0, c1, c2):
    s = [f'<rect x="0" y="{y0}" width="{W}" height="{H-y0}" fill="{c1}"/>']
    size = 120
    for row in range(0, (H - y0) // size + 1):
        for col in range(0, W // size + 1):
            if (row + col) % 2:
                s.append(f'<rect x="{col*size}" y="{y0+row*size}" width="{size}" height="{size}" fill="{c2}"/>')
    s.append(f'<line x1="0" y1="{y0}" x2="{W}" y2="{y0}" stroke="{O}" stroke-width="8"/>')
    return "".join(s)


def kitchen():
    s = [f'<rect width="{W}" height="{H}" fill="#f6e3b4"/>']
    s.append(f'<rect x="0" y="0" width="{W}" height="120" fill="#e9cf96"/>')
    # jendela
    s.append(_r(90, 260, 360, 300, "#9fd8ff", 8, 10))
    s.append(f'<circle cx="370" cy="340" r="40" fill="#ffe066"/>')
    s.append(f'<line x1="270" y1="260" x2="270" y2="560" stroke="{O}" stroke-width="8"/>')
    s.append(f'<line x1="90" y1="410" x2="450" y2="410" stroke="{O}" stroke-width="8"/>')
    s.append(f'<path d="M 70,250 Q 160,330 150,580 L 70,580 Z" fill="#e85d75" stroke="{O}" stroke-width="6"/>')
    s.append(f'<path d="M 470,250 Q 380,330 390,580 L 470,580 Z" fill="#e85d75" stroke="{O}" stroke-width="6"/>')
    # jam dinding
    s.append(f'<circle cx="640" cy="320" r="70" fill="#ffffff" stroke="{O}" stroke-width="8"/>')
    s.append(f'<path d="M 640,320 L 640,270 M 640,320 L 675,340" stroke="{O}" stroke-width="7" stroke-linecap="round"/>')
    # lemari atas & meja dapur
    s.append(_r(0, 680, 760, 120, "#c8553d", 6))
    s.append(_r(0, 800, 760, 40, "#e7e7e7", 6))
    s.append(_r(0, 840, 760, 420, "#d9774f", 6))
    for x in (40, 290, 540):
        s.append(_r(x, 880, 200, 330, "#c8553d", 5, 8))
        s.append(f'<circle cx="{x+170}" cy="1040" r="10" fill="#ffd23f" stroke="{O}" stroke-width="4"/>')
    # kompor + panci
    s.append(_r(300, 740, 200, 60, "#555555", 5, 6))
    s.append(_r(330, 650, 140, 90, "#9aa5b1", 6, 10))
    s.append(f'<path d="M 360,630 Q 370,600 360,580 M 400,630 Q 410,595 400,570 M 440,630 Q 450,600 440,580" fill="none" stroke="#ffffff" stroke-width="6" stroke-linecap="round" opacity="0.8"/>')
    # kulkas
    s.append(_r(800, 420, 260, 840, "#dfe9f0", 8, 22))
    s.append(f'<line x1="800" y1="720" x2="1060" y2="720" stroke="{O}" stroke-width="7"/>')
    s.append(_r(830, 560, 22, 120, "#9aa5b1", 5, 8) + _r(830, 760, 22, 160, "#9aa5b1", 5, 8))
    s.append(_r(900, 480, 90, 110, "#fff59d", 4) + _r(950, 780, 80, 80, "#a5d6a7", 4))
    s.append(_floor_checker(1260, "#ffffff", "#e3e3e3"))
    return "".join(s)


def living_room():
    s = [f'<rect width="{W}" height="{H}" fill="#b9d7c9"/>']
    for x in range(0, W, 90):
        s.append(f'<rect x="{x}" y="0" width="40" height="1260" fill="#aacbbc"/>')
    # lukisan
    s.append(_r(330, 260, 420, 300, "#fff4d6", 10, 4))
    s.append(f'<path d="M 350,540 L 470,380 L 560,480 L 620,420 L 730,540 Z" fill="#4caf7a" stroke="{O}" stroke-width="5"/>')
    s.append(f'<circle cx="650" cy="330" r="35" fill="#ff9f43" stroke="{O}" stroke-width="5"/>')
    # lampu berdiri
    s.append(f'<line x1="120" y1="560" x2="120" y2="1250" stroke="{O}" stroke-width="12"/>')
    s.append(f'<path d="M 50,560 L 190,560 L 160,440 L 80,440 Z" fill="#ffe066" stroke="{O}" stroke-width="7"/>')
    # sofa
    s.append(_r(180, 820, 720, 300, "#e07a3f", 8, 40))
    s.append(_r(220, 760, 300, 170, "#f08d52", 7, 30) + _r(560, 760, 300, 170, "#f08d52", 7, 30))
    s.append(_r(140, 880, 110, 280, "#d0692f", 8, 40) + _r(830, 880, 110, 280, "#d0692f", 8, 40))
    s.append(_r(250, 1110, 30, 60, "#5b3a1e", 5) + _r(800, 1110, 30, 60, "#5b3a1e", 5))
    # lantai kayu + karpet
    s.append(f'<rect x="0" y="1260" width="{W}" height="{H-1260}" fill="#b07b45"/>')
    for y in range(1300, H, 80):
        s.append(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="#946234" stroke-width="5"/>')
    s.append(f'<line x1="0" y1="1260" x2="{W}" y2="1260" stroke="{O}" stroke-width="8"/>')
    s.append(f'<ellipse cx="540" cy="1640" rx="520" ry="170" fill="#c94f6d" stroke="{O}" stroke-width="7"/>')
    s.append(f'<ellipse cx="540" cy="1640" rx="420" ry="120" fill="none" stroke="#f2c14e" stroke-width="10"/>')
    return "".join(s)


def backyard():
    s = ['<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
         '<stop offset="0" stop-color="#5cc8ff"/><stop offset="1" stop-color="#bfeaff"/></linearGradient></defs>',
         f'<rect width="{W}" height="{H}" fill="url(#sky)"/>']
    s.append(f'<circle cx="880" cy="260" r="90" fill="#ffe066" stroke="{O}" stroke-width="6"/>')
    for cx, cy in ((220, 300), (560, 420)):
        s.append(f'<path d="M {cx-110},{cy+40} Q {cx-120},{cy-20} {cx-50},{cy-20} Q {cx-30},{cy-80} {cx+30},{cy-50} '
                 f'Q {cx+110},{cy-60} {cx+110},{cy+40} Z" fill="#ffffff" stroke="{O}" stroke-width="6"/>')
    # pohon
    s.append(_r(70, 700, 70, 560, "#7a4a24", 7))
    for cx, cy, r in ((105, 640, 150), (20, 720, 110), (200, 720, 110)):
        s.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#3f9e4d" stroke="{O}" stroke-width="7"/>')
    # pagar
    for x in range(240, W + 60, 95):
        s.append(f'<path d="M {x},1260 L {x},960 L {x+40},920 L {x+80},960 L {x+80},1260 Z" fill="#fff6e0" stroke="{O}" stroke-width="6"/>')
    s.append(_r(230, 1010, W, 30, "#fff6e0", 6) + _r(230, 1170, W, 30, "#fff6e0", 6))
    # panggangan barbeku
    s.append(f'<path d="M 760,1020 L 980,1020 Q 975,1140 870,1150 Q 765,1140 760,1020 Z" fill="#333333" stroke="{O}" stroke-width="7"/>')
    s.append(f'<path d="M 800,1150 L 770,1300 M 940,1150 L 970,1300" stroke="{O}" stroke-width="10"/>')
    s.append(f'<path d="M 810,1000 Q 820,950 810,920 M 870,1000 Q 880,940 870,900 M 930,1000 Q 940,950 930,920" fill="none" stroke="#cfcfcf" stroke-width="8" stroke-linecap="round"/>')
    # rumput
    s.append(f'<rect x="0" y="1260" width="{W}" height="{H-1260}" fill="#69c35a"/>')
    s.append(f'<line x1="0" y1="1260" x2="{W}" y2="1260" stroke="{O}" stroke-width="8"/>')
    for i in range(40):
        x = (i * 137) % W
        y = 1320 + (i * 211) % (H - 1360)
        s.append(f'<path d="M {x},{y} l 10,-28 l 10,28 l 10,-22 l 8,22" fill="none" stroke="#4fa544" stroke-width="5"/>')
    return "".join(s)


def bedroom():
    s = [f'<rect width="{W}" height="{H}" fill="#9fc3e8"/>']
    for i in range(25):                      # bintang di dinding
        x, y = (i * 173) % W, 80 + (i * 97) % 1050
        s.append(f'<circle cx="{x}" cy="{y}" r="7" fill="#e8f2ff"/>')
    # poster roket
    s.append(_r(90, 260, 280, 380, "#273c75", 8, 6))
    s.append(f'<path d="M 230,320 Q 280,400 270,520 L 190,520 Q 180,400 230,320 Z" fill="#e8e8e8" stroke="{O}" stroke-width="6"/>')
    s.append(f'<circle cx="230" cy="420" r="22" fill="#5cc8ff" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M 195,560 L 230,620 L 265,560 Z" fill="#ff9f43" stroke="{O}" stroke-width="5"/>')
    # rak dengan "penemuan" Max
    s.append(_r(620, 330, 380, 26, "#8d5a3b", 6))
    s.append(_r(650, 250, 80, 80, "#ff6b6b", 5, 8) + f'<circle cx="800" cy="290" r="38" fill="#ffd23f" stroke="{O}" stroke-width="5"/>')
    s.append(f'<path d="M 880,330 L 880,250 L 940,250" fill="none" stroke="{O}" stroke-width="8"/><circle cx="950" cy="250" r="16" fill="#69c35a" stroke="{O}" stroke-width="5"/>')
    # tempat tidur
    s.append(_r(560, 900, 520, 240, "#2f5fb3", 8, 20))
    s.append(_r(560, 860, 160, 90, "#ffffff", 7, 30))
    s.append(_r(540, 760, 40, 420, "#8d5a3b", 7, 8))
    s.append(f'<path d="M 720,900 Q 900,860 1080,900 L 1080,1080 L 720,1080 Z" fill="#e63946" stroke="{O}" stroke-width="7"/>')
    # lantai + mainan berserakan
    s.append(f'<rect x="0" y="1260" width="{W}" height="{H-1260}" fill="#d9b48a"/>')
    s.append(f'<line x1="0" y1="1260" x2="{W}" y2="1260" stroke="{O}" stroke-width="8"/>')
    s.append(f'<circle cx="120" cy="1820" r="50" fill="#ff6b6b" stroke="{O}" stroke-width="6"/>')
    s.append(_r(900, 1760, 110, 90, "#ffd23f", 6, 8))
    return "".join(s)


# ------------------------------------------------------- MUSIM NATAL
def xmas_living_room():
    """Ruang keluarga dihias Natal: pohon cemara, kado, kaus kaki, garland, salju di jendela."""
    s = [living_room()]
    s.append(xmas.garland(0, W, 130, 4))
    for i, x in enumerate((230, 400, 570, 740)):               # kaus kaki di dinding
        s.append(xmas.stocking(x, 610, ["#e63946", "#2ed573", "#1e90ff", "#e63946"][i], 0.8))
    s.append(xmas.tree(930, 1262, 1.0))
    s.append(xmas.presents(900, 1300, 0.9))
    return "".join(s)


def xmas_kitchen():
    """Dapur Natal: jendela bersalju, garland, kue jahe + susu untuk Santa."""
    s = [kitchen()]
    s.append(xmas.snowy_window(90, 260, 360, 300))
    s.append(xmas.garland(0, W, 150, 3))
    s.append(xmas.cookies(160, 790, 0.9))
    s.append(xmas.wreath(640, 320, 0.85))                      # karangan menutupi jam dinding
    return "".join(s)


def snowy_yard():
    """Halaman bersalju: rumah dengan lampu Natal, manusia salju, cemara bersalju (salju turun animasi)."""
    s = [xmas.winter_sky(W, H)]
    s.append(xmas.house_with_lights(140, 640, 800, 622))
    s.append(xmas.snowy_pine(90, 1290, 1.1) + xmas.snowy_pine(1000, 1290, 1.2))
    s.append(xmas.snow_ground(1260, W, H))
    s.append(xmas.snowman(860, 1500, 0.85))
    return "".join(s)


BACKGROUNDS = {"kitchen": kitchen, "living_room": living_room, "backyard": backyard, "bedroom": bedroom,
               "xmas_living_room": xmas_living_room, "xmas_kitchen": xmas_kitchen, "snowy_yard": snowy_yard}
XMAS_SWAP = {"living_room": "xmas_living_room", "kitchen": "xmas_kitchen", "backyard": "snowy_yard"}


@lru_cache(maxsize=16)
def render(name):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">{BACKGROUNDS[name]()}</svg>'
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode()))).convert("RGBA")


if __name__ == "__main__":
    row = Image.new("RGB", (W * len(BACKGROUNDS), H), "white")
    for i, n in enumerate(BACKGROUNDS):
        row.paste(render(n).convert("RGB"), (i * W, 0))
    row.resize((W * len(BACKGROUNDS) // 4, H // 4)).save("backgrounds_sheet.png")
