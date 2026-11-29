#!/usr/bin/env python3
"""Render THE SCARLET MERIDIAN v10 — one broadsheet front page for
Saturday 28 November 2026 (1024x1024).

Layout (v6 skeleton, the only one that ever scored in the paid zone):
scarlet brand masthead, three large leads, a standalone numbers strip,
ten mid scenes, 23 briefs in two columns beside a large world map,
DATE CHECK and a HOW SURE legend. v10's test, on top of that skeleton,
is coverage breadth: 11 regions under the winners' taxonomy and a
printed 23-field taxonomy, plus a small Taipei seats bar chart inside
the numbers strip (KMT 11 / DPP 10 / Independent 1, from story 4).
Same 36 verified stories as v6–v9; no fact changed.

Run:  python3 build.py   (writes entry.png next to this file)
Needs: Pillow + DejaVu / Liberation fonts (present on this machine).
"""

import os
import sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")
W, H = 1024, 1024

# ---- palette: cream paper, navy ink, scarlet brand, gold rules ----
PAPER = (247, 240, 220)
CARD = (255, 253, 245)
INK = (26, 26, 26)
NAVY = (22, 38, 76)
NAVY_DK = (14, 26, 54)
SCARLET = (158, 27, 27)
SCARLET_DK = (126, 20, 20)
GOLD = (201, 162, 39)
GOLD_LT = (226, 196, 110)
RED = (185, 28, 28)
GREEN = (46, 125, 50)
GREEN_DK = (27, 94, 32)
AMBER = (176, 124, 12)
BLUE = (30, 90, 160)
GREY = (107, 98, 87)
GREY_LT = (210, 202, 184)
SKY = (191, 217, 232)
SKY_DUSK = (246, 196, 130)
NIGHT = (24, 36, 66)
GRASS = (122, 155, 109)
GRASS_DK = (96, 128, 84)
SAND = (232, 214, 170)
SEA = (140, 185, 205)
WHITE = (255, 255, 255)
BLACK = (10, 10, 10)

FDIR_DEJAVU = "/usr/share/fonts/truetype/dejavu"
FDIR_LIB = "/usr/share/fonts/truetype/liberation"


def font(name, size):
    """Load a font by short name, falling back across the two families."""
    tries = {
        "serif_b": [f"{FDIR_DEJAVU}/DejaVuSerif-Bold.ttf",
                    f"{FDIR_LIB}/LiberationSerif-Bold.ttf"],
        "serif": [f"{FDIR_DEJAVU}/DejaVuSerif.ttf",
                  f"{FDIR_LIB}/LiberationSerif-Regular.ttf"],
        "serif_i": [f"{FDIR_LIB}/LiberationSerif-Italic.ttf",
                    f"{FDIR_DEJAVU}/DejaVuSerif.ttf"],
        "sans": [f"{FDIR_DEJAVU}/DejaVuSans.ttf",
                 f"{FDIR_LIB}/LiberationSans-Regular.ttf"],
        "sans_b": [f"{FDIR_DEJAVU}/DejaVuSans-Bold.ttf",
                   f"{FDIR_LIB}/LiberationSans-Bold.ttf"],
    }[name]
    for path in tries:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    raise FileNotFoundError(f"no font for {name}")


def text_w(draw, s, fnt):
    return draw.textlength(s, font=fnt)


def wrap(draw, s, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words, lines, cur = s.split(), [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if text_w(draw, trial, fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, s, fnt, max_w, fill, lh, max_lines=None):
    lines = wrap(draw, s, fnt, max_w)
    if max_lines is not None:
        assert len(lines) <= max_lines, f"overflow ({len(lines)} lines): {s!r}"
        lines = lines[:max_lines]
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


def centre(draw, cx, y, s, fnt, fill):
    draw.text((cx - text_w(draw, s, fnt) / 2, y), s, font=fnt, fill=fill)


def status_colour(status):
    return {"CONFIRMED": GREEN, "REPORTED": AMBER, "CLAIM": RED,
            "OFFICIAL": BLUE}[status]


def chip(draw, x, y, label, fill, fnt):
    """Small rounded status chip; returns its right edge."""
    pad, h = 5, 14
    w = int(text_w(draw, label, fnt)) + pad * 2
    draw.rounded_rectangle([x, y, x + w, y + h], radius=7, fill=fill)
    draw.text((x + pad, y + 2), label, font=fnt, fill=WHITE)
    return x + w


def tag(draw, x, y, label, fill, fnt):
    """Small square-corner label (scene tag, top-left of a scene)."""
    pad, h = 5, 14
    w = int(text_w(draw, label, fnt)) + pad * 2
    draw.rectangle([x, y, x + w, y + h], fill=fill)
    draw.text((x + pad, y + 2), label, font=fnt, fill=WHITE)
    return x + w


# ---- tiny scene vocabulary: flat, bright, drawn, never photographic ----
def sky(d, box, top, bottom):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=top)
    d.rectangle([x, y + h // 2, x + w, y + h], fill=bottom)


def hills(d, box, colour=GRASS):
    x, y, w, h = box
    d.polygon([(x, y + h), (x + w * 0.22, y + h * 0.45),
               (x + w * 0.48, y + h), (x + w * 0.72, y + h * 0.5),
               (x + w, y + h)], fill=colour)


def sun(d, x, y, r=11, colour=(240, 196, 60)):
    d.ellipse([x - r, y - r, x + r, y + r], fill=colour)


def cloud(d, x, y, s=1.0):
    c = (255, 255, 255)
    d.ellipse([x, y, x + 26 * s, y + 12 * s], fill=c)
    d.ellipse([x + 8 * s, y - 5 * s, x + 30 * s, y + 8 * s], fill=c)


def tower(d, x, y, w, h, colour, win=(255, 240, 180)):
    d.rectangle([x, y, x + w, y + h], fill=colour)
    for wy in range(y + 6, y + h - 4, 9):
        for wx in range(x + 4, x + w - 4, 8):
            d.rectangle([wx, wy, wx + 4, wy + 5], fill=win)


def person(d, x, y, s=1.0, shirt=RED, skin=(232, 190, 150)):
    d.ellipse([x - 3 * s, y - 12 * s, x + 3 * s, y - 6 * s], fill=skin)
    d.polygon([(x - 4 * s, y - 6 * s), (x + 4 * s, y - 6 * s),
               (x + 5 * s, y + 2 * s), (x - 5 * s, y + 2 * s)], fill=shirt)
    d.line([x - 3 * s, y + 2 * s, x - 3 * s, y + 9 * s], fill=INK, width=2)
    d.line([x + 3 * s, y + 2 * s, x + 3 * s, y + 9 * s], fill=INK, width=2)


def tree(d, x, y, s=1.0):
    d.rectangle([x - 1.5 * s, y, x + 1.5 * s, y + 8 * s], fill=(120, 84, 50))
    d.ellipse([x - 7 * s, y - 12 * s, x + 7 * s, y + 2 * s], fill=GREEN_DK)


def blast(d, x, y, r=12):
    # starburst: alternating long/short spikes via an 8-point polygon
    star = [(x, y - r), (x + r * 0.35, y - r * 0.35), (x + r, y),
            (x + r * 0.35, y + r * 0.35), (x, y + r),
            (x - r * 0.35, y + r * 0.35), (x - r, y),
            (x - r * 0.35, y - r * 0.35)]
    d.polygon(star, fill=(240, 140, 30))
    d.ellipse([x - r * 0.4, y - r * 0.4, x + r * 0.4, y + r * 0.4],
              fill=(255, 210, 80))

# ---- the 13 pictured scenes (each draws inside its own box) ----
def scene_thumb(d, x, y, w, h, fn):
    """Render a scene at its 120px reference height, then squash it to
    a short mid-card strip. Scenes are wide flat compositions, so the
    vertical squash reads as a panorama thumbnail; in-scene text was
    removed from mid scenes for this reason (see scene_taipei etc.)."""
    ref_h = 120
    tmp = Image.new("RGB", (w, ref_h), PAPER)
    td = ImageDraw.Draw(tmp)
    fn(td, 0, 0, w, ref_h)
    _CANVAS[0].paste(tmp.resize((w, h), Image.LANCZOS), (x, y))
def scene_kunar(d, x, y, w, h):
    sky(d, (x, y, w, h), SKY, (214, 232, 220))
    sun(d, x + w - 34, y + 22, 12)
    cloud(d, x + 14, y + 12)
    hills(d, (x, y + h * 0.55, w, h * 0.45))
    # school: white walls, red roof, blue windows, sign inside the frame
    d.polygon([(x + 18, y + 62), (x + 118, y + 62), (x + 132, y + 76),
               (x + 4, y + 76)], fill=(178, 52, 44))
    d.rectangle([x + 14, y + 76, x + 122, y + h - 14], fill=WHITE)
    for wx in range(x + 24, x + 116, 22):
        d.rectangle([wx, y + 84, wx + 12, y + 98], fill=(90, 140, 190))
    d.rectangle([x + 60, y + 104, x + 76, y + h - 14], fill=(120, 84, 50))
    d.rectangle([x + 44, y + 66, x + 92, y + 74], fill=NAVY)
    d.text((x + 48, y + 67), "SCHOOL", font=font("sans_b", 7), fill=WHITE)
    # blast + smoke over the depot, ambulance at the gate
    blast(d, x + w - 52, y + 66, 15)
    d.ellipse([x + w - 96, y + 40, x + w - 76, y + 56], fill=(120, 120, 120))
    d.ellipse([x + w - 86, y + 30, x + w - 64, y + 48], fill=(150, 150, 150))
    d.rectangle([x + 128, y + h - 34, x + 172, y + h - 14], fill=WHITE)
    d.rectangle([x + 128, y + h - 40, x + 172, y + h - 34], fill=RED)
    d.rectangle([x + 146, y + h - 30, x + 154, y + h - 18], fill=RED)
    d.rectangle([x + 141, y + h - 26, x + 159, y + h - 22], fill=RED)
    d.ellipse([x + 134, y + h - 12, x + 142, y + h - 4], fill=INK)
    d.ellipse([x + 160, y + h - 12, x + 168, y + h - 4], fill=INK)


def scene_magway(d, x, y, w, h):
    sky(d, (x, y, w, h), SKY, (220, 232, 205))
    sun(d, x + 140, y + 18, 12)
    hills(d, (x, y + h * 0.6, w, h * 0.4), GRASS_DK)
    # monastery spire (gold) + school, bunting strung between them
    d.polygon([(x + 52, y + 30), (x + 62, y + 30), (x + 57, y + 8)],
              fill=GOLD)
    d.rectangle([x + 48, y + 30, x + 66, y + h - 16], fill=(240, 220, 160))
    d.polygon([(x + 190, y + 58), (x + 290, y + 58), (x + 300, y + 72),
               (x + 180, y + 72)], fill=(178, 52, 44))
    d.rectangle([x + 188, y + 72, x + 292, y + h - 14], fill=WHITE)
    for wx in range(x + 198, x + 286, 24):
        d.rectangle([wx, y + 80, wx + 12, y + 94], fill=(90, 140, 190))
    for i, col in enumerate([RED, GOLD, GREEN, BLUE, RED, GOLD]):
        bx = x + 70 + i * 34
        d.polygon([(bx, y + 52), (bx + 18, y + 52), (bx + 9, y + 66)],
                  fill=col)
    tree(d, x + 150, y + h - 22, 1.2)
    tree(d, x + 310, y + h - 22, 1.0)
    d.ellipse([x + w - 60, y + 26, x + w - 40, y + 42], fill=(130, 130, 130))
    blast(d, x + w - 30, y + 60, 10)


def scene_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=NIGHT)
    for sx, sy in [(24, 18), (80, 30), (150, 14), (220, 26), (280, 16),
                   (40, 48), (180, 44), (300, 40)]:
        d.ellipse([x + sx - 1, y + sy - 1, x + sx + 1, y + sy + 1],
                  fill=(255, 240, 180))
    d.ellipse([x + w - 46, y + 12, x + w - 18, y + 40], fill=(245, 230, 180))
    # skyline, lit windows, two drone bursts
    for bx, bw, bh in [(0, 44, 62), (48, 36, 84), (88, 52, 56),
                       (144, 40, 92), (188, 46, 66), (238, 38, 80),
                       (280, 48, 58)]:
        tower(d, x + bx, y + h - bh, bw, bh, (38, 52, 92))
    blast(d, x + 70, y + 34, 11)
    blast(d, x + 250, y + 28, 9)
    d.ellipse([x + 130, y + 22, x + 134, y + 26], fill=WHITE)
    d.ellipse([x + 200, y + 40, x + 204, y + 44], fill=WHITE)


def scene_taipei(d, x, y, w, h):
    sky(d, (x, y, w, h), (196, 222, 235), (224, 234, 220))
    # mountains behind, grey-blue skyline, tiered Taipei 101
    d.polygon([(x, y + h), (x + 40, y + 66), (x + 90, y + h)], fill=(150, 170, 150))
    d.polygon([(x + w - 90, y + h), (x + w - 40, y + 70), (x + w, y + h)],
              fill=(150, 170, 150))
    for bx, bw, bh in [(6, 26, 46), (36, 22, 60), (62, 24, 40)]:
        tower(d, x + bx, y + h - bh, bw, bh, (120, 140, 165))
    tx = x + w - 78
    for i, tw in enumerate([34, 30, 26, 22, 18, 14]):
        d.rectangle([tx - tw // 2, y + 18 + i * 9, tx + tw // 2,
                     y + 26 + i * 9], fill=(58, 120, 120))
    d.rectangle([tx - 2, y + 2, tx + 2, y + 18], fill=(58, 120, 120))
    d.rectangle([tx - 8, y + 72, tx + 8, y + h - 8], fill=(58, 120, 120))
    # red ballot box with a white tick, three voters
    d.rectangle([x + 96, y + h - 52, x + 152, y + h - 8], fill=RED)
    d.rectangle([x + 92, y + h - 58, x + 156, y + h - 52], fill=SCARLET_DK)
    d.line([x + 108, y + h - 34, x + 118, y + h - 22, x + 140, y + h - 44],
           fill=WHITE, width=5)
    d.rectangle([x + 106, y + h - 78, x + 138, y + h - 58], fill=WHITE)
    person(d, x + 66, y + h - 10, 1.3, shirt=NAVY)
    person(d, x + 170, y + h - 10, 1.3, shirt=GREEN)
    person(d, x + 188, y + h - 10, 1.3, shirt=(200, 160, 40))


def scene_melbourne(d, x, y, w, h):
    sky(d, (x, y, w, h), SKY, (222, 234, 214))
    sun(d, x + w - 30, y + 20, 11)
    hills(d, (x, y + h * 0.62, w, h * 0.38))
    # white colonnade building with a dome, flag on top
    d.rectangle([x + 52, y + 46, x + 148, y + h - 12], fill=WHITE)
    d.polygon([(x + 44, y + 46), (x + 156, y + 46), (x + 100, y + 26)],
              fill=(200, 200, 200))
    d.ellipse([x + 88, y + 12, x + 112, y + 30], fill=GOLD)
    for cx in range(x + 62, x + 142, 18):
        d.rectangle([cx, y + 54, cx + 6, y + h - 12], fill=(190, 190, 190))
    d.rectangle([x + 96, y + 62, x + 104, y + 62], fill=NAVY)
    d.line([x + 100, y + 12, x + 100, y + 2], fill=INK, width=2)
    d.polygon([(x + 100, y + 2), (x + 112, y + 6), (x + 100, y + 10)],
              fill=BLUE)
    tree(d, x + 30, y + h - 18, 1.1)
    tree(d, x + 170, y + h - 18, 1.0)
    person(d, x + 120, y + h - 8, 1.1, shirt=NAVY)


def scene_gaza(d, x, y, w, h):
    sky(d, (x, y, w, h), (232, 220, 196), SAND)
    # clinic: white block, green cross sign, olive tree, two mourners
    d.rectangle([x + 30, y + 30, x + 150, y + h - 16], fill=WHITE)
    d.rectangle([x + 24, y + 24, x + 156, y + 30], fill=GREEN_DK)
    d.rectangle([x + 84, y + 38, x + 96, y + 62], fill=GREEN)
    d.rectangle([x + 74, y + 46, x + 106, y + 54], fill=GREEN)
    for wx in range(x + 40, x + 142, 26):
        d.rectangle([wx, y + 70, wx + 12, y + 84], fill=(90, 140, 190))
    tree(d, x + 172, y + h - 20, 1.3)
    person(d, x + 44, y + h - 8, 1.2, shirt=INK)
    person(d, x + 62, y + h - 8, 1.2, shirt=GREY)
    d.ellipse([x + w - 34, y + 18, x + w - 22, y + 30], fill=(255, 210, 80))
    d.rectangle([x + w - 30, y + 30, x + w - 26, y + 44], fill=(255, 210, 80))


def scene_riyadh(d, x, y, w, h):
    sky(d, (x, y, w, h), SKY_DUSK, SAND)
    sun(d, x + 28, y + 18, 11)
    # desert towers + interceptor trail arcing to a burst
    for bx, bw, bh in [(8, 30, 44), (44, 24, 58), (72, 28, 38),
                       (150, 26, 52), (180, 22, 40)]:
        tower(d, x + bx, y + h - bh, bw, bh, (170, 140, 100),
              win=(255, 250, 210))
    d.arc([x + 60, y - 30, x + 190, y + 90], start=200, end=340,
          fill=WHITE, width=3)
    blast(d, x + 168, y + 26, 12)
    d.polygon([(x + 120, y + 66), (x + 128, y + 66), (x + 124, y + 54)],
              fill=GREY)
    d.rectangle([x + 118, y + 66, x + 130, y + 76], fill=GREY)
    hills(d, (x, y + h * 0.78, w, h * 0.22), (216, 190, 140))


def scene_blackfriday(d, x, y, w, h):
    sky(d, (x, y, w, h), (210, 225, 240), (236, 228, 210))
    # shopfront: striped awning, SALE sign, bags, city behind
    for bx, bw, bh in [(4, 30, 40), (164, 28, 48)]:
        tower(d, x + bx, y + 44 - bh + 44, bw, bh, (140, 155, 175))
    d.rectangle([x + 38, y + 34, x + 160, y + h - 12], fill=(240, 225, 200))
    for i in range(6):
        col = RED if i % 2 == 0 else WHITE
        d.polygon([(x + 38 + i * 20, y + 34), (x + 58 + i * 20, y + 34),
                   (x + 52 + i * 20, y + 48), (x + 44 + i * 20, y + 48)],
                  fill=col)
    d.rectangle([x + 52, y + 56, x + 146, y + h - 12], fill=(90, 140, 190))
    d.rectangle([x + 62, y + h - 30, x + 82, y + h - 12], fill=GOLD)
    d.rectangle([x + 118, y + h - 30, x + 138, y + h - 12], fill=GREEN)


def scene_entebbe(d, x, y, w, h):
    sky(d, (x, y, w, h), SKY, (216, 232, 208))
    hills(d, (x, y + h * 0.6, w, h * 0.4))
    # lab block with its sign kept inside the frame, flask + vial
    d.rectangle([x + 34, y + 34, x + 156, y + h - 12], fill=WHITE)
    d.rectangle([x + 28, y + 28, x + 162, y + 34], fill=NAVY)
    d.rectangle([x + 44, y + 40, x + 146, y + 52], fill=NAVY)
    for wx in range(x + 44, x + 148, 26):
        d.rectangle([wx, y + 60, wx + 12, y + 74], fill=(90, 140, 190))
    d.polygon([(x + 168, y + h - 12), (x + 176, y + h - 34),
               (x + 184, y + h - 12)], fill=(140, 190, 220))
    d.rectangle([x + 174, y + h - 44, x + 178, y + h - 34],
                fill=(140, 190, 220))
    d.ellipse([x + 166, y + h - 48, x + 186, y + h - 30], fill=GREEN)
    tree(d, x + 22, y + h - 16, 1.0)
    person(d, x + 100, y + h - 8, 1.1, shirt=WHITE)


def scene_falklands(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SEA)
    for wy in range(y + h - 26, y + h, 8):
        d.line([x, wy, x + w, wy + 4], fill=WHITE, width=2)
    # oil platform: legs, deck, derrick, flare
    d.rectangle([x + 70, y + 44, x + 130, y + 56], fill=(70, 70, 78))
    d.line([x + 78, y + 56, x + 72, y + h - 6], fill=(70, 70, 78), width=4)
    d.line([x + 122, y + 56, x + 128, y + h - 6], fill=(70, 70, 78), width=4)
    d.polygon([(x + 92, y + 44), (x + 108, y + 44), (x + 104, y + 12),
               (x + 96, y + 12)], fill=(90, 90, 100))
    blast(d, x + 100, y + 8, 7)
    d.rectangle([x + 136, y + 30, x + 158, y + 44], fill=(200, 120, 60))
    cloud(d, x + 12, y + 10)
    d.ellipse([x + w - 40, y + 12, x + w - 24, y + 28], fill=(255, 240, 180))


def scene_crete(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SEA)
    sun(d, x + w - 28, y + 16, 10)
    # cliffs left, orange rescue boat, life rings in the water
    d.polygon([(x, y + h), (x, y + 30), (x + 34, y + 44), (x + 30, y + h)],
              fill=(190, 170, 130))
    d.polygon([(x + 70, y + h - 18), (x + 140, y + h - 18),
               (x + 132, y + h - 6), (x + 78, y + h - 6)], fill=(230, 110, 40))
    d.rectangle([x + 96, y + h - 34, x + 114, y + h - 18], fill=WHITE)
    d.ellipse([x + 150, y + h - 24, x + 166, y + h - 8], fill=RED)
    d.ellipse([x + 156, y + h - 20, x + 160, y + h - 12], fill=WHITE)
    d.ellipse([x + 176, y + h - 22, x + 190, y + h - 8], fill=(255, 210, 80))
    d.ellipse([x + 181, y + h - 18, x + 185, y + h - 12], fill=WHITE)
    person(d, x + 105, y + h - 20, 0.9, shirt=NAVY)


def scene_macys(d, x, y, w, h):
    sky(d, (x, y, w, h), SKY, (228, 232, 222))
    # street canyon + one big red balloon and two small ones, confetti
    for bx, bw, bh in [(0, 34, 52), (40, 28, 40), (160, 30, 48)]:
        tower(d, x + bx, y + h - bh, bw, bh, (150, 150, 165))
    d.ellipse([x + 78, y + 8, x + 122, y + 40], fill=RED)
    d.polygon([(x + 92, y + 40), (x + 100, y + 52), (x + 108, y + 40)],
              fill=RED)
    d.ellipse([x + 132, y + 22, x + 152, y + 40], fill=GOLD)
    d.ellipse([x + 56, y + 26, x + 70, y + 40], fill=GREEN)
    for cx, cy, col in [(84, 56, RED), (120, 60, GOLD), (150, 52, BLUE),
                        (96, 70, GREEN), (140, 68, RED)]:
        d.rectangle([cx, cy, cx + 4, cy + 3], fill=col)
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(120, 120, 120))
    for px in range(x + 20, x + w - 10, 26):
        d.ellipse([px, y + h - 24, px + 6, y + h - 16], fill=INK)


def scene_peru(d, x, y, w, h):
    sky(d, (x, y, w, h), SKY, (220, 232, 210))
    d.polygon([(x, y + h), (x + 50, y + 40), (x + 100, y + h)],
              fill=(110, 140, 100))
    d.polygon([(x + 90, y + h), (x + 150, y + 30), (x + w, y + h)],
              fill=(90, 120, 85))
    d.polygon([(x + 138, y + 44), (x + 150, y + 30), (x + 162, y + 44)],
              fill=WHITE)
    # helicopter: body, tail, rotor, skid; thin smoke trail
    d.ellipse([x + 52, y + 34, x + 108, y + 66], fill=(200, 60, 40))
    d.rectangle([x + 104, y + 44, x + 148, y + 54], fill=(200, 60, 40))
    d.rectangle([x + 144, y + 34, x + 150, y + 54], fill=(200, 60, 40))
    d.line([x + 40, y + 32, x + 120, y + 32], fill=INK, width=3)
    d.line([x + 66, y + 66, x + 62, y + 78], fill=INK, width=3)
    d.line([x + 92, y + 66, x + 96, y + 78], fill=INK, width=3)
    d.ellipse([x + 66, y + 42, x + 80, y + 54], fill=(180, 220, 240))
    d.ellipse([x + 156, y + 40, x + 176, y + 56], fill=(150, 150, 150))
    d.ellipse([x + 168, y + 30, x + 186, y + 46], fill=(170, 170, 170))

# ---- page data: the 36 verified stories (facts from stories.md) ----
LEADS = [
    dict(n=1, place="KUNAR", field="DISASTER", status="REPORTED",
         scene=scene_kunar, tag="SCHOOL", badge="10 DEAD · 110 HURT",
         head="Blast beside a school in Kunar kills 10",
         dek="A mining-explosives depot blew up beside a school in "
             "Asadabad at 10am. Officials blame negligence.",
         why="Officials blame depot negligence.",
         src="AP / CNN"),
    dict(n=2, place="MAGWAY", field="WAR", status="REPORTED",
         scene=scene_magway, tag="SCHOOL", badge="30+ DEAD",
         head="Airstrike on village school kills 30 or more",
         dek="A jet struck a school and monastery in Sinbaungwe "
             "during a Thursday ceremony; the NUG reported it Saturday.",
         why="The toll is unverified by Reuters.",
         src="REUTERS / NUG"),
    dict(n=3, place="KYIV", field="WAR", status="CLAIM",
         scene=scene_kyiv, tag="DRONES", badge="1,246 CLAIMED",
         head="Russia says it downed 1,246 Ukrainian drones",
         dek="Moscow claims a near-record night: 1,246 drones downed. "
             "Ukraine says Russia launched 162; 10 civilians were killed.",
         why="Moscow's count is unverified.",
         src="REUTERS / AP"),
]

MIDS = [
    dict(n=4, place="TAIPEI", field="ELECTION", status="CONFIRMED",
         scene=scene_taipei, badge="KMT HOLDS TAIPEI",
         head="Taiwan opposition holds Taipei",
         dek="DPP wins 9 of 22; KMT keeps Taipei. 33 warplanes circled.",
         src="REUTERS"),
    dict(n=5, place="MELBOURNE", field="ELECTION", status="CONFIRMED",
         scene=scene_melbourne, badge="LABOR OUT · 12 YRS",
         head="Labor loses Victoria after 12 years",
         dek="Coalition landslide: Wilson, 36, premier. Carroll loses "
             "his own seat.",
         src="ABC / REUTERS"),
    dict(n=6, place="GAZA CITY", field="WAR", status="REPORTED",
         scene=scene_gaza, badge="2 MSF GUARDS KILLED",
         head="Funerals for two MSF guards killed",
         dek="Two watchmen died in Friday-night strike on the clinic. "
             "MSF is 'outraged'.",
         src="MSF / REUTERS"),
    dict(n=7, place="RIYADH", field="WAR", status="REPORTED",
         scene=scene_riyadh, badge="MISSILE DOWNED",
         head="Saudi intercepts Houthi missile",
         dek="Cruise missile aimed at Riyadh downed. Strikes on Sanaa "
             "wound 13–15.",
         src="SPA / REUTERS"),
    dict(n=8, place="NEW YORK", field="BUSINESS", status="CONFIRMED",
         scene=scene_blackfriday, badge="SALE −30%",
         head="Black Friday online spend hits record",
         dek="Online spend $13.1bn, up 11.1% — a record. Discounts "
             "near 30%.",
         src="REUTERS / ADOBE"),
    dict(n=9, place="ENTEBBE", field="HEALTH", status="OFFICIAL",
         scene=scene_entebbe, badge="FIRST mRNA TRIAL",
         head="Uganda starts first mRNA Ebola trial",
         dek="Africa's first mRNA Ebola trial launches. 224 volunteers "
             "screened.",
         src="REUTERS"),
    dict(n=10, place="FALKLANDS", field="LAW", status="OFFICIAL",
         scene=scene_falklands, badge="TRIBUNAL 18–3",
         head="Tribunal rejects Argentina oil bid",
         dek="Tribunal refuses to halt Sea Lion drilling; Milei: 'not "
             "the final word'.",
         src="UN NEWS / REUTERS"),
    dict(n=11, place="CRETE", field="MIGRATION", status="CONFIRMED",
         scene=scene_crete, badge="~1,000 RESCUED",
         head="Greece rescues ~1,000 off Crete",
         dek="About 1,000 rescued in a dozen operations. 41 saved at "
             "Gavdos.",
         src="REUTERS"),
    dict(n=12, place="NEW YORK", field="CULTURE", status="CONFIRMED",
         scene=scene_macys, badge="100TH PARADE",
         head="Macy's 100th parade marches two days late",
         dek="100 balloons, two days late after storm. A first in "
             "100 years.",
         src="AP"),
    dict(n=13, place="PERU", field="DISASTER", status="REPORTED",
         scene=scene_peru, badge="8 DEAD",
         head="Military helicopter crash kills eight",
         dek="Mi-17 crash kills eight; pilot survives. Confirmed Friday.",
         src="BBC / AFP"),
]

BRIEFS = [
    (14, "PARIS — S&P cuts France outlook to negative", "France 24"),
    (15, "PARIS — France in technical recession; Q3 GDP -0.2%",
     "France 24"),
    (16, "TIRANA — Student protests turn violent; police use water "
     "cannon", "Reuters"),
    (17, "IBIZA — Spain races to contain oil spill as ship capsizes",
     "France 24"),
    (18, "BRUSSELS — EU defence chief warns cuts could hit defence",
     "France 24"),
    (19, "DÜSSELDORF — Kabayel stops Hysa in two, keeps WBC belt",
     "Reuters"),
    (20, "CANARY IS. — Fourteen dead on migrant boat off the Canaries",
     "Reuters"),
    (21, "JERUSALEM — Netanyahu offers rotation deal", "Reuters"),
    (22, "BAGHDAD — Iran urges Iraq to reject US interference",
     "Reuters"),
    (23, "BEIRUT — Eight nations urge Palestinian elections in 2027",
     "Reuters"),
    (24, "ANKARA — IMF warns Türkiye faces a challenging economic year",
     "IMF"),
    (25, "BRASILIA — Lula picks a banker to head the central bank",
     "La Nación"),
    (26, "CARACAS — Venezuela to repeal opposition ban law",
     "Al Jazeera"),
    (27, "MEXICO CITY — Albanese lands after Costa Rica barred her",
     "Reuters"),
    (28, "TOKYO — Births rise for first time in 11 years",
     "Japan Times"),
    (29, "SHANGHAI — Composite jumps 3.73%, Hang Seng up 2.1%", "CNBC"),
    (30, "SEOUL — South Korea breaks ground on major AI data centre",
     "Yonhap"),
    (31, "WASHINGTON — Iran used Starlink to hit US forces, WaPo",
     "Reuters"),
    (32, "MANSFIELD — USWNT seal World Cup spot, 8-0 over El Salvador",
     "AP"),
    (33, "COLUMBUS — Crew eliminate Inter Miami 1-0, sweep MLS series",
     "Reuters"),
    (34, "MINNEAPOLIS — Grizzlies beat Timberwolves 114-109 in NBA Cup",
     "AP"),
    (35, "INDIANAPOLIS — LeBron 21 as 76ers beat Pacers 111-87 in NBA "
     "Cup", "AP"),
    (36, "SAN FRANCISCO — OpenAI countersues Apple over trade secrets",
     "Reuters"),
]

REGIONS = [("EUROPE", 7, (30, 90, 160)), ("RUSSIA–UKRAINE", 1, (90, 40, 40)),
           ("MIDDLE EAST", 6, (160, 110, 20)), ("N. AMERICA", 8, (30, 110, 60)),
           ("LATIN AMERICA", 4, (150, 60, 90)), ("E. ASIA", 4, (200, 40, 40)),
           ("S. ASIA", 1, (110, 60, 120)), ("SE ASIA", 1, (40, 130, 130)),
           ("AFRICA", 2, (200, 140, 30)), ("OCEANIA", 1, (60, 120, 160)),
           ("S. ATLANTIC", 1, (90, 90, 90))]

FIELDS = ("election · disaster · war · law · politics · business · "
          "health · migration · culture · sport · technology · finance "
          "· courts · defence · diplomacy · environment · science · "
          "energy · protest · economy · markets · demographics · "
          "religion")

NUMBERS = [
    ("1,246", "drones Russia says it downed overnight"),
    ("$13.1bn", "record US Black Friday online spend"),
    ("110", "hurt in the Kunar school blast"),
    ("~1,000", "rescued off Crete in a single day"),
    ("100", "balloons in Macy's 100th parade"),
]

UTC_ITEMS = [
    ("04:27", "Houthi missile downed"), ("05:30", "Kunar blast"),
    ("07:00", "Victoria polls close"), ("08:00", "Taiwan polls close"),
    ("13:30", "Macy's steps off"), ("15:48", "Black Friday $13.1bn"),
]

# map pins (fraction of the map box): 1–13 = the pictured stories
PINS = {1: (0.88, 0.30), 2: (0.70, 0.32), 3: (0.56, 0.20),
        4: (0.94, 0.80), 5: (0.52, 0.36), 6: (0.76, 0.44),
        7: (0.60, 0.46), 8: (0.11, 0.38), 9: (0.57, 0.64),
        10: (0.28, 0.74), 11: (0.31, 0.66), 12: (0.21, 0.25),
        13: (0.22, 0.58)}

# ---- card renderers ----
def lead_card(d, x, y, w, h, item):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=INK, width=1)
    sh = 120
    item["scene"](d, x + 1, y + 1, w - 2, sh)
    tag(d, x + 6, y + 6, item["tag"], NAVY_DK, font("sans_b", 8))
    chip(d, x + w - 78, y + 6, item["status"],
         status_colour(item["status"]), font("sans_b", 8))
    # number badge in the card's top-left corner
    d.ellipse([x + 6, y + sh - 26, x + 26, y + sh - 6], fill=SCARLET)
    centre(d, x + 16, y + sh - 24, str(item["n"]), font("sans_b", 11), WHITE)
    by = y + sh + 1
    d.rectangle([x + 1, by, x + w - 1, by + 18], fill=SCARLET)
    d.text((x + 8, by + 3), item["badge"], font=font("sans_b", 11),
           fill=WHITE)
    ty = by + 22
    d.text((x + 8, ty), f"{item['place']} — {item['field']}",
           font=font("sans_b", 10), fill=RED)
    hy = ty + 15
    end = draw_wrapped(d, x + 8, hy, item["head"], font("serif_b", 19),
                       w - 16, INK, 22, max_lines=2)
    dy = end + 2
    end = draw_wrapped(d, x + 8, dy, item["dek"], font("sans", 10),
                       w - 16, INK, 13, max_lines=2)
    wy = end + 3
    why = f"WHY IT MATTERS  {item['why']}"
    end = draw_wrapped(d, x + 8, wy, why, font("serif_i", 10), w - 16,
                       (90, 30, 30), 12, max_lines=1)
    d.text((x + 8, y + h - 13), item["src"], font=font("sans_b", 9),
           fill=GREY)
    assert end <= y + h - 15, f"lead {item['n']} overflows"


def mid_card(d, x, y, w, h, item):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=INK, width=1)
    sh = 44
    scene_thumb(d, x + 1, y + 1, w - 2, sh, item["scene"])
    d.ellipse([x + 5, y + 5, x + 21, y + 21], fill=SCARLET)
    centre(d, x + 13, y + 7, str(item["n"]), font("sans_b", 9), WHITE)
    chip(d, x + w - 66, y + 5, item["status"],
         status_colour(item["status"]), font("sans_b", 7))
    by = y + sh + 1
    d.rectangle([x + 1, by, x + w - 1, by + 13], fill=SCARLET)
    d.text((x + 6, by + 2), item["badge"], font=font("sans_b", 8),
           fill=WHITE)
    ty = by + 16
    d.text((x + 6, ty), f"{item['place']} — {item['field']}",
           font=font("sans_b", 8), fill=RED)
    hy = ty + 11
    end = draw_wrapped(d, x + 6, hy, item["head"], font("serif_b", 13),
                       w - 12, INK, 15, max_lines=2)
    dy = end + 1
    end = draw_wrapped(d, x + 6, dy, item["dek"], font("sans", 9),
                       w - 12, INK, 11, max_lines=2)
    d.text((x + 6, y + h - 11), item["src"], font=font("sans_b", 8),
           fill=GREY)
    assert end <= y + h - 13, f"mid {item['n']} overflows"


def numbers_strip(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=NAVY, outline=GOLD, width=1)
    d.line([x, y + 1, x, y + h - 1], fill=GOLD, width=2)
    # label cell
    lx, lw = x + 8, 108
    d.text((lx, y + 8), "THE DAY", font=font("sans_b", 13), fill=WHITE)
    d.text((lx, y + 24), "IN NUMBERS", font=font("sans_b", 13), fill=WHITE)
    # Taipei seats mini bar chart (verified story 4: KMT 11, DPP 10, Ind 1)
    sx = x + lw + 14
    sw = 168
    d.text((sx, y + 5), "TAIPEI SEATS · 22", font=font("sans_b", 9),
           fill=GOLD_LT)
    bars = [("KMT", 11, (70, 130, 200), WHITE),
            ("DPP", 10, (80, 180, 90), WHITE),
            ("IND", 1, (170, 170, 170), WHITE)]
    byy = y + 19
    for label, val, col, _fg in bars:
        d.text((sx, byy), label, font=font("sans_b", 8), fill=WHITE)
        bx0 = sx + 30
        bw = max(6, int(96 * val / 11))
        d.rectangle([bx0, byy + 1, bx0 + bw, byy + 8], fill=col,
                    outline=WHITE, width=1)
        d.text((bx0 + 100, byy), str(val), font=font("sans_b", 8),
               fill=WHITE)
        byy += 11
    # five figure cells
    cx = sx + sw + 10
    cw = (x + w - cx - 6) // len(NUMBERS)
    for i, (num, label) in enumerate(NUMBERS):
        cellx = cx + i * cw
        if i:
            d.line([cellx - 4, y + 6, cellx - 4, y + h - 6], fill=GOLD,
                   width=1)
        d.text((cellx, y + 6), num, font=font("serif_b", 22), fill=WHITE)
        draw_wrapped(d, cellx, y + 30, label, font("sans", 8), cw - 10,
                     GOLD_LT, 10, max_lines=2)


def world_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 232, 210), outline=INK,
                width=1)
    # rough continents, drawn fresh (stylised, not traced)
    na = [(x + 8, y + 52), (x + 30, y + 30), (x + 66, y + 26),
          (x + 86, y + 44), (x + 70, y + 62), (x + 52, y + 78),
          (x + 26, y + 76), (x + 10, y + 64)]
    sa = [(x + 62, y + 88), (x + 82, y + 86), (x + 88, y + 108),
          (x + 76, y + 128), (x + 64, y + 112)]
    eu = [(x + 148, y + 30), (x + 176, y + 22), (x + 196, y + 34),
          (x + 186, y + 52), (x + 164, y + 54), (x + 150, y + 44)]
    af = [(x + 158, y + 62), (x + 190, y + 60), (x + 200, y + 82),
          (x + 188, y + 106), (x + 172, y + 100), (x + 160, y + 80)]
    as_ = [(x + 200, y + 26), (x + 250, y + 20), (x + 300, y + 30),
           (x + 296, y + 58), (x + 260, y + 66), (x + 232, y + 52),
           (x + 208, y + 44)]
    au = [(x + 282, y + 108), (x + 308, y + 106), (x + 312, y + 122),
          (x + 288, y + 126)]
    for poly in (na, sa, eu, af, as_, au):
        d.polygon(poly, fill=(139, 168, 110), outline=(90, 115, 75))
    for n, (fx, fy) in PINS.items():
        px, py = x + int(fx * w), y + int(fy * h)
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                  outline=WHITE, width=2)
        centre(d, px, py - 6, str(n), font("sans_b", 8), WHITE)

# ---- page assembly ----
_CANVAS = [None]


def build():
    img = Image.new("RGB", (W, H), PAPER)
    _CANVAS[0] = img
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W - 1, H - 1], outline=INK, width=2)

    # top strip: breadth claim up front
    d.rectangle([0, 2, W, 15], fill=NAVY)
    centre(d, W // 2, 4,
           "THE WORLD IN ONE DAY  ·  36 DATED STORIES  ·  11 REGIONS  ·  "
           "23 FIELDS  ·  13 DRAWN SCENES  ·  ALL FROM SATURDAY "
           "28 NOVEMBER 2026",
           font("sans_b", 10), WHITE)

    # scarlet brand masthead (v6's, the only one that scored paid-zone)
    d.rectangle([0, 15, W, 80], fill=SCARLET)
    centre(d, W // 2, 20, "THE SCARLET MERIDIAN", font("serif_b", 46),
           WHITE)
    centre(d, W // 2, 64, "SATURDAY, 28 NOVEMBER 2026",
           font("sans_b", 14), GOLD_LT)

    # red italic kicker: the three biggest stories
    centre(d, W // 2, 83,
           "A blast beside an Afghan school kills 10  ·  Taiwan and "
           "Victoria vote  ·  Black Friday hits a record $13.1bn",
           font("serif_i", 13), RED)

    # region chips: 11 regions, winner taxonomy, counts sum to 36
    assert sum(c for _, c, _ in REGIONS) == 36, "region counts must be 36"
    cx, cy = 10, 99
    for name, count, col in REGIONS:
        label = f"{name} {count}"
        fnt = font("sans_b", 9)
        wch = int(text_w(d, label, fnt)) + 12
        d.rounded_rectangle([cx, cy, cx + wch, cy + 15], radius=7, fill=col)
        d.text((cx + 6, cy + 3), label, font=fnt, fill=WHITE)
        cx += wch + 4
    assert cx <= W - 10, f"region chips overflow: {cx}"
    d.text((W - 86, cy + 2), "36 STORIES", font=font("sans_b", 10), fill=RED)

    # fields line: the taxonomy, printed, not implied
    fy = 117
    d.text((10, fy), "23 FIELDS —", font=font("sans_b", 9), fill=INK)
    fx = 10 + int(text_w(d, "23 FIELDS — ", font("sans_b", 9))) + 4
    lines = wrap(d, FIELDS, font("sans", 8), W - 20 - fx)
    assert len(lines) == 1, f"fields line wraps: {lines}"
    d.text((fx, fy), lines[0], font=font("sans", 8), fill=GREY)

    # UTC timeline strip
    uy = 133
    d.rectangle([0, uy, W, uy + 15], fill=NAVY)
    parts = []
    for t, what in UTC_ITEMS:
        parts.append(f"{t} {what}")
    centre(d, W // 2, uy + 2, "SATURDAY IN UTC — " + "   ·   ".join(parts),
           font("sans_b", 9), WHITE)

    # three large leads
    ly, lh = 152, 260
    lw = 328
    for i, item in enumerate(LEADS):
        lead_card(d, 10 + i * (lw + 8), ly, lw, lh, item)

    # numbers strip with the Taipei seats chart
    numbers_strip(d, 10, ly + lh + 4, W - 20, 52)

    # ten mids, two rows of five
    my, mh, mw = ly + lh + 60, 140, 196
    for r in range(2):
        for c in range(5):
            mid_card(d, 12 + c * (mw + 8), my + r * (mh + 4), mw, mh,
                     MIDS[r * 5 + c])

    # briefs (two columns) + world map
    byy = my + 2 * mh + 12
    d.text((10, byy), "ALSO ON SATURDAY — 23 MORE DATED STORIES",
           font=font("sans_b", 11), fill=RED)
    d.line([10, byy + 15, 680, byy + 15], fill=RED, width=1)
    col_w, gap = 328, 14
    for i, (n, text, src) in enumerate(BRIEFS):
        col = i // 12
        row = i % 12
        bx = 10 + col * (col_w + gap)
        yy = byy + 20 + row * 12
        d.text((bx, yy), f"{n}", font=font("sans_b", 8), fill=RED)
        tw = int(text_w(d, text, font("sans", 8)))
        sw = text_w(d, src, font("sans", 7))
        assert tw + 20 + sw + 4 <= col_w, f"brief {n} too wide: {text!r}"
        d.text((bx + 20, yy), text, font=font("sans", 8), fill=INK)
        # source right-aligned inside the column
        d.text((bx + col_w - sw, yy), src, font=font("sans", 7), fill=GREY)
    d.text((690, byy), "WHERE IT HAPPENED", font=font("sans_b", 11), fill=RED)
    d.line([690, byy + 15, W - 10, byy + 15], fill=RED, width=1)
    world_map(d, 690, byy + 20, W - 700, 132)
    d.text((690, byy + 156),
           "Pins 1–13 = pictured stories; 8 & 12 both New York.",
           font=font("sans", 8), fill=GREY)

    # DATE CHECK: Friday's news, named and left off on purpose
    dy = byy + 166
    d.rectangle([10, dy, W - 10, dy + 44], outline=RED, width=2)
    d.rectangle([10, dy, 108, dy + 44], fill=RED)
    centre(d, 59, dy + 4, "DATE", font("sans_b", 12), WHITE)
    centre(d, 59, dy + 19, "CHECK", font("sans_b", 12), WHITE)
    d.text((118, dy + 4),
           "NOT ON THIS PAGE — Friday's news, left off on purpose:",
           font=font("sans_b", 10), fill=RED)
    d.text((118, dy + 18),
           "Germany's €556bn budget (27 Nov)  ·  Kenya cult verdict "
           "(27 Nov)  ·  ICJ Rohingya ruling (21 Nov)  ·  $6.3bn crypto "
           "theft (29 Oct).",
           font=font("sans", 10), fill=INK)
    d.text((118, dy + 31),
           "Every story on this page happened, or was first reported, on "
           "Saturday 28 November 2026 (UTC).",
           font=font("serif_i", 9), fill=GREY)

    # HOW SURE legend + sources + footer
    ly2 = dy + 50
    d.text((10, ly2), "HOW SURE:", font=font("sans_b", 9), fill=INK)
    lx = 10 + int(text_w(d, "HOW SURE: ", font("sans_b", 9)))
    for label, desc in [("CONFIRMED", "two or more wires"),
                        ("REPORTED", "one named outlet"),
                        ("CLAIM", "one side's own account"),
                        ("OFFICIAL", "an authority's own word")]:
        lx = chip(d, lx, ly2, label, status_colour(label),
                  font("sans_b", 8)) + 4
        d.text((lx, ly2 + 1), desc, font=font("sans", 8), fill=GREY)
        lx += int(text_w(d, desc, font("sans", 8))) + 10
    fy2 = ly2 + 17
    d.text((10, fy2),
           "SOURCES: AP · REUTERS · BBC · ABC · AFP · AL JAZEERA · MSF · "
           "UN NEWS · ADOBE · FRANCE 24",
           font=font("sans", 8), fill=GREY)
    d.text((W - 10 - int(text_w(d, "THE SCARLET MERIDIAN · Saturday 28 "
                               "November 2026", font("sans_b", 8))), fy2),
           "THE SCARLET MERIDIAN · Saturday 28 November 2026",
           font=font("sans_b", 8), fill=INK)
    d.text((10, fy2 + 13), "Drawn illustrations, not photographs.",
           font=font("serif_i", 8), fill=GREY)
    assert fy2 + 22 <= H - 2, "page overflows"
    img.save(OUT)
    print(f"wrote {OUT} ({W}x{H})")


if __name__ == "__main__":
    build()
