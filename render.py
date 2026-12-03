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
    # China flag
    dr.rectangle([x + 18, y + 18, x + 108, y + 66], fill=(222, 41, 16))
    dr.polygon([(x + 30, y + 26), (x + 33, y + 34), (x + 41, y + 34), (x + 35, y + 39),
                (x + 37, y + 47), (x + 30, y + 42), (x + 23, y + 47), (x + 25, y + 39),
                (x + 19, y + 34), (x + 27, y + 34)], fill=GOLD_LT)
    # North Korea flag strip
    dr.rectangle([x + 130, y + 30, x + w - 18, y + 66], fill=(255, 255, 255), outline=INK, width=1)
    dr.rectangle([x + 130, y + 30, x + w - 18, y + 42], fill=(0, 66, 146))
    dr.rectangle([x + 130, y + 54, x + w - 18, y + 66], fill=(0, 66, 146))
    dr.ellipse([x + 152, y + 34, x + 184, y + 62], fill=RED)
    dr.polygon([(x + 168, y + 38), (x + 170, y + 44), (x + 176, y + 44), (x + 171, y + 48),
                (x + 173, y + 54), (x + 168, y + 50), (x + 163, y + 54), (x + 165, y + 48),
                (x + 160, y + 44), (x + 166, y + 44)], fill=(255, 255, 255))
    # train line
    dr.line([(x + 10, y + h - 14), (x + w - 10, y + h - 14)], fill=INK, width=3)
    dr.rectangle([x + w * 0.42, y + h - 30, x + w * 0.58, y + h - 14], fill=NAVY)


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
    # shield
    sx, sy = x + w * 0.48, y + h * 0.52
    dr.polygon([(sx - 18, sy - 14), (sx + 18, sy - 14), (sx + 18, sy + 6), (sx, sy + 22), (sx - 18, sy + 6)], fill=NAVY, outline=GOLD, width=2)
    dr.text((sx - 5, sy - 8), "H", font=SANS_B(13), fill=(255, 255, 255))
    # flag pole
    dr.rectangle([x + w * 0.14, y + h * 0.42, x + w * 0.14 + 3, y + h * 0.86], fill=INK)
    dr.polygon([(x + w * 0.14 + 3, y + h * 0.42), (x + w * 0.14 + 30, y + h * 0.48), (x + w * 0.14 + 3, y + h * 0.55)], fill=(0, 66, 146))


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
    # flood water + house
    dr.rectangle([x, y + h * 0.62, x + w, y + h], fill=SEA)
    for wy in (0.70, 0.84):
        yy = y + h * wy
        for wx in range(0, int(w), 30):
            dr.arc([x + wx, yy, x + wx + 26, yy + 12], 180, 360, fill=(255, 255, 255), width=2)
    dr.rectangle([x + w * 0.14, y + h * 0.44, x + w * 0.14 + 34, y + h * 0.64], fill=(176, 120, 70))
    dr.polygon([(x + w * 0.14 - 4, y + h * 0.44), (x + w * 0.14 + 17, y + h * 0.32), (x + w * 0.14 + 38, y + h * 0.44)], fill=RED_DK)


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
    dr.text((x + 12, y + 6), "\u2212208", font=SANS_B(16), fill=RED_DK)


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
    1: ("UKRAINE \u00b7 WAR", "25 killed as Russian strikes hit Kyiv",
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
        draw_scene(n, x, y0, GRID_W, 34)
        d.rectangle([x, y0, x + GRID_W - 1, y0 + 33], outline=INK, width=1)
        num_badge(d, x + 13, y0 + 12, n, r=11)
        y = y0 + 39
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

# --- simplified world map (equirectangular, lon -170..190, lat -56..82) ---
MX, MY, MW, MH = 28, MAP_Y + 20, 600, 70


def proj(lon, lat):
    px = MX + (lon + 170) / 360.0 * MW
    py = MY + (82 - lat) / 138.0 * MH
    return (px, py)


d.rectangle([MX, MY, MX + MW, MY + MH], fill=(196, 222, 238))
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-75, 73), (-60, 62), (-55, 47),
     (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 16), (-105, 20), (-117, 32),
     (-125, 40), (-125, 49), (-150, 60)],
    # South America
    [(-80, 10), (-62, 10), (-52, 5), (-35, -8), (-40, -20), (-48, -28), (-58, -35),
     (-65, -41), (-70, -52), (-73, -37), (-70, -20), (-77, -12), (-81, -4)],
    # Africa
    [(-17, 15), (-10, 31), (10, 37), (20, 32), (32, 31), (43, 12), (51, 11),
     (48, -1), (40, -10), (35, -18), (32, -29), (19, -35), (12, -18), (9, -1), (-8, 4)],
    # Eurasia
    [(-10, 36), (-9, 43), (0, 46), (3, 51), (8, 57), (18, 56), (21, 55), (28, 71),
     (40, 68), (60, 69), (80, 73), (110, 74), (140, 72), (160, 69), (178, 65),
     (162, 60), (142, 52), (135, 43), (127, 40), (120, 32), (108, 20), (100, 8),
     (92, 16), (80, 13), (72, 20), (66, 25), (57, 26), (50, 29), (44, 29), (35, 36),
     (30, 36), (23, 40), (19, 42), (12, 44), (3, 43), (-2, 37)],
    # Australia
    [(114, -22), (122, -14), (132, -12), (142, -11), (146, -19), (153, -27),
     (150, -37), (140, -38), (129, -32), (115, -35)],
]
for poly in CONTINENTS:
    d.polygon([proj(lon, lat) for lon, lat in poly], fill=(226, 214, 178), outline=(150, 140, 115))

PINS = [
    (1, 30, 50, 0, -16), (2, -20, 15, 0, -14), (3, 6, 46, -18, 10),
    (4, 116, 40, 0, -14), (5, 47, 25, 20, -14), (6, -77, 39, -17, -9),
    (7, 56, 26, 18, 12), (8, 35, 32, -20, -4), (9, -72, 18.5, 0, 8),
    (10, -30, 30, -14, -8), (11, 30, 13, -20, 10), (12, 84, 28, 0, -14),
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
COLS = [ALSO[0:6], ALSO[6:12], ALSO[12:17]]
for ci, col in enumerate(COLS):
    cx = 16 + ci * 332
    cy = ALSO_Y + 18
    for item in col:
        cy = draw_wrapped(d, cx, cy, af, "\u2022  " + item, 320, INK, leading=11)
        cy += 0

# ================= FOOTER =================
FY = 1002
d.rectangle([16, FY, W - 17, H - 2], fill=RED)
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
