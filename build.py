#!/usr/bin/env python3
"""Draw the news-image-20261128 front page: Saturday 28 November 2026.

One 1024x1024 PNG, drawn from scratch with Pillow. Concept: "the classic
front page, scarlet-kept" - a giant serif date masthead (the layout every
top-ranked rival uses), a scarlet subline of the three biggest stories, a
six-figure number strip, region chips, a UTC timeline, 3 large lead scenes,
10 mid scenes, one large world map with numbered pins, 23 briefs in two
columns, a DATE CHECK box and a HOW SURE legend. 36 verified stories, all
from Saturday 28 November 2026, each named with its source.
"""

import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# --- palette ---------------------------------------------------------------
CREAM = (248, 242, 226)
PAPER = (250, 245, 232)
INK = (26, 24, 22)
NAVY = (31, 42, 68)
SCARLET = (176, 30, 36)
SCARLET_DK = (140, 20, 26)
GOLD = (214, 164, 65)
GREY = (110, 104, 92)
LIGHT_LINE = (201, 190, 168)
MAP_GREEN = (158, 178, 128)
MAP_GREEN_DK = (126, 148, 100)
MAP_BG = (239, 231, 208)
SKY_DAY = (168, 205, 226)
SKY_DUSK = (244, 196, 130)
SKY_NIGHT = (24, 32, 58)
WHITE = (255, 255, 255)
BLACK = (12, 12, 12)

FDIR = "/usr/share/fonts/truetype"


def font(name, size):
    """Load a font, falling back through a short chain."""
    for path in (
        os.path.join(FDIR, "noto", name),
        os.path.join(FDIR, "dejavu", name),
        os.path.join(FDIR, "liberation", name),
    ):
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default(size)


F_MAST = lambda s: font("NotoSerifDisplay-Black.ttf", s)
F_SERIF = lambda s: font("NotoSerifDisplay-Bold.ttf", s)
F_SERIF_IT = lambda s: font("NotoSerif-Italic.ttf", s)
F_SERIF_RG = lambda s: font("NotoSerif-Regular.ttf", s)
F_SANS = lambda s: font("NotoSans-Regular.ttf", s)
F_SANS_B = lambda s: font("NotoSans-Bold.ttf", s)
F_SANS_X = lambda s: font("NotoSans-Black.ttf", s)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, lines, fnt, fill, leading=None, align="left", width=None):
    """Draw lines; returns the y just below the last line."""
    if leading is None:
        leading = int(fnt.size * 1.18)
    for line in lines:
        if align == "center":
            lx = x + (width - draw.textlength(line, font=fnt)) / 2
        elif align == "right":
            lx = x + width - draw.textlength(line, font=fnt)
        else:
            lx = x
        draw.text((lx, y), line, font=fnt, fill=fill)
        y += leading
    return y


def pill(draw, x, y, w, h, fill, outline=None):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=fill,
                           outline=outline, width=1 if outline else 0)


def badge_num(draw, cx, cy, n, r=11):
    """Red numbered circle for a pictured story."""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=SCARLET,
                 outline=WHITE, width=2)
    f = F_SANS_X(13 if n < 10 else 11)
    t = str(n)
    draw.text((cx - draw.textlength(t, font=f) / 2,
               cy - f.size / 2 - 1), t, font=f, fill=WHITE)


def status_pill(draw, x, y, status):
    """Small status tag: CONFIRMED green, REPORTED amber, CLAIM red,
    OFFICIAL blue."""
    colors = {"CONFIRMED": (46, 125, 50), "REPORTED": (176, 124, 12),
              "CLAIM": SCARLET, "OFFICIAL": (36, 83, 140)}
    f = F_SANS_B(8)
    w = draw.textlength(status, font=f) + 10
    pill(draw, x, y, w, 13, colors[status])
    draw.text((x + 5, y + 1), status, font=f, fill=WHITE)
    return w


def fig_band(draw, x, y, w, text, fill=BLACK):
    """Black caption band with a white figure line across a scene."""
    draw.rectangle([x, y, x + w, y + 18], fill=fill)
    f = F_SANS_X(11)
    draw.text((x + 6, y + 2), text, font=f, fill=WHITE)


# --- scene helpers ---------------------------------------------------------
def sky(draw, x, y, w, h, top, bottom):
    """Vertical two-tone sky."""
    for i in range(h):
        t = i / max(1, h - 1)
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        draw.line([(x, y + i), (x + w, y + i)], fill=c)


def clouds(draw, x, y, w, cy, n=3, color=(255, 255, 255)):
    import random
    rnd = random.Random(7)
    for _ in range(n):
        cx = x + rnd.randint(0, max(1, w - 46))
        cw = rnd.randint(30, 46)
        draw.ellipse([cx, cy, cx + cw, cy + 12], fill=color)
        draw.ellipse([cx + 8, cy - 5, cx + cw - 6, cy + 8], fill=color)


def sun(draw, cx, cy, r=13, color=(250, 204, 84)):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
    draw.ellipse([cx - r - 3, cy - r - 3, cx + r + 3, cy + r + 3],
                 outline=color, width=2)


def hills(draw, x, y, w, h, color=(139, 178, 110), color2=(112, 152, 88)):
    draw.polygon([(x, y + h), (x, y + h * 0.45), (x + w * 0.35, y + h * 0.15),
                  (x + w * 0.7, y + h * 0.5), (x + w, y + h * 0.3),
                  (x + w, y + h)], fill=color)
    draw.polygon([(x, y + h), (x, y + h * 0.7), (x + w * 0.5, y + h * 0.35),
                  (x + w, y + h * 0.65), (x + w, y + h)], fill=color2)


def ground(draw, x, y, w, h, color=(188, 168, 120)):
    draw.rectangle([x, y, x + w, y + h], fill=color)


def building(draw, x, y, w, h, wall=(240, 234, 220), roof=(176, 30, 36),
             windows=(52, 68, 96)):
    """Flat house with a pitched roof and lit windows."""
    draw.polygon([(x - 4, y), (x + w / 2, y - 12), (x + w + 4, y),
                  (x + w + 4, y + 4), (x - 4, y + 4)], fill=roof)
    draw.rectangle([x, y, x + w, y + h], fill=wall, outline=(120, 110, 96))
    cols = max(1, w // 18)
    for c in range(cols):
        wx = x + 5 + c * 18
        draw.rectangle([wx, y + 7, wx + 9, y + 17], fill=windows)
    draw.rectangle([x + w / 2 - 6, y + h - 16, x + w / 2 + 6, y + h],
                   fill=(96, 70, 44))


def tower_block(draw, x, y, w, h, color=(96, 112, 140)):
    draw.rectangle([x, y, x + w, y + h], fill=color, outline=(70, 84, 110))
    for r in range(0, h - 8, 12):
        for c in range(4, w - 6, 12):
            draw.rectangle([x + c, y + r + 4, x + c + 6, y + r + 10],
                           fill=(250, 214, 130))


def explosion(draw, cx, cy, r=16):
    """Orange starburst with smoke puffs."""
    import math
    pts = []
    for i in range(16):
        ang = i * math.pi / 8
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    draw.polygon(pts, fill=(244, 140, 40))
    draw.ellipse([cx - r * 0.45, cy - r * 0.45, cx + r * 0.45, cy + r * 0.45],
                 fill=(252, 210, 80))
    for dx, dy, s in ((-r, -r * 0.7, 9), (r * 0.7, -r * 0.8, 8), (0, -r, 7)):
        draw.ellipse([cx + dx - s, cy + dy - s, cx + dx + s, cy + dy + s],
                     fill=(120, 116, 110))


def jet(draw, cx, cy, s=1.0, color=(40, 40, 46)):
    """Small jet silhouette flying right."""
    draw.polygon([(cx - 22 * s, cy), (cx + 20 * s, cy - 4 * s),
                  (cx + 26 * s, cy), (cx + 20 * s, cy + 4 * s)],
                 fill=color)
    draw.polygon([(cx - 4 * s, cy - 3 * s), (cx + 2 * s, cy - 12 * s),
                  (cx + 8 * s, cy - 3 * s)], fill=color)
    draw.polygon([(cx - 4 * s, cy + 3 * s), (cx + 2 * s, cy + 12 * s),
                  (cx + 8 * s, cy + 3 * s)], fill=color)


def smoke(draw, cx, cy, color=(150, 146, 140)):
    for dx, dy, r in ((0, 0, 8), (8, -8, 10), (-7, -11, 9), (3, -20, 11),
                      (-5, -28, 8)):
        draw.ellipse([cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r],
                     fill=color)


def tree(draw, x, y, s=1.0, trunk=(110, 82, 52), leaf=(74, 130, 74)):
    draw.rectangle([x - 2 * s, y, x + 2 * s, y + 12 * s], fill=trunk)
    draw.ellipse([x - 10 * s, y - 14 * s, x + 10 * s, y + 4 * s], fill=leaf)
    draw.ellipse([x - 6 * s, y - 20 * s, x + 6 * s, y - 6 * s], fill=leaf)


def ballot_box(draw, x, y, w=34, h=26, color=SCARLET, detail=True):
    draw.rectangle([x, y, x + w, y + h], fill=color, outline=(120, 20, 26))
    draw.rectangle([x + w / 2 - 8, y - 5, x + w / 2 + 8, y], fill=WHITE,
                   outline=(120, 20, 26))
    if detail:
        f = F_SANS_X(10)
        draw.text((x + 5, y + h - 15), "VOTE", font=f, fill=WHITE)


# --- the 13 pictured scenes -----------------------------------------------
def scene_kunar(d, x, y, w, h, detail=True):
    sky(d, x, y, w, h, (190, 216, 232), SKY_DUSK)
    sun(d, x + w - 34, y + 22, 12)
    clouds(d, x, y, w, y + 16, 2)
    hills(d, x, y + h * 0.45, w, h * 0.55)
    building(d, x + 18, y + h - 52, 96, 40, wall=(244, 238, 226))
    if detail:
        d.text((x + 30, y + h - 48), "SCHOOL", font=F_SANS_B(9), fill=INK)
    # ambulance, clear of the figure band at the bottom
    ax, ay = x + w - 78, y + h - 46
    d.rectangle([ax, ay, ax + 52, ay + 18], fill=WHITE, outline=SCARLET)
    d.rectangle([ax + 34, ay - 8, ax + 52, ay + 18], fill=WHITE,
                outline=SCARLET)
    d.text((ax + 38, ay - 1), "+", font=F_SANS_X(13), fill=SCARLET)
    for wx in (ax + 4, ax + 42):
        d.ellipse([wx, ay + 15, wx + 9, ay + 24], fill=INK)
    explosion(d, x + w - 40, y + h - 62, 17)
    smoke(d, x + w - 96, y + h - 84)


def scene_magway(d, x, y, w, h, detail=True):
    """Enriched: monastery with golden spire + school, jet, smoke, hills."""
    sky(d, x, y, w, h, (246, 205, 138), (250, 226, 180))
    sun(d, x + 40, y + 24, 13)
    clouds(d, x, y, w, y + 14, 2, color=(255, 244, 214))
    hills(d, x, y + h * 0.5, w, h * 0.5, (150, 184, 118), (122, 158, 96))
    # golden-spired monastery, left
    mx, my = x + 16, y + h - 58
    d.rectangle([mx, my, mx + 58, my + 46], fill=(238, 226, 198),
                outline=(150, 130, 96))
    d.polygon([(mx + 8, my), (mx + 29, my - 26), (mx + 50, my)],
              fill=(214, 164, 65))
    d.polygon([(mx + 24, my - 26), (mx + 29, my - 40), (mx + 34, my - 26)],
              fill=(214, 164, 65))
    d.rectangle([mx + 24, my + 20, mx + 34, my + 46], fill=(96, 70, 44))
    # school, right
    building(d, x + w - 112, y + h - 50, 92, 38, wall=(244, 238, 226))
    if detail:
        d.text((x + w - 100, y + h - 46), "SCHOOL", font=F_SANS_B(9), fill=INK)
    tree(d, x + w - 126, y + h - 30, 0.9)
    tree(d, x + 92, y + h - 26, 0.8)
    jet(d, x + w * 0.55, y + 34, 0.9)
    explosion(d, x + w - 52, y + h - 72, 15)
    smoke(d, x + w - 92, y + h - 66)
    # prayer flags
    for i, c in enumerate((SCARLET, GOLD, (46, 125, 50), (36, 83, 140))):
        fx = x + 96 + i * 12
        d.polygon([(fx, y + 44), (fx + 10, y + 44), (fx + 5, y + 56)],
                  fill=c)


def scene_drones(d, x, y, w, h, detail=True):
    """Night sky, lit city, drone swarm, bursts."""
    sky(d, x, y, w, h, SKY_NIGHT, (52, 62, 96))
    import random
    rnd = random.Random(11)
    for _ in range(26):
        sx, sy = x + rnd.randint(4, w - 4), y + rnd.randint(4, int(h * 0.4))
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=WHITE)
    # city skyline with lit windows
    base = y + h
    for bx, bw, bh in ((8, 34, 46), (48, 26, 62), (80, 40, 40),
                       (126, 30, 56), (162, 36, 44), (204, 28, 66),
                       (238, 34, 48), (278, 30, 58)):
        tower_block(d, x + bx, base - bh, bw, bh, color=(58, 68, 96))
    # drone silhouettes with lights
    for dx, dy in ((60, 30), (120, 52), (190, 26), (250, 48), (150, 70)):
        d.line([(x + dx - 7, y + dy), (x + dx + 7, y + dy)], fill=WHITE,
               width=2)
        d.line([(x + dx, y + dy - 5), (x + dx, y + dy + 5)], fill=WHITE,
               width=2)
        d.ellipse([x + dx - 2, y + dy - 2, x + dx + 2, y + dy + 2],
                  fill=(252, 210, 80))
    explosion(d, x + 96, y + 66, 14)
    explosion(d, x + w - 52, y + 52, 12)


def scene_taipei(d, x, y, w, h, detail=True):
    sky(d, x, y, w, h, (178, 214, 232), (232, 238, 240))
    clouds(d, x, y, w, y + 12, 2)
    # Taipei 101 silhouette
    tx = x + w / 2 - 12
    for i in range(6):
        ww = 24 - i * 2
        d.rectangle([tx - ww / 2, y + 26 + i * 9, tx + ww / 2,
                     y + 34 + i * 9], fill=(52, 96, 110))
    d.rectangle([tx - 2, y + 12, tx + 2, y + 26], fill=(52, 96, 110))
    tower_block(d, x + 8, y + h - 40, 34, 40, color=(120, 134, 152))
    tower_block(d, x + w - 46, y + h - 48, 36, 48, color=(96, 112, 140))
    ground(d, x, y + h - 14, w, 14, (196, 186, 160))
    ballot_box(d, x + w / 2 - 44, y + h - 40)
    # ballot slip
    d.polygon([(x + w / 2 - 30, y + h - 52), (x + w / 2 - 18, y + h - 52),
               (x + w / 2 - 22, y + h - 40), (x + w / 2 - 34, y + h - 40)],
              fill=WHITE, outline=INK)


def scene_melbourne(d, x, y, w, h, detail=True):
    sky(d, x, y, w, h, (196, 220, 236), (244, 238, 222))
    clouds(d, x, y, w, y + 12, 2)
    # parliament-style building with columns
    bx, by, bw, bh = x + 22, y + h - 58, w - 44, 46
    d.rectangle([bx, by, bx + bw, by + bh], fill=(238, 230, 210),
                outline=(150, 140, 116))
    d.polygon([(bx - 4, by), (bx + bw / 2, by - 16), (bx + bw + 4, by)],
              fill=(120, 110, 92))
    for i in range(5):
        cx = bx + 12 + i * (bw - 24) / 4
        d.rectangle([cx - 3, by + 8, cx + 3, by + bh - 6], fill=(200, 190, 164))
    ground(d, x, y + h - 12, w, 12, (170, 196, 140))
    ballot_box(d, x + 8, y + h - 38, 30, 24)
    # ballot slip with check
    d.polygon([(x + w - 34, y + 16), (x + w - 18, y + 16),
               (x + w - 22, y + 30), (x + w - 38, y + 30)], fill=WHITE,
              outline=INK)
    if detail:
        d.text((x + w - 33, y + 16), "✓", font=F_SANS_B(11), fill=(46, 125, 50))


def scene_gaza(d, x, y, w, h, detail=True):
    sky(d, x, y, w, h, SKY_DUSK, (250, 226, 180))
    sun(d, x + w - 30, y + 20, 11)
    hills(d, x, y + h * 0.55, w, h * 0.45, (168, 160, 120), (146, 138, 100))
    # clinic with MSF cross sign
    cx, cy = x + 24, y + h - 56
    d.rectangle([cx, cy, cx + 88, cy + 44], fill=(244, 238, 226),
                outline=(140, 130, 110))
    d.polygon([(cx - 4, cy), (cx + 44, cy - 14), (cx + 92, cy)],
              fill=(176, 30, 36))
    d.rectangle([cx + 34, cy + 6, cx + 54, cy + 26], fill=WHITE,
                outline=SCARLET)
    d.text((cx + 41, cy + 7), "+", font=F_SANS_X(13), fill=SCARLET)
    # mourners: small dark figures
    for fx in (x + 128, x + 146, x + 164):
        d.ellipse([fx, cy + 22, fx + 8, cy + 30], fill=(40, 40, 44))
        d.polygon([(fx - 2, cy + 30), (fx + 10, cy + 30), (fx + 6, cy + 44),
                   (fx + 2, cy + 44)], fill=(40, 40, 44))
    # flag
    d.line([(x + w - 22, y + 14), (x + w - 22, y + 44)], fill=INK, width=2)
    d.rectangle([x + w - 22, y + 14, x + w - 6, y + 26], fill=SCARLET)


def scene_riyadh(d, x, y, w, h, detail=True):
    sky(d, x, y, w, h, (150, 190, 220), (240, 220, 190))
    sun(d, x + 30, y + 20, 11)
    # skyline
    for bx, bw, bh in ((6, 26, 36), (36, 20, 48), (60, 30, 30)):
        tower_block(d, x + bx, y + h - bh - 12, bw, bh,
                    color=(110, 124, 148))
    # Kingdom tower-like spire
    d.polygon([(x + w - 52, y + h - 12), (x + w - 44, y + 22),
               (x + w - 36, y + h - 12)], fill=(96, 112, 140))
    d.rectangle([x + w - 52, y + h - 12, x + w - 36, y + h - 12],
                fill=(96, 112, 140))
    ground(d, x, y + h - 12, w, 12, (196, 186, 160))
    # intercept: missile trail + burst high in the sky
    d.line([(x + 30, y + 58), (x + w - 70, y + 26)], fill=(120, 120, 120),
           width=2)
    explosion(d, x + w - 62, y + 26, 13)
    # small interceptor streak
    d.line([(x + w - 96, y + 52), (x + w - 70, y + 30)], fill=WHITE, width=3)


def scene_blackfriday(d, x, y, w, h, detail=True):
    sky(d, x, y, w, h, (232, 226, 214), (244, 238, 226))
    # storefronts
    for sx, col in ((8, (176, 30, 36)), (66, (36, 83, 140)), (124, (46, 125, 50))):
        d.rectangle([x + sx, y + 26, x + sx + 52, y + h - 16], fill=col)
        d.rectangle([x + sx + 6, y + 34, x + sx + 46, y + h - 30],
                    fill=(250, 244, 226))
        if detail:
            d.text((x + sx + 10, y + 28), "SALE", font=F_SANS_X(9), fill=WHITE)
    # sale tag
    d.polygon([(x + w - 44, y + 10), (x + w - 14, y + 10), (x + w - 14, y + 30),
               (x + w - 44, y + 30), (x + w - 52, y + 20)], fill=GOLD)
    if detail:
        d.text((x + w - 42, y + 15), "-30%", font=F_SANS_X(9), fill=INK)
    ground(d, x, y + h - 14, w, 14, (120, 112, 96))
    # shopping bags
    for bx, col in ((x + 26, SCARLET), (x + 52, NAVY), (x + w - 60, GOLD)):
        d.polygon([(bx, y + h - 34), (bx + 20, y + h - 34),
                   (bx + 24, y + h - 14), (bx - 4, y + h - 14)], fill=col)
        d.arc([bx + 4, y + h - 42, bx + 16, y + h - 30], 180, 360,
              fill=INK, width=2)


def scene_entebbe(d, x, y, w, h, detail=True):
    """Enriched: UVRI lab, vial + virus motif, acacia, green hills."""
    sky(d, x, y, w, h, (178, 214, 232), (226, 240, 220))
    clouds(d, x, y, w, y + 10, 2)
    hills(d, x, y + h * 0.55, w, h * 0.45, (140, 180, 110), (112, 154, 88))
    # lab building
    lx, ly = x + 14, y + h - 54
    d.rectangle([lx, ly, lx + 96, ly + 42], fill=(244, 240, 228),
                outline=(140, 130, 110))
    d.rectangle([lx, ly - 8, lx + 96, ly], fill=(36, 83, 140))
    if detail:
        d.text((lx + 8, ly - 7), "UVRI LAB", font=F_SANS_X(8), fill=WHITE)
    for wx in range(lx + 8, lx + 90, 18):
        d.rectangle([wx, ly + 8, wx + 10, ly + 20], fill=(140, 180, 200))
    # mRNA vial + virus particles, right
    vx, vy = x + w - 44, y + 22
    d.rounded_rectangle([vx, vy, vx + 18, vy + 30], radius=4,
                        fill=(200, 230, 240), outline=(36, 83, 140))
    d.rectangle([vx + 4, vy - 6, vx + 14, vy], fill=(36, 83, 140))
    if detail:
        d.text((vx + 2, vy + 8), "mRNA", font=F_SANS_B(6), fill=NAVY)
    for px, py in ((x + w - 66, y + 52), (x + w - 20, y + 56),
                   (x + w - 52, y + 14)):
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=SCARLET)
        for ang in range(0, 360, 60):
            import math
            ex = px + 8 * math.cos(math.radians(ang))
            ey = py + 8 * math.sin(math.radians(ang))
            d.line([(px, py), (ex, ey)], fill=SCARLET, width=1)
    # acacia tree
    tree(d, x + w - 30, y + h - 34, 1.0)
    d.ellipse([x + w - 46, y + h - 52, x + w - 14, y + h - 42],
              fill=(74, 130, 74))


def scene_falklands(d, x, y, w, h, detail=True):
    sky(d, x, y, w, h, (168, 205, 226), (214, 230, 238))
    clouds(d, x, y, w, y + 10, 2)
    # sea
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(52, 110, 150))
    for wy in (0.62, 0.74, 0.88):
        for wx in range(6, w - 10, 26):
            d.arc([x + wx, y + h * wy, x + wx + 16, y + h * wy + 8], 180, 360,
                  fill=WHITE, width=2)
    # oil platform / ship
    sx, sy = x + w / 2 - 34, y + h * 0.42
    d.rectangle([sx, sy, sx + 68, sy + 14], fill=(200, 120, 60),
                outline=(120, 70, 30))
    d.rectangle([sx + 8, sy - 16, sx + 24, sy], fill=(200, 120, 60))
    d.rectangle([sx + 44, sy - 12, sx + 56, sy], fill=(200, 120, 60))
    d.line([(sx + 52, sy - 12), (sx + 52, sy - 26)], fill=INK, width=2)
    d.polygon([(sx + 52, sy - 26), (sx + 66, sy - 22), (sx + 52, sy - 18)],
              fill=SCARLET)
    # gavel badge for the tribunal
    d.ellipse([x + 10, y + 12, x + 34, y + 36], fill=GOLD, outline=WHITE,
              width=2)
    if detail:
        d.text((x + 16, y + 17), "18-3", font=F_SANS_X(9), fill=INK)


def scene_crete(d, x, y, w, h, detail=True):
    sky(d, x, y, w, h, (190, 216, 234), (246, 226, 190))
    sun(d, x + w - 28, y + 18, 11)
    d.rectangle([x, y + h * 0.5, x + w, y + h], fill=(52, 110, 150))
    for wy in (0.58, 0.72, 0.88):
        for wx in range(4, w - 10, 24):
            d.arc([x + wx, y + h * wy, x + wx + 15, y + h * wy + 7], 180, 360,
                  fill=WHITE, width=2)
    # rescue boat
    bx, by = x + w / 2 - 46, y + h * 0.46
    d.polygon([(bx, by), (bx + 92, by), (bx + 82, by + 16), (bx + 10, by + 16)],
              fill=(214, 90, 40))
    d.rectangle([bx + 40, by - 14, bx + 52, by], fill=(240, 238, 230))
    d.line([(bx + 46, by - 14), (bx + 46, by - 26)], fill=INK, width=2)
    d.polygon([(bx + 46, by - 26), (bx + 60, by - 21), (bx + 46, by - 16)],
              fill=SCARLET)
    # life ring
    d.ellipse([x + 14, y + h - 34, x + 38, y + h - 10], fill=WHITE,
              outline=SCARLET, width=4)
    d.ellipse([x + 20, y + h - 28, x + 32, y + h - 16], fill=(52, 110, 150))
    # distant island
    d.polygon([(x + w - 56, y + h * 0.5), (x + w - 34, y + h * 0.32),
               (x + w - 8, y + h * 0.5)], fill=(140, 160, 110))


def scene_macys(d, x, y, w, h, detail=True):
    sky(d, x, y, w, h, (178, 210, 232), (240, 232, 214))
    clouds(d, x, y, w, y + 10, 2)
    # buildings
    tower_block(d, x + 6, y + h - 44, 30, 44, color=(120, 134, 152))
    tower_block(d, x + w - 40, y + h - 52, 34, 52, color=(96, 112, 140))
    ground(d, x, y + h - 12, w, 12, (170, 160, 140))
    # star balloon on a string
    import math
    cx, cy = x + w / 2, y + 34
    pts = []
    for i in range(10):
        ang = i * math.pi / 5 - math.pi / 2
        rr = 20 if i % 2 == 0 else 9
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=GOLD, outline=(160, 120, 40))
    d.line([(cx, cy + 18), (cx + 8, y + h - 14)], fill=INK, width=1)
    # confetti
    for px, py, c in ((x + 20, y + 20, SCARLET), (x + 44, y + 44, NAVY),
                      (x + w - 52, y + 22, (46, 125, 50)),
                      (x + w - 70, y + 46, GOLD), (x + 70, y + 14, SCARLET)):
        d.rectangle([px, py, px + 5, py + 3], fill=c)
    # small marching band figures
    for fx in (x + 60, x + 82, x + 104):
        d.ellipse([fx, y + h - 34, fx + 7, y + h - 27], fill=(40, 40, 44))
        d.rectangle([fx + 1, y + h - 27, fx + 6, y + h - 14], fill=NAVY)


def scene_peru(d, x, y, w, h, detail=True):
    sky(d, x, y, w, h, (196, 220, 236), (244, 226, 196))
    hills(d, x, y + h * 0.5, w, h * 0.5, (110, 150, 96), (88, 128, 80))
    # snow caps
    d.polygon([(x + 20, y + h * 0.5), (x + 44, y + h * 0.32),
               (x + 68, y + h * 0.5)], fill=(240, 244, 248))
    d.polygon([(x + w - 70, y + h * 0.5), (x + w - 44, y + h * 0.36),
               (x + w - 18, y + h * 0.5)], fill=(240, 244, 248))
    # helicopter
    hx, hy = x + w / 2 - 10, y + 30
    d.ellipse([hx, hy, hx + 34, hy + 14], fill=(96, 110, 90))
    d.rectangle([hx + 30, hy + 4, hx + 52, hy + 9], fill=(96, 110, 90))
    d.line([(hx + 2, hy - 4), (hx + 32, hy - 4)], fill=INK, width=3)
    d.line([(hx + 50, hy - 4), (hx + 50, hy + 14)], fill=INK, width=2)
    d.line([(hx + 48, hy - 6), (hx + 52, hy - 6)], fill=INK, width=2)
    smoke(d, x + w - 40, y + h - 40, color=(120, 116, 110))
    explosion(d, x + w - 46, y + h - 52, 11)


def render_scene(name, w, h, detail=True):
    """Paint one scene at canonical 330x140, then scale to the card box."""
    tmp = Image.new("RGB", (330, 140), CREAM)
    d2 = ImageDraw.Draw(tmp)
    SCENES[name](d2, 0, 0, 330, 140, detail=detail)
    return tmp.resize((w, h), Image.LANCZOS)


PAGE = None


def paste_scene(name, x, y, w, h, detail=True):
    PAGE.paste(render_scene(name, w, h, detail), (x, y))


SCENES = {"kunar": scene_kunar, "magway": scene_magway,
          "drones": scene_drones, "taipei": scene_taipei,
          "melbourne": scene_melbourne, "gaza": scene_gaza,
          "riyadh": scene_riyadh, "blackfriday": scene_blackfriday,
          "entebbe": scene_entebbe, "falklands": scene_falklands,
          "crete": scene_crete, "macys": scene_macys, "peru": scene_peru}


# --- data: the 36 verified stories -----------------------------------------
LEADS = [
    dict(n=1, place="KUNAR", field="DISASTER", status="REPORTED",
         fig="10 DEAD · 110 HURT",
         head="Blast beside Afghan school kills 10",
         body="A depot holding mining explosives blew up beside a school "
              "in Asadabad at 10am. Officials blame negligence.",
         src="AP / CNN", scene="kunar"),
    dict(n=2, place="MAGWAY", field="WAR", status="REPORTED",
         fig="30+ DEAD",
         head="Airstrike on village school kills 30 or more",
         body="A jet struck a school and monastery in Sinbaungwe during a "
              "Thursday ceremony; the opposition NUG reported it Saturday.",
         src="REUTERS / NUG", scene="magway"),
    dict(n=3, place="KYIV", field="WAR", status="CLAIM",
         fig="1,246 CLAIMED",
         head="Russia says it downed 1,246 Ukrainian drones",
         body="Moscow claims a near-record night: 1,246 drones downed. "
              "Ukraine says Russia launched 162; 10 civilians were killed.",
         src="REUTERS / AP", scene="drones"),
]

MIDS = [
    dict(n=4, place="TAIPEI", field="ELECTION", status="CONFIRMED",
         fig="KMT HOLDS TAIPEI", head="Taiwan opposition holds Taipei",
         body="DPP wins 9 of 22; KMT keeps Taipei. 33 warplanes circled "
              "the island.", src="REUTERS", scene="taipei"),
    dict(n=5, place="MELBOURNE", field="ELECTION", status="CONFIRMED",
         fig="LABOR OUT · 12 YRS", head="Labor loses Victoria after 12 years",
         body="Coalition landslide; Wilson, 36, premier. Carroll loses his "
              "own seat.", src="ABC / REUTERS", scene="melbourne"),
    dict(n=6, place="GAZA CITY", field="WAR", status="REPORTED",
         fig="2 MSF GUARDS KILLED", head="Funerals for two MSF guards killed",
         body="Two watchmen died in a Friday-night strike. MSF says the "
              "clinic was marked.", src="MSF / REUTERS", scene="gaza"),
    dict(n=7, place="RIYADH", field="WAR", status="REPORTED",
         fig="MISSILE DOWNED", head="Saudi intercepts Houthi missile",
         body="Cruise missile aimed at Riyadh downed. Strikes on Sanaa "
              "wound 13–15.", src="SPA / REUTERS", scene="riyadh"),
    dict(n=8, place="NEW YORK", field="BUSINESS", status="CONFIRMED",
         fig="SALE −30%", head="Black Friday online spend hits record",
         body="Online spend $13.1bn, up 11.1% — a record. Discounts near "
              "30% on electronics.", src="REUTERS / ADOBE",
         scene="blackfriday"),
    dict(n=9, place="ENTEBBE", field="HEALTH", status="OFFICIAL",
         fig="FIRST mRNA TRIAL", head="Uganda starts first mRNA Ebola trial",
         body="Africa's first mRNA Ebola trial launches. Screening of 224 "
              "volunteers under way.", src="REUTERS", scene="entebbe"),
    dict(n=10, place="FALKLANDS", field="LAW", status="OFFICIAL",
         fig="TRIBUNAL 18–3", head="Tribunal rejects Argentina oil bid",
         body="Tribunal refuses to halt Sea Lion drilling. Milei: “not the "
              "final word”.", src="UN NEWS / REUTERS", scene="falklands"),
    dict(n=11, place="CRETE", field="MIGRATION", status="CONFIRMED",
         fig="~1,000 RESCUED", head="Greece rescues ~1,000 off Crete",
         body="About 1,000 rescued in a dozen operations. 41 saved at "
              "Gavdos; two bodies found.", src="REUTERS", scene="crete"),
    dict(n=12, place="NEW YORK", field="CULTURE", status="CONFIRMED",
         fig="100TH PARADE", head="Macy's 100th parade marches two days late",
         body="100 balloons, two days late after the storm. First "
              "postponement in 100 years.", src="AP", scene="macys"),
    dict(n=13, place="PERU", field="DISASTER", status="REPORTED",
         fig="8 DEAD", head="Military helicopter crash kills eight",
         body="Mi-17 crash kills eight; the pilot survives. The defence "
              "ministry confirmed Friday.", src="BBC / AFP", scene="peru"),
]

BRIEFS = [
    (14, "PARIS", "S&P cuts France outlook to negative", "France 24"),
    (15, "PARIS", "France enters technical recession; Q3 GDP −0.2%",
     "France 24"),
    (16, "TIRANA", "Student protests turn violent; water cannon used",
     "Reuters"),
    (17, "IBIZA", "Spain races to contain oil spill after ship capsizes",
     "France 24"),
    (18, "BRUSSELS", "EU defence chief warns of budget cuts",
     "France 24"),
    (19, "DÜSSELDORF", "Kabayel stops Hysa in two, keeps WBC belt",
     "Reuters"),
    (20, "CANARY IS.", "Fourteen found dead on migrant boat",
     "Reuters"),
    (21, "JERUSALEM", "Netanyahu offers rotation deal; Eisenkot may lead",
     "Reuters"),
    (22, "BAGHDAD", "Iran urges Iraq to reject US interference", "Reuters"),
    (23, "BEIRUT", "Eight nations urge Palestinian elections in 2027",
     "Reuters"),
    (24, "ANKARA", "IMF warns Türkiye faces a challenging year", "IMF"),
    (25, "BRASILIA", "Lula picks a banker to head the central bank",
     "La Nación"),
    (26, "CARACAS", "Venezuela to repeal opposition ban law", "Al Jazeera"),
    (27, "MEXICO CITY", "Albanese lands after Costa Rica barred her",
     "Reuters"),
    (28, "TOKYO", "Births rise for first time in 11 years", "Japan Times"),
    (29, "SHANGHAI", "Composite jumps 3.73%, Hang Seng up 2.1%", "CNBC"),
    (30, "SEOUL", "South Korea breaks ground on AI data centre", "Yonhap"),
    (31, "WASHINGTON", "Iran used Starlink in attacks, Post reports",
     "Reuters"),
    (32, "MANSFIELD", "USWNT seal World Cup spot, 8–0 over El Salvador",
     "AP"),
    (33, "COLUMBUS", "Crew eliminate Inter Miami 1–0, sweep series",
     "Reuters"),
    (34, "MINNEAPOLIS", "Grizzlies beat Timberwolves 114–109, NBA Cup",
     "AP"),
    (35, "INDIANAPOLIS", "LeBron scores 21, 76ers beat Pacers 111–87",
     "AP"),
    (36, "SAN FRANCISCO", "OpenAI countersues Apple over secrets",
     "Reuters"),
]

NUMBERS = [
    ("53.7%", "KMT's vote in Taipei"),
    ("110", "hurt in Kunar blast"),
    ("1,246", "drones: Russia's claim"),
    ("$13.1bn", "record US Black Friday spend"),
    ("18–3", "sea tribunal ruling"),
    ("100th", "Macy's parade, NYC"),
]

CHIPS = [
    ("EUROPE", 9, (36, 83, 140)), ("MIDDLE EAST", 6, (140, 90, 30)),
    ("N. AMERICA", 9, (46, 125, 50)), ("LATIN AM.", 4, (176, 30, 36)),
    ("E. ASIA", 4, (120, 60, 140)), ("AFRICA", 1, (150, 110, 20)),
    ("S. ASIA", 1, (200, 90, 90)), ("SE ASIA", 1, (30, 120, 120)),
    ("OCEANIA", 1, (90, 90, 90)),
]

TIMELINE = ("SATURDAY IN UTC  —  04:27 Houthi missile downed  ·  05:30 "
            "Kunar blast  ·  07:00 Victoria polls close  ·  08:00 Taiwan "
            "polls close  ·  13:30 Macy's steps off  ·  15:48 Black Friday "
            "$13.1bn")

SUBLINE = ("KMT holds Taipei in Taiwan vote  ·  Afghan school blast: "
           "officials count 10 dead  ·  Russia claims 1,246 drones downed")

# map pins (fraction of map box): story number -> (fx, fy). Spread so no
# two pins overlap: the Middle East cluster is fanned out on purpose.
PINS = {1: (0.69, 0.34), 2: (0.80, 0.45), 3: (0.56, 0.22),
        4: (0.87, 0.42), 5: (0.89, 0.72), 6: (0.58, 0.39),
        7: (0.63, 0.44), 8: (0.21, 0.29), 9: (0.56, 0.56),
        10: (0.31, 0.74), 11: (0.51, 0.32), 12: (0.26, 0.36),
        13: (0.27, 0.59)}

# simplified continents, normalised coords inside the map box
CONTINENTS = [
    [(0.03, 0.20), (0.09, 0.08), (0.19, 0.05), (0.28, 0.10),
     (0.31, 0.19), (0.28, 0.27), (0.24, 0.33), (0.20, 0.40),
     (0.16, 0.44), (0.12, 0.38), (0.07, 0.30)],            # N. America
    [(0.23, 0.48), (0.30, 0.45), (0.36, 0.52), (0.37, 0.62),
     (0.33, 0.75), (0.29, 0.73), (0.25, 0.60), (0.22, 0.52)],  # S. America
    [(0.44, 0.42), (0.51, 0.37), (0.59, 0.39), (0.63, 0.47),
     (0.60, 0.60), (0.55, 0.69), (0.50, 0.62), (0.46, 0.52)],  # Africa
    [(0.44, 0.20), (0.50, 0.14), (0.57, 0.16), (0.58, 0.24),
     (0.53, 0.29), (0.46, 0.29), (0.43, 0.25)],             # Europe
    [(0.58, 0.13), (0.70, 0.07), (0.84, 0.08), (0.94, 0.16),
     (0.97, 0.26), (0.92, 0.33), (0.85, 0.30), (0.84, 0.38),
     (0.78, 0.42), (0.72, 0.36), (0.64, 0.32), (0.58, 0.24)],  # Asia
    [(0.63, 0.33), (0.67, 0.31), (0.69, 0.38), (0.66, 0.44),
     (0.62, 0.40)],                                          # India
    [(0.76, 0.40), (0.81, 0.38), (0.83, 0.46), (0.79, 0.52),
     (0.76, 0.46)],                                          # SE Asia
    [(0.84, 0.66), (0.92, 0.63), (0.96, 0.70), (0.93, 0.78),
     (0.85, 0.77)],                                          # Australia
    [(0.42, 0.16), (0.45, 0.14), (0.46, 0.20), (0.43, 0.21)],  # Britain
    [(0.93, 0.30), (0.95, 0.28), (0.96, 0.36), (0.94, 0.38)],  # Japan
]


# --- page layout -----------------------------------------------------------
def fit_one_line(draw, text, fnt, max_w):
    """Truncate with an ellipsis so text fits on one line."""
    if draw.textlength(text, font=fnt) <= max_w:
        return text
    words = text.split()
    while words and draw.textlength(" ".join(words) + " …", font=fnt) > max_w:
        words.pop()
    return " ".join(words) + " …"


def draw_kicker(d):
    d.rectangle([0, 0, W, 24], fill=NAVY)
    f = F_SANS_B(11)
    t = ("THE WORLD IN ONE DAY  ·  36 DATED STORIES  ·  9 REGIONS  ·  "
         "13 DRAWN SCENES  ·  ALL FROM SATURDAY 28 NOVEMBER 2026")
    d.text(((W - d.textlength(t, font=f)) / 2, 5), t, font=f, fill=WHITE)


def draw_masthead(d):
    f = F_MAST(57)
    t = "Saturday 28 November 2026"
    d.text(((W - d.textlength(t, font=f)) / 2, 28), t, font=f, fill=INK)
    d.rectangle([10, 100, W - 10, 103], fill=SCARLET)
    f2 = F_SERIF_IT(16)
    d.text(((W - d.textlength(SUBLINE, font=f2)) / 2, 108), SUBLINE,
           font=f2, fill=SCARLET)


def draw_numbers(d, y0):
    d.line([(10, y0), (W - 10, y0)], fill=LIGHT_LINE, width=1)
    d.line([(10, y0 + 54), (W - 10, y0 + 54)], fill=LIGHT_LINE, width=1)
    cell = (W - 20) / 6
    for i, (num, label) in enumerate(NUMBERS):
        x = 10 + i * cell
        f_num = F_SERIF(27)
        f_lab = F_SANS(9)
        d.text((x + (cell - d.textlength(num, font=f_num)) / 2, y0 + 4),
               num, font=f_num, fill=SCARLET)
        lab = fit_one_line(d, label, f_lab, cell - 8)
        d.text((x + (cell - d.textlength(lab, font=f_lab)) / 2, y0 + 36),
               lab, font=f_lab, fill=GREY)
        if i:
            d.line([(x, y0 + 6), (x, y0 + 48)], fill=LIGHT_LINE, width=1)


def draw_chips(d, y0):
    f = F_SANS_B(10)
    widths = [d.textlength(f"{name} {n}", font=f) + 16 for name, n, _ in CHIPS]
    total = sum(widths) + 5 * (len(CHIPS) - 1)
    x = (W - total) / 2
    for (name, n, color), wdt in zip(CHIPS, widths):
        pill(d, x, y0, wdt, 18, color)
        d.text((x + 8, y0 + 3), f"{name} {n}", font=f, fill=WHITE)
        x += wdt + 5


def draw_timeline(d, y0):
    d.rectangle([0, y0, W, y0 + 24], fill=NAVY)
    f = F_SANS(11)
    d.text(((W - d.textlength(TIMELINE, font=f)) / 2, y0 + 5), TIMELINE,
           font=f, fill=WHITE)


def lead_card(d, x, y, w, s):
    scene_h = 140
    paste_scene(s["scene"], x, y, w, scene_h, detail=True)
    badge_num(d, x + 16, y + 16, s["n"], 12)
    fig_band(d, x, y + scene_h - 18, w, s["fig"])
    yy = y + scene_h + 6
    f_reg = F_SANS_B(9)
    d.text((x, yy), f"{s['place']} · {s['field']}", font=f_reg, fill=SCARLET)
    status_pill(d, x + w - 62, yy - 1, s["status"])
    yy += 15
    f_head = F_SERIF(19)
    lines = wrap(d, s["head"], f_head, w)[:3]
    yy = text_block(d, x, yy, lines, f_head, INK, leading=22)
    yy += 2
    f_body = F_SANS(10)
    lines = wrap(d, s["body"], f_body, w)[:3]
    yy = text_block(d, x, yy, lines, f_body, (60, 56, 50), leading=12)
    yy += 3
    d.text((x, yy), s["src"], font=F_SANS_B(9), fill=GREY)
    return yy + 11


def mid_card(d, x, y, w, s):
    scene_h = 58
    paste_scene(s["scene"], x, y, w, scene_h, detail=False)
    badge_num(d, x + 13, y + 13, s["n"], 10)
    fig_band(d, x, y + scene_h - 16, w, s["fig"])
    yy = y + scene_h + 4
    f_reg = F_SANS_B(8)
    d.text((x, yy), f"{s['place']} · {s['field']}", font=f_reg, fill=SCARLET)
    status_pill(d, x + w - 58, yy - 1, s["status"])
    yy += 13
    f_head = F_SERIF(13)
    lines = wrap(d, s["head"], f_head, w)[:2]
    yy = text_block(d, x, yy, lines, f_head, INK, leading=15)
    f_body = F_SANS(9)
    lines = wrap(d, s["body"], f_body, w)[:2]
    yy = text_block(d, x, yy, lines, f_body, (60, 56, 50), leading=11)
    yy += 2
    d.text((x, yy), s["src"], font=F_SANS_B(8), fill=GREY)
    return yy + 9


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=MAP_BG, outline=LIGHT_LINE)
    # faint graticule
    for gx in range(1, 6):
        gx0 = x + w * gx / 6
        d.line([(gx0, y + 4), (gx0, y + h - 4)], fill=(222, 212, 186))
    for gy in range(1, 4):
        gy0 = y + h * gy / 4
        d.line([(x + 4, gy0), (x + w - 4, gy0)], fill=(222, 212, 186))
    for poly in CONTINENTS:
        pts = [(x + px * w, y + py * h) for px, py in poly]
        d.polygon(pts, fill=MAP_GREEN, outline=MAP_GREEN_DK)
    for n, (fx, fy) in PINS.items():
        badge_num(d, x + fx * w, y + fy * h, n, 8)


def draw_briefs(d, x, y, w, rows_h):
    f_num = F_SANS_X(9)
    f_pl = F_SANS_B(9)
    f_tx = F_SANS(9)
    f_src = F_SANS(9)
    half = (len(BRIEFS) + 1) // 2
    cols = [BRIEFS[:half], BRIEFS[half:]]
    col_w = w / 2 - 6
    for ci, col in enumerate(cols):
        cx = x + ci * (w / 2)
        yy = y
        for n, place, txt, src in col:
            d.text((cx, yy), str(n), font=f_num, fill=SCARLET)
            tx = cx + 18
            d.text((tx, yy), place + " — ", font=f_pl, fill=INK)
            rest = d.textlength(place + " — ", font=f_pl)
            full = txt + " (" + src + ")"
            full = fit_one_line(d, full, f_tx, col_w - 18 - rest)
            d.text((tx + rest, yy), full, font=f_tx, fill=(60, 56, 50))
            yy += rows_h
    return yy


def draw_datecheck(d, y0):
    d.rectangle([10, y0, W - 10, y0 + 50], outline=SCARLET, width=2)
    d.rectangle([12, y0 + 2, 104, y0 + 48], fill=SCARLET)
    f = F_SANS_X(12)
    d.text((20, y0 + 10), "DATE", font=f, fill=WHITE)
    d.text((20, y0 + 26), "CHECK", font=f, fill=WHITE)
    f2 = F_SANS_B(11)
    t = ("NOT ON THIS PAGE — Friday's news, left off on purpose: "
         "Germany's €556bn budget (27 Nov) · Kenya cult verdict (27 Nov) · "
         "ICJ Rohingya ruling (21 Nov) · $6.3bn crypto theft (29 Oct).")
    lines = wrap(d, t, f2, W - 140)
    text_block(d, 116, y0 + 6, lines, f2, INK, leading=14)
    f3 = F_SANS(10)
    t2 = ("Every story on this page happened, or was first reported, on "
          "Saturday 28 November 2026 (UTC).")
    d.text((116, y0 + 36), t2, font=f3, fill=GREY)


def draw_footer(d, y0):
    f = F_SANS_B(10)
    d.text((10, y0), "HOW SURE:", font=f, fill=SCARLET)
    f2 = F_SANS(10)
    legend = ("CONFIRMED  two or more wires    ·    REPORTED  one named "
              "outlet    ·    CLAIM  one side's account    ·    OFFICIAL  "
              "an authority's own word")
    d.text((78, y0), legend, font=f2, fill=INK)
    f3 = F_SANS(9)
    credit = ("THE SCARLET MERIDIAN  ·  Saturday 28 November 2026  ·  "
              "Drawn illustrations, not photographs.")
    d.text(((W - d.textlength(credit, font=f3)) / 2, y0 + 16), credit,
           font=f3, fill=GREY)


def build():
    global PAGE
    img = Image.new("RGB", (W, H), CREAM)
    PAGE = img
    d = ImageDraw.Draw(img)
    draw_kicker(d)
    draw_masthead(d)
    draw_numbers(d, 130)
    draw_chips(d, 190)
    draw_timeline(d, 214)
    # leads
    y = 244
    col_w = (W - 20 - 16) // 3
    lead_end = y
    for i, s in enumerate(LEADS):
        x = 10 + i * (col_w + 8)
        end = lead_card(d, x, y, col_w if i < 2 else W - 10 - x, s)
        lead_end = max(lead_end, end)
    # mid grid, two rows of five
    y = lead_end + 6
    mid_w = (W - 20 - 24) // 5
    row_end = y
    for r in range(2):
        row_y = y + r * 138
        for c in range(5):
            s = MIDS[r * 5 + c]
            x = 10 + c * (mid_w + 6)
            end = mid_card(d, x, row_y, mid_w, s)
            row_end = max(row_end, end)
    y = row_end + 4
    # section headers
    f_h = F_SANS_X(12)
    d.text((10, y), "WHERE IT HAPPENED", font=f_h, fill=SCARLET)
    f_h2 = F_SANS(9)
    d.text((150, y + 2), "pins = pictures 1–13", font=f_h2, fill=GREY)
    d.text((352, y), "ALSO ON SATURDAY — 23 MORE DATED STORIES", font=f_h,
           fill=SCARLET)
    y += 16
    map_h = 936 - y
    draw_map(d, 10, y, 330, map_h)
    draw_briefs(d, 352, y + 1, W - 10 - 352, 12)
    draw_datecheck(d, 942)
    draw_footer(d, 996)
    img.save(OUT, "PNG", optimize=True)
    return OUT


if __name__ == "__main__":
    path = build()
    print("wrote", path, os.path.getsize(path), "bytes")
