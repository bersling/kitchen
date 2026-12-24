"""Inked SVG drawings: exact shapes with a slight wobble in every stroke."""
import math
import random


def wobble(points, seed, amp=1.2, step=9.0):
    rnd = random.Random(seed)
    phases = [rnd.uniform(0, 6.283) for _ in range(3)]
    freqs = [0.031, 0.067, 0.143]
    pts, dist = [], 0.0
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        seg = math.hypot(x1 - x0, y1 - y0)
        n = max(1, int(seg / step))
        nx, ny = (-(y1 - y0) / seg, (x1 - x0) / seg) if seg else (0, 0)
        for i in range(n):
            f = i / n
            d = dist + seg * f
            off = amp * sum(math.sin(d * fr + ph) / (k + 1) for k, (fr, ph) in enumerate(zip(freqs, phases)))
            pts.append((x0 + (x1 - x0) * f + nx * off, y0 + (y1 - y0) * f + ny * off))
        dist += seg
    pts.append(points[-1])
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)


class Ink:
    """Collects strokes. Every stroke gets its own seed, so a rebuild gives the same drawing."""

    def __init__(self, seed):
        self.seed, self.out = seed * 1000, []

    def line(self, *pts, cls="ink", amp=1.2, step=9.0):
        self.seed += 1
        self.out.append(f'<path class="{cls}" d="{wobble(pts, self.seed, amp, step)}"/>')

    def rect(self, x0, y0, x1, y1, cls="ink", over=2.5):
        """Four strokes that overshoot their corners a little."""
        o = over
        d = []
        for a, b in [((x0 - o, y0), (x1 + o, y0)), ((x1, y0 - o), (x1, y1 + o)),
                     ((x1 + o, y1), (x0 - o, y1)), ((x0, y1 + o), (x0, y0 - o))]:
            self.seed += 1
            d.append(wobble([a, b], self.seed, 0.9))
        self.out.append(f'<path class="{cls}" d="{" ".join(d)}"/>')

    def oval(self, cx, cy, rx, ry=None, cls="ink", start=-0.4, turn=6.5):
        ry = rx if ry is None else ry
        rnd = random.Random(self.seed)
        self.seed += 1
        n = max(16, int((rx + ry) * 0.8))
        p1, p2 = rnd.uniform(0, 6.283), rnd.uniform(0, 6.283)
        pts = []
        for i in range(n + 1):
            a = start + turn * i / n
            k = 1 + 0.018 * math.sin(2 * a + p1) + 0.012 * math.sin(3 * a + p2) + 0.012 * i / n
            pts.append(f"{cx + rx * k * math.cos(a):.1f} {cy + ry * k * math.sin(a):.1f}")
        self.out.append(f'<path class="{cls}" d="M{" L".join(pts)}"/>')

    def arc(self, cx, cy, rx, ry, a0=180, a1=360, cls="ink"):
        """Part of an oval, angles in degrees, 270 is the top."""
        n = max(12, int((rx + ry) * abs(a1 - a0) / 500))
        pts = []
        for i in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * i / n)
            k = 1 + 0.015 * math.sin(3 * a + self.seed)
            pts.append(f"{cx + rx * k * math.cos(a):.1f} {cy + ry * k * math.sin(a):.1f}")
        self.seed += 1
        self.out.append(f'<path class="{cls}" d="M{" L".join(pts)}"/>')

    def wave(self, x, y, length, cls="orange", vertical=True, size=5, turns=2.5):
        n = max(24, int(length))
        pts = []
        for i in range(n + 1):
            t = i / n
            off = size * math.sin(t * turns * 6.283)
            pts.append((x + off, y - length * t) if vertical else (x + length * t, y + off))
        self.out.append(f'<path class="{cls}" d="M{" L".join(f"{a:.1f} {b:.1f}" for a, b in pts)}"/>')

    def knob(self, cx, cy, r, angle=-90, cls="ink"):
        self.oval(cx, cy, r, cls=cls)
        a = math.radians(angle)
        self.line((cx + r * .25 * math.cos(a), cy + r * .25 * math.sin(a)),
                  (cx + r * .85 * math.cos(a), cy + r * .85 * math.sin(a)), cls=cls, amp=.3)

    def text(self, x, y, s, cls="", size=18, anchor="middle"):
        self.out.append(f'<text class="{cls}" x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}">{s}</text>')

    def svg(self, w, h, label="", cls="drawing"):
        a11y = f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
        return f'<svg class="{cls}" viewBox="0 0 {w} {h}" {a11y}>{"".join(self.out)}</svg>'


def rule(seed=1, cls="rule"):
    d = wobble([(4, 7), (996, 7)], seed, amp=1.3, step=14)
    return f'<svg class="{cls}" viewBox="0 0 1000 14" preserveAspectRatio="none" aria-hidden="true"><path d="{d}"/></svg>'


def frame(seed):
    rnd = random.Random(seed)
    j = lambda: rnd.uniform(-2, 2)
    sides = [[(-2 + j(), 2 + j()), (302 + j(), 2 + j())], [(298 + j(), -2 + j()), (298 + j(), 252 + j())],
             [(302 + j(), 248 + j()), (-2 + j(), 248 + j())], [(2 + j(), 252 + j()), (2 + j(), -2 + j())]]
    d = " ".join(wobble(s, seed * 7 + i, amp=1.0, step=12) for i, s in enumerate(sides))
    return f'<svg class="frame" viewBox="0 0 300 250" preserveAspectRatio="none" aria-hidden="true"><path d="{d}"/></svg>'


# ------------------------------------------------------------------ the four appliances (320 x 250)

def mikrowelle():
    k = Ink(1)
    k.rect(18, 34, 302, 218)
    k.line((18, 80), (302, 80))
    k.knob(52, 57, 13, -40)
    k.knob(268, 57, 13, -120)
    k.rect(112, 45, 208, 70, cls="ink thin", over=1.5)
    k.text(160, 64, "400 W", size=17)
    k.line((70, 92), (250, 92), cls="ink", amp=.6)
    k.rect(38, 104, 282, 206, cls="ink thin")
    k.oval(160, 188, 84, 9)
    k.oval(160, 178, 40, 7, cls="ink thin")
    k.arc(160, 177, 31, 24, 183, 357)
    for x, y in ((146, 166), (158, 160), (170, 167), (156, 171), (178, 172)):
        k.line((x, y), (x + 5, y - 2), cls="ink thin", amp=.1)
    for x in (78, 160, 242):
        k.wave(x, 142, 28)
    return k


def geschirrspueler():
    k = Ink(2)
    k.rect(48, 14, 272, 178)
    # upper basket with glasses
    k.line((62, 50), (66, 82), (254, 82), (258, 50), cls="ink thin")
    for x in (84, 116, 148):
        k.line((x, 76), (x - 3, 46), (x + 21, 46), (x + 18, 76), (x, 76), cls="ink")
    k.oval(200, 64, 14, 12)
    k.line((213, 58), (222, 60), (221, 69), (212, 71), cls="ink thin", amp=.4)
    # lower basket with plates
    k.line((60, 116), (66, 160), (254, 160), (260, 116), cls="ink thin")
    for x in (88, 112, 136, 160):
        k.oval(x, 134, 9, 22)
    k.line((206, 156), (206, 137), cls="ink", amp=.4)
    k.oval(206, 130, 5, 7)
    k.line((228, 156), (228, 134), cls="ink", amp=.4)
    k.line((223, 122), (223, 134), (233, 134), (233, 122), cls="ink thin", amp=.2)
    # spray arm between the baskets, water in blue
    k.line((110, 98), (210, 98), cls="ink")
    for x, dx in ((122, -8), (146, -4), (174, 4), (198, 8)):
        k.line((x, 95), (x + dx, 86), cls="blue", amp=.3)
        k.line((x, 102), (x + dx, 109), cls="blue", amp=.3)
    # open door
    k.line((48, 178), (20, 232), (300, 232), (272, 178))
    k.line((30, 214), (290, 214), cls="ink thin")
    k.text(160, 229, "3:30", size=14)
    return k


def backofen():
    k = Ink(3)
    k.rect(22, 14, 298, 236)
    k.line((22, 58), (298, 58))
    k.knob(56, 36, 13, -60)
    k.knob(264, 36, 13, -100)
    k.rect(114, 24, 206, 49, cls="ink thin", over=1.5)
    k.text(160, 43, "180 °C", size=17)
    k.line((66, 70), (254, 70), cls="ink", amp=.6)
    k.rect(44, 84, 276, 222, cls="ink thin")
    for y in (108, 132, 156, 180, 204):
        k.line((44, y), (56, y), cls="ink thin", amp=.2)
        k.line((264, y), (276, y), cls="ink thin", amp=.2)
    k.line((52, 180), (268, 180), cls="ink")
    # a gugelhupf on the rack
    k.arc(160, 178, 46, 44, 180, 360)
    k.line((114, 178), (206, 178), cls="ink", amp=.6)
    k.oval(160, 139, 13, 4, cls="ink thin")
    k.arc(160, 178, 28, 38, 180, 243, cls="ink thin")
    k.arc(160, 178, 28, 38, 360, 297, cls="ink thin")
    k.line((160, 176), (160, 145), cls="ink thin", amp=.4)
    for x in (84, 160, 236):
        k.wave(x, 122, 26)
    return k


def kochfeld():
    k = Ink(4)
    k.rect(30, 12, 290, 178)
    for x, y in ((88, 54), (232, 54), (232, 130)):
        k.oval(x, y, 29, 27, cls="ink")
    for r in (29, 21, 13):
        k.oval(88, 130, r, r * .93, cls="orange")
    k.text(160, 150, "P 9 9 P", size=13)
    k.text(160, 168, "P 7 9 P", size=13)
    k.rect(48, 194, 272, 238)
    for x, a in ((84, 40), (135, -90), (186, -90), (237, -90)):
        k.knob(x, 216, 13, a, cls="orange" if x == 84 else "ink")
    return k


DEVICES = {"mikrowelle": mikrowelle, "geschirrspueler": geschirrspueler, "backofen": backofen, "kochfeld": kochfeld}


# ------------------------------------------------------------------ figures inside the guides

def fig_watt():
    """Power ladder of the microwave."""
    k = Ink(11)
    rows = [("100 bis 200 W", 200, "auftauen, Schokolade und Butter schmelzen"), ("300 bis 400 W", 400, "Heikles, Babynahrung"),
            ("500 bis 700 W", 700, "Teller, Gemüse, Eintopf, Fertiggerichte"), ("800 W", 800, "Reis, Popcorn"),
            ("900 bis 1000 W", 1000, "Getränke und Suppe")]
    for i, (w, v, what) in enumerate(rows):
        y = 20 + i * 80
        k.text(2, y, w, size=20, anchor="start")
        x1 = 4 + 352 * v / 1000
        cls = "orange fat" if v >= 700 else "blue fat"
        k.line((4, y + 13), (x1, y + 13), cls=cls, amp=1.0)
        k.line((4, y + 18), (x1 - 5, y + 18), cls=cls, amp=1.4)
        k.text(2, y + 37, what, size=17, anchor="start", cls="soft")
    return k.svg(362, 386, "Leistung: 100 bis 200 Watt zum Auftauen und Schmelzen, 300 bis 400 für Heikles, 500 bis 700 für Teller "
                 "und Gemüse, 800 für Reis und Popcorn, 900 bis 1000 für Getränke und Suppe", "figure")


def fig_level():
    """Rack levels of the oven, counted from the bottom."""
    k = Ink(12)
    k.rect(40, 12, 300, 292)
    rows = {5: ("Toast", "Grill"), 4: ("zweites Blech", "Heissluft"), 3: ("Lasagne", "Feuchte Umluft"),
            2: ("Guetsli, Biskuit", "Heissluft"), 1: ("knuspriger Boden", "Unterhitze")}
    for n, (food, func) in rows.items():
        y = 292 - n * 50
        cls = "orange" if n in (2, 4) else "ink thin"
        k.line((44, y), (296, y), cls=cls)
        k.text(20, y + 7, str(n), size=24, cls="blue-text")
        k.text(170, y - 8, food, size=20)
        k.text(316, y + 6, func, size=17, anchor="start", cls="soft")
    return k.svg(450, 304, "Einschubebenen von unten gezählt: 1 Unterhitze, 2 Heissluft mit einem Blech, 3 Lasagne mit Feuchter Umluft, "
                 "2 und 4 Heissluft mit zwei Blechen, 5 Toast unter dem Grill", "figure")


def fig_knobs():
    """Which knob belongs to which zone."""
    k = Ink(13)
    k.rect(50, 10, 430, 230)
    zones = [(135, 170, "1", "orange"), (135, 68, "2", "ink"), (345, 68, "3", "ink"), (345, 170, "4", "blue")]
    for x, y, n, cls in zones:
        k.oval(x, y, 42, 40, cls=cls)
        k.text(x, y + 11, n, size=32, cls={"orange": "orange-text", "blue": "blue-text"}.get(cls, ""))
    k.text(240, 74, "hinten", size=22, cls="soft")
    k.text(240, 178, "vorne", size=22, cls="soft")
    k.rect(50, 256, 430, 346)
    for i, (x, cls) in enumerate(((105, "orange"), (195, "ink"), (285, "ink"), (375, "blue"))):
        k.knob(x, 288, 20, cls=cls)
        k.text(x, 334, str(i + 1), size=24, cls={"orange": "orange-text", "blue": "blue-text"}.get(cls, ""))
    return k.svg(480, 356, "Drehknöpfe von links nach rechts: 1 vorne links, 2 hinten links, 3 hinten rechts, 4 vorne rechts", "figure")


def fig_filter():
    """The three filter parts of the dishwasher."""
    k = Ink(14)
    k.line((112, 14), (112, 40), (102, 31), cls="orange", amp=.4)
    k.line((112, 40), (122, 31), cls="orange", amp=.4)
    k.line((86, 52), (90, 118), (134, 118), (138, 52), cls="ink")
    k.oval(112, 52, 26, 8)
    for y in (68, 82, 96, 110):
        k.line((90, y), (134, y), cls="ink thin", amp=.8)
    k.text(168, 92, "C, der Becher", size=19, anchor="start")
    k.line((74, 140), (80, 188), (144, 188), (150, 140), cls="ink")
    k.oval(112, 140, 38, 10)
    k.text(168, 172, "B, der Feinfilter", size=19, anchor="start")
    k.oval(112, 224, 90, 20)
    k.oval(112, 224, 34, 8, cls="ink thin")
    k.text(214, 231, "A, das flache Sieb", size=19, anchor="start")
    return k.svg(380, 254, "Filter von oben nach unten: Becher C, Feinfilter B, flaches Sieb A", "figure")


# ------------------------------------------------------------------ small display symbols (40 x 40)

def sym(name):
    k = Ink(30 + sum(map(ord, name)))
    if name in ("trocknen", "nichttrocknen"):
        for x in (12, 20, 28):
            k.wave(x, 32, 24, cls="ink", size=2.5, turns=1.5)
        if name == "nichttrocknen":
            k.line((6, 34), (34, 6), cls="orange", amp=.4)
    elif name == "salz":
        k.out.append('<path class="ink" d="M28 12 C24 6 11 7 12 14 C13 21 28 18 28 26 C28 33 14 33 11 27"/>')
        k.line((28, 12), (29, 5), cls="ink", amp=.2)
        k.line((11, 27), (10, 34), cls="ink", amp=.2)
    elif name == "klarspueler":
        for i in range(8):
            a = i * math.pi / 4
            k.line((20 + 6 * math.cos(a), 20 + 6 * math.sin(a)), (20 + 14 * math.cos(a), 20 + 14 * math.sin(a)), cls="ink", amp=.2)
    elif name == "machinecare":
        k.line((14, 8), (32, 8), (32, 32), (18, 32), cls="orange", amp=.4)
        k.line((14, 8), (14, 20), cls="orange", amp=.3)
        k.line((8, 28), (16, 28), cls="orange", amp=.2)
        k.line((12, 24), (12, 32), cls="orange", amp=.2)
    elif name == "rinse":
        for i in range(3):
            k.line((10 + i * 8, 10 - i), (14 + i * 8, 32 - i * 5), cls="blue", amp=.4)
    return k.svg(40, 40, cls="sym")
