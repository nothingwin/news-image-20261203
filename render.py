#!/usr/bin/env python3
"""Render the make.fun news-image-20261203 entry: a one-day newspaper front page.

Thursday 3 December 2026. Flat vector illustration drawn with Pillow primitives
only, system fonts only, fully deterministic (no random, no time, fixed order).
Output: entry.png, 1024x1024, PNG, <= 1 MiB.
"""
import textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "entry.png"

# ---------- palette ----------
NAVY = (20, 33, 61)
NAVY2 = (28, 46, 84)
CREAM = (247, 241, 227)
PAPER = (250, 246, 236)
RED = (192, 57, 43)
RED_DK = (160, 44, 32)
GOLD = (201, 162, 39)
GOLD_LT = (226, 190, 90)
INK = (26, 26, 26)
GREY = (110, 110, 104)
SKY = (168, 205, 225)
SEA = (64, 120, 165)
SEA_DK = (44, 92, 132)
GREEN = (46, 125, 70)
ORANGE = (224, 122, 42)

# ---------- fonts (system only) ----------
FD = "/usr/share/fonts/truetype/dejavu/"
FL = "/usr/share/fonts/truetype/liberation/"


def F(path, size):
    return ImageFont.truetype(path, size)


SERIF_B = lambda s: F(FD + "DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: F(FD + "DejaVuSerif.ttf", s)
SANS_B = lambda s: F(FD + "DejaVuSans-Bold.ttf", s)
SANS = lambda s: F(FD + "DejaVuSans.ttf", s)
SANS_I = lambda s: F(FL + "LiberationSans-Italic.ttf", s)
LSERIF_B = lambda s: F(FL + "LiberationSerif-Bold.ttf", s)

# ---------- text helpers ----------


def wrap(font, text, width):
    """Greedy wrap by measured width; returns list of lines."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for w in words[1:]:
            if font.getlength(cur + " " + w) <= width:
                cur += " " + w
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def draw_wrapped(d, x, y, font, text, width, fill, leading=None, max_lines=None):
    lines = wrap(font, text, width)
    if max_lines is not None:
        lines = lines[:max_lines]
    lh = leading or int(font.size * 1.28)
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += lh
    return y


def fit_size(path_fn, text, width, start, minimum=9):
    """Largest font size (<= start) whose text fits width."""
    s = start
    while s > minimum and path_fn(s).getlength(text) > width:
        s -= 1
    return path_fn(s)


def badge(d, x, y, text, fill=RED):
    """Small rounded status badge; returns width used."""
    f = SANS_B(10)
    tw = f.getlength(text)
    w = int(tw) + 12
    h = 15
    d.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=fill)
    d.text((x + 6, y + 2), text, font=f, fill=(255, 255, 255))
    return w


def num_badge(d, x, y, n, r=13, fill=RED):
    d.ellipse([x - r, y - r, x + r, y + r], fill=fill, outline=(255, 255, 255), width=2)
    f = SANS_B(15)
    t = str(n)
    d.text((x - f.getlength(t) / 2, y - 8), t, font=f, fill=(255, 255, 255))


def rule(d, x, y, w, fill=INK, width=1):
    d.line([(x, y), (x + w, y)], fill=fill, width=width)


# ---------- canvas ----------
img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)
d.rectangle([0, 0, W - 1, H - 1], outline=INK, width=2)

# ================= HEADER =================
d.rectangle([2, 2, W - 3, 142], fill=NAVY)
d.rectangle([2, 142, W - 3, 145], fill=GOLD)
ribbon = "T H E   W O R L D   I N   O N E   D A Y"
rf = SANS_B(15)
d.text(((W - rf.getlength(ribbon)) / 2, 10), ribbon, font=rf, fill=GOLD_LT)
mf = SERIF_B(54)
title = "Thursday 3 December 2026"
d.text(((W - mf.getlength(title)) / 2, 30), title, font=mf, fill=(255, 255, 255))
sf = SERIF(16)
summary = "Ukraine counts its dead, a boat lost at sea, and the planet passes 2\u00b0C \u2014 the world in one day."
d.text(((W - sf.getlength(summary)) / 2, 94), summary, font=sf, fill=(214, 222, 235))
d.line([(24, 118), (W - 24, 118)], fill=GOLD, width=1)
df = SANS(11)
dateline = "ONE DAY  \u00b7  30 STORIES  \u00b7  THIRTEEN MAIN  \u00b7  SEVENTEEN MORE INSIDE  \u00b7  ALL VERIFIED"
d.text(((W - df.getlength(dateline)) / 2, 124), dateline, font=df, fill=(170, 182, 200))

# ================= NUMBERS STRIP =================
NY, NH = 148, 62
d.rectangle([16, NY, W - 17, NY + NH], fill=(255, 252, 244), outline=NAVY, width=2)
nf = SANS_B(11)
d.text((28, NY + 5), "THURSDAY IN NUMBERS", font=nf, fill=RED)
numbers = [
    ("25", "killed in Ukraine strikes"),
    ("224", "feared dead at sea"),
    ("2\u00b0C", "Nov. above pre-industrial"),
    ("19M", "severely hungry in Sudan"),
    ("3,915", "declared dead in Nepal"),
    ("\u2212208", "Dow futures"),
]
cell_w = (W - 32) / 6
for i, (num, cap) in enumerate(numbers):
    cx = 16 + i * cell_w
    nfont = fit_size(SERIF_B, num, cell_w - 16, 26)
    d.text((cx + (cell_w - nfont.getlength(num)) / 2, NY + 20), num, font=nfont, fill=NAVY)
    cfont = SANS(10)
    for j, ln in enumerate(wrap(cfont, cap, cell_w - 14)):
        d.text((cx + (cell_w - cfont.getlength(ln)) / 2, NY + 46 + j * 12), ln, font=cfont, fill=INK)
    if i:
        d.line([(cx, NY + 22), (cx, NY + NH - 6)], fill=(200, 190, 170), width=1)

# ================= STORY SCENES =================
# Each scene function draws inside box (x, y, w, h) on draw object.


def scene_kyiv(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(52, 74, 110))
    dr.ellipse([x + w - 52, y + 10, x + w - 22, y + 40], fill=GOLD_LT)
    # skyline
    for bx, bw, bh, col in [(0, 46, 46, (30, 44, 66)), (50, 34, 62, (38, 54, 80)),
                            (88, 40, 38, (30, 44, 66)), (132, 30, 56, (38, 54, 80)),
                            (166, 44, 44, (30, 44, 66)), (214, 36, 60, (38, 54, 80)),
                            (248, 40, 40, (30, 44, 66))]:
        dr.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=col)
    # gold dome church
    dr.rectangle([x + 96, y + h - 78, x + 118, y + h - 40], fill=(226, 190, 90))
    dr.ellipse([x + 94, y + h - 96, x + 120, y + h - 72], fill=GOLD)
    dr.rectangle([x + 105, y + h - 108, x + 109, y + h - 96], fill=GOLD)
    # smoke
    for sx, sy, sr in [(x + 30, y + 22, 12), (x + 48, y + 12, 15), (x + 66, y + 24, 10),
                       (x + 240, y + 18, 13), (x + 258, y + 30, 10)]:
        dr.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(150, 150, 148))
    # red flash
    dr.polygon([(x + 180, y + 30), (x + 196, y + 52), (x + 172, y + 52)], fill=RED)


def scene_boat(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=SKY)
    dr.ellipse([x + w - 46, y + 8, x + w - 18, y + 36], fill=(250, 220, 120))
    dr.rectangle([x, y + h * 0.55, x + w, y + h], fill=SEA)
    for wy in (0.60, 0.72, 0.84):
        yy = y + h * wy
        for wx in range(0, int(w), 34):
            dr.arc([x + wx, yy, x + wx + 30, yy + 14], 180, 360, fill=(255, 255, 255), width=3)
    # boat hull
    dr.polygon([(x + w * 0.28, y + h * 0.42), (x + w * 0.72, y + h * 0.42),
                (x + w * 0.62, y + h * 0.62), (x + w * 0.38, y + h * 0.62)], fill=(176, 92, 30))
    dr.rectangle([x + w * 0.47, y + h * 0.20, x + w * 0.50, y + h * 0.42], fill=(90, 60, 40))
    dr.polygon([(x + w * 0.50, y + h * 0.20), (x + w * 0.50, y + h * 0.38),
                (x + w * 0.68, y + h * 0.38)], fill=(240, 240, 235))


def scene_climate(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(238, 226, 200))
    # globe
    cx, cy, r = x + w * 0.30, y + h * 0.52, 34
    dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=SEA)
    dr.ellipse([cx - r + 8, cy - r + 10, cx - r + 26, cy - r + 26], fill=GREEN)
    dr.ellipse([cx + 2, cy + 4, cx + 24, cy + 22], fill=GREEN)
    dr.ellipse([cx - 6, cy + 16, cx + 12, cy + 30], fill=GREEN)
    # thermometer
    tx = x + w * 0.68
    dr.rounded_rectangle([tx - 9, y + 12, tx + 9, y + h - 26], radius=9, fill=(255, 255, 255), outline=INK, width=2)
    dr.rectangle([tx - 5, y + h - 52, tx + 5, y + h - 30], fill=RED)
    dr.ellipse([tx - 16, y + h - 40, tx + 16, y + h - 8], fill=RED, outline=INK, width=2)
    for i, lab in enumerate(["3\u00b0", "2\u00b0", "1\u00b0"]):
        yy = y + 18 + i * 18
        dr.line([(tx + 12, yy), (tx + 20, yy)], fill=INK, width=2)
        dr.text((tx + 24, yy - 6), lab, font=SANS_B(10), fill=INK)
    dr.line([(tx - 14, y + 36), (tx + 14, y + 36)], fill=RED, width=2)


def scene_diplomacy(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(238, 232, 214))
    # China flag (shifted up to make room for a readable train)
    dr.rectangle([x + 18, y + 12, x + 108, y + 60], fill=(222, 41, 16))
    dr.polygon([(x + 30, y + 20), (x + 33, y + 28), (x + 41, y + 28), (x + 35, y + 33),
                (x + 37, y + 41), (x + 30, y + 36), (x + 23, y + 41), (x + 25, y + 33),
                (x + 19, y + 28), (x + 27, y + 28)], fill=GOLD_LT)
    # North Korea flag strip
    dr.rectangle([x + 130, y + 24, x + w - 18, y + 60], fill=(255, 255, 255), outline=INK, width=1)
    dr.rectangle([x + 130, y + 24, x + w - 18, y + 36], fill=(0, 66, 146))
    dr.rectangle([x + 130, y + 48, x + w - 18, y + 60], fill=(0, 66, 146))
    dr.ellipse([x + 152, y + 28, x + 184, y + 56], fill=RED)
    dr.polygon([(x + 168, y + 32), (x + 170, y + 38), (x + 176, y + 38), (x + 171, y + 42),
                (x + 173, y + 48), (x + 168, y + 44), (x + 163, y + 48), (x + 165, y + 42),
                (x + 160, y + 38), (x + 166, y + 38)], fill=(255, 255, 255))
    # two-car train: engine + carriage, windows, wheels, rail
    for cx0, cx1 in [(x + w * 0.28, x + w * 0.48), (x + w * 0.52, x + w * 0.72)]:
        dr.rectangle([cx0, y + h - 34, cx1, y + h - 10], fill=NAVY)
        dr.rectangle([cx0, y + h - 34, cx1, y + h - 30], fill=GOLD)
        for wx in (cx0 + 5, cx0 + 17, cx0 + 29):
            if wx + 8 <= cx1:
                dr.rectangle([wx, y + h - 26, wx + 8, y + h - 18], fill=(240, 235, 220))
    for wx in (x + w * 0.32, x + w * 0.44, x + w * 0.56, x + w * 0.68):
        dr.ellipse([wx - 4, y + h - 10, wx + 4, y + h - 2], fill=INK)
    dr.line([(x + 8, y + h - 4), (x + w - 8, y + h - 4)], fill=INK, width=3)


def scene_riyadh(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(214, 190, 150))
    # tower
    tx = x + w * 0.42
    dr.polygon([(tx - 26, y + h), (tx - 20, y + 14), (tx + 20, y + 14), (tx + 26, y + h)], fill=(70, 90, 120))
    for wy in range(22, int(h) - 8, 12):
        dr.line([(tx - 22, y + wy), (tx + 22, y + wy)], fill=(150, 175, 200), width=2)
    dr.rectangle([tx - 30, y + h - 8, tx + 30, y + h], fill=(50, 60, 70))
    # debris burst
    bx, by = x + w * 0.72, y + 30
    for ang in range(0, 360, 45):
        import math
        dx = int(20 * math.cos(math.radians(ang)))
        dy = int(20 * math.sin(math.radians(ang)))
        dr.line([(bx, by), (bx + dx, by + dy)], fill=ORANGE, width=3)
    dr.ellipse([bx - 9, by - 9, bx + 9, by + 9], fill=RED)
    dr.ellipse([x + w * 0.12, y + 18, x + w * 0.12 + 22, y + 40], fill=(150, 150, 148))


def scene_nvidia(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(30, 44, 66))
    # capitol dome
    dr.ellipse([x + w * 0.36, y + 8, x + w * 0.64, y + 34], fill=(240, 240, 235))
    dr.rectangle([x + w * 0.34, y + 30, x + w * 0.66, y + h - 18], fill=(240, 240, 235))
    dr.rectangle([x + w * 0.30, y + h - 18, x + w * 0.70, y + h - 10], fill=(240, 240, 235))
    # chip
    cx, cy = x + w * 0.78, y + h * 0.62
    dr.rectangle([cx - 24, cy - 24, cx + 24, cy + 24], fill=(118, 185, 0), outline=(255, 255, 255), width=2)
    dr.rectangle([cx - 12, cy - 12, cx + 12, cy + 12], fill=(30, 44, 66))
    for px in (-24, -8, 8, 24):
        dr.line([(cx + px, cy - 32), (cx + px, cy - 24)], fill=(255, 255, 255), width=2)
        dr.line([(cx + px, cy + 24), (cx + px, cy + 32)], fill=(255, 255, 255), width=2)


def scene_tanker(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=SKY)
    dr.rectangle([x, y + h * 0.62, x + w, y + h], fill=SEA_DK)
    for wy in (0.70, 0.84):
        yy = y + h * wy
        for wx in range(0, int(w), 30):
            dr.arc([x + wx, yy, x + wx + 26, yy + 12], 180, 360, fill=(255, 255, 255), width=2)
    # tanker
    dr.rectangle([x + w * 0.14, y + h * 0.44, x + w * 0.62, y + h * 0.62], fill=(60, 60, 62))
    dr.rectangle([x + w * 0.52, y + h * 0.32, x + w * 0.62, y + h * 0.44], fill=(220, 220, 215))
    dr.rectangle([x + w * 0.18, y + h * 0.36, x + w * 0.48, y + h * 0.44], fill=(176, 92, 30))
    # explosion + mine
    ex, ey = x + w * 0.78, y + h * 0.34
    dr.ellipse([ex - 18, ey - 14, ex + 18, ey + 14], fill=ORANGE)
    dr.ellipse([ex - 9, ey - 8, ex + 9, ey + 8], fill=(250, 220, 120))
    mx, my = x + w * 0.80, y + h * 0.72
    dr.ellipse([mx - 9, my - 9, mx + 9, my + 9], fill=INK)
    for ang in range(0, 360, 45):
        import math
        dx = int(13 * math.cos(math.radians(ang)))
        dy = int(13 * math.sin(math.radians(ang)))
        dr.line([(mx, my), (mx + dx, my + dy)], fill=INK, width=2)


def scene_church(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(238, 228, 204))
    # church
    dr.rectangle([x + w * 0.30, y + h * 0.38, x + w * 0.70, y + h * 0.86], fill=(240, 235, 220), outline=INK, width=2)
    dr.polygon([(x + w * 0.26, y + h * 0.38), (x + w * 0.50, y + h * 0.14), (x + w * 0.74, y + h * 0.38)], fill=RED_DK)
    dr.rectangle([x + w * 0.485, y + h * 0.02, x + w * 0.515, y + h * 0.14], fill=GOLD)
    dr.rectangle([x + w * 0.45, y + h * 0.06, x + w * 0.55, y + h * 0.09], fill=GOLD)
    dr.rectangle([x + w * 0.45, y + h * 0.62, x + w * 0.55, y + h * 0.86], fill=(90, 60, 40))
    dr.ellipse([x + w * 0.38, y + h * 0.48, x + w * 0.44, y + h * 0.58], fill=SKY, outline=INK, width=1)
    dr.ellipse([x + w * 0.56, y + h * 0.48, x + w * 0.62, y + h * 0.58], fill=SKY, outline=INK, width=1)
    # dove
    dx, dy = x + w * 0.84, y + h * 0.24
    dr.ellipse([dx - 12, dy - 6, dx + 12, dy + 6], fill=(255, 255, 255))
    dr.polygon([(dx - 12, dy), (dx - 24, dy - 8), (dx - 22, dy + 2)], fill=(255, 255, 255))
    dr.ellipse([dx + 8, dy - 8, dx + 14, dy - 2], fill=(255, 255, 255))
    # olive branch
    dr.line([(x + 12, y + h - 12), (x + 46, y + h - 26)], fill=GREEN, width=3)
    for ox, oy in [(18, -14), (28, -18), (38, -22)]:
        dr.ellipse([x + ox, y + h + oy, x + ox + 10, y + h + oy + 6], fill=GREEN)


def scene_haiti(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(214, 232, 214))
    dr.polygon([(x, y + h), (x + w * 0.30, y + h * 0.30), (x + w * 0.55, y + h)], fill=(90, 140, 90))
    dr.polygon([(x + w * 0.35, y + h), (x + w * 0.68, y + h * 0.18), (x + w, y + h)], fill=(60, 110, 70))
    dr.ellipse([x + w * 0.78, y + 8, x + w * 0.78 + 22, y + 30], fill=(250, 220, 120))
    # shield (enlarged so the H reads at grid scale)
    sx, sy = x + w * 0.48, y + h * 0.52
    dr.polygon([(sx - 26, sy - 20), (sx + 26, sy - 20), (sx + 26, sy + 8), (sx, sy + 32), (sx - 26, sy + 8)], fill=NAVY, outline=GOLD, width=2)
    dr.text((sx - 7, sy - 12), "H", font=SANS_B(20), fill=(255, 255, 255))
    # Haiti bicolor flag (blue over red) on pole
    dr.rectangle([x + w * 0.14, y + h * 0.38, x + w * 0.14 + 3, y + h * 0.86], fill=INK)
    dr.rectangle([x + w * 0.14 + 3, y + h * 0.38, x + w * 0.14 + 36, y + h * 0.49], fill=(0, 66, 146))
    dr.rectangle([x + w * 0.14 + 3, y + h * 0.49, x + w * 0.14 + 36, y + h * 0.60], fill=(222, 41, 16))
    dr.rectangle([x + w * 0.14 + 3, y + h * 0.38, x + w * 0.14 + 36, y + h * 0.60], outline=INK, width=1)


def scene_space(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(16, 24, 48))
    for sx, sy in [(12, 10), (40, 26), (70, 8), (150, 14), (172, 30), (30, 44)]:
        dr.ellipse([x + sx, y + sy, x + sx + 3, y + sy + 3], fill=(255, 255, 255))
    # Earth arc
    dr.ellipse([x - 30, y + h - 30, x + w * 0.55, y + h + 70], fill=SEA)
    dr.arc([x - 30, y + h - 30, x + w * 0.55, y + h + 70], 270, 360, fill=GREEN, width=10)
    # spacecraft with trail
    sx0, sy0 = x + w * 0.60, y + h * 0.30
    dr.line([(x + w * 0.18, y + h * 0.78), (sx0, sy0)], fill=GOLD_LT, width=3)
    dr.polygon([(sx0, sy0 - 12), (sx0 + 26, sy0), (sx0, sy0 + 12), (sx0 - 8, sy0)], fill=(240, 240, 235))
    dr.rectangle([sx0 - 20, sy0 - 4, sx0 - 8, sy0 + 4], fill=GOLD)
    dr.ellipse([sx0 + 2, sy0 - 3, sx0 + 8, sy0 + 3], fill=SKY)


def scene_hunger(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(238, 222, 186))
    # cracked earth
    dr.rectangle([x, y + h * 0.55, x + w, y + h], fill=(196, 150, 96))
    dr.line([(x + 20, y + h * 0.55), (x + 60, y + h * 0.75), (x + 50, y + h)], fill=(120, 80, 50), width=3)
    dr.line([(x + 110, y + h * 0.55), (x + 90, y + h * 0.72), (x + 130, y + h)], fill=(120, 80, 50), width=3)
    dr.line([(x + 150, y + h * 0.60), (x + 170, y + h * 0.80)], fill=(120, 80, 50), width=3)
    # empty bowl
    bx, by = x + w * 0.30, y + h * 0.52
    dr.pieslice([bx - 34, by - 18, bx + 34, by + 18], 0, 180, fill=(200, 60, 40))
    dr.rectangle([bx - 34, by - 18, bx + 34, by - 10], fill=(200, 60, 40))
    # wheat stalk
    wx = x + w * 0.78
    dr.line([(wx, y + h * 0.30), (wx, y + h * 0.86)], fill=GREEN, width=3)
    for i in range(4):
        yy = y + h * 0.32 + i * 12
        dr.ellipse([wx - 12, yy, wx - 2, yy + 8], fill=GOLD)
        dr.ellipse([wx + 2, yy, wx + 12, yy + 8], fill=GOLD)
    dr.ellipse([x + w * 0.10, y + 10, x + w * 0.10 + 24, y + 34], fill=(250, 220, 120))


def scene_nepal(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(200, 220, 232))
    # Himalaya
    dr.polygon([(x, y + h * 0.62), (x + w * 0.28, y + h * 0.14), (x + w * 0.52, y + h * 0.62)], fill=(90, 100, 120))
    dr.polygon([(x + w * 0.24, y + h * 0.62), (x + w * 0.55, y + h * 0.06), (x + w * 0.82, y + h * 0.62)], fill=(70, 80, 100))
    dr.polygon([(x + w * 0.28 - 12, y + h * 0.14 + 18), (x + w * 0.28, y + h * 0.14), (x + w * 0.28 + 12, y + h * 0.14 + 18), (x + w * 0.28 + 4, y + h * 0.14 + 14), (x + w * 0.28 - 4, y + h * 0.14 + 14)], fill=(255, 255, 255))
    dr.polygon([(x + w * 0.55 - 12, y + h * 0.06 + 16), (x + w * 0.55, y + h * 0.06), (x + w * 0.55 + 12, y + h * 0.06 + 16), (x + w * 0.55 + 4, y + h * 0.06 + 12), (x + w * 0.55 - 4, y + h * 0.06 + 12)], fill=(255, 255, 255))
    # flooded house: drawn first so the water overlaps its lower half;
    # bigger body, door + window, crisp waterline across the front
    hx = x + w * 0.10
    dr.rectangle([hx, y + h * 0.40, hx + 52, y + h * 0.74], fill=(176, 120, 70))
    dr.polygon([(hx - 4, y + h * 0.40), (hx + 26, y + h * 0.24), (hx + 56, y + h * 0.40)], fill=RED_DK)
    dr.rectangle([hx + 21, y + h * 0.52, hx + 31, y + h * 0.74], fill=(90, 60, 40))
    dr.rectangle([hx + 6, y + h * 0.46, hx + 14, y + h * 0.56], fill=(240, 235, 220), outline=INK, width=1)
    # flood water
    dr.rectangle([x, y + h * 0.62, x + w, y + h], fill=SEA)
    dr.line([(x, y + h * 0.62), (x + w, y + h * 0.62)], fill=(255, 255, 255), width=2)
    for wy in (0.70, 0.84):
        yy = y + h * wy
        for wx in range(0, int(w), 30):
            dr.arc([x + wx, yy, x + wx + 26, yy + 12], 180, 360, fill=(255, 255, 255), width=2)


def scene_markets(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(240, 240, 234))
    # candlesticks falling
    base = y + h - 14
    for i, (ch, cl) in enumerate([(10, 26), (18, 34), (26, 42), (34, 50), (42, 58)]):
        cx = x + 22 + i * 30
        dr.line([(cx, y + ch), (cx, y + cl + 10)], fill=INK, width=2)
        dr.rectangle([cx - 7, y + ch + 4, cx + 7, y + cl], fill=RED)
    # down arrow
    dr.line([(x + 12, y + 12), (x + w - 30, y + h - 22)], fill=RED_DK, width=4)
    dr.polygon([(x + w - 34, y + h - 30), (x + w - 8, y + h - 30), (x + w - 8, y + h - 8)], fill=RED_DK)
    # -208 label moved to top-right clear space (was colliding with the number badge)
    dr.text((x + 132, y + 2), "\u2212208", font=SANS_B(16), fill=RED_DK)


SCENES = {1: scene_kyiv, 2: scene_boat, 3: scene_climate, 4: scene_diplomacy,
          5: scene_riyadh, 6: scene_nvidia, 7: scene_tanker, 8: scene_church,
          9: scene_haiti, 10: scene_space, 11: scene_hunger, 12: scene_nepal,
          13: scene_markets}

SCENE_H = 96  # scenes are composed at this height, then scaled to fit


def draw_scene(n, x, y, w, h):
    """Render scene n into a temp image at SCENE_H and paste scaled to (w, h)."""
    tmp = Image.new("RGB", (w, SCENE_H))
    tdr = ImageDraw.Draw(tmp)
    SCENES[n](tdr, 0, 0, w, SCENE_H)
    if h != SCENE_H:
        tmp = tmp.resize((w, h), Image.LANCZOS)
    img.paste(tmp, (x, y))

# ================= STORY DATA =================
# (label, headline, body, why, source, badge)
STORIES = {
    1: ("UKRAINE \u00b7 WAR", "25 killed as Russian strikes hit Ukraine",
        "Russian strikes on Wednesday killed 25 people across several cities. "
        "The German embassy and the National Opera in Kyiv were damaged, and a "
        "strike on a mall in Obolon on Thursday killed 4.",
        "Germany summoned Russia's ambassador after its embassy was hit.",
        "BBC / Reuters", "CONFIRMED"),
    2: ("ATLANTIC \u00b7 MIGRATION", "Up to 224 feared dead at sea",
        "A migrant boat from Senegal bound for the Canary Islands is feared to "
        "have lost up to 224 people. About 395 were on board; 171 survived.",
        "One of the deadliest Atlantic crossings of the year.",
        "BBC", "REPORTED"),
    3: ("CLIMATE \u00b7 RECORD", "November passes 2\u00b0C for the first time",
        "November was the first month more than 2\u00b0C above pre-industrial "
        "levels. El Ni\u00f1o will continue into March, the WMO says.",
        "The planet's hottest threshold has now been crossed in a single month.",
        "Copernicus via AFP; WMO", "REPORTED"),
    4: ("ASIA \u00b7 DIPLOMACY", "Kim ends state visit to China",
        "Kim Jong Un ended a state visit to China and returned home on Thursday.",
        "A rare trip abroad for Kim.",
        "Yonhap / NIS", "REPORTED"),
    5: ("SAUDI ARABIA \u00b7 SECURITY", "Missile debris hits Riyadh tower",
        "Debris from an intercepted Houthi missile hit an office tower in Riyadh, "
        "injuring 4 people.",
        "War in Yemen reaches Riyadh.",
        "Arab News / SPA", "CONFIRMED"),
    6: ("USA \u00b7 TECH", "Nvidia chief grilled on chips and China",
        "Nvidia CEO Jensen Huang faced the US Senate Banking Committee over "
        "chips and China.",
        "Washington weighs AI chip curbs.",
        "Al Jazeera", "TODAY"),
    7: ("IRAN \u00b7 GULF", "Tanker ablaze after Hormuz mine strike",
        "A tanker exploded and caught fire on a sea mine in the Strait of Hormuz "
        "(IRGC claim).",
        "Iran vowed to break the US blockade.",
        "Reuters", "REPORTED"),
    8: ("VATICAN \u00b7 WEST BANK", "Pope condemns Taybeh church attack",
        "Pope Leo XIV condemned the attack on a church in Taybeh, West Bank.",
        "Attacks on Christian sites alarm.",
        "AP", "CONFIRMED"),
    9: ("HAITI \u00b7 SECURITY", "El Salvador retakes gang land in Haiti",
        "El Salvadoran forces retook gang-held territory in Haiti near "
        "Port-au-Prince.",
        "A rare win against Haiti's gangs.",
        "France 24", "REPORTED"),
    10: ("SPACE \u00b7 FLYBY", "Europa Clipper slingshots past Earth",
        "Europa Clipper passed Earth at 20:14 UTC, about 3,200 km up, on its way "
        "to Jupiter.",
        "Gravity steers the road to Europa.",
        "NASA JPL", "FORECAST"),
    11: ("AFRICA \u00b7 HUNGER", "Famine risk rises across Africa",
        "UN: famine risk rising in Africa \u2014 Sudan 19 million severely hungry, "
        "Somalia 1.5 million.",
        "Millions pushed towards starvation.",
        "UN", "OFFICIAL"),
    12: ("NEPAL \u00b7 DISASTER", "3,915 flood missing declared dead",
        "3,915 people missing since the August floods were declared dead.",
        "Nepal closes its worst flood toll.",
        "Annapurna / AP", "OFFICIAL"),
    13: ("MARKETS \u00b7 STOCKS", "Wall Street futures fall; Salesforce \u221210%",
        "Wall Street futures fell, Dow futures \u2212208, and Salesforce fell 10% "
        "after hours.",
        "Markets open lower.",
        "Investopedia", "REPORTED"),
}

# ================= BIG STORIES 1-3 =================
BIG_Y = 218
BIG_H = 244
BIG_W = 318
GAP = 10
for idx, n in enumerate((1, 2, 3)):
    x = 16 + idx * (BIG_W + GAP)
    label, headline, body, why, source, bdg = STORIES[n]
    # scene
    draw_scene(n, x, BIG_Y, BIG_W, 80)
    d.rectangle([x, BIG_Y, x + BIG_W - 1, BIG_Y + 79], outline=INK, width=1)
    num_badge(d, x + 16, BIG_Y + 16, n)
    y = BIG_Y + 88
    d.text((x, y), label, font=SANS_B(11), fill=RED)
    y += 14
    y = draw_wrapped(d, x, y, LSERIF_B(19), headline, BIG_W, INK, leading=21, max_lines=2)
    y += 3
    y = draw_wrapped(d, x, y, SANS(12), body, BIG_W, (50, 50, 48), leading=13, max_lines=4)
    y += 3
    d.text((x, y), "WHY IT MATTERS", font=SANS_B(10), fill=(140, 110, 20))
    y += 13
    y = draw_wrapped(d, x, y, SANS_I(11), why, BIG_W, (70, 70, 66), leading=12, max_lines=2)
    # source + badge pinned at bottom of block
    sy = BIG_Y + BIG_H - 15
    d.text((x, sy), "Source: " + source, font=SANS(10), fill=GREY)
    badge(d, x + BIG_W - 86, sy - 2, bdg)
    if idx < 2:
        d.line([(x + BIG_W + 5, BIG_Y), (x + BIG_W + 5, BIG_Y + BIG_H)], fill=(200, 190, 170), width=1)

# ================= GRID STORIES 4-13 =================
GRID_Y = 470
GRID_W = 186
GRID_H = 142
GRID_GAP = 9
for row in range(2):
    for col in range(5):
        n = 4 + row * 5 + col
        x = 16 + col * (GRID_W + GRID_GAP)
        y0 = GRID_Y + row * (GRID_H + 8)
        label, headline, body, why, source, bdg = STORIES[n]
        draw_scene(n, x, y0, GRID_W, 38)
        d.rectangle([x, y0, x + GRID_W - 1, y0 + 37], outline=INK, width=1)
        num_badge(d, x + 13, y0 + 14, n, r=11)
        y = y0 + 43
        d.text((x, y), label, font=SANS_B(9), fill=RED)
        y += 11
        y = draw_wrapped(d, x, y, LSERIF_B(13), headline, GRID_W, INK, leading=13, max_lines=2)
        y += 1
        y = draw_wrapped(d, x, y, SANS(11), body, GRID_W, (50, 50, 48), leading=11, max_lines=3)
        y += 2
        wf = fit_size(SANS_I, "WHY: " + why, GRID_W, 10, 8)
        d.text((x, y), "WHY: " + why, font=wf, fill=(70, 70, 66))
        sy = y0 + GRID_H - 11
        d.text((x, sy), "Source: " + source, font=SANS(9), fill=GREY)
        badge(d, x + GRID_W - 62, sy - 2, bdg)

# ================= MAP + LEGEND =================
MAP_Y = 770
MAP_H = 96
d.rectangle([16, MAP_Y, W - 17, MAP_Y + MAP_H], fill=(255, 252, 244), outline=NAVY, width=2)
d.text((28, MAP_Y + 5), "WHERE IT HAPPENED", font=SANS_B(12), fill=NAVY)
d.text((648, MAP_Y + 5), "PINS 1\u201313 \u2014 THE MAIN STORIES", font=SANS_B(11), fill=NAVY)

# --- world map: detailed coastlines (equirectangular, lon -170..190, lat -56..82) ---
MX, MY, MW, MH = 28, MAP_Y + 20, 600, 70


def proj(lon, lat):
    px = MX + (lon + 170) / 360.0 * MW
    py = MY + (82 - lat) / 138.0 * MH
    return (px, py)


d.rectangle([MX, MY, MX + MW, MY + MH], fill=(196, 222, 238))
CONTINENTS = [
    # North America: Pacific coast down to Panama, Atlantic coast back up,
    # smooth Arctic coast (a Hudson Bay notch was tried and read as a crack)
    [(-168, 66), (-163, 60), (-158, 58), (-153, 58), (-147, 61), (-140, 60),
     (-135, 58), (-130, 54), (-126, 49), (-124, 43), (-121, 37), (-117, 33),
     (-112, 29), (-109, 25), (-105, 20), (-100, 18), (-95, 16), (-91, 14),
     (-87, 13), (-83, 9), (-79, 9), (-80, 8), (-82, 9), (-84, 10), (-86, 13),
     (-88, 16), (-90, 18), (-91, 19), (-94, 19), (-97, 22), (-97, 26),
     (-94, 29), (-90, 30), (-86, 30), (-83, 30), (-81, 26), (-80, 28),
     (-79, 32), (-76, 35), (-74, 39), (-71, 41), (-69, 44), (-66, 45),
     (-61, 46), (-56, 47), (-53, 48), (-55, 51), (-57, 53), (-60, 55),
     (-64, 58), (-70, 61), (-76, 62), (-82, 64), (-88, 65), (-94, 66),
     (-100, 68), (-106, 68), (-112, 69), (-118, 69), (-124, 70), (-130, 70),
     (-136, 70), (-142, 70), (-148, 70), (-154, 71), (-160, 71), (-166, 68)],
    # South America
    [(-79, 9), (-77, 7), (-75, 10), (-72, 11), (-68, 11), (-64, 10), (-61, 9),
     (-58, 8), (-54, 6), (-51, 4), (-50, 0), (-44, -3), (-38, -5), (-35, -8),
     (-37, -12), (-39, -15), (-40, -20), (-42, -23), (-48, -27), (-53, -33),
     (-57, -38), (-62, -41), (-65, -45), (-67, -49), (-69, -52), (-71, -54),
     (-74, -52), (-73, -47), (-73, -42), (-73, -37), (-72, -32), (-71, -27),
     (-70, -22), (-70, -18), (-75, -15), (-78, -10), (-81, -6), (-81, -2),
     (-80, 2), (-79, 6)],
    # Africa
    [(-17, 15), (-17, 20), (-15, 24), (-10, 29), (-6, 33), (-2, 35), (3, 37),
     (10, 37), (12, 34), (19, 32), (25, 32), (30, 31), (32, 31), (34, 28),
     (37, 22), (39, 18), (41, 14), (43, 11), (46, 11), (51, 11), (51, 7),
     (48, 2), (46, -2), (41, -4), (40, -10), (39, -15), (36, -20), (35, -24),
     (32, -28), (28, -32), (20, -35), (17, -32), (15, -27), (13, -22),
     (12, -18), (12, -12), (9, -4), (9, 0), (6, 4), (2, 6), (-4, 5), (-8, 5),
     (-12, 8), (-15, 11)],
    # Eurasia: Atlantic coast, Scandinavia, Arctic coast, Pacific coast,
    # SE Asia, India, Arabia, Mediterranean north shore back to Iberia
    [(-10, 37), (-9, 38), (-9, 43), (-2, 44), (-1, 46), (-2, 48), (0, 50),
     (2, 51), (4, 53), (7, 54), (8, 57), (10, 59), (12, 56), (18, 56),
     (21, 55), (24, 58), (21, 59), (18, 61), (12, 62), (8, 63), (12, 66),
     (16, 68), (20, 70), (25, 71), (30, 70), (35, 68), (40, 67), (45, 68),
     (50, 68), (55, 69), (60, 69), (66, 69), (70, 72), (75, 73), (80, 73),
     (85, 74), (90, 74), (95, 74), (100, 73), (105, 74), (110, 74), (115, 73),
     (120, 73), (125, 72), (130, 72), (135, 71), (140, 72), (145, 72),
     (150, 71), (155, 70), (160, 69), (165, 67), (170, 66), (175, 66),
     (178, 65), (173, 64), (170, 60), (163, 60), (158, 56), (156, 51),
     (142, 50), (141, 45), (138, 40), (135, 35), (130, 33), (127, 35),
     (126, 38), (122, 40), (120, 37), (122, 32), (120, 28), (115, 22),
     (110, 20), (108, 18), (106, 10), (104, 8), (100, 8), (98, 10), (95, 16),
     (92, 21), (90, 22), (88, 21), (86, 20), (83, 17), (80, 13), (77, 8),
     (75, 10), (73, 15), (72, 20), (70, 22), (67, 24), (64, 25), (61, 25),
     (57, 26), (55, 25), (58, 23), (55, 17), (52, 15), (48, 14), (44, 13),
     (42, 15), (40, 20), (38, 24), (36, 28), (35, 29), (35, 32), (36, 36),
     (33, 36), (30, 36), (27, 37), (23, 40), (22, 40), (19, 42), (15, 44),
     (12, 44), (8, 44), (3, 43), (0, 40), (-2, 37), (-6, 36), (-9, 37)],
    # Australia
    [(114, -22), (118, -20), (122, -14), (126, -14), (132, -12), (136, -12),
     (142, -11), (146, -16), (146, -19), (150, -22), (153, -27), (153, -32),
     (150, -37), (146, -39), (140, -38), (137, -35), (132, -32), (129, -32),
     (126, -32), (124, -33), (120, -34), (115, -35), (113, -26), (113, -22)],
]
ISLANDS = [
    # Greenland
    [(-55, 60), (-52, 64), (-54, 69), (-58, 73), (-56, 77), (-50, 80),
     (-42, 81), (-33, 82), (-25, 81), (-20, 76), (-22, 71), (-28, 68),
     (-35, 66), (-42, 64), (-48, 61)],
    # Madagascar
    [(44, -16), (47, -15), (50, -16), (50, -20), (47, -24), (44, -25),
     (43, -21), (43, -17)],
    # United Kingdom
    [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (0, 55), (1, 52), (-1, 50)],
    # Iceland
    [(-22, 64), (-18, 63), (-14, 64), (-15, 66), (-20, 66)],
    # Japan
    [(130, 31), (133, 34), (136, 35), (139, 37), (141, 40), (143, 43),
     (145, 44), (142, 42), (140, 38), (137, 36), (134, 34), (131, 32)],
    # Sumatra, Borneo, New Guinea, Java
    [(95, 5), (99, 3), (102, 0), (105, -4), (106, -6), (102, -5), (98, -1),
     (95, 3)],
    [(109, 1), (112, 3), (116, 5), (118, 2), (117, -2), (114, -4), (110, -3),
     (109, 0)],
    [(131, -1), (136, -2), (141, -4), (146, -7), (150, -9), (147, -9),
     (142, -7), (137, -4), (132, -2)],
    [(105, -6), (109, -7), (113, -8), (114, -7), (110, -6), (106, -6)],
    # New Zealand
    [(167, -45), (170, -42), (174, -40), (177, -38), (175, -41), (172, -43),
     (168, -46)],
]
for poly in CONTINENTS + ISLANDS:
    d.polygon([proj(lon, lat) for lon, lat in poly], fill=(226, 214, 178), outline=(150, 140, 115))

PINS = [
    (1, 30, 50, 0, -24), (2, -20, 15, 0, -14), (3, 6, 46, -18, 10),
    (4, 116, 40, 0, -14), (5, 47, 25, 26, -20), (6, -77, 39, -17, -9),
    (7, 56, 26, 24, 18), (8, 35, 32, -28, 4), (9, -72, 18.5, 0, 8),
    (10, -30, 30, -14, -8), (11, 30, 13, 4, 0), (12, 84, 28, 0, -14),
    (13, -74, 41, 15, -11),
]
for n, lon, lat, dx, dy in PINS:
    px, py = proj(lon, lat)
    num_badge(d, px + dx, py + dy, n, r=9)

# pin legend, two columns
LEGEND = [
    "1 Kyiv, Ukraine", "2 Atlantic, off Senegal", "3 Geneva", "4 Beijing",
    "5 Riyadh", "6 Washington DC", "7 Strait of Hormuz", "8 Taybeh, West Bank",
    "9 Port-au-Prince", "10 Mid-Atlantic", "11 Sudan", "12 Nepal", "13 New York",
]
lf = SANS(10)
for i, item in enumerate(LEGEND):
    lx = 648 + (i // 7) * 180
    ly = MAP_Y + 22 + (i % 7) * 10
    d.text((lx, ly), item, font=lf, fill=INK)

# ================= ALSO ON THURSDAY \u2014 17 MORE =================
ALSO_Y = 874
d.text((16, ALSO_Y), "ALSO ON THURSDAY \u2014 17 MORE", font=SANS_B(12), fill=RED)
ALSO = [
    "Winter storm floods 20,000+ tents in Gaza",
    "Japan rejects China's East China Sea claim (SCMP)",
    "Epstein files bill passes unanimously in US Senate",
    "Rajya Sabha passes bill to expand parliament to 850 seats",
    "M5.3 earthquake in Mackay, Australia",
    "Hasina on returning to Bangladesh",
    "ECOWAS $873m",
    "Australia heatwave 40\u00b0C",
    "Brent $95.53",
    "US general: about 500 troops could deploy to Gaza within 60 days (AP)",
    "Nobel Peace Prize head J\u00f8rgen Watne Frydnes ousted; Labour declined a second term (AP)",
    "Israel PM-elect Eisenkot back on track to unseat Netanyahu as allies break ranks (Just Security)",
    "Houthi strike on Saudi military base killed 4 Syrian officers, incl. navy commander (AP)",
    "Venezuela's Edmundo Gonz\u00e1lez to return from exile after 2 years (AP)",
    "Ukraine says it struck the Taneco oil refinery in Tatarstan, over 1,000 km from the front",
    "US-backed deal for Lukoil's international assets could bring in $3.5bn+ for the US (AP)",
    "Major US tech firms \u2014 OpenAI, Anthropic, Google \u2014 backed the US call to upgrade digital security systems (AP)",
]
af = SANS(10)
COLS = [ALSO[0:8], ALSO[8:13], ALSO[13:17]]
for ci, col in enumerate(COLS):
    cx = 16 + ci * 332
    cy = ALSO_Y + 18
    for item in col:
        cy = draw_wrapped(d, cx, cy, af, "\u2022  " + item, 304, INK, leading=11)
        cy += 0

# ================= FOOTER =================
FY = 997
d.rectangle([16, FY, W - 17, FY + 20], fill=RED)
ff = fit_size(SANS_B, "NOT 3 DECEMBER, LEFT OUT: Kim Keon Hee sentence upheld 19 Nov \u00b7 "
                      "Fort Hood execution delayed 1 Dec \u00b7 UAE left the Sudan Quad 2 Dec \u00b7 "
                      "Bougainville vote in PNG 2 Dec", W - 48, 11, 9)
leftout = ("NOT 3 DECEMBER, LEFT OUT: Kim Keon Hee sentence upheld 19 Nov \u00b7 "
           "Fort Hood execution delayed 1 Dec \u00b7 UAE left the Sudan Quad 2 Dec \u00b7 "
           "Bougainville vote in PNG 2 Dec")
d.text(((W - ff.getlength(leftout)) / 2, FY + 1), leftout, font=ff, fill=(255, 255, 255))
fn = SANS(9)
foot = ("Every story above happened or was first reported on Thursday 3 December 2026. "
        "Scenes are illustrations drawn for this page, not photographs. Sources named on each story.")
d.text(((W - fn.getlength(foot)) / 2, FY + 11), foot, font=fn, fill=(235, 225, 215))

img.save(OUT, format="PNG", optimize=False)
print("saved", OUT, img.size)
