#!/usr/bin/env python3
"""THE SATURDAY GLOBE - one broadsheet front page summing up the world news
of Saturday 28 November 2026. Pure Pillow drawing, no network, deterministic:
same input -> same bytes every run. Run: python3 build.py  ->  entry.png
(1024x1024, under 1 MiB). Sources and facts: see stories.md."""

import os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# ---- palette: newsprint cream, ink navy, crimson, ochre, teal ----------------
PAPER = (247, 241, 227)
PAPER2 = (241, 233, 214)
INK = (22, 22, 22)
NAVY = (20, 33, 61)
CRIMSON = (180, 35, 24)
CRIMSON_D = (140, 24, 16)
OCHRE = (217, 164, 65)
TEAL = (14, 124, 123)
SLATE = (46, 90, 136)
GREY = (90, 86, 76)
LIGHT_GREY = (200, 194, 178)
SKY = (168, 205, 225)
SKY_DUSK = (38, 52, 92)
CREAM_CARD = (252, 248, 238)

FD = "/usr/share/fonts/truetype/dejavu"
FL = "/usr/share/fonts/truetype/liberation"


def font(name, size):
    for base in (FD, FL):
        p = os.path.join(base, name)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: font("DejaVuSerif.ttf", s)
SERIF_I = lambda s: font("LiberationSerif-Italic.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)


def wrap(d, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if d.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def para(d, x, y, text, fnt, max_w, fill=INK, leading=None, max_lines=None):
    """Draw wrapped paragraph; returns y after the last line."""
    lines = wrap(d, text, fnt, max_w)
    if max_lines:
        lines = lines[:max_lines]
    lh = leading or int(fnt.size * 1.22)
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def rule(d, x0, y, x1, fill=INK, w=2):
    d.line([(x0, y), (x1, y)], fill=fill, width=w)


def card(d, x, y, w, h, fill=CREAM_CARD, outline=INK, ow=1):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=fill, outline=outline, width=ow)


def badge(d, x, y, text, fnt, fg=(255, 255, 255), bg=CRIMSON, pad=5):
    tw = d.textlength(text, font=fnt)
    d.rounded_rectangle([x, y, x + tw + 2 * pad, y + fnt.size + 2 * pad],
                        radius=4, fill=bg)
    d.text((x + pad, y + pad - 1), text, font=fnt, fill=fg)
    return x + tw + 2 * pad


def tag(d, x, y, text, fnt, fill=CRIMSON):
    d.text((x, y), text, font=fnt, fill=fill)
    return x + d.textlength(text, font=fnt)


# ---- dotted world map: coarse land mask, 56 cols x 26 rows ------------------
# Columns span lon -180..180, rows span lat 80..-60. Hand-drawn from geography.
MAP_ROWS = [
    "..#####....########.....####..................#################",
    "..#######..##########...#####.................################",
    "...##################....####....#######.....#################",
    "...###################...###...#########....##################",
    ".....#################........##########..#################..",
    "........###############........##########..###############....",
    ".........##############.........#########...#############..##..",
    "..........############..........#########...############...##..",
    "...........#######..........##########....###########........",
    "...........#####............##########....##########.........",
    "............###.............##########....#########..........",
    ".............##.............##########.....########..........",
    "..............##............###########....########..........",
    "................####........##########.....#########.........",
    "................#####.......#########......##########........",
    "................######......########.......###########.......",
    "................######......#######.........####....###.......",
    ".................#####......######..........##########.......",
    ".................####.......#####...........##########.......",
    "..................###.......####............#########........",
    "..................##........###.............####.....##......",
    "..................##............................##..##......",
    "..................#................................##......",
    "..................#........................................",
    "..................#........................................",
    "............................................................",
]


def map_xy(mx, my, mw, mh, lat, lon):
    return (mx + int((lon + 180.0) / 360.0 * mw),
            my + int((80.0 - lat) / 140.0 * mh))


def draw_map(d, mx, my, mw, mh, pins):
    """Dotted world map with numbered red pins. pins: [(lat, lon, n), ...]."""
    d.rectangle([mx, my, mx + mw - 1, my + mh - 1], fill=(226, 236, 242))
    cols, rows = 56, 26
    cw, ch = mw / cols, mh / rows
    for r, row in enumerate(MAP_ROWS):
        for c, ch_ in enumerate(row[:cols]):
            if ch_ == "#":
                cx, cy = mx + c * cw + cw / 2, my + r * ch + ch / 2
                d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=NAVY)
    for lat, lon, n in pins:
        px, py = map_xy(mx, my, mw, mh, lat, lon)
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=CRIMSON,
                  outline=(255, 255, 255), width=2)
        t = str(n)
        d.text((px - d.textlength(t, font=SANS_B(10)) / 2, py - 6),
               t, font=SANS_B(10), fill=(255, 255, 255))


# ---- flat illustrated scenes (all drawn, no photos) --------------------------
def scene_school_kunar(d, x, y, w, h):
    """Mountain valley, schoolhouse, smoke plume, morning sun."""
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    d.ellipse([x + w - 52, y + 8, x + w - 12, y + 48], fill=(245, 214, 120))
    d.polygon([(x, y + h), (x + w * 0.30, y + h * 0.25), (x + w * 0.55, y + h)],
              fill=(96, 110, 128))
    d.polygon([(x + w * 0.45, y + h), (x + w * 0.75, y + h * 0.15),
               (x + w, y + h)], fill=(72, 84, 104))
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(122, 142, 92))
    # schoolhouse, set low so the smoke stays inside the frame
    bx, by, bw, bh = x + w * 0.30, y + h - 64, w * 0.42, 44
    d.rectangle([bx, by, bx + bw, by + bh], fill=(250, 244, 224),
                outline=INK, width=2)
    d.polygon([(bx - 8, by), (bx + bw / 2, by - 22), (bx + bw + 8, by)],
              fill=CRIMSON)
    for i in range(3):
        wx = bx + 12 + i * (bw - 24) / 2
        d.rectangle([wx, by + 12, wx + 16, by + 28], fill=SLATE, outline=INK)
    d.rectangle([bx + bw / 2 - 10, by + 22, bx + bw / 2 + 10, by + bh],
                fill=(90, 60, 30))
    # low smoke drifting sideways from the roof, never above the frame
    for i, (sx, sy, sr) in enumerate([(0, 0, 9), (13, -7, 11), (26, -13, 12)]):
        d.ellipse([bx + bw * 0.72 + sx - sr, by - 8 + sy - sr,
                   bx + bw * 0.72 + sx + sr, by - 8 + sy + sr],
                  fill=(120, 116, 108))
    d.polygon([(x + w * 0.08, y + h - 26), (x + w * 0.14, y + h - 52),
               (x + w * 0.20, y + h - 26)], fill=(58, 96, 58))


def scene_school_myanmar(d, x, y, w, h):
    """Green hills, village schoolhouse, smoke, palm trees."""
    d.rectangle([x, y, x + w, y + h], fill=(196, 222, 235))
    d.ellipse([x + 14, y + 10, x + 54, y + 50], fill=(245, 214, 120))
    d.polygon([(x, y + h), (x + w * 0.35, y + h * 0.35), (x + w * 0.7, y + h)],
              fill=(110, 158, 96))
    d.polygon([(x + w * 0.6, y + h), (x + w * 0.9, y + h * 0.3), (x + w, y + h)],
              fill=(88, 138, 82))
    d.rectangle([x, y + h - 24, x + w, y + h], fill=(140, 176, 92))
    bx, by, bw, bh = x + w * 0.32, y + h - 60, w * 0.40, 42
    d.rectangle([bx, by, bx + bw, by + bh], fill=(238, 226, 196),
                outline=INK, width=2)
    d.polygon([(bx - 6, by), (bx + bw / 2, by - 20), (bx + bw + 6, by)],
              fill=(120, 84, 44))
    for i in range(3):
        wx = bx + 10 + i * (bw - 20) / 2
        d.rectangle([wx, by + 10, wx + 13, by + 24], fill=SLATE, outline=INK)
    for i, (sx, sy, sr) in enumerate([(0, 0, 9), (-11, -6, 11), (-22, -11, 12)]):
        d.ellipse([bx + 8 + sx - sr, by - 8 + sy - sr,
                   bx + 8 + sx + sr, by - 8 + sy + sr], fill=(110, 106, 100))
    for tx in (0.08, 0.88):
        px = x + w * tx
        d.line([(px, y + h - 24), (px, y + h - 62)], fill=(90, 60, 30), width=4)
        for a in (-28, 0, 28):
            d.line([(px, y + h - 62), (px + a, y + h - 78)], fill=(58, 96, 58),
                   width=4)


def scene_drones(d, x, y, w, h):
    """Night sky, moon, drone silhouettes, city lights, sea below."""
    d.rectangle([x, y, x + w, y + h], fill=SKY_DUSK)
    for sx, sy in [(0.12, 0.15), (0.3, 0.3), (0.55, 0.1), (0.72, 0.28),
                   (0.88, 0.14), (0.45, 0.42), (0.2, 0.5), (0.95, 0.45)]:
        d.ellipse([x + w * sx - 2, y + h * sy - 2, x + w * sx + 2, y + h * sy + 2],
                  fill=(255, 255, 255))
    d.ellipse([x + w - 58, y + 10, x + w - 18, y + 50], fill=(240, 232, 200))
    d.ellipse([x + w - 50, y + 16, x + w - 20, y + 44], fill=SKY_DUSK)
    # drones: small quadcopters with rotor blur
    for dx, dy, s in [(0.18, 0.35, 1.0), (0.45, 0.22, 1.2), (0.68, 0.42, 0.9),
                      (0.85, 0.3, 1.1), (0.32, 0.55, 0.8)]:
        cx, cy = x + w * dx, y + h * dy
        d.line([(cx - 16 * s, cy - 8), (cx + 16 * s, cy - 8)], fill=(220, 220, 220),
               width=2)
        d.line([(cx - 16 * s, cy + 6), (cx + 16 * s, cy + 6)], fill=(220, 220, 220),
               width=2)
        d.rectangle([cx - 8 * s, cy - 4, cx + 8 * s, cy + 4], fill=(200, 200, 200))
        d.ellipse([cx - 20 * s, cy - 12, cx - 10 * s, cy - 4], fill=(255, 220, 120))
        d.ellipse([cx + 10 * s, cy - 12, cx + 20 * s, cy - 4], fill=(255, 220, 120))
    d.rectangle([x, y + h - 30, x + w, y + h], fill=(16, 24, 44))
    for i in range(9):
        lx = x + 12 + i * (w - 24) / 8
        d.rectangle([lx, y + h - 22, lx + 5, y + h - 12], fill=(255, 200, 90))
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(24, 60, 96))


def scene_taiwan(d, x, y, w, h):
    """Ballot box, voting slip, red sun, crowd dots."""
    d.rectangle([x, y, x + w, y + h], fill=(214, 232, 240))
    d.ellipse([x + w * 0.62, y + 6, x + w * 0.62 + 74, y + 80], fill=CRIMSON)
    d.ellipse([x + w * 0.62 + 18, y + 24, x + w * 0.62 + 56, y + 62],
              fill=(255, 255, 255))
    d.polygon([(x + w * 0.62 + 37, y + 28), (x + w * 0.62 + 33, y + 44),
               (x + w * 0.62 + 41, y + 44)], fill=SLATE)
    d.rectangle([x, y + h - 22, x + w, y + h], fill=(120, 150, 110))
    bx, by, bw, bh = x + w * 0.16, y + h - 76, w * 0.42, 54
    d.rectangle([bx, by, bx + bw, by + bh], fill=SLATE, outline=INK, width=2)
    d.rectangle([bx + bw * 0.28, by - 4, bx + bw * 0.72, by + 4], fill=INK)
    d.polygon([(bx + bw * 0.32, by - 34), (bx + bw * 0.44, by - 34),
               (bx + bw * 0.40, by - 6), (bx + bw * 0.28, by - 6)],
              fill=(255, 255, 255), outline=INK)
    d.line([(bx + bw * 0.33, by - 28), (bx + bw * 0.40, by - 18)], fill=CRIMSON,
           width=3)
    d.line([(bx + bw * 0.40, by - 18), (bx + bw * 0.47, by - 32)], fill=CRIMSON,
           width=3)
    for i in range(5):
        cx = x + w * (0.10 + i * 0.18)
        d.ellipse([cx - 7, y + h - 44, cx + 7, y + h - 30], fill=(60, 60, 70))
        d.rectangle([cx - 6, y + h - 30, cx + 6, y + h - 22], fill=(60, 60, 70))


def scene_victoria(d, x, y, w, h):
    """Parliament columns, rising sun, crowd, ballot paper."""
    d.rectangle([x, y, x + w, y + h], fill=(240, 214, 150))
    d.ellipse([x + w / 2 - 30, y + 8, x + w / 2 + 30, y + 68], fill=(245, 170, 60))
    d.rectangle([x, y + h - 46, x + w, y + h], fill=(140, 170, 120))
    bx, by, bw, bh = x + w * 0.14, y + h - 96, w * 0.72, 56
    d.rectangle([bx, by, bx + bw, by + bh], fill=(250, 244, 224), outline=INK,
                width=2)
    d.polygon([(bx - 6, by), (bx + bw / 2, by - 22), (bx + bw + 6, by)],
              fill=NAVY)
    for i in range(5):
        cx = bx + 12 + i * (bw - 24) / 4
        d.rectangle([cx - 5, by + 8, cx + 5, by + bh - 8], fill=NAVY)
    for i in range(6):
        cx = x + w * (0.08 + i * 0.17)
        d.ellipse([cx - 7, y + h - 34, cx + 7, y + h - 20], fill=(60, 60, 70))
        d.rectangle([cx - 6, y + h - 20, cx + 6, y + h - 12], fill=(60, 60, 70))


def scene_germany(d, x, y, w, h):
    """Dome building (Bundestag), big euro coin, flag bands."""
    d.rectangle([x, y, x + w, y + h], fill=(210, 224, 238))
    d.rectangle([x, y, x + w, y + 10], fill=INK)
    d.rectangle([x, y + 10, x + w, y + 20], fill=CRIMSON)
    d.rectangle([x, y + 20, x + w, y + 30], fill=OCHRE)
    d.rectangle([x, y + h - 22, x + w, y + h], fill=(120, 140, 120))
    bx, by, bw, bh = x + w * 0.08, y + h - 62, w * 0.52, 44
    d.rectangle([bx, by, bx + bw, by + bh], fill=(250, 244, 224), outline=INK,
                width=2)
    d.pieslice([bx + bw / 2 - 14, by - 16, bx + bw / 2 + 14, by + 12], 180, 360,
               fill=SLATE, outline=INK)
    for i in range(3):
        cx = bx + 8 + i * (bw - 16) / 2
        d.rectangle([cx - 3, by + 8, cx + 3, by + bh - 6], fill=NAVY)
    cx, cy = x + w * 0.76, y + h - 40
    d.ellipse([cx - 20, cy - 20, cx + 20, cy + 20],
              fill=OCHRE, outline=INK, width=2)
    d.text((cx - 9, cy - 15), "\u20ac", font=SANS_B(26), fill=NAVY)


def scene_spain(d, x, y, w, h):
    """Sun, ballot box, red-yellow bands, crowd."""
    d.rectangle([x, y, x + w, y + h], fill=(244, 224, 170))
    d.ellipse([x + w - 56, y + 8, x + w - 16, y + 48], fill=(245, 170, 60))
    d.rectangle([x, y + h - 22, x + w, y + h], fill=(150, 120, 80))
    bx, by, bw, bh = x + w * 0.18, y + h - 70, w * 0.44, 48
    d.rectangle([bx, by, bx + bw, by + bh], fill=(250, 240, 200), outline=INK,
                width=2)
    d.rectangle([bx, by, bx + bw, by + 10], fill=CRIMSON)
    d.rectangle([bx, by + 10, bx + bw, by + 20], fill=OCHRE)
    d.rectangle([bx + bw * 0.3, by - 4, bx + bw * 0.7, by + 4], fill=INK)
    d.polygon([(bx + bw * 0.34, by - 30), (bx + bw * 0.46, by - 30),
               (bx + bw * 0.42, by - 6), (bx + bw * 0.30, by - 6)],
              fill=(255, 255, 255), outline=INK)
    for i in range(4):
        cx = x + w * (0.72 + i * 0.08)
        d.ellipse([cx - 6, y + h - 40, cx + 6, y + h - 28], fill=(60, 60, 70))
        d.rectangle([cx - 5, y + h - 28, cx + 5, y + h - 22], fill=(60, 60, 70))


def scene_gaza(d, x, y, w, h):
    """Clinic building with cross, ambulance, dusk sky."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 214, 190))
    d.ellipse([x + w - 50, y + 8, x + w - 14, y + 44], fill=(245, 200, 110))
    d.rectangle([x, y + h - 20, x + w, y + h], fill=(150, 140, 120))
    bx, by, bw, bh = x + w * 0.08, y + h - 58, w * 0.46, 40
    d.rectangle([bx, by, bx + bw, by + bh], fill=(250, 246, 236), outline=INK,
                width=2)
    d.rectangle([bx + bw / 2 - 11, by - 14, bx + bw / 2 + 11, by + 4],
                fill=CRIMSON)
    d.rectangle([bx + bw / 2 - 5, by - 20, bx + bw / 2 + 5, by + 10],
                fill=CRIMSON)
    for i in range(2):
        wx = bx + 6 + i * (bw - 18)
        d.rectangle([wx, by + 12, wx + 10, by + 24], fill=SLATE, outline=INK)
    ax, ay = x + w * 0.60, y + h - 36
    d.rectangle([ax, ay, ax + 32, ay + 18], fill=(255, 255, 255), outline=INK,
                width=2)
    d.rectangle([ax + 22, ay + 3, ax + 32, ay + 14], fill=(255, 255, 255),
                outline=INK, width=2)
    d.rectangle([ax + 6, ay + 4, ax + 15, ay + 7], fill=CRIMSON)
    d.rectangle([ax + 9, ay + 1, ax + 12, ay + 10], fill=CRIMSON)
    d.ellipse([ax + 5, ay + 16, ax + 13, ay + 24], fill=INK)
    d.ellipse([ax + 21, ay + 16, ax + 29, ay + 24], fill=INK)


def scene_kenya(d, x, y, w, h):
    """Courthouse, scales of justice, sun."""
    d.rectangle([x, y, x + w, y + h], fill=(228, 216, 188))
    d.ellipse([x + 10, y + 8, x + 46, y + 44], fill=(245, 200, 110))
    d.rectangle([x, y + h - 20, x + w, y + h], fill=(140, 150, 110))
    bx, by, bw, bh = x + w * 0.08, y + h - 54, w * 0.44, 36
    d.rectangle([bx, by, bx + bw, by + bh], fill=(250, 244, 224), outline=INK,
                width=2)
    d.polygon([(bx - 5, by), (bx + bw / 2, by - 14), (bx + bw + 5, by)],
              fill=NAVY)
    for i in range(3):
        cx = bx + 7 + i * (bw - 14) / 2
        d.rectangle([cx - 3, by + 7, cx + 3, by + bh - 5], fill=NAVY)
    cx, cy = x + w * 0.74, y + h - 44
    d.line([(cx, cy - 20), (cx, cy + 12)], fill=INK, width=3)
    d.line([(cx - 16, cy - 20), (cx + 16, cy - 20)], fill=INK, width=3)
    d.line([(cx - 16, cy - 20), (cx - 22, cy - 6)], fill=INK, width=2)
    d.line([(cx + 16, cy - 20), (cx + 22, cy - 6)], fill=INK, width=2)
    d.pieslice([cx - 28, cy - 9, cx - 16, cy + 1], 0, 180, fill=OCHRE,
               outline=INK)
    d.pieslice([cx + 16, cy - 9, cx + 28, cy + 1], 0, 180, fill=OCHRE,
               outline=INK)
    d.rectangle([cx - 9, cy + 12, cx + 9, cy + 17], fill=INK)


def scene_peru(d, x, y, w, h):
    """Helicopter over Andes, rain, river below."""
    d.rectangle([x, y, x + w, y + h], fill=(180, 200, 214))
    d.polygon([(x, y + h), (x + w * 0.3, y + h * 0.3), (x + w * 0.6, y + h)],
              fill=(96, 110, 128))
    d.polygon([(x + w * 0.5, y + h), (x + w * 0.8, y + h * 0.25), (x + w, y + h)],
              fill=(72, 84, 104))
    for i in range(8):
        rx = x + 8 + i * (w - 16) / 7
        d.line([(rx, y + 6), (rx - 6, y + 26)], fill=(120, 140, 160), width=2)
    cx, cy = x + w * 0.5, y + h * 0.34
    d.ellipse([cx - 26, cy - 12, cx + 26, cy + 12], fill=TEAL, outline=INK,
              width=2)
    d.ellipse([cx + 8, cy - 8, cx + 22, cy + 2], fill=SKY)
    d.line([(cx - 44, cy - 14), (cx + 44, cy - 14)], fill=INK, width=3)
    d.line([(cx + 26, cy), (cx + 52, cy - 8)], fill=INK, width=3)
    d.line([(cx - 4, cy + 12), (cx - 4, cy + 26)], fill=INK, width=3)
    d.rectangle([x, y + h - 18, x + w, y + h], fill=(70, 110, 150))


def scene_argentina(d, x, y, w, h):
    """Bank with columns, peso sign, sky-blue bands."""
    d.rectangle([x, y, x + w, y + h], fill=(206, 226, 240))
    d.rectangle([x, y, x + w, y + 8], fill=(116, 185, 220))
    d.rectangle([x, y + h - 20, x + w, y + h], fill=(130, 150, 120))
    bx, by, bw, bh = x + w * 0.08, y + h - 58, w * 0.52, 40
    d.rectangle([bx, by, bx + bw, by + bh], fill=(250, 244, 224), outline=INK,
                width=2)
    d.polygon([(bx - 5, by), (bx + bw / 2, by - 14), (bx + bw + 5, by)],
              fill=NAVY)
    for i in range(3):
        cx = bx + 7 + i * (bw - 14) / 2
        d.rectangle([cx - 3, by + 7, cx + 3, by + bh - 5], fill=NAVY)
    cx, cy = x + w * 0.76, y + h - 38
    d.ellipse([cx - 18, cy - 18, cx + 18, cy + 18],
              fill=OCHRE, outline=INK, width=2)
    d.text((cx - 7, cy - 14), "$", font=SANS_B(24), fill=NAVY)


# ---- story data (facts from stories.md; status: CONFIRMED / REPORTED / CLAIMED)
LEADS = [
    dict(n=1, place="ASADABAD, KUNAR", kicker="AFGHANISTAN — SATURDAY MORNING",
         headline="Blast beside a school kills seven pupils",
         deck="A depot storing mining explosives blew up next to a middle "
              "school; up to 99 people were hurt. Officials blame negligence.",
         scene=scene_school_kunar, badge="7 KILLED \u2022 UP TO 99 HURT",
         source="AP / REUTERS", status="REPORTED"),
    dict(n=2, place="MAGWAY REGION", kicker="MYANMAR — SATURDAY",
         headline="Airstrike on village school kills 30 or more",
         deck="A military jet hit a school in rebel-held country. Among the "
              "dead, an infant and several schoolchildren.",
         scene=scene_school_myanmar, badge="30+ KILLED",
         source="REUTERS / NUG", status="REPORTED"),
]

MID = [
    dict(n=3, place="MOSCOW \u2014 KYIV", kicker="THE DRONE WAR",
         headline="A record night in the sky: 1,246 drones claimed downed",
         deck="Kyiv offers a Black Sea ceasefire for food exports.",
         scene=scene_drones, badge="1,246 CLAIMED", source="REUTERS / RFE/RL",
         status=""),
    dict(n=4, place="TAIPEI", kicker="TAIWAN VOTES",
         headline="Local elections held as 33 Chinese warplanes circle",
         deck="Voters also decide a referendum on nuclear power.",
         scene=scene_taiwan, badge="33 WARPLANES \u2022 8 WARSHIPS",
         source="REUTERS", status="REPORTED"),
    dict(n=5, place="MELBOURNE", kicker="VICTORIA, AUSTRALIA",
         headline="Landslide ends Labor's 12-year rule",
         deck="Wilson set to be first elected female premier.",
         scene=scene_victoria, badge="LIBERALS WIN", source="REUTERS",
         status="CONFIRMED"),
]

SMALL = [
    dict(n=6, place="BERLIN", kicker="GERMANY",
         headline="Record \u20ac556bn budget passes, 317\u2013260",
         deck="\u20ac210.4bn borrowing; \u20ac12bn for Ukraine.",
         scene=scene_germany, source="BUNDESTAG", status="CONFIRMED"),
    dict(n=7, place="MADRID", kicker="SPAIN VOTES SUNDAY",
         headline="Snap election: conservatives lead final polls",
         deck="Sanchez's Socialists trail; Vox third.",
         scene=scene_spain, source="REUTERS", status="REPORTED"),
    dict(n=8, place="GAZA CITY", kicker="GAZA",
         headline="Strike kills two MSF staff outside a clinic",
         deck="Army acknowledged it. MSF dead in Gaza: 17.",
         scene=scene_gaza, source="MSF", status="REPORTED"),
    dict(n=9, place="MOMBASA", kicker="KENYA",
         headline="Cult leader guilty of 123 deaths",
         deck="Followers told to fast to death in Shakahola.",
         scene=scene_kenya, source="COURT", status="CONFIRMED"),
    dict(n=10, place="VRAEM VALLEY", kicker="PERU",
         headline="Army helicopter crash kills eight",
         deck="Pilot sole survivor; floods hit Peru, Ecuador.",
         scene=scene_peru, source="REUTERS", status="REPORTED"),
    dict(n=11, place="BUENOS AIRES", kicker="ARGENTINA",
         headline="Congress bans printing money for the state",
         deck="Milei's anti-inflation pillar becomes law.",
         scene=scene_argentina, source="AP", status="CONFIRMED"),
]

ALSO = [
    (12, "RIYADH", "Houthi missile at Riyadh shot down \u2014 third weapon in 72 hours."),
    (13, "BENGHAZI", "Ukraine sank Russian warship Merkury; Kyiv: not coordinated."),
    (14, "CANARIES", "14 found dead on a migrant boat off Spain's Canary Islands."),
    (15, "CRETE", "Greece rescues 41 migrants; about 1,000 taken off boats in a day."),
    (16, "UGANDA", "Africa's first mRNA Ebola vaccine trial begins."),
    (17, "GULF OF OMAN", "US disables ship it says tried to breach the Iran blockade."),
    (18, "JERUSALEM", "Netanyahu offers to go second in a unity deal led by Eisenkot."),
    (19, "PARIS", "44,500 march across France; turnout sharply down."),
    (20, "BLACK FRIDAY", "AI-shopping surge; S&P +1.6%, Nasdaq +2.3%, Nikkei +2.1%."),
]

PINS = [(34.9, 70.9, 1), (20.1, 94.7, 2), (50.4, 30.5, 3), (25.0, 121.6, 4),
        (-37.8, 145.0, 5), (52.5, 13.4, 6), (40.4, -3.7, 7), (31.5, 34.5, 8),
        (-4.0, 39.7, 9), (-12.0, -77.0, 10), (-34.6, -58.4, 11),
        (24.7, 46.7, 12), (32.1, 20.1, 13)]

CHIPS = [("ASIA", 3), ("EUROPE", 6), ("MIDDLE EAST", 4), ("AFRICA", 3),
         ("AMERICAS", 2), ("OCEANIA", 1), ("MARKETS", 1)]

NUMBERS = [
    ("1,246", "DRONES CLAIMED DOWNED"),
    ("30+", "KILLED, MYANMAR SCHOOL"),
    ("7", "STUDENTS KILLED, KUNAR"),
    ("12 YRS", "LABOR RULE ENDS, VICTORIA"),
    ("\u20ac556 BN", "RECORD GERMAN BUDGET"),
    ("33", "WARPLANES AROUND TAIWAN"),
]


def num_badge(d, x, y, n):
    """Small circled story number."""
    d.ellipse([x, y, x + 18, y + 18], fill=NAVY)
    t = str(n)
    d.text((x + 9 - d.textlength(t, font=SANS_B(11)) / 2, y + 2), t,
           font=SANS_B(11), fill=(255, 255, 255))


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    def blit(fn, x, y, w, h):
        """Draw a scene on its own canvas so nothing can spill outside it."""
        tmp = Image.new("RGB", (w, h), PAPER)
        td = ImageDraw.Draw(tmp)
        fn(td, 0, 0, w, h)
        img.paste(tmp, (x, y))

    M = 26
    CW = W - 2 * M  # 972

    # ---- top line ------------------------------------------------------------
    d.text((M, 12), "EST. 2026  \u2022  ONE DAY, EVERY CONTINENT",
           font=SANS_B(11), fill=INK)
    rt = "20 STORIES  \u2022  7 REGIONS  \u2022  13 PLACES ON THE MAP"
    d.text((W - M - d.textlength(rt, font=SANS_B(11)), 12), rt,
           font=SANS_B(11), fill=INK)
    rule(d, M, 32, W - M, w=2)

    # ---- masthead ------------------------------------------------------------
    title = "THE SATURDAY GLOBE"
    tf = SERIF_B(76)
    d.text(((W - d.textlength(title, font=tf)) / 2, 36), title, font=tf,
           fill=NAVY)
    dateline = "SATURDAY, 28 NOVEMBER 2026"
    df = SANS_B(21)
    dw = d.textlength(dateline, font=df)
    cx = W / 2
    rule(d, M, 128, cx - dw / 2 - 16, w=1)
    rule(d, cx + dw / 2 + 16, 128, W - M, w=1)
    d.text((cx - dw / 2, 117), dateline, font=df, fill=CRIMSON)
    rule(d, M, 142, W - M, fill=CRIMSON, w=3)

    # ---- the day in numbers ---------------------------------------------------
    y0 = 150
    bw = CW // 6
    for i, (val, lab) in enumerate(NUMBERS):
        x = M + i * bw
        if i:
            d.line([(x, y0 + 2), (x, y0 + 38)], fill=LIGHT_GREY, width=1)
        vf = SANS_B(20)
        d.text((x + 8, y0), val, font=vf, fill=NAVY)
        para(d, x + 8, y0 + 24, lab, SANS(9), bw - 14, fill=GREY,
             leading=11, max_lines=2)
    rule(d, M, 192, W - M, w=1)

    # ---- standfirst ------------------------------------------------------------
    sf = ("Two schools struck on the same day \u2014 as a record drone night, "
          "a landslide in Victoria and a vote under warplanes reshape the map.")
    sff = SERIF_I(16)
    d.text(((W - d.textlength(sf, font=sff)) / 2, 198), sf, font=sff,
           fill=(60, 40, 40))

    # ---- region chips -----------------------------------------------------------
    chip_f = SANS_B(10)
    widths = [d.textlength(f"{a} {b}", font=chip_f) + 18 for a, b in CHIPS]
    total = sum(widths) + 8 * (len(CHIPS) - 1)
    x = (W - total) / 2
    y = 224
    for (a, b), wd in zip(CHIPS, widths):
        d.rounded_rectangle([x, y, x + wd, y + 20], radius=10,
                            outline=NAVY, width=1, fill=CREAM_CARD)
        d.text((x + 9, y + 4), f"{a} {b}", font=chip_f, fill=NAVY)
        x += wd + 8

    # ---- lead: two schools -------------------------------------------------------
    d.text(((W - d.textlength("TWO SCHOOLS, ONE DAY OF GRIEF",
                              font=SERIF_B(32))) / 2, 254),
           "TWO SCHOOLS, ONE DAY OF GRIEF", font=SERIF_B(32), fill=INK)
    ly = 292
    for i, s in enumerate(LEADS):
        x = M + i * (CW // 2 + 8)
        w = CW // 2 - 4
        card(d, x, ly, w, 224)
        blit(s["scene"], x + 1, ly + 1, w - 2, 108)
        num_badge(d, x + 10, ly + 114, s["n"])
        d.text((x + 34, ly + 116), s["kicker"], font=SANS_B(11), fill=CRIMSON)
        ty = para(d, x + 12, ly + 132, s["headline"], SERIF_B(19), w - 24,
                  leading=22, max_lines=2)
        para(d, x + 12, ty + 2, s["deck"], SANS(11.5), w - 24, fill=(50, 50, 50),
             leading=14, max_lines=2)
        fy = ly + 206
        bx = badge(d, x + 12, fy, s["badge"], SANS_B(10))
        st = f"{s['source']}  \u2022  {s['status']}"
        d.text((x + w - 12 - d.textlength(st, font=SANS(10)), fy + 2), st,
               font=SANS(10), fill=GREY)

    # ---- mid row: three stories --------------------------------------------------
    my = 526
    mw = (CW - 24) // 3
    for i, s in enumerate(MID):
        x = M + i * (mw + 12)
        card(d, x, my, mw, 178)
        blit(s["scene"], x + 1, my + 1, mw - 2, 84)
        num_badge(d, x + 8, my + 90, s["n"])
        d.text((x + 30, my + 92), s["kicker"], font=SANS_B(10), fill=CRIMSON)
        ty = para(d, x + 10, my + 108, s["headline"], SERIF_B(15.5), mw - 20,
                  leading=18, max_lines=2)
        para(d, x + 10, ty + 1, s["deck"], SANS(10), mw - 20, fill=(50, 50, 50),
             leading=13, max_lines=1)
        fy = my + 178 - 18
        badge(d, x + 10, fy, s["badge"], SANS_B(9))
        st = s["source"] + (f" \u2022 {s['status']}" if s["status"] else "")
        d.text((x + mw - 10 - d.textlength(st, font=SANS(9)), fy + 1), st,
               font=SANS(9), fill=GREY)

    # ---- small grid: six stories --------------------------------------------------
    sy = 710
    sw, sh = (CW - 24) // 3, 76
    for i, s in enumerate(SMALL):
        x = M + (i % 3) * (sw + 12)
        y = sy + (i // 3) * (sh + 8)
        card(d, x, y, sw, sh)
        blit(s["scene"], x + 1, y + 1, 92, sh - 2)
        tx = x + 100
        num_badge(d, tx, y + 6, s["n"])
        d.text((tx + 22, y + 8), s["kicker"], font=SANS_B(9), fill=CRIMSON)
        ty = para(d, tx, y + 22, s["headline"], SANS_B(12), sw - 108,
                  leading=14, max_lines=2)
        para(d, tx, ty + 1, s["deck"], SANS(10), sw - 108, fill=(50, 50, 50),
             leading=12, max_lines=1)
        st = f"{s['source']} \u2022 {s['status']}"
        d.text((tx, y + sh - 12), st, font=SANS(8.5), fill=GREY)

    # ---- bottom: map + also today --------------------------------------------------
    by = 880
    rule(d, M, by - 6, W - M, w=1)
    d.text((M, by), "WHERE IT HAPPENED \u2014 13 PINS, ONE DAY",
           font=SANS_B(11), fill=NAVY)
    d.text((W - M - d.textlength("ALSO TODAY", font=SANS_B(11)), by),
           "ALSO TODAY", font=SANS_B(11), fill=NAVY)
    draw_map(d, M, by + 16, 471, 92, PINS)
    ax = M + 471 + 30
    ay = by + 16
    for n, place, text in ALSO:
        d.text((ax, ay), f"{n}.", font=SANS_B(10), fill=CRIMSON)
        d.text((ax + 22, ay), f"{place} \u2014 {text}", font=SANS(10),
               fill=INK)
        ay += 11
    # ---- footer ---------------------------------------------------------------------
    rule(d, M, 998, W - M, w=2)
    d.text((M, 1004), "DATE CHECK: EVERY STORY IS FROM 28 NOVEMBER 2026",
           font=SANS_B(10), fill=CRIMSON)
    mid = "HOW SURE:  \u25cf CONFIRMED   \u25d0 REPORTED   \u25cb CLAIMED"
    d.text(((W - d.textlength(mid, font=SANS(10))) / 2, 1004), mid,
           font=SANS(10), fill=INK)
    src = "SOURCES: AP \u2022 REUTERS \u2022 RFE/RL \u2022 MSF"
    d.text((W - M - d.textlength(src, font=SANS(10)), 1004), src,
           font=SANS(10), fill=GREY)

    img.save(OUT, "PNG", optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    build()
