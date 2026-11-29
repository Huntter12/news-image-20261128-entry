#!/usr/bin/env python3
"""THE SCARLET MERIDIAN -- Saturday 28 November 2026, 36 stories.

One 1024x1024 broadsheet front page, drawn entirely with Pillow.
Concept: fewer, bigger, brighter. 36 stories (not 53): 3 large lead
scenes, 10 mid scenes in a clean 2-row grid, one bold standalone
number strip, one large world map, briefs in 2 readable columns.
Every scene is a bright flat illustration -- no mostly-dark panels.
Every fact is traced to the outlet named beside it; see stories.md.
Deterministic: no clock, no randomness, fixed palette and geometry.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

PAPER = (247, 241, 222)      # warm cream newsprint
INK = (26, 26, 26)
RED = (122, 14, 30)          # deep scarlet masthead
RED2 = (176, 30, 40)         # bright scarlet accent
NAVY = (31, 42, 68)          # timeline / number-strip ink
GOLD = (201, 162, 39)
SAGE = (122, 155, 110)       # map land
SAGE_D = (90, 120, 82)
SKY1 = (186, 220, 240)       # pale morning blue
SKY2 = (245, 233, 200)       # pale warm horizon
SEA = (140, 190, 210)
SAND = (232, 205, 150)
GREEN = (150, 190, 120)
WHITE = (255, 255, 255)
GREY = (90, 90, 90)

FD = "/usr/share/fonts/truetype/dejavu/"


def font(name, size):
    return ImageFont.truetype(FD + name, size)


SERIF = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF_R = lambda s: font("DejaVuSerif.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap to max_w pixels; returns list of lines."""
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, lines, fnt, fill, leading=None):
    if leading is None:
        leading = fnt.size + 3
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def sky(d, box, top=SKY1, bot=SKY2):
    """Vertical gradient sky inside box (x0,y0,x1,y1)."""
    x0, y0, x1, y1 = box
    n = max(1, y1 - y0)
    for i in range(n):
        t = i / n
        c = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        d.line([(x0, y0 + i), (x1, y0 + i)], fill=c)


def sun(d, cx, cy, r, col=(250, 205, 90)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col, outline=(230, 170, 60), width=2)


def cloud(d, cx, cy, s, col=(255, 255, 255)):
    d.ellipse([cx - s, cy - s // 2, cx + s, cy + s // 2], fill=col)
    d.ellipse([cx - s // 2, cy - s // 2 - 4, cx + s // 2, cy + s // 2 - 4], fill=col)


def hills(d, box, col=GREEN, col2=(120, 165, 95)):
    x0, y0, x1, y1 = box
    d.polygon([(x0, y1), (x0, y0 + 26), (x0 + 90, y0 + 6),
               (x0 + 200, y0 + 24), (x1, y0 + 10), (x1, y1)], fill=col)
    d.polygon([(x0, y1), (x0, y0 + 40), (x0 + 140, y0 + 22),
               (x1 - 60, y0 + 38), (x1, y0 + 30), (x1, y1)], fill=col2)


def burst(d, cx, cy, r, col=(245, 140, 40)):
    """Starburst: alternating long/short rays + orange core."""
    pts = []
    for i in range(16):
        ang = math.pi * i / 8
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=col)
    d.ellipse([cx - r * 0.42, cy - r * 0.42, cx + r * 0.42, cy + r * 0.42],
              fill=(255, 205, 80))


def building(d, x, y, w, h, col, roof=None):
    d.rectangle([x, y, x + w, y + h], fill=col, outline=(60, 60, 60), width=1)
    if roof:
        d.polygon([(x - 3, y), (x + w // 2, y - 12), (x + w + 3, y)], fill=roof)
    for wx in range(x + 6, x + w - 6, 12):
        for wy in range(y + 8, y + h - 6, 12):
            d.rectangle([wx, wy, wx + 6, wy + 7], fill=(255, 240, 180))


def person(d, x, y, s, shirt, skin=(220, 180, 140)):
    d.ellipse([x - s // 2, y - s, x + s // 2, y - s // 2], fill=skin)
    d.polygon([(x - s // 2, y - s // 2), (x + s // 2, y - s // 2),
               (x + s // 3, y + s), (x - s // 3, y + s)], fill=shirt)


def badge(d, x, y, text, fill=RED2, fg=WHITE, size=10):
    f = SANS_B(size)
    tw = d.textlength(text, font=f)
    d.rounded_rectangle([x, y, x + tw + 12, y + size + 8], radius=3, fill=fill)
    d.text((x + 6, y + 4), text, font=f, fill=fg)
    return tw + 12


def chip(d, x, y, text, fill, fg=WHITE, size=9):
    f = SANS_B(size)
    tw = d.textlength(text, font=f)
    d.rounded_rectangle([x, y, x + tw + 12, y + 16], radius=8, fill=fill)
    d.text((x + 6, y + 3), text, font=f, fill=fg)
    return tw + 12

# ---------------------------------------------------------------- scenes
# Each scene draws inside box (x0,y0,x1,y1). All bright flat illustration.

def scene_kunar(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (190, 222, 242), (250, 230, 190))
    sun(d, x1 - 40, y0 + 26, 16)
    cloud(d, x0 + 60, y0 + 20, 26)
    d.polygon([(x0, y1), (x0, y0 + 62), (x0 + 80, y0 + 30),
               (x0 + 170, y0 + 58), (x1, y0 + 38), (x1, y1)], fill=(170, 180, 150))
    d.rectangle([x0, y1 - 22, x1, y1], fill=(200, 175, 120))
    building(d, x0 + 24, y1 - 78, 120, 56, (245, 240, 225), roof=RED)
    d.rectangle([x0 + 62, y1 - 44, x0 + 82, y1 - 22], fill=(90, 60, 40))
    d.text((x0 + 34, y1 - 72), "SCHOOL", font=SANS_B(11), fill=RED)
    burst(d, x1 - 78, y1 - 62, 26)
    d.ellipse([x1 - 108, y1 - 40, x1 - 48, y1 - 22], fill=(120, 120, 120))
    d.ellipse([x1 - 96, y1 - 52, x1 - 60, y1 - 30], fill=(150, 150, 150))
    # ambulance: white van with red cross, right foreground
    d.rectangle([x1 - 150, y1 - 34, x1 - 96, y1 - 12], fill=WHITE, outline=RED, width=2)
    d.rectangle([x1 - 126, y1 - 30, x1 - 118, y1 - 16], fill=RED)
    d.rectangle([x1 - 122, y1 - 26, x1 - 114, y1 - 20], fill=RED)
    d.ellipse([x1 - 144, y1 - 14, x1 - 134, y1 - 4], fill=INK)
    d.ellipse([x1 - 108, y1 - 14, x1 - 98, y1 - 4], fill=INK)
    person(d, x0 + 170, y1 - 8, 12, (40, 90, 160))
    person(d, x0 + 190, y1 - 8, 12, (160, 40, 40))


def scene_magway(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (200, 228, 245), (252, 240, 205))
    sun(d, x0 + 42, y0 + 24, 15)
    cloud(d, x1 - 70, y0 + 18, 24)
    hills(d, (x0, y0 + 58, x1, y1))
    d.rectangle([x0, y1 - 18, x1, y1], fill=(140, 180, 100))
    # schoolhouse left, monastery spire right
    building(d, x0 + 20, y1 - 62, 110, 44, (250, 244, 220), roof=(150, 60, 40))
    d.text((x0 + 30, y1 - 56), "SCHOOL", font=SANS_B(10), fill=(150, 60, 40))
    d.polygon([(x1 - 70, y1 - 18), (x1 - 70, y1 - 66), (x1 - 46, y1 - 88),
               (x1 - 22, y1 - 66), (x1 - 22, y1 - 18)], fill=(210, 170, 90))
    d.polygon([(x1 - 52, y1 - 88), (x1 - 46, y1 - 100), (x1 - 40, y1 - 88)],
              fill=(176, 30, 40))
    # small high jet + one burst, open sky kept
    d.polygon([(x0 + 150, y0 + 22), (x0 + 172, y0 + 28), (x0 + 150, y0 + 32)],
              fill=(70, 70, 70))
    burst(d, x0 + 210, y0 + 52, 14)
    person(d, x0 + 150, y1 - 6, 11, (30, 120, 60))
    person(d, x0 + 168, y1 - 6, 11, (200, 140, 40))


def scene_kyiv(d, box):
    # Dawn, NOT night: pale blue-grey morning sky, city silhouette,
    # small drone dots and orange bursts -- bright and legible.
    x0, y0, x1, y1 = box
    sky(d, box, (205, 220, 235), (250, 225, 180))
    sun(d, x1 - 46, y0 + 24, 15, col=(255, 215, 110))
    cloud(d, x0 + 70, y0 + 18, 26)
    # city silhouette in soft slate blue
    for i, (bx, bw, bh) in enumerate([(0, 44, 34), (52, 30, 52), (90, 52, 40),
                                      (150, 36, 60), (196, 46, 44), (250, 40, 56)]):
        d.rectangle([x0 + bx, y1 - 30 - bh, x0 + bx + bw, y1 - 30],
                    fill=(110, 130, 155))
        for wy in range(y1 - 30 - bh + 8, y1 - 34, 12):
            d.rectangle([x0 + bx + 6, wy, x0 + bx + 12, wy + 6],
                        fill=(255, 225, 130))
    d.rectangle([x0, y1 - 30, x1, y1], fill=(150, 165, 130))
    # drone swarm: tiny dark dots with dashed trails
    for (dx, dy) in [(40, 26), (90, 40), (150, 22), (205, 44), (255, 28), (290, 48)]:
        d.ellipse([x0 + dx - 2, y0 + dy - 2, x0 + dx + 2, y0 + dy + 2], fill=INK)
        d.line([(x0 + dx - 14, y0 + dy + 8), (x0 + dx - 2, y0 + dy)], fill=GREY, width=1)
    burst(d, x0 + 120, y0 + 62, 16)
    burst(d, x0 + 250, y0 + 70, 12)


def scene_taipei(d, box):
    x0, y0, x1, y1 = box
    sky(d, box)
    sun(d, x1 - 36, y0 + 22, 14)
    # Taipei 101 silhouette, light blue-grey
    d.polygon([(x1 - 78, y1 - 24), (x1 - 78, y0 + 34), (x1 - 62, y0 + 18),
               (x1 - 46, y0 + 34), (x1 - 46, y1 - 24)], fill=(120, 150, 180))
    for bx in range(x0 + 8, x1 - 90, 26):
        building(d, bx, y1 - 58, 20, 34, (180, 195, 210))
    d.rectangle([x0, y1 - 24, x1, y1], fill=(190, 185, 165))
    # red ballot box, front centre
    d.rectangle([x0 + 66, y1 - 66, x0 + 130, y1 - 24], fill=RED2, outline=INK, width=2)
    d.rectangle([x0 + 60, y1 - 74, x0 + 136, y1 - 66], fill=(140, 20, 30))
    d.polygon([(x0 + 92, y1 - 96), (x0 + 104, y1 - 96), (x0 + 110, y1 - 74),
               (x0 + 86, y1 - 74)], fill=WHITE, outline=INK)
    d.line([(x0 + 92, y1 - 90), (x0 + 98, y1 - 80), (x0 + 106, y1 - 94)],
           fill=(30, 140, 70), width=3)
    d.text((x0 + 74, y1 - 56), "VOTE", font=SANS_B(13), fill=WHITE)
    person(d, x0 + 150, y1 - 6, 12, (40, 90, 160))
    person(d, x0 + 170, y1 - 6, 12, (30, 130, 80))


def scene_melbourne(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (170, 210, 240), (250, 238, 205))
    sun(d, x0 + 34, y0 + 20, 13)
    cloud(d, x1 - 60, y0 + 16, 22)
    # parliament: white colonnade on green lawn
    d.rectangle([x0, y1 - 26, x1, y1], fill=(140, 185, 110))
    d.rectangle([x0 + 30, y1 - 74, x1 - 30, y1 - 26], fill=(245, 242, 230),
                outline=(120, 110, 90), width=1)
    d.polygon([(x0 + 24, y1 - 74), (x0 + (x1 - x0) // 2, y1 - 92),
               (x1 - 24, y1 - 74)], fill=(200, 60, 50))
    for cx in range(x0 + 42, x1 - 42, 22):
        d.rectangle([cx, y1 - 68, cx + 8, y1 - 26], fill=(220, 210, 185))
    d.rectangle([x0 + 86, y1 - 52, x0 + 110, y1 - 26], fill=(90, 60, 40))
    # flags
    d.line([(x0 + 52, y1 - 92), (x0 + 52, y1 - 108)], fill=INK, width=2)
    d.polygon([(x0 + 52, y1 - 108), (x0 + 70, y1 - 103), (x0 + 52, y1 - 98)],
              fill=(40, 80, 160))
    person(d, x0 + 150, y1 - 6, 11, (160, 40, 40))


def scene_gaza(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (195, 225, 243), (250, 235, 200))
    sun(d, x1 - 34, y0 + 20, 13)
    # white clinic building, olive trees, daylight crowd
    d.rectangle([x0, y1 - 24, x1, y1], fill=(205, 190, 140))
    building(d, x0 + 26, y1 - 66, 100, 42, (250, 250, 245), roof=(120, 120, 120))
    d.rectangle([x0 + 66, y1 - 40, x0 + 86, y1 - 24], fill=(176, 30, 40))
    d.rectangle([x0 + 74, y1 - 48, x0 + 78, y1 - 32], fill=WHITE)
    d.rectangle([x0 + 70, y1 - 44, x0 + 82, y1 - 36], fill=WHITE)
    d.text((x0 + 34, y1 - 60), "MSF", font=SANS_B(11), fill=RED2)
    for tx in (x1 - 66, x1 - 40):
        d.ellipse([tx - 12, y1 - 62, tx + 12, y1 - 40], fill=(110, 150, 80))
        d.rectangle([tx - 2, y1 - 42, tx + 2, y1 - 24], fill=(120, 90, 50))
    for i, px in enumerate(range(x0 + 140, x1 - 8, 16)):
        person(d, px, y1 - 4, 10, ((40, 90, 160), (160, 40, 40), (30, 130, 80))[i % 3])


def scene_riyadh(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (180, 215, 240), (250, 228, 185))
    sun(d, x0 + 36, y0 + 20, 14)
    cloud(d, x1 - 70, y0 + 18, 24)
    # towers
    for bx, bw, bh in [(10, 26, 46), (44, 20, 62), (72, 30, 38), (150, 24, 56)]:
        building(d, x0 + bx, y1 - 30 - bh, bw, bh, (190, 200, 215))
    d.rectangle([x0, y1 - 30, x1, y1], fill=(225, 200, 150))
    # interceptor trail arcing up to a burst
    d.arc([x0 + 120, y0 + 8, x1 - 20, y0 + 90], start=200, end=340, fill=WHITE, width=3)
    burst(d, x1 - 52, y0 + 34, 13)
    d.polygon([(x1 - 70, y0 + 44), (x1 - 56, y0 + 52), (x1 - 70, y0 + 56)],
              fill=(80, 80, 80))


def scene_blackfriday(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (200, 225, 245), (252, 240, 210))
    # bright storefront with red SALE banner
    d.rectangle([x0, y1 - 22, x1, y1], fill=(200, 185, 150))
    building(d, x0 + 16, y1 - 66, 150, 44, (90, 130, 190), roof=None)
    d.rectangle([x0 + 16, y1 - 66, x1 - 16, y1 - 46], fill=RED2)
    d.text((x0 + 26, y1 - 62), "SALE  -30%", font=SANS_B(13), fill=WHITE)
    for wx in range(x0 + 24, x1 - 30, 22):
        d.rectangle([wx, y1 - 40, wx + 14, y1 - 22], fill=(255, 240, 180))
    # shopping bags
    for i, bx in enumerate((x0 + 30, x0 + 62, x0 + 94)):
        col = [(176, 30, 40), (40, 90, 160), (30, 130, 80)][i]
        d.polygon([(bx, y1 - 20), (bx + 18, y1 - 20), (bx + 15, y1 - 2),
                   (bx + 3, y1 - 2)], fill=col)
        d.arc([bx + 4, y1 - 26, bx + 14, y1 - 14], start=180, end=360, fill=INK, width=2)


def scene_entebbe(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (185, 220, 240), (245, 238, 205))
    sun(d, x1 - 34, y0 + 20, 13)
    hills(d, (x0, y0 + 52, x1, y1), (150, 190, 120), (120, 165, 95))
    d.rectangle([x0, y1 - 20, x1, y1], fill=(140, 180, 100))
    building(d, x0 + 24, y1 - 62, 110, 42, (250, 246, 230), roof=(40, 90, 160))
    d.text((x0 + 32, y1 - 56), "UVRI LAB", font=SANS_B(10), fill=NAVY)
    # big vial with green liquid
    d.rectangle([x1 - 52, y1 - 58, x1 - 28, y1 - 20], fill=WHITE, outline=INK, width=2)
    d.rectangle([x1 - 50, y1 - 40, x1 - 30, y1 - 22], fill=(60, 180, 90))
    d.rectangle([x1 - 48, y1 - 64, x1 - 32, y1 - 58], fill=(40, 90, 160))
    person(d, x0 + 150, y1 - 6, 11, (30, 130, 80))
    person(d, x0 + 168, y1 - 6, 11, (40, 90, 160))


def scene_falklands(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (190, 220, 242), (250, 236, 200))
    sun(d, x0 + 32, y0 + 20, 13)
    cloud(d, x1 - 60, y0 + 16, 22)
    d.rectangle([x0, y0 + 52, x1, y1], fill=SEA)
    for wy in range(y0 + 60, y1, 12):
        d.arc([x0 + 10 + (wy % 24), wy, x0 + 40 + (wy % 24), wy + 8],
              start=180, end=360, fill=WHITE, width=2)
    # oil platform: legs + deck + derrick
    d.rectangle([x0 + 70, y1 - 46, x0 + 130, y1 - 30], fill=(220, 170, 80))
    d.polygon([(x0 + 76, y1 - 30), (x0 + 70, y1 - 12), (x0 + 82, y1 - 12),
               (x0 + 88, y1 - 30)], fill=(150, 100, 50))
    d.polygon([(x0 + 118, y1 - 30), (x0 + 124, y1 - 12), (x0 + 132, y1 - 12),
               (x0 + 126, y1 - 30)], fill=(150, 100, 50))
    d.polygon([(x0 + 92, y1 - 46), (x0 + 96, y1 - 74), (x0 + 104, y1 - 74),
               (x0 + 108, y1 - 46)], fill=(200, 60, 50))
    d.text((x0 + 74, y1 - 42), "SEA LION", font=SANS_B(9), fill=INK)
    # gulls
    for gx, gy in [(x1 - 60, y0 + 22), (x1 - 40, y0 + 32)]:
        d.arc([gx - 8, gy - 5, gx, gy + 5], start=200, end=340, fill=INK, width=2)
        d.arc([gx, gy - 5, gx + 8, gy + 5], start=200, end=340, fill=INK, width=2)


def scene_crete(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (185, 220, 242), (250, 238, 205))
    sun(d, x0 + 32, y0 + 20, 13)
    d.rectangle([x0, y0 + 50, x1, y1], fill=SEA)
    for wy in range(y0 + 58, y1, 12):
        d.arc([x0 + 8 + (wy % 30), wy, x0 + 38 + (wy % 30), wy + 8],
              start=180, end=360, fill=WHITE, width=2)
    # rocky coast right
    d.polygon([(x1 - 46, y1), (x1 - 46, y0 + 62), (x1 - 20, y0 + 48),
               (x1, y0 + 58), (x1, y1)], fill=(170, 160, 130))
    # orange rescue boat
    d.polygon([(x0 + 30, y1 - 34), (x0 + 110, y1 - 34), (x0 + 100, y1 - 18),
               (x0 + 40, y1 - 18)], fill=(240, 110, 40))
    d.rectangle([x0 + 60, y1 - 46, x0 + 84, y1 - 34], fill=WHITE, outline=INK)
    person(d, x0 + 52, y1 - 36, 9, (40, 90, 160))
    person(d, x0 + 92, y1 - 36, 9, (176, 30, 40))


def scene_macys(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (190, 222, 243), (250, 236, 205))
    sun(d, x1 - 32, y0 + 18, 12)
    for bx in range(x0 + 6, x1 - 10, 30):
        building(d, bx, y1 - 52, 24, 28, (185, 195, 210))
    d.rectangle([x0, y1 - 24, x1, y1], fill=(190, 185, 160))
    # balloons: red star + blue round + gold star
    bx, by = x0 + 52, y0 + 26
    burst(d, bx, by, 15, col=(220, 50, 60))
    d.line([(bx, by + 14), (bx - 4, y1 - 24)], fill=GREY, width=1)
    d.ellipse([x0 + 100, y0 + 12, x0 + 130, y0 + 42], fill=(60, 120, 200),
              outline=INK, width=1)
    d.line([(x0 + 115, y0 + 42), (x0 + 110, y1 - 24)], fill=GREY, width=1)
    burst(d, x1 - 44, y0 + 30, 12, col=(230, 180, 50))
    d.line([(x1 - 44, y0 + 42), (x1 - 48, y1 - 24)], fill=GREY, width=1)
    # marchers
    for i, px in enumerate(range(x0 + 40, x1 - 20, 18)):
        person(d, px, y1 - 4, 10, ((176, 30, 40), (40, 90, 160), (30, 130, 80))[i % 3])


def scene_peru(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (190, 222, 242), (250, 235, 200))
    sun(d, x0 + 32, y0 + 20, 13)
    # green VRAEM valley
    d.polygon([(x0, y1), (x0, y0 + 56), (x0 + 70, y0 + 28),
               (x0 + 150, y0 + 52), (x1, y0 + 34), (x1, y1)], fill=(120, 165, 95))
    d.polygon([(x0, y1), (x0, y0 + 72), (x0 + 120, y0 + 58),
               (x1 - 40, y0 + 74), (x1, y0 + 62), (x1, y1)], fill=(150, 190, 120))
    d.rectangle([x0, y1 - 18, x1, y1], fill=(140, 180, 100))
    # small helicopter + smoke wisp, bright sky kept
    d.ellipse([x0 + 120, y0 + 24, x0 + 158, y0 + 38], fill=(200, 60, 50))
    d.rectangle([x0 + 152, y0 + 28, x0 + 172, y0 + 34], fill=(200, 60, 50))
    d.line([(x0 + 112, y0 + 26), (x0 + 168, y0 + 26)], fill=INK, width=2)
    d.line([(x0 + 132, y0 + 38), (x0 + 132, y0 + 46)], fill=INK, width=2)
    d.ellipse([x0 + 60, y0 + 52, x0 + 92, y0 + 70], fill=(200, 200, 200))
    d.ellipse([x0 + 76, y0 + 44, x0 + 104, y0 + 60], fill=(220, 220, 220))
    person(d, x0 + 170, y1 - 6, 11, (40, 90, 160))


SCENES = {
    1: scene_kunar, 2: scene_magway, 3: scene_kyiv, 4: scene_taipei,
    5: scene_melbourne, 6: scene_gaza, 7: scene_riyadh, 8: scene_blackfriday,
    9: scene_entebbe, 10: scene_falklands, 11: scene_crete, 12: scene_macys,
    13: scene_peru,
}

# ---------------------------------------------------------------- data
# Pictured stories 1-13: (number, place, kicker, headline, dek, badge,
# status, source). Facts exactly as in stories.md (v5 verified list).
LEADS = [
    (1, "KUNAR", "DISASTER",
     "Blast beside Afghan school kills 10",
     "A mining-explosives depot blew up beside a school in Asadabad at "
     "10am. Officials blame negligence.",
     "10 DEAD · 110 HURT", "REPORTED", "AP / CNN"),
    (2, "MAGWAY", "WAR",
     "Airstrike on village school kills 30 or more",
     "A jet struck a school and monastery in Sinbaungwe during a Thursday "
     "ceremony; the opposition NUG reported it Saturday.",
     "30+ DEAD", "REPORTED", "REUTERS / NUG"),
    (3, "KYIV", "WAR",
     "Russia says it downed 1,246 Ukrainian drones",
     "Moscow claims a near-record night: 1,246 drones downed. Ukraine "
     "says Russia launched 162; 10 civilians were killed.",
     "1,246 CLAIMED", "CLAIM", "REUTERS / AP"),
]

MIDS = [
    (4, "TAIPEI", "ELECTION", "Taiwan opposition holds Taipei",
     "DPP wins 9 of 22; KMT keeps Taipei.", "KMT HOLDS TAIPEI",
     "CONFIRMED", "REUTERS"),
    (5, "MELBOURNE", "ELECTION", "Labor loses Victoria after 12 years",
     "Coalition landslide; Wilson, 36, premier.", "LABOR OUT · 12 YRS",
     "CONFIRMED", "ABC / REUTERS"),
    (6, "GAZA CITY", "WAR", "Funerals for two MSF guards killed",
     "Two watchmen died in Friday-night strike.", "2 MSF GUARDS KILLED",
     "REPORTED", "MSF / REUTERS"),
    (7, "RIYADH", "WAR", "Saudi intercepts Houthi missile",
     "Cruise missile aimed at Riyadh downed.", "MISSILE DOWNED",
     "REPORTED", "SPA / REUTERS"),
    (8, "NEW YORK", "BUSINESS", "Black Friday online spend hits record",
     "Online spend $13.1bn, up 11.1% — record.", "SALE −30%",
     "CONFIRMED", "REUTERS / ADOBE"),
    (9, "ENTEBBE", "HEALTH", "Uganda starts first mRNA Ebola trial",
     "Africa's first mRNA Ebola trial launches.", "FIRST mRNA TRIAL",
     "OFFICIAL", "REUTERS"),
    (10, "FALKLANDS", "LAW", "Tribunal rejects Argentina oil bid",
     "Tribunal refuses to halt Sea Lion drilling.", "TRIBUNAL 18–3",
     "OFFICIAL", "UN NEWS / REUTERS"),
    (11, "CRETE", "MIGRATION", "Greece rescues ~1,000 off Crete",
     "About 1,000 rescued in a dozen operations.", "~1,000 RESCUED",
     "CONFIRMED", "REUTERS"),
    (12, "NEW YORK", "CULTURE", "Macy's 100th parade marches late",
     "100 balloons, two days late after storm.", "100TH PARADE",
     "CONFIRMED", "AP"),
    (13, "PERU", "DISASTER", "Military helicopter crash kills eight",
     "Mi-17 crash kills eight; pilot survives.", "8 DEAD",
     "REPORTED", "BBC / AFP"),
]

# Briefs 14-36: (number, place, text, source). One line each where possible.
BRIEFS = [
    (14, "PARIS", "S&P cuts France outlook to negative", "France 24"),
    (15, "PARIS", "France in technical recession; Q3 GDP −0.2%", "France 24"),
    (16, "TIRANA", "Student protests turn violent", "Reuters"),
    (17, "IBIZA", "Spain races to contain oil spill", "France 24"),
    (18, "BRUSSELS", "EU defence chief warns of budget cuts", "France 24"),
    (19, "DÜSSELDORF", "Kabayel stops Hysa in two", "Reuters"),
    (20, "CANARY IS.", "Fourteen found dead on migrant boat", "Reuters"),
    (21, "JERUSALEM", "Netanyahu offers rotation deal", "Reuters"),
    (22, "BAGHDAD", "Iran urges Iraq to reject US interference", "Reuters"),
    (23, "BEIRUT", "Eight nations urge Palestinian elections", "Reuters"),
    (24, "ANKARA", "IMF warns Türkiye faces a challenging year", "IMF"),
    (25, "BRASILIA", "Lula picks a banker for central bank", "La Nación"),
    (26, "CARACAS", "Venezuela to repeal opposition ban law", "Al Jazeera"),
    (27, "MEXICO CITY", "Albanese lands in Mexico City", "Reuters"),
    (28, "TOKYO", "Births rise for first time in 11 years", "Japan Times"),
    (29, "SHANGHAI", "Composite jumps 3.73%", "CNBC"),
    (30, "SEOUL", "South Korea breaks ground on AI data centre", "Yonhap"),
    (31, "WASHINGTON", "Iran used Starlink in attacks", "Reuters"),
    (32, "MANSFIELD", "USWNT seal World Cup spot with 8–0 win", "AP"),
    (33, "COLUMBUS", "Crew eliminate Inter Miami 1–0", "Reuters"),
    (34, "MINNEAPOLIS", "Grizzlies beat Timberwolves 114–109", "AP"),
    (35, "INDIANAPOLIS", "LeBron scores 21 in 76ers win", "AP"),
    (36, "SAN FRANCISCO", "OpenAI countersues Apple", "Reuters"),
]

NUMBERS = [
    ("1,246", "drones Russia says it downed overnight"),
    ("$13.1bn", "record US Black Friday online spend"),
    ("110", "hurt in the Kunar school blast"),
    ("~1,000", "rescued off Crete in a single day"),
    ("100", "balloons in Macy's 100th parade"),
    ("8–0", "USWNT rout El Salvador, reach World Cup"),
]

CHIPS = [("EUROPE 9", (31, 42, 68)), ("MIDDLE EAST 6", (122, 14, 30)),
         ("N. AMERICA 9", (176, 30, 40)), ("LATIN AM. 4", (40, 90, 60)),
         ("E. ASIA 4", (200, 140, 40)), ("AFRICA 1", (90, 120, 82)),
         ("S. ASIA 1", (150, 60, 40)), ("SE ASIA 1", (30, 130, 80)),
         ("OCEANIA 1", (120, 90, 140))]

TIMELINE = ("SATURDAY IN UTC —  04:27  Houthi missile downed  ·  05:30  Kunar "
            "blast  ·  07:00  Victoria polls close  ·  08:00  Taiwan polls "
            "close  ·  13:30  Macy's steps off  ·  15:48  Black Friday $13.1bn")

# lat, lon of the 13 pictured places, for the map pins.
PINS = [(35.0, 71.3), (19.5, 95.2), (50.5, 30.5), (25.0, 121.6),
        (-37.8, 145.0), (31.5, 34.5), (24.7, 46.7), (40.7, -74.0),
        (0.05, 32.5), (-51.7, -57.8), (35.2, 24.8), (40.7, -74.0),
        (-12.5, -73.8)]
PIN_NAMES = ["1 Asadabad", "2 Sinbaungwe", "3 Kyiv", "4 Taipei",
             "5 Melbourne", "6 Gaza City", "7 Riyadh", "8 New York",
             "9 Entebbe", "10 Falklands", "11 Crete", "12 New York",
             "13 Peru"]


# ---------------------------------------------------------------- cards
def draw_scene(img, num, box, ref_h=180):
    """Render a scene at fixed 320x{ref_h} reference size, then scale to box.

    Scene functions use absolute offsets from the box bottom, so drawing
    them directly into a short mid-grid box would overflow the card.
    Rendering once at reference size and scaling keeps every scene
    identical in composition at any card size. Leads use the tall
    reference (wide panorama look); mids use a short one so the flat
    illustration is not squashed vertically.
    """
    x0, y0, x1, y1 = box
    tmp = Image.new("RGB", (320, ref_h), PAPER)
    td = ImageDraw.Draw(tmp)
    SCENES[num](td, (0, 0, 320, ref_h))
    img.paste(tmp.resize((x1 - x0, y1 - y0), Image.LANCZOS), (x0, y0))


def status_chip(d, x, y, status):
    col = {"CONFIRMED": (30, 130, 80), "REPORTED": (200, 140, 40),
           "CLAIM": (176, 30, 40), "OFFICIAL": (40, 90, 160)}[status]
    return badge(d, x, y, status, fill=col, size=8)


def lead_card(img, d, x, y, w, story):
    num, place, kicker, head, dek, bdg, status, src = story
    scene_h, total_h = 100, 204
    d.rectangle([x, y, x + w, y + total_h], fill=WHITE, outline=INK, width=1)
    draw_scene(img, num, (x + 1, y + 1, x + w - 1, y + scene_h))
    badge(d, x + 8, y + scene_h - 20, bdg, fill=RED2, size=10)
    status_chip(d, x + w - 62, y + 6, status)
    d.ellipse([x + 6, y + 6, x + 24, y + 24], fill=RED)
    d.text((x + 15, y + 8), str(num), font=SANS_B(11), fill=WHITE, anchor="ma")
    ty = y + scene_h + 6
    d.text((x + 8, ty), "%s — %s" % (place, kicker), font=SANS_B(10), fill=RED2)
    ty += 15
    ty = text_block(d, x + 8, ty, wrap(d, head, SERIF(16), w - 16), SERIF(16), INK, 19)
    ty = text_block(d, x + 8, ty + 2, wrap(d, dek, SANS(10), w - 16), SANS(10), (60, 60, 60), 12)
    d.text((x + 8, y + total_h - 13), src, font=SANS_B(9), fill=GREY)


def mid_card(img, d, x, y, w, story):
    num, place, kicker, head, dek, bdg, status, src = story
    scene_h, total_h = 62, 128
    d.rectangle([x, y, x + w, y + total_h], fill=WHITE, outline=INK, width=1)
    draw_scene(img, num, (x + 1, y + 1, x + w - 1, y + scene_h), ref_h=104)
    bw = d.textlength(bdg, font=SANS_B(8)) + 12
    badge(d, x + w - bw - 6, y + 24, bdg, fill=RED2, size=8)
    status_chip(d, x + w - 52, y + 5, status)
    d.ellipse([x + 5, y + 5, x + 20, y + 20], fill=RED)
    d.text((x + 12, y + 6), str(num), font=SANS_B(9), fill=WHITE, anchor="ma")
    ty = y + scene_h + 5
    d.text((x + 6, ty), "%s — %s" % (place, kicker), font=SANS_B(8), fill=RED2)
    ty += 12
    ty = text_block(d, x + 6, ty, wrap(d, head, SERIF(11), w - 12), SERIF(11), INK, 13)
    ty = text_block(d, x + 6, ty + 1, [dek], SANS(8), (60, 60, 60), 10)
    d.text((x + 6, y + total_h - 13), src, font=SANS_B(8), fill=GREY)


# ---------------------------------------------------------------- map
def draw_map(d, x0, y0, x1, y1):
    """Simplified world map: sage continent blobs on cream, red pins."""
    d.rectangle([x0, y0, x1, y1], fill=(238, 232, 210), outline=INK, width=1)
    mx, my = x1 - x0, y1 - y0

    def px(lon, lat):
        return (x0 + (lon + 180) / 360.0 * mx, y0 + (90 - lat) / 180.0 * my)

    # Hand-drawn approximate continent outlines (lon/lat polygons).
    continents = [
        # North America
        [(-168, 66), (-160, 70), (-140, 70), (-125, 71), (-110, 68),
         (-95, 69), (-85, 66), (-75, 62), (-65, 60), (-60, 55), (-55, 47),
         (-60, 44), (-70, 42), (-75, 35), (-80, 32), (-81, 26), (-84, 30),
         (-90, 21), (-95, 19), (-97, 16), (-92, 15), (-86, 12), (-83, 9),
         (-90, 14), (-97, 16), (-105, 20), (-110, 23), (-114, 28),
         (-117, 33), (-122, 37), (-125, 40), (-124, 48), (-130, 54),
         (-140, 60), (-155, 58), (-162, 58), (-168, 66)],
        # South America
        [(-80, 10), (-60, 8), (-50, 0), (-35, -8), (-40, -20), (-48, -28),
         (-58, -38), (-65, -45), (-70, -52), (-73, -40), (-70, -20),
         (-80, -5), (-80, 10)],
        # Africa
        [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31),
         (35, 28), (43, 12), (51, 11), (40, -5), (40, -20), (32, -29),
         (20, -35), (12, -18), (9, -2), (-8, 4), (-17, 15)],
        # Europe
        [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 58), (10, 59),
         (18, 56), (21, 55), (28, 60), (30, 70), (40, 68), (32, 58),
         (28, 45), (23, 40), (19, 42), (12, 44), (3, 43), (-2, 37),
         (-10, 36)],
        # Asia
        [(30, 70), (50, 72), (70, 73), (100, 76), (130, 72), (160, 69),
         (178, 65), (162, 60), (158, 52), (142, 50), (140, 40), (130, 33),
         (122, 30), (110, 20), (105, 10), (100, 8), (92, 16), (88, 22),
         (80, 13), (77, 8), (72, 20), (66, 25), (60, 25), (52, 27),
         (48, 30), (44, 29), (40, 36), (36, 36), (30, 36), (30, 42),
         (28, 45), (30, 58), (30, 70)],
        # Australia
        [(113, -22), (114, -30), (115, -35), (124, -33), (130, -32),
         (136, -35), (140, -38), (147, -39), (150, -37), (153, -27),
         (146, -19), (142, -11), (136, -12), (132, -11), (126, -14),
         (122, -17), (113, -22)],
    ]
    for poly in continents:
        d.polygon([px(lon, lat) for lon, lat in poly], fill=SAGE,
                  outline=SAGE_D)
    # graticule: light dotted lines
    for lon in range(-150, 181, 30):
        gx = x0 + (lon + 180) / 360.0 * mx
        for gy in range(y0 + 4, y1 - 2, 6):
            d.point((gx, gy), fill=(200, 195, 175))
    # pins (nudge the tight pairs apart so numbers stay readable)
    nudges = {6: (-9, 8), 11: (-9, -7), 12: (14, 10)}
    for i, (lat, lon) in enumerate(PINS, start=1):
        cx, cy = px(lon, lat)
        dx, dy = nudges.get(i, (0, 0))
        cx, cy = cx + dx, cy + dy
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED2,
                  outline=WHITE, width=2)
        d.text((cx, cy - 1), str(i), font=SANS_B(8), fill=WHITE, anchor="mm")


# ---------------------------------------------------------------- page
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # top strip
    d.rectangle([0, 0, W, 14], fill=RED)
    d.text((W // 2, 7),
           "THE WORLD IN ONE DAY  •  36 DATED STORIES  •  9 REGIONS  •  "
           "13 DRAWN SCENES  •  ALL FROM SATURDAY 28 NOVEMBER 2026",
           font=SANS_B(8), fill=WHITE, anchor="mm")
    # masthead
    d.rectangle([0, 14, W, 76], fill=RED)
    d.text((W // 2, 34), "THE SCARLET MERIDIAN", font=SERIF(46),
           fill=WHITE, anchor="mm")
    d.text((W // 2, 64), "SATURDAY, 28 NOVEMBER 2026",
           font=SANS_B(12), fill=(245, 210, 160), anchor="mm")
    # subline
    d.text((W // 2, 88),
           "A blast beside an Afghan school kills 10  •  Taiwan and Victoria "
           "vote  •  Black Friday hits a record $13.1bn",
           font=SERIF_R(13), fill=RED2, anchor="mm")
    # region chips
    cx = 8
    for label, col in CHIPS:
        cx += chip(d, cx, 100, label, col) + 6
    d.text((W - 8, 108), "36 STORIES", font=SANS_B(9), fill=RED2, anchor="ra")
    # timeline
    d.rectangle([0, 118, W, 138], fill=NAVY)
    d.text((W // 2, 128), TIMELINE, font=SANS_B(9), fill=WHITE, anchor="mm")

    # lead row: 3 large cards
    lx, lw, lgap = 8, 328, 8
    for i, story in enumerate(LEADS):
        lead_card(img, d, lx + i * (lw + lgap), 146, lw, story)

    # STANDALONE number strip -- bold, full width, own band
    ny = 356
    d.rectangle([0, ny, W, ny + 62], fill=NAVY)
    d.rectangle([0, ny, W, ny + 3], fill=GOLD)
    d.rectangle([0, ny + 59, W, ny + 62], fill=GOLD)
    d.text((10, ny + 20), "THE DAY", font=SANS_B(11), fill=(245, 210, 160))
    d.text((10, ny + 34), "IN NUMBERS", font=SANS_B(11), fill=(245, 210, 160))
    for i, (num, label) in enumerate(NUMBERS):
        x = 108 + i * ((W - 108) // 6)
        d.text((x + 8, ny + 10), num, font=SERIF(25), fill=WHITE)
        text_block(d, x + 8, ny + 40,
                   wrap(d, label, SANS(8), (W - 108) // 6 - 14),
                   SANS(8), (200, 205, 220), 10)

    # mid grid: 2 rows x 5
    mx, mw, mgap = 8, 196, 6
    for r in range(2):
        for c in range(5):
            mid_card(img, d, mx + c * (mw + mgap), 424 + r * 134, mw,
                     MIDS[r * 5 + c])

    # section header
    d.text((8, 700), "ALSO ON SATURDAY — 23 MORE DATED STORIES",
           font=SANS_B(11), fill=RED)
    d.text((W - 8, 700), "WHERE IT HAPPENED", font=SANS_B(11), fill=RED,
           anchor="ra")
    d.line([(8, 716), (W - 8, 716)], fill=RED, width=2)

    # briefs: 2 columns x 12 rows
    by = 724
    for i, (num, place, text, src) in enumerate(BRIEFS):
        col = i // 12
        row = i % 12
        bx = 8 + col * 322
        byy = by + row * 15
        d.text((bx, byy), "%d" % num, font=SANS_B(9), fill=RED2)
        d.text((bx + 18, byy), "%s — %s (%s)" % (place, text, src),
               font=SANS(9), fill=INK)

    # map: large, right side
    draw_map(d, 656, 724, 1016, 884)
    d.text((656, 890), "Pins 1–13 = the pictured stories. 8 and 12 are both New York.",
           font=SANS(8), fill=GREY)

    # date check
    dy = 912
    d.rectangle([8, dy, W - 8, dy + 52], outline=RED2, width=2)
    d.rectangle([8, dy, 128, dy + 52], fill=RED2)
    d.text((68, dy + 26), "DATE\nCHECK", font=SANS_B(11), fill=WHITE,
           anchor="mm")
    d.text((138, dy + 10),
           "NOT ON THIS PAGE — Friday's news, left off on purpose:",
           font=SANS_B(10), fill=RED2)
    d.text((138, dy + 26),
           "Germany's €556bn budget (27 Nov)  •  Kenya cult verdict (27 Nov)  •  "
           "ICJ Rohingya ruling (21 Nov)  •  $6.3bn crypto theft (29 Oct)",
           font=SANS(10), fill=INK)
    d.text((138, dy + 42),
           "Every story on this page happened, or was first reported, on "
           "Saturday 28 November 2026 (UTC).",
           font=SANS(10), fill=INK)

    # footer: how sure + sources
    fy = 976
    d.text((8, fy), "HOW SURE:  ", font=SANS_B(9), fill=INK)
    fx = 8 + d.textlength("HOW SURE:  ", font=SANS_B(9))
    for label, desc, col in [("CONFIRMED", "two or more wires",
                              (30, 130, 80)),
                             ("REPORTED", "one named outlet",
                              (200, 140, 40)),
                             ("CLAIM", "one side's own account",
                              (176, 30, 40)),
                             ("OFFICIAL", "an authority's own word",
                              (40, 90, 160))]:
        fx += badge(d, fx, fy - 1, label, fill=col, size=8) + 4
        tw = d.textlength(desc, font=SANS(8))
        d.text((fx, fy), desc, font=SANS(8), fill=GREY)
        fx += tw + 10
    d.text((8, 992), "SOURCES: AP · REUTERS · BBC · ABC · AFP · AL JAZEERA · MSF · "
           "UN NEWS · ADOBE · FRANCE 24",
           font=SANS_B(8), fill=GREY)
    d.text((W - 8, 992), "Drawn illustrations, not photographs.",
           font=SANS(8), fill=GREY, anchor="ra")
    d.line([(8, 1008), (W - 8, 1008)], fill=(180, 170, 150), width=1)
    d.text((W // 2, 1016), "THE SCARLET MERIDIAN  •  Saturday 28 November 2026",
           font=SANS_B(8), fill=GREY, anchor="mm")

    # ---- self-check: no text may exceed its box (fail loudly, not silently)
    problems = []
    for num, place, text, src in BRIEFS:
        wline = "%d %s — %s (%s)" % (num, place, text, src)
        wdt = d.textlength(wline, font=SANS(9))
        if wdt > 314:
            problems.append("brief %d too wide: %.0fpx" % (num, wdt))
    for num, place, kicker, head, dek, bdg, status, src in MIDS:
        if d.textlength(dek, font=SANS(8)) > 184:
            problems.append("mid dek %d too wide" % num)
        if len(wrap(d, head, SERIF(11), 184)) > 2:
            problems.append("mid head %d wraps to >2 lines" % num)
    for num, place, kicker, head, dek, bdg, status, src in LEADS:
        if len(wrap(d, head, SERIF(16), 312)) > 2:
            problems.append("lead head %d wraps to >2 lines" % num)
        if len(wrap(d, dek, SANS(10), 312)) > 2:
            problems.append("lead dek %d wraps to >2 lines" % num)
    if problems:
        raise SystemExit("LAYOUT PROBLEMS: " + "; ".join(problems))
    print("layout check OK: 23 briefs, 10 mid deks, 3 lead heads/deks in bounds")

    img.save(OUT, format="PNG", optimize=True)
    print("wrote %s %dx%d" % (OUT, W, H))


if __name__ == "__main__":
    build()
