"""
Karakter TETAP untuk serial kartun "MAX ATTACKS!" (nama bisa diganti).

Semua karakter digambar dari kode ini, bukan oleh AI. Artinya bentuk,
warna, dan pakaian TIDAK PERNAH berubah di video mana pun. AI hanya
menulis cerita; kode ini yang menggambar.

Setiap karakter digambar dalam kotak 500 x 900 unit (kaki di y = 880).
Parameter yang boleh berubah per frame hanyalah:
  - expr  : neutral | happy | angry | shocked | sad | smug
  - mouth : 0 (tertutup) .. 3 (terbuka lebar)  -> untuk lip-sync
  - blink : True/False
  - pose  : idle | point | up | hips | shrug | wave | facepalm | headgrab
  - fx    : efek sementara (keringat, marah, air mata) - desain karakter tetap sama
  - look  : -1 (lihat kiri) | 0 | 1 (lihat kanan)
"""
from functools import lru_cache
import io

import cairosvg
from PIL import Image

PAD = 120           # ruang ekstra kiri/kanan untuk tangan
W = 500 + 2 * PAD   # lebar kanvas karakter
OUT = "#1b1b1b"   # warna garis luar
SW = 7            # tebal garis luar

EXPRESSIONS = ["neutral", "happy", "angry", "shocked", "sad", "smug"]
POSES = ["idle", "point", "point_l", "up", "hips", "shrug", "wave", "wave2", "facepalm", "headgrab"]
FX_NAMES = ["", "angry", "angry2", "sweat", "tears"]


# ----------------------------------------------------------------- helpers
def _p(d, fill, sw=SW, extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{OUT}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'


def _e(cx, cy, rx, ry, fill, sw=SW, extra=""):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{OUT}" stroke-width="{sw}" {extra}/>'


def _line(pts, color, width):
    d = "M " + " L ".join(f"{x},{y}" for x, y in pts)
    return (f'<path d="{d}" fill="none" stroke="{OUT}" stroke-width="{width + 2 * SW}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>')


def _arm(shoulder, elbow, hand, sleeve, skin, thick=30, hand_r=24):
    return _line([shoulder, elbow, hand], sleeve, thick) + _e(hand[0], hand[1], hand_r, hand_r, skin)


def _arms(cfg, pose):
    """Gambar dua lengan sesuai pose. cfg berisi bahu, warna, panjang."""
    (lsx, lsy), (rsx, rsy) = cfg["shoulders"]
    L = cfg["arm_len"]
    sl, sk, th, hr = cfg["sleeve"], cfg["skin"], cfg["arm_thick"], cfg["hand_r"]
    if pose == "point":       # tangan kanan menunjuk ke kanan-atas
        left = _arm((lsx, lsy), (lsx - 18, lsy + L * 0.5), (lsx - 10, lsy + L), sl, sk, th, hr)
        fx, fy = rsx + L * 0.85, rsy - L * 0.3
        right = _line([(fx + 8, fy - 5), (fx + 40, fy - 18)], sk, 12)     # jari telunjuk
        right += _arm((rsx, rsy), (rsx + L * 0.45, rsy - L * 0.05), (fx, fy), sl, sk, th, hr)
    elif pose == "point_l":   # tangan kiri menunjuk ke kiri-atas
        right = _arm((rsx, rsy), (rsx + 18, rsy + L * 0.5), (rsx + 10, rsy + L), sl, sk, th, hr)
        fx, fy = lsx - L * 0.85, lsy - L * 0.3
        left = _line([(fx - 8, fy - 5), (fx - 40, fy - 18)], sk, 12)
        left += _arm((lsx, lsy), (lsx - L * 0.45, lsy - L * 0.05), (fx, fy), sl, sk, th, hr)
    elif pose == "up":        # dua tangan ke atas (kaget / girang)
        left = _arm((lsx, lsy), (lsx - L * 0.45, lsy - L * 0.25), (lsx - L * 0.55, lsy - L * 0.8), sl, sk, th, hr)
        right = _arm((rsx, rsy), (rsx + L * 0.45, rsy - L * 0.25), (rsx + L * 0.55, rsy - L * 0.8), sl, sk, th, hr)
    elif pose == "hips":      # tangan di pinggang (marah / sok)
        left = _arm((lsx, lsy), (lsx - L * 0.55, lsy + L * 0.45), (lsx + 12, lsy + L * 0.75), sl, sk, th, hr)
        right = _arm((rsx, rsy), (rsx + L * 0.55, rsy + L * 0.45), (rsx - 12, rsy + L * 0.75), sl, sk, th, hr)
    elif pose == "shrug":     # angkat bahu, telapak ke atas
        left = _arm((lsx, lsy), (lsx - L * 0.5, lsy + L * 0.35), (lsx - L * 0.85, lsy + L * 0.02), sl, sk, th, hr)
        right = _arm((rsx, rsy), (rsx + L * 0.5, rsy + L * 0.35), (rsx + L * 0.85, rsy + L * 0.02), sl, sk, th, hr)
    elif pose in ("wave", "wave2"):   # melambai (wave2 = tangan sedikit bergeser, untuk animasi)
        left = _arm((lsx, lsy), (lsx - 22, lsy + L * 0.5), (lsx - 18, lsy + L), sl, sk, th, hr)
        hx = rsx + L * (0.95 if pose == "wave" else 0.7)
        right = _arm((rsx, rsy), (rsx + L * 0.7, rsy - L * 0.05), (hx, rsy - L * 0.95), sl, sk, th, hr)
    elif pose == "facepalm":  # tangan kanan digambar di depan wajah (_front)
        left = _arm((lsx, lsy), (lsx - 22, lsy + L * 0.5), (lsx - 18, lsy + L), sl, sk, th, hr)
        right = ""
    elif pose == "headgrab":  # dua tangan memegang kepala (_front)
        left = right = ""
    else:                     # idle
        left = _arm((lsx, lsy), (lsx - 22, lsy + L * 0.5), (lsx - 18, lsy + L), sl, sk, th, hr)
        right = _arm((rsx, rsy), (rsx + 22, rsy + L * 0.5), (rsx + 18, rsy + L), sl, sk, th, hr)
    return left + right


class _FX:
    """Efek wajah sementara (keringat, marah, air mata) - diatur oleh render(), bukan bagian desain karakter."""
    v = ""

    def get(self):
        return self.v


FX = _FX()


def _front(cfg, f, pose, expr, fx):
    """Lapisan paling depan: tangan yang menyentuh wajah + efek wajah. Kosong untuk pose/efek biasa."""
    out = []
    (exl, eyl), (exr, eyr) = f["eyeL"], f["eyeR"]
    rx, ry = f["eye_rx"], f["eye_ry"]
    if cfg and pose in ("facepalm", "headgrab"):
        (lsx, lsy), (rsx, rsy) = cfg["shoulders"]
        L, sl, sk, th, hr = cfg["arm_len"], cfg["sleeve"], cfg["skin"], cfg["arm_thick"], cfg["hand_r"]
        if pose == "facepalm":
            out.append(_arm((rsx, rsy), (rsx + L * 0.25, rsy - (rsy - eyr) * 0.35), (exr - rx * 0.2, eyr + ry * 0.2),
                            sl, sk, th, hr * 1.45))
        else:
            out.append(_arm((lsx, lsy), (lsx - L * 0.55, lsy - (lsy - eyl) * 0.45), (exl - rx * 1.9, eyl - ry * 0.9),
                            sl, sk, th, hr * 1.2))
            out.append(_arm((rsx, rsy), (rsx + L * 0.55, rsy - (rsy - eyr) * 0.45), (exr + rx * 1.9, eyr - ry * 0.9),
                            sl, sk, th, hr * 1.2))
    if fx in ("angry", "angry2"):          # pipi merah + uap dari kepala
        for x in (exl - rx * 0.3, exr + rx * 0.3):
            out.append(f'<ellipse cx="{x}" cy="{eyl + ry * 1.25}" rx="{rx * 0.75}" ry="{ry * 0.3}" fill="#ff2b2b" opacity="0.45"/>')
        k = 1 if fx == "angry" else -1
        for side, x0 in ((-1, exl - rx * 2.3), (1, exr + rx * 2.3)):
            y0 = eyl - ry * 2.2 - (10 if k * side > 0 else 0)
            for i, r in enumerate((16, 22, 13)):
                out.append(_e(x0 + side * i * 10, y0 - i * 26, r, r * 0.85, "#f4f4f4", 4))
    elif fx == "sweat":                     # tetes keringat
        x, y = exr + rx * 1.7, eyr - ry * 1.0
        out.append(f'<path d="M {x},{y-30} Q {x+16},{y} {x},{y+10} Q {x-16},{y} {x},{y-30} Z" fill="#7fd3ff" stroke="{OUT}" stroke-width="4"/>')
        out.append(f'<path d="M {x+30},{y-36} L {x+44},{y-54} M {x+34},{y-20} L {x+54},{y-26}" stroke="{OUT}" stroke-width="5" stroke-linecap="round"/>')
    elif fx == "tears":                     # air mata mengalir
        for x in (exl, exr):
            out.append(f'<path d="M {x-8},{eyl + ry * 0.7} Q {x-14},{eyl + ry * 2.2} {x-4},{eyl + ry * 3.0} '
                       f'L {x+8},{eyl + ry * 3.0} Q {x+12},{eyl + ry * 2.2} {x+8},{eyl + ry * 0.7} Z" fill="#7fd3ff" opacity="0.9"/>')
    return "".join(out)


# ------------------------------------------------------------------ face
def _eyes(f, expr, blink, look):
    out = []
    skin = f["skin"]
    for side, (cx, cy) in (("L", f["eyeL"]), ("R", f["eyeR"])):
        rx, ry = f["eye_rx"], f["eye_ry"]
        if expr == "shocked":
            rx, ry = rx * 1.18, ry * 1.18
        inner = 1 if side == "L" else -1          # arah ke tengah wajah
        if blink:
            out.append(f'<path d="M {cx-rx},{cy} Q {cx},{cy+ry*0.45} {cx+rx},{cy}" fill="none" stroke="{OUT}" stroke-width="{SW}" stroke-linecap="round"/>')
        elif expr == "happy":
            out.append(f'<path d="M {cx-rx},{cy+6} Q {cx},{cy-ry*1.1} {cx+rx},{cy+6}" fill="none" stroke="{OUT}" stroke-width="{SW+2}" stroke-linecap="round"/>')
        else:
            out.append(_e(cx, cy, rx, ry, "#ffffff"))
            pr = f["pupil_r"] * (0.55 if expr == "shocked" else 0.85 if expr == "angry" else 1.0)
            px = cx + look * rx * 0.38
            py = cy + (4 if expr == "sad" else 0)
            out.append(f'<circle cx="{px}" cy="{py}" r="{pr}" fill="{OUT}"/>')
            out.append(f'<circle cx="{px - pr*0.35}" cy="{py - pr*0.4}" r="{pr*0.3}" fill="#ffffff"/>')
            # kelopak mata sesuai ekspresi
            if expr == "smug":
                out.append(f'<path d="M {cx-rx-4},{cy-ry-6} L {cx+rx+4},{cy-ry-6} L {cx+rx+4},{cy+2} Q {cx},{cy-6} {cx-rx-4},{cy+2} Z" fill="{skin}"/>')
                out.append(f'<path d="M {cx-rx},{cy+1} Q {cx},{cy-6} {cx+rx},{cy+1}" fill="none" stroke="{OUT}" stroke-width="{SW}"/>')
            elif expr == "angry":
                ix = cx + inner * rx
                ox = cx - inner * rx
                out.append(f'<path d="M {ox-inner*6},{cy-ry-8} L {ix+inner*6},{cy-ry-8} L {ix+inner*6},{cy-ry*0.05} Z" fill="{skin}"/>')
                out.append(f'<path d="M {ox},{cy-ry*0.75} L {ix},{cy-ry*0.1}" stroke="{OUT}" stroke-width="{SW}" stroke-linecap="round"/>')
            elif expr == "sad":
                ix = cx + inner * rx
                ox = cx - inner * rx
                out.append(f'<path d="M {ox-inner*6},{cy-ry-8} L {ix+inner*6},{cy-ry-8} L {ox-inner*6},{cy-ry*0.1} Z" fill="{skin}"/>')
                out.append(f'<path d="M {ix},{cy-ry*0.75} L {ox},{cy-ry*0.15}" stroke="{OUT}" stroke-width="{SW}" stroke-linecap="round"/>')
        if f.get("lashes") and not blink and expr != "happy":
            ox = cx - inner * rx
            out.append(f'<path d="M {ox},{cy-ry*0.5} L {ox-inner*16},{cy-ry*0.95}" stroke="{OUT}" stroke-width="5" stroke-linecap="round"/>')
            out.append(f'<path d="M {ox+inner*6},{cy-ry*0.8} L {ox-inner*6},{cy-ry*1.25}" stroke="{OUT}" stroke-width="5" stroke-linecap="round"/>')
        # alis
        by = cy - ry - f["brow_gap"]
        bw = rx * 1.05
        ix, ox = cx + inner * bw, cx - inner * bw
        if expr == "angry":
            a, b, mid = by + 16, by - 10, by
        elif expr == "sad":
            a, b, mid = by - 16, by + 6, by - 2
        elif expr == "shocked":
            a, b, mid = by - 22, by - 22, by - 40
        elif expr == "happy":
            a, b, mid = by - 8, by - 8, by - 22
        elif expr == "smug":
            if side == "L":
                a, b, mid = by - 18, by - 12, by - 34
            else:
                a, b, mid = by + 6, by + 4, by + 2
        else:
            a, b, mid = by, by, by - 8
        out.append(f'<path d="M {ox},{b} Q {cx},{mid} {ix},{a}" fill="none" stroke="{f["brow"]}" stroke-width="{f["brow_w"]}" stroke-linecap="round"/>')
    return "".join(out)


def _mouth(f, expr, level, uid):
    cx, cy = f["mouth"]
    w = f["mouth_w"]
    lip = f.get("lip", OUT)
    lw = SW + (3 if f.get("lip") else 0)
    if level == 0:
        if expr == "happy":
            d = f"M {cx-w/2},{cy-8} Q {cx},{cy+30} {cx+w/2},{cy-8}"
        elif expr == "angry":
            d = f"M {cx-w/2},{cy+10} Q {cx},{cy-8} {cx+w/2},{cy+10}"
        elif expr == "sad":
            d = f"M {cx-w/2},{cy+14} Q {cx},{cy-14} {cx+w/2},{cy+14}"
        elif expr == "shocked":
            return f'<ellipse cx="{cx}" cy="{cy+4}" rx="14" ry="18" fill="#5a1414" stroke="{OUT}" stroke-width="{SW}"/>'
        elif expr == "smug":
            d = f"M {cx-w/2},{cy+4} Q {cx+w*0.1},{cy+10} {cx+w/2},{cy-16}"
        else:
            d = f"M {cx-w/2},{cy} Q {cx},{cy+8} {cx+w/2},{cy}"
        return f'<path d="{d}" fill="none" stroke="{lip}" stroke-width="{lw}" stroke-linecap="round"/>'

    h = [0, 16, 28, 42][level] * (1.25 if expr == "shocked" else 1.0)
    ww = w * (0.62 + 0.12 * level) * (0.7 if expr == "shocked" else 1.0)
    if expr == "happy":
        top = cy - 6
        d = (f"M {cx-ww/2},{top} L {cx+ww/2},{top} "
             f"Q {cx+ww/2},{top+h*1.35} {cx},{top+h*1.35} Q {cx-ww/2},{top+h*1.35} {cx-ww/2},{top} Z")
    elif expr == "angry":
        top = cy - 4
        d = (f"M {cx-ww/2},{top} L {cx+ww/2},{top} L {cx+ww/2*0.85},{top+h} L {cx-ww/2*0.85},{top+h} Z")
    elif expr == "sad":
        top = cy
        d = (f"M {cx-ww/2},{top+h} Q {cx},{top-h*0.4} {cx+ww/2},{top+h} Q {cx},{top+h*1.25} {cx-ww/2},{top+h} Z")
    else:
        top = cy - h / 2
        d = (f"M {cx-ww/2},{cy} Q {cx-ww/2},{top} {cx},{top} Q {cx+ww/2},{top} {cx+ww/2},{cy} "
             f"Q {cx+ww/2},{cy+h*0.75} {cx},{cy+h*0.75} Q {cx-ww/2},{cy+h*0.75} {cx-ww/2},{cy} Z")
    cid = f"m{uid}"
    return (f'<defs><clipPath id="{cid}"><path d="{d}"/></clipPath></defs>'
            f'<path d="{d}" fill="#5a1414"/>'
            f'<g clip-path="url(#{cid})">'
            f'<rect x="{cx-ww/2}" y="{cy-60}" width="{ww}" height="{60 + (top - cy) + 11}" fill="#ffffff"/>'
            f'<ellipse cx="{cx}" cy="{cy + h*0.95}" rx="{ww*0.32}" ry="{max(8, h*0.35)}" fill="#e8737f"/>'
            f'</g>'
            f'<path d="{d}" fill="none" stroke="{lip}" stroke-width="{lw}" stroke-linejoin="round"/>')


# ============================================================ CHARACTERS
CHARACTERS = {}


def character(key, name, voice, color):
    def deco(fn):
        CHARACTERS[key] = {"name": name, "voice": voice, "color": color, "draw": fn}
        return fn
    return deco


# ---------------------------------------------------------------- MAX
@character("max", "Max", {"voice": "af_sky", "speed": 1.1, "pitch": 1.12}, "#ffd23f")
def draw_max(expr, mouth, blink, pose, look):
    skin = "#f3c39b"
    hoodie = "#3cae5a"
    s = []
    # kaki + celana pendek + sepatu
    s.append(_p("M 205,760 L 205,835 L 238,835 L 238,760 Z", skin))
    s.append(_p("M 262,760 L 262,835 L 295,835 L 295,760 Z", skin))
    s.append(_p("M 200,828 L 242,828 L 242,848 L 200,848 Z", "#ffffff"))
    s.append(_p("M 258,828 L 300,828 L 300,848 L 258,848 Z", "#ffffff"))
    s.append(_p("M 172,878 Q 172,846 214,846 L 244,846 L 244,878 Z", "#e63946"))
    s.append(_p("M 256,846 L 286,846 Q 328,846 328,878 L 256,878 Z", "#e63946"))
    s.append(_p("M 172,872 L 244,872 M 256,872 L 328,872", "none", 5))
    s.append(_p("M 180,690 L 320,690 L 330,775 L 256,775 L 250,740 L 244,775 L 170,775 Z", "#2f5fb3"))
    # badan hoodie
    s.append(_p("M 160,560 Q 160,520 205,515 L 295,515 Q 340,520 340,560 L 345,700 Q 250,720 155,700 Z", hoodie))
    s.append(_p("M 195,625 L 305,625 L 315,690 L 185,690 Z", "#33994e"))           # kantong
    s.append(_p("M 228,525 L 224,585 M 272,525 L 276,585", "none", 5))             # tali hoodie
    s.append(_e(224, 590, 6, 6, "#ffffff", 4) + _e(276, 590, 6, 6, "#ffffff", 4))
    # lengan
    arm = {"shoulders": ((168, 545), (332, 545)), "arm_len": 140, "sleeve": hoodie,
                    "skin": skin, "arm_thick": 30, "hand_r": 22}
    s.append(_arms(arm, pose))
    # kepala
    s.append(_e(108, 395, 28, 32, skin) + _e(392, 395, 28, 32, skin))
    s.append(_e(250, 385, 142, 136, skin))
    # topi terbalik (merah) + jambul coklat
    s.append(_p("M 350,245 Q 420,232 452,262 Q 428,282 384,280 Z", "#b51f1f"))     # lidah topi di belakang
    s.append(_p("M 104,306 Q 106,212 250,208 Q 394,212 396,306 Q 250,280 104,306 Z", "#d62828"))
    s.append(_p("M 104,306 Q 250,280 396,306 L 394,318 Q 250,294 106,318 Z", "#a61b1b", 5))
    s.append(_p("M 220,302 Q 228,262 240,292 Q 250,256 262,292 Q 274,262 282,302 Z", "#7a4a24"))  # jambul
    s.append(f'<circle cx="250" cy="214" r="9" fill="#a61b1b" stroke="{OUT}" stroke-width="5"/>')
    # bintik-bintik wajah
    for x, y in ((158, 430), (172, 442), (150, 446), (342, 430), (328, 442), (350, 446)):
        s.append(f'<circle cx="{x}" cy="{y}" r="4.5" fill="#c97b52"/>')
    face = {"skin": skin, "eyeL": (198, 378), "eyeR": (302, 378), "eye_rx": 36, "eye_ry": 42,
            "pupil_r": 14, "brow": "#7a4a24", "brow_w": 12, "brow_gap": 10,
            "mouth": (250, 468), "mouth_w": 74}
    s.append(_eyes(face, expr, blink, look))
    s.append(_p("M 244,420 Q 236,440 254,442", "none", 6))                         # hidung
    s.append(_mouth(face, expr, mouth, "max"))
    s.append(_front(locals().get("arm"), face, pose, expr, FX.get()))
    return "".join(s)


# ---------------------------------------------------------------- DAD
@character("dad", "Dad", {"voice": "am_michael", "speed": 1.0, "pitch": 0.94}, "#6ec1ff")
def draw_dad(expr, mouth, blink, pose, look):
    skin = "#eab48c"
    shirt = "#4a78c2"
    s = []
    s.append('<defs><pattern id="plaid" width="44" height="44" patternUnits="userSpaceOnUse">'
             f'<rect width="44" height="44" fill="{shirt}"/>'
             '<rect x="0" y="18" width="44" height="9" fill="#3a5f9e"/>'
             '<rect x="18" y="0" width="9" height="44" fill="#3a5f9e"/>'
             '<rect x="0" y="21" width="44" height="3" fill="#d94b4b" opacity="0.8"/>'
             '<rect x="21" y="0" width="3" height="44" fill="#d94b4b" opacity="0.8"/>'
             '</pattern></defs>')
    # celana & sepatu
    s.append(_p("M 140,670 L 360,670 L 352,850 L 262,850 L 250,730 L 238,850 L 148,850 Z", "#c9a66b"))
    s.append(_p("M 120,880 Q 120,846 160,846 L 240,846 L 240,880 Z", "#5b3a1e"))
    s.append(_p("M 260,846 L 340,846 Q 380,846 380,880 L 260,880 Z", "#5b3a1e"))
    # perut buncit + kemeja kotak
    s.append(_p("M 140,400 Q 150,365 210,360 L 290,360 Q 350,365 360,400 Q 420,520 380,665 Q 250,705 120,665 Q 80,520 140,400 Z", "url(#plaid)"))
    s.append(_p("M 250,365 L 250,690", "none", 5))
    for y in (420, 490, 560, 630):
        s.append(f'<circle cx="262" cy="{y}" r="6" fill="#ffffff" stroke="{OUT}" stroke-width="4"/>')
    s.append(_p("M 125,655 Q 250,695 375,655 L 372,680 Q 250,718 128,680 Z", "#4b2e17", 5))  # ikat pinggang
    s.append(_p("M 232,682 L 268,682 L 268,706 L 232,706 Z", "#e0b43a", 5))
    arm = {"shoulders": ((140, 410), (360, 410)), "arm_len": 210, "sleeve": shirt,
                    "skin": skin, "arm_thick": 40, "hand_r": 28}
    s.append(_arms(arm, pose))
    # kepala
    s.append(_e(138, 235, 24, 30, skin) + _e(362, 235, 24, 30, skin))
    s.append(_e(250, 225, 118, 128, skin))
    # rambut coklat acak-acakan
    s.append(_p("M 132,200 Q 120,110 190,95 Q 210,70 250,88 Q 290,62 320,92 Q 385,100 370,200 "
                "Q 350,150 320,150 Q 300,120 270,140 Q 240,115 215,140 Q 180,125 165,160 Q 145,165 132,200 Z", "#6b4226"))
    # jenggot (mulut digambar di atasnya)
    s.append(_p("M 134,240 Q 138,360 250,372 Q 362,360 366,240 Q 352,300 300,292 Q 250,282 200,292 Q 148,300 134,240 Z", "#6b4226"))
    face = {"skin": skin, "eyeL": (208, 220), "eyeR": (292, 220), "eye_rx": 28, "eye_ry": 32,
            "pupil_r": 11, "brow": "#4a2c17", "brow_w": 16, "brow_gap": 18,
            "mouth": (250, 312), "mouth_w": 70}
    s.append(_eyes(face, expr, blink, look))
    # kacamata kotak
    s.append(f'<rect x="168" y="184" width="80" height="70" rx="16" fill="none" stroke="{OUT}" stroke-width="8"/>')
    s.append(f'<rect x="252" y="184" width="80" height="70" rx="16" fill="none" stroke="{OUT}" stroke-width="8"/>')
    s.append(f'<path d="M 140,210 L 168,206 M 332,206 L 360,210" stroke="{OUT}" stroke-width="7"/>')
    s.append(_p("M 250,248 Q 228,280 252,284 Q 272,282 262,262", skin, 6))          # hidung besar
    s.append(_mouth(face, expr, mouth, "dad"))
    s.append(_front(locals().get("arm"), face, pose, expr, FX.get()))
    return "".join(s)


# ---------------------------------------------------------------- MOM
@character("mom", "Mom", {"voice": "af_bella", "speed": 1.05, "pitch": 1.0}, "#ff8fd8")
def draw_mom(expr, mouth, blink, pose, look):
    skin = "#9a6142"
    top = "#8b3fa8"
    s = []
    # rambut keriting (belakang)
    for cx, cy, r in ((150, 200, 62), (350, 200, 62), (130, 290, 58), (370, 290, 58), (180, 120, 66),
                      (320, 120, 66), (250, 95, 72), (140, 370, 48), (360, 370, 48)):
        s.append(_e(cx, cy, r, r, "#211a1a"))
    # kaki, celana, sepatu
    s.append(_p("M 185,615 L 315,615 L 312,850 L 262,850 L 250,700 L 238,850 L 188,850 Z", "#1f9e9a"))
    s.append(_p("M 160,880 Q 160,848 200,848 L 242,848 L 242,880 Z", "#f2f2f2"))
    s.append(_p("M 258,848 L 300,848 Q 340,848 340,880 L 258,880 Z", "#f2f2f2"))
    # baju
    s.append(_p("M 175,430 Q 180,400 220,396 L 280,396 Q 320,400 325,430 L 330,625 L 170,625 Z", top))
    s.append(_p("M 222,398 Q 250,440 278,398", skin, 5))
    s.append(_p("M 170,598 L 330,598 L 330,625 L 170,625 Z", "#6e2f87", 5))
    arm = {"shoulders": ((180, 430), (320, 430)), "arm_len": 175, "sleeve": top,
                    "skin": skin, "arm_thick": 28, "hand_r": 22}
    s.append(_arms(arm, pose))
    # kepala
    s.append(_e(144, 280, 22, 28, skin) + _e(356, 280, 22, 28, skin))
    s.append(f'<circle cx="140" cy="322" r="18" fill="none" stroke="#e0b43a" stroke-width="7"/>')
    s.append(f'<circle cx="360" cy="322" r="18" fill="none" stroke="#e0b43a" stroke-width="7"/>')
    s.append(_e(250, 270, 110, 122, skin))
    # poni keriting depan
    for cx, cy, r in ((185, 170, 40), (230, 155, 42), (275, 155, 42), (318, 172, 38)):
        s.append(_e(cx, cy, r, r, "#211a1a"))
    face = {"skin": skin, "eyeL": (208, 262), "eyeR": (292, 262), "eye_rx": 30, "eye_ry": 34,
            "pupil_r": 12, "brow": "#211a1a", "brow_w": 9, "brow_gap": 14,
            "mouth": (250, 342), "mouth_w": 66, "lashes": True, "lip": "#b8344e"}
    s.append(_eyes(face, expr, blink, look))
    s.append(_p("M 246,290 Q 236,312 256,314", "none", 6))
    s.append(_mouth(face, expr, mouth, "mom"))
    s.append(_front(locals().get("arm"), face, pose, expr, FX.get()))
    return "".join(s)


# ======================================================= KARAKTER TAMBAHAN
# (untuk episode panjang; Max/Dad/Mom di atas TIDAK diubah)

# ---------------------------------------------------------------- LEO
@character("leo", "Leo", {"voice": "af_nova", "speed": 1.1, "pitch": 1.18}, "#7ee081")
def draw_leo(expr, mouth, blink, pose, look):
    """Sahabat Max: polos, setia, 'karyawan' semua bisnis Max."""
    skin = "#7a4a2e"
    shirt = "#ff8c2a"
    s = []
    # rambut kribo besar (belakang)
    for cx, cy, r in ((150, 330, 70), (350, 330, 70), (175, 250, 78), (325, 250, 78), (250, 225, 88)):
        s.append(_e(cx, cy, r, r, "#1c1310"))
    # kaki, celana panjang jeans, sepatu
    s.append(_p("M 185,680 L 315,680 L 318,845 L 262,845 L 250,740 L 238,845 L 182,845 Z", "#3d5a99"))
    s.append(_p("M 160,880 Q 160,846 200,846 L 244,846 L 244,880 Z", "#2bb3a3"))
    s.append(_p("M 256,846 L 300,846 Q 340,846 340,880 L 256,880 Z", "#2bb3a3"))
    # kaos oranye dengan bintang + tali ransel
    s.append(_p("M 165,560 Q 168,525 210,520 L 290,520 Q 332,525 335,560 L 338,690 L 162,690 Z", shirt))
    s.append(_p("M 250,575 L 262,605 L 294,606 L 268,625 L 278,656 L 250,638 L 222,656 L 232,625 L 206,606 L 238,605 Z", "#ffe066", 5))
    s.append(_p("M 188,522 L 178,690", "none", 14) + _p("M 312,522 L 322,690", "none", 14))
    arm = {"shoulders": ((172, 548), (328, 548)), "arm_len": 135, "sleeve": shirt,
                    "skin": skin, "arm_thick": 26, "hand_r": 21}
    s.append(_arms(arm, pose))
    # kepala bulat
    s.append(_e(118, 400, 26, 30, skin) + _e(382, 400, 26, 30, skin))
    s.append(_e(250, 395, 135, 128, skin))
    for cx, cy, r in ((190, 285, 44), (250, 272, 48), (310, 285, 44)):    # poni kribo
        s.append(_e(cx, cy, r, r, "#1c1310"))
    face = {"skin": skin, "eyeL": (200, 392), "eyeR": (300, 392), "eye_rx": 38, "eye_ry": 44,
            "pupil_r": 15, "brow": "#1c1310", "brow_w": 11, "brow_gap": 12,
            "mouth": (250, 478), "mouth_w": 78}
    s.append(_eyes(face, expr, blink, look))
    s.append(_e(250, 440, 16, 11, "#5e3721", 5))                             # hidung bulat
    s.append(_mouth(face, expr, mouth, "leo"))
    s.append(_front(locals().get("arm"), face, pose, expr, FX.get()))
    return "".join(s)


# ------------------------------------------------------------- BISCUIT
@character("biscuit", "Biscuit", None, "#f4b860")
def draw_biscuit(expr, mouth, blink, pose, look):
    """Anjing keluarga. Tidak bicara; 'dialog'-nya berupa gonggongan."""
    fur = "#d9963f"
    s = []
    # ekor (bergoyang saat happy lewat pose 'up')
    tail = "M 345,700 Q 420,600 400,560" if pose == "up" or expr == "happy" else "M 345,720 Q 410,700 430,740"
    s.append(_line([(345, 715), (395, 650), (410, 600)] if pose == "up" or expr == "happy" else [(345, 720), (405, 705), (432, 742)], fur, 24))
    # badan + kaki
    s.append(_e(255, 735, 120, 85, fur))
    for x in (175, 215, 295, 335):
        s.append(_p(f"M {x-16},770 L {x-16},862 Q {x},880 {x+16},862 L {x+16},770 Z", fur))
    s.append(_e(250, 765, 70, 45, "#f6dcae", 0))                              # perut terang
    # kalung merah + liontin
    s.append(_p("M 180,640 Q 250,690 320,640 L 318,660 Q 250,708 182,660 Z", "#d62828", 5))
    s.append(f'<circle cx="250" cy="690" r="14" fill="#ffd23f" stroke="{OUT}" stroke-width="5"/>')
    # kepala
    s.append(_p("M 140,470 Q 110,560 150,610 Q 185,575 178,500 Z", "#8a5a25"))          # telinga kiri
    s.append(_p("M 360,470 Q 390,560 350,610 Q 315,575 322,500 Z", "#8a5a25"))          # telinga kanan
    s.append(_e(250, 545, 112, 100, fur))
    s.append(_e(250, 600, 62, 46, "#f6dcae"))                                     # moncong
    face = {"skin": fur, "eyeL": (208, 525), "eyeR": (292, 525), "eye_rx": 24, "eye_ry": 28,
            "pupil_r": 12, "brow": "#8a5a25", "brow_w": 9, "brow_gap": 10,
            "mouth": (250, 625), "mouth_w": 52}
    s.append(_eyes(face, expr, blink, look))
    s.append(_e(250, 583, 22, 16, OUT, 0))                                        # hidung
    if mouth > 0:                                                                 # gonggong
        h = 10 + mouth * 9
        s.append(_p(f"M 222,618 Q 250,{618 + h * 2} 278,618 Z", "#5a1414"))
        s.append(_e(250, 618 + h * 1.2, 12, 7, "#e8737f", 0))
    elif expr == "happy":                                                         # lidah menjulur
        s.append(_p("M 228,622 Q 250,640 272,622", "none", 6))
        s.append(_p("M 240,630 Q 240,668 256,666 Q 266,664 262,630 Z", "#e8737f", 5))
    else:
        s.append(_p("M 228,622 Q 250,636 272,622", "none", 6))
    s.append(_front(locals().get("arm"), face, pose, expr, FX.get()))
    return "".join(s)


# ---------------------------------------------------------------- BRAD
@character("brad", "Brad", {"voice": "am_eric", "speed": 1.08, "pitch": 1.03}, "#ffb347")
def draw_brad(expr, mouth, blink, pose, look):
    """Tetangga sebelah: atletis, terlalu ceria, rumput halamannya sempurna. Rival Gary."""
    skin = "#f2b48e"
    top = "#2f8fd6"
    s = []
    s.append(_p("M 172,640 L 328,640 L 330,760 L 262,760 L 250,700 L 238,760 L 170,760 Z", "#2b2b38"))   # celana pendek olahraga
    s.append(_p("M 185,760 L 185,840 L 225,840 L 225,760 Z", skin) + _p("M 275,760 L 275,840 L 315,840 L 315,760 Z", skin))
    s.append(_p("M 150,880 Q 150,840 195,840 L 235,840 L 235,880 Z", "#ffffff"))
    s.append(_p("M 265,840 L 305,840 Q 350,840 350,880 L 265,880 Z", "#ffffff"))
    s.append(_p("M 150,868 L 235,868 M 265,868 L 350,868", "none", 5))
    # badan tegap (kaos tanpa lengan)
    s.append(_p("M 140,395 Q 150,360 205,355 L 295,355 Q 350,360 360,395 L 330,650 L 170,650 Z", top))
    s.append(_p("M 205,357 Q 250,400 295,357", skin, 5))
    s.append(_p("M 232,470 L 268,470 M 250,452 L 250,488", "none", 8))               # logo plus di kaos
    arm = {"shoulders": ((150, 405), (350, 405)), "arm_len": 205, "sleeve": skin,
                    "skin": skin, "arm_thick": 36, "hand_r": 26}
    s.append(_arms(arm, pose))
    # kepala kotak-ish
    s.append(_e(140, 240, 22, 28, skin) + _e(360, 240, 22, 28, skin))
    s.append(_p("M 145,170 Q 150,110 250,108 Q 350,110 355,170 L 352,290 Q 345,345 250,350 Q 155,345 148,290 Z", skin))
    # rambut pirang klimis + ikat kepala
    s.append(_p("M 140,185 Q 130,85 250,78 Q 375,82 362,170 Q 320,120 250,128 Q 180,120 140,185 Z", "#f2d15c"))
    s.append(_p("M 140,165 Q 250,140 360,165 L 360,192 Q 250,168 140,192 Z", "#e63946", 5))
    face = {"skin": skin, "eyeL": (208, 256), "eyeR": (292, 256), "eye_rx": 26, "eye_ry": 28,
            "pupil_r": 11, "brow": "#c9a227", "brow_w": 11, "brow_gap": 8,
            "mouth": (250, 318), "mouth_w": 92}
    s.append(_eyes(face, expr, blink, look))
    s.append(_p("M 250,272 L 240,298 L 258,298", "none", 6))
    if mouth == 0 and expr in ("neutral", "happy", "smug"):                          # senyum lebar gigi putih
        s.append(_p("M 205,308 Q 250,350 295,308 Z", "#ffffff", 6))
        s.append(_p("M 215,319 L 285,319", "none", 3))
    else:
        s.append(_mouth(face, expr, mouth, "brad"))
    s.append(_front(locals().get("arm"), face, pose, expr, FX.get()))
    return "".join(s)


# ---------------------------------------------------------- MS. PICKETT
@character("pickett", "Ms. Pickett", {"voice": "bf_emma", "speed": 0.97, "pitch": 0.97}, "#c8a2ff")
def draw_pickett(expr, mouth, blink, pose, look):
    """Guru Max: tegas, tidak pernah tertipu oleh Max."""
    skin = "#f5cfae"
    cardigan = "#3f8f5f"
    s = []
    # rok panjang + sepatu
    s.append(_p("M 185,600 L 315,600 L 345,845 L 155,845 Z", "#5b4a7a"))
    s.append(_p("M 165,880 Q 165,850 205,848 L 240,848 L 240,880 Z", "#2b2b2b"))
    s.append(_p("M 260,848 L 295,848 Q 335,850 335,880 L 260,880 Z", "#2b2b2b"))
    # kardigan panjang di atas blus putih
    s.append(_p("M 178,410 Q 182,385 215,382 L 285,382 Q 318,385 322,410 L 330,640 L 170,640 Z", "#fafafa"))
    s.append(_p("M 178,410 Q 182,385 215,382 L 238,382 L 236,640 L 170,640 Z", cardigan))
    s.append(_p("M 262,382 L 285,382 Q 318,385 322,410 L 330,640 L 264,640 Z", cardigan))
    for y in (450, 510, 570):
        s.append(f'<circle cx="236" cy="{y}" r="6" fill="#ffd23f" stroke="{OUT}" stroke-width="4"/>')
    s.append(_p("M 218,392 Q 250,440 282,392", "none", 4))                          # kalung mutiara
    for i, x in enumerate(range(222, 282, 10)):
        y = 392 + 40 * (1 - ((x - 250) / 32) ** 2)
        s.append(f'<circle cx="{x}" cy="{y:.0f}" r="5" fill="#ffffff" stroke="{OUT}" stroke-width="2"/>')
    arm = {"shoulders": ((182, 415), (318, 415)), "arm_len": 175, "sleeve": cardigan,
                    "skin": skin, "arm_thick": 26, "hand_r": 21}
    s.append(_arms(arm, pose))
    # kepala lonjong + sanggul abu-abu
    s.append(_e(250, 92, 52, 46, "#a9a9b3"))
    s.append(_e(158, 260, 20, 26, skin) + _e(342, 260, 20, 26, skin))
    s.append(_e(250, 250, 96, 122, skin))
    s.append(_p("M 155,230 Q 150,128 250,122 Q 350,128 345,230 Q 330,170 250,168 Q 170,170 155,230 Z", "#a9a9b3"))
    face = {"skin": skin, "eyeL": (212, 245), "eyeR": (288, 245), "eye_rx": 24, "eye_ry": 26,
            "pupil_r": 10, "brow": "#6d6d78", "brow_w": 8, "brow_gap": 12,
            "mouth": (250, 335), "mouth_w": 52, "lashes": True, "lip": "#9c2f45"}
    s.append(_eyes(face, expr, blink, look))
    # kacamata cat-eye + rantai
    s.append(f'<path d="M 176,232 L 244,226 L 240,268 Q 210,276 182,262 Z M 256,226 L 324,232 L 318,262 Q 290,276 260,268 Z" fill="none" stroke="#8a2be2" stroke-width="7" stroke-linejoin="round"/>')
    s.append(f'<path d="M 244,236 L 256,236" stroke="#8a2be2" stroke-width="6"/>')
    s.append('<path d="M 178,250 Q 165,330 190,380 M 322,250 Q 335,330 310,380" fill="none" stroke="#e0b43a" stroke-width="3"/>')
    s.append(_p("M 250,270 L 242,302 L 258,302", "none", 5))
    s.append(_mouth(face, expr, mouth, "pickett"))
    s.append(_front(locals().get("arm"), face, pose, expr, FX.get()))
    return "".join(s)


# ---------------------------------------------------------------- SANTA
@character("santa", "Santa", {"voice": "am_santa", "speed": 0.95, "pitch": 0.95}, "#ff5a5a")
def draw_santa(expr, mouth, blink, pose, look):
    """Santa Claus (tamu musim Natal): ramah, gembira, sedikit capek menghadapi rencana Max."""
    skin = "#f6c7a6"
    suit = "#d62828"
    fur = "#f7f7f7"
    s = []
    # celana + sepatu bot hitam
    s.append(_p("M 150,660 L 350,660 L 345,820 L 262,820 L 250,720 L 238,820 L 155,820 Z", suit))
    s.append(_p("M 118,880 Q 118,812 160,812 L 242,812 L 242,880 Z", "#1f1f1f"))
    s.append(_p("M 258,812 L 340,812 Q 382,812 382,880 L 258,880 Z", "#1f1f1f"))
    s.append(_p("M 150,812 L 244,812 L 244,832 L 150,832 Z M 256,812 L 350,812 L 350,832 L 256,832 Z", fur, 5))
    # jas merah perut besar + bulu putih
    s.append(_p("M 140,410 Q 150,372 210,366 L 290,366 Q 350,372 360,410 Q 425,540 385,672 Q 250,712 115,672 Q 75,540 140,410 Z", suit))
    s.append(_p("M 238,370 L 262,370 L 262,690 L 238,690 Z", fur, 5))
    s.append(_p("M 112,650 Q 250,694 388,650 L 386,690 Q 250,735 114,690 Z", fur, 5))
    s.append(_p("M 118,560 Q 250,600 382,560 L 384,598 Q 250,640 116,598 Z", "#1f1f1f", 5))       # ikat pinggang
    s.append(_p("M 222,566 L 278,566 L 278,612 L 222,612 Z", "#ffd23f", 5))
    s.append(_p("M 236,578 L 264,578 L 264,600 L 236,600 Z", "#1f1f1f", 3))
    arm = {"shoulders": ((142, 418), (358, 418)), "arm_len": 205, "sleeve": suit,
           "skin": fur, "arm_thick": 40, "hand_r": 27}
    s.append(_arms(arm, pose))
    # kepala
    s.append(_e(140, 245, 22, 28, skin) + _e(360, 245, 22, 28, skin))
    s.append(_e(250, 238, 112, 118, skin))
    # janggut putih besar (mulut digambar di atasnya)
    s.append(_p("M 132,250 Q 118,330 150,380 Q 170,430 210,428 Q 230,460 250,452 Q 272,462 292,428 "
                "Q 332,430 350,380 Q 382,330 368,250 Q 345,300 300,296 Q 250,286 200,296 Q 155,300 132,250 Z", fur))
    for cx in (190, 310):                                                    # pipi merah
        s.append(f'<ellipse cx="{cx}" cy="262" rx="26" ry="16" fill="#ff8a8a" opacity="0.8"/>')
    face = {"skin": skin, "eyeL": (208, 222), "eyeR": (292, 222), "eye_rx": 24, "eye_ry": 26,
            "pupil_r": 10, "brow": "#f7f7f7", "brow_w": 16, "brow_gap": 12,
            "mouth": (250, 318), "mouth_w": 62}
    s.append(_eyes(face, expr, blink, look))
    s.append(_e(250, 268, 22, 18, "#f2a07e", 6))                             # hidung bulat
    s.append(_mouth(face, expr, mouth, "santa"))
    s.append(_p("M 250,296 Q 220,278 186,300 Q 200,312 222,306 Q 238,304 250,300 Q 262,304 278,306 "
                "Q 300,312 314,300 Q 280,278 250,296 Z", fur, 5))            # kumis
    # topi Santa + pompon
    s.append(_p("M 140,170 Q 160,60 270,62 Q 380,80 410,190 Q 420,226 440,236 L 410,250 Q 380,170 350,150 L 360,170 Z", suit))
    s.append(_p("M 128,160 Q 250,128 372,160 L 372,196 Q 250,166 128,196 Z", fur, 6))
    s.append(_e(440, 250, 28, 28, fur, 6))
    s.append(_front(locals().get("arm"), face, pose, expr, FX.get()))
    return "".join(s)


# ============================================================== RENDERING
@lru_cache(maxsize=400)   # dibatasi supaya memori GitHub tidak penuh
def render(key, expr="neutral", mouth=0, blink=False, pose="idle", look=0, scale=1.0, fx=""):
    """Kembalikan PIL.Image RGBA karakter (ukuran W x 900 * scale). Titik tengah karakter = W/2.
    fx = efek wajah sementara: '' | angry | angry2 | sweat | tears"""
    FX.v = fx
    try:
        body = CHARACTERS[key]["draw"](expr, mouth, blink, pose, look)
    finally:
        FX.v = ""
    w, h = int(W * scale), int(900 * scale)
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{-PAD} 0 {W} 900">{body}</svg>'
    png = cairosvg.svg2png(bytestring=svg.encode())
    return Image.open(io.BytesIO(png)).convert("RGBA")


if __name__ == "__main__":
    import sys
    # Lembar karakter (character sheet) untuk dicek
    sheet = Image.new("RGBA", (W * 6, 900 * 3), "#ffffff")
    keys = sys.argv[1:] or ["max", "dad", "mom"]
    sheet = Image.new("RGBA", (W * 6, 900 * len(keys)), "#ffffff")
    for r, key in enumerate(keys):
        for c, ex in enumerate(EXPRESSIONS):
            pose = ["idle", "point", "hips", "up", "point_l", "hips"][c]
            im = render(key, ex, 2 if c % 2 else 0, False, pose, 0)
            sheet.alpha_composite(im, (c * W, r * 900))
    sheet.convert("RGB").resize((W * 3, 450 * len(keys))).save("character_sheet.png")
    print("saved character_sheet.png")
