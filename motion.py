"""
Gerakan badan bergaya kartun potongan (mirip South Park) untuk Shorts & episode panjang.

Desain karakter TIDAK diubah: gambar karakter dari characters.py hanya digeser,
dimiringkan, dan sedikit dipencet/ditarik (squash & stretch) per frame.

Yang ditangani di sini:
  - napas pelan saat diam, badan bergoyang & condong ke lawan bicara saat bicara
  - gaya sesuai emosi: marah (gemetar + condong), senang (lompat kecil), sedih (lesu),
    kaget (badan memanjang sesaat), sok (condong ke belakang)
  - efek wajah otomatis: marah = pipi merah + uap, kaget = keringat, sedih = air mata
  - berjalan masuk di awal adegan, aksi "enter" / "exit" (masuk / keluar adegan)
  - aksi "jump" (lompat), "fall" (jatuh terjengkang), "tremble" (gemetar ketakutan)
  - pose "wave" (melambai) dianimasikan
"""
import math

from PIL import Image

import characters

ACTIONS = ["jump", "shake", "fall", "tremble", "enter", "exit"]
LINE_POSES = ["idle", "point", "up", "hips", "shrug", "wave", "facepalm", "headgrab"]


def _ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


class Motion:
    def __init__(self, scenes, events, scene_starts, width, scale_of, walk_time=0.8, px=1.0):
        """scale_of(si) -> skala karakter di adegan si. px = faktor ukuran gerakan (piksel)."""
        self.W, self.px, self.walk = width, px, walk_time
        self.scale_of = scale_of
        self.last_expr = {}
        self.walks = {}                     # (si, key) -> [(t0, 'in'|'out')]
        for si, sc in enumerate(scenes):
            evs = [e for e in events if e["scene"] == si]
            k = 0
            for key in sc["cast"]:
                mine = [e for e in evs if e["who"] == key]
                lst = []
                visible = not (mine and mine[0].get("action") == "enter")
                if visible:                                  # masuk otomatis di awal adegan
                    lst.append((scene_starts[si] + 0.15 * k, "in"))
                    k += 1
                for e in mine:
                    if not visible:                          # bicara saat di luar layar -> masuk dulu
                        lst.append((e["start"], "in"))
                        visible = True
                    if e.get("action") == "exit":
                        lst.append((e["end"] + 0.1, "out"))
                        visible = False
                self.walks[(si, key)] = lst

    # ------------------------------------------------------------------
    def compute(self, t, si, key, cx, scale, ev, expr, pose, listener_x):
        """Hitung gerakan satu karakter pada waktu t. Hasil: dict atau None (tidak terlihat)."""
        px = self.px
        ph = sum(map(ord, key)) * 0.7
        dirl = 1 if listener_x is not None and listener_x > cx else (-1 if listener_x is not None else 0)
        m = {"x": cx, "dy": 0.0, "sx": 1.0, "sy": 1.0, "ang": 0.0, "look": None, "pose": pose, "fx": ""}

        # --- berjalan masuk / keluar
        walk = None
        for t0, kind in self.walks.get((si, key), []):
            if t0 <= t:
                walk = (t0, kind)
        half = characters.W * scale / 2
        edge = -half - 10 if cx < self.W / 2 else self.W + half + 10
        if walk is None:
            return None                     # belum masuk adegan
        t0, kind = walk
        p = (t - t0) / self.walk
        if kind == "out" and p >= 1:
            return None
        if p < 1:
            if kind == "in":
                m["x"] = edge + (cx - edge) * p
                m["look"] = 1 if cx > edge else -1
            else:
                m["x"] = cx + (edge - cx) * p
                m["look"] = 1 if edge > cx else -1
            tau = t - t0
            m["dy"] -= 16 * px * abs(math.sin(2 * math.pi * 1.5 * tau))
            m["ang"] = 5 * math.sin(2 * math.pi * 1.5 * tau)
            m["pose"] = "idle"
            return m

        # --- napas & goyang pelan
        m["dy"] -= 3 * px * (1 + math.sin(2 * math.pi * 0.4 * t + ph))     # napas pelan (geser saja, murah)

        # --- ekspresi berubah -> catat waktunya (untuk efek kaget)
        le = self.last_expr.get(key)
        if le is None or le[0] != expr:
            self.last_expr[key] = le = (expr, t)
        expr_t = t - le[1]

        mine = ev is not None and ev["who"] == key
        speaking = mine and ev["start"] <= t < ev["end"]
        bob = 0.0
        if speaking:
            tau = t - ev["start"]
            bob = abs(math.sin(2 * math.pi * 1.8 * tau))
            m["dy"] -= 12 * px * bob
            m["sy"] += 0.03 * bob
            m["sx"] -= 0.02 * bob
            m["ang"] += -dirl * 2.5 + 2.0 * math.sin(2 * math.pi * 0.9 * tau + ph)

        # --- gaya sesuai emosi
        if expr == "angry":
            m["fx"] = "angry" if int(t / 0.3) % 2 == 0 else "angry2"
            if speaking:
                m["x"] += 4 * px * math.sin(2 * math.pi * 13 * t)
                m["ang"] += -dirl * 3
        elif expr == "happy" and speaking:
            m["dy"] -= 8 * px * bob
        elif expr == "sad":
            m["fx"] = "tears"
            m["sy"] *= 0.97
            m["sx"] *= 1.01
        elif expr == "shocked":
            m["fx"] = "sweat"
            if expr_t < 0.35:
                k = 1 - expr_t / 0.35
                m["sy"] += 0.10 * k
                m["sx"] -= 0.06 * k
        elif expr == "smug":
            m["ang"] += dirl * 2.5

        # --- aksi milik baris ini
        act = ev.get("action") if mine else None
        if mine:
            tau = t - ev["start"]
            if act == "jump":
                if tau < 0.6:
                    m["dy"] -= 150 * px * math.sin(math.pi * tau / 0.6)
                    m["sy"] += 0.08
                    m["sx"] -= 0.05
                elif tau < 0.75:
                    m["sy"] -= 0.10
                    m["sx"] += 0.07
            elif act == "tremble" and t < ev["end"] + 0.3:
                m["x"] += 7 * px * math.sin(2 * math.pi * 17 * t)
                m["fx"] = m["fx"] or "sweat"
            elif act == "fall":
                # jatuh ke arah tengah layar; kaki digeser ke pinggir supaya kepala tetap terlihat
                tc = 1 if cx < self.W / 2 else -1            # arah tengah layar
                body = 820 * scale * 0.95
                lo, hi = 40 - tc * body, self.W - 40 - tc * body
                fx_ = min(max(cx, min(lo, hi)), max(lo, hi))
                down_end = ev["end"] + 0.5
                k = 0.0
                if t < down_end:
                    k = _ease(tau / 0.3)
                elif t < down_end + 0.3:
                    k = 1 - _ease((t - down_end) / 0.3)
                    m["dy"] -= 30 * px * math.sin(math.pi * (t - down_end) / 0.3)
                m["ang"] = -tc * 82 * k
                m["x"] = cx + (fx_ - cx) * k
                m["fx"] = "sweat" if k > 0.5 else m["fx"]
        # --- pose melambai dianimasikan
        if m["pose"] == "wave" and int(t / 0.18) % 2:
            m["pose"] = "wave2"
        return m


def apply(img, scale, m):
    """Terapkan squash/stretch + kemiringan (satu transformasi affine, cepat).
    Hasil (gambar, anchor_x, anchor_y) dengan anchor = titik kaki."""
    w, h = img.size
    px, py = w / 2, 880 * scale
    sx, sy, ang = m["sx"], m["sy"], m["ang"]
    if abs(sx - 1) < 0.004 and abs(sy - 1) < 0.004 and abs(ang) < 0.3:
        return img, px, py                     # tidak ada perubahan berarti -> lewati (hemat waktu)
    if abs(ang) > 12:                          # miring besar (jatuh): pakai kanvas lebih besar
        side = int(2 * max(w, h))
        canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
        canvas.alpha_composite(img, (int(side / 2 - px), int(side / 2 - py)))
        img, px, py, w, h = canvas, side / 2, side / 2, side, side
    th = math.radians(ang)
    c, s = math.cos(th), math.sin(th)
    a, b = c / sx, -s / sx
    d, e = s / sy, c / sy
    data = (a, b, px - a * px - b * py, d, e, py - d * px - e * py)
    return img.transform((w, h), Image.AFFINE, data, resample=Image.BILINEAR), px, py
