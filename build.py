#!/usr/bin/env python3
"""THE SCARLET MERIDIAN, third edition -- Saturday 28 November 2026.

One 1024x1024 broadsheet front page, drawn entirely with Pillow.
Concept (v6 recipe, true return): fewer, bigger, brighter. 36 stories
(not 39): 3 large bright dawn-lit lead scenes, 10 larger mid scenes,
a standalone navy THE DAY IN NUMBERS strip, a 360x160 world map with
13 numbered pins, 23 one-line briefs, a UTC timeline, a DATE CHECK
band and a HOW SURE legend. Facts are the verified v13 set minus the
three weakest briefs (see stories.md); no new facts, no new numbers.

Deterministic: running build.py twice produces a byte-identical
entry.png. Any text overflow or count mismatch fails the build loudly
instead of shipping silently.
"""

import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024
MX = 14                      # side margin
CW = W - 2 * MX              # 996 content width

# ---------------------------------------------------------------- palette
NAVY = (13, 24, 58)
SCARLET = (154, 20, 32)
SCARLET_D = (122, 14, 24)
GOLD = (214, 178, 62)
GOLD_L = (232, 200, 110)
PAPER = (250, 246, 236)
CREAM = (244, 238, 222)
INK = (22, 22, 22)
GREY = (96, 96, 96)
RED = (176, 28, 38)
GREEN = (24, 118, 68)
AMBER = (172, 116, 8)
BLUE = (28, 78, 158)
SKY_DAWN_TOP = (255, 214, 150)
SKY_DAWN_BOT = (168, 205, 232)
SKY_DAY_TOP = (146, 196, 232)
SKY_DAY_BOT = (214, 236, 246)
SEA = (62, 138, 178)
LAND = (122, 164, 112)

# ---------------------------------------------------------------- fonts
FD = "/usr/share/fonts/truetype/dejavu"
FL = "/usr/share/fonts/truetype/liberation"


def _font(*paths, size=12):
    for p in paths:
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            continue
    return ImageFont.load_default()


def serif_b(s):
    return _font(os.path.join(FD, "DejaVuSerif-Bold.ttf"), size=s)


def serif(s):
    return _font(os.path.join(FD, "DejaVuSerif.ttf"), size=s)


def serif_i(s):
    return _font(os.path.join(FL, "LiberationSerif-Italic.ttf"),
                 os.path.join(FD, "DejaVuSerif.ttf"), size=s)


def sans(s):
    return _font(os.path.join(FD, "DejaVuSans.ttf"), size=s)


def sans_b(s):
    return _font(os.path.join(FD, "DejaVuSans-Bold.ttf"), size=s)


def sans_o(s):
    return _font(os.path.join(FD, "DejaVuSans-Oblique.ttf"),
                 os.path.join(FL, "LiberationSans-Italic.ttf"),
                 os.path.join(FD, "DejaVuSans.ttf"), size=s)


# ---------------------------------------------------------------- text utils
class Overflow(RuntimeError):
    pass


def wrap(d, text, font, width):
    """Greedy word wrap; raises Overflow if a single word is too wide."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if d.textlength(trial, font=font) <= width:
            cur = trial
        elif not cur:
            raise Overflow("word too wide for %dpx: %r" % (width, word))
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(d, text, font, width, max_lines, what):
    lines = wrap(d, text, font, width)
    if len(lines) > max_lines:
        raise Overflow("%s needs %d lines (max %d): %r"
                       % (what, len(lines), max_lines, text))
    return lines


def draw_lines(d, x, y, lines, font, fill, leading):
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y


def text_w(d, text, font):
    return d.textlength(text, font=font)


# ---------------------------------------------------------------- primitives
def vgrad(d, box, top, bot):
    x0, y0, x1, y1 = box
    n = max(1, y1 - y0)
    for i in range(n):
        t = i / n
        c = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        d.line([(x0, y0 + i), (x1, y0 + i)], fill=c)


def sun(d, cx, cy, r, col=(255, 214, 110)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    d.ellipse([cx - r - 5, cy - r - 5, cx + r + 5, cy + r + 5],
              outline=(255, 232, 170), width=2)


def cloud(d, x, y, s, col=(255, 255, 255)):
    d.ellipse([x, y, x + 34 * s, y + 12 * s], fill=col)
    d.ellipse([x + 8 * s, y - 6 * s, x + 30 * s, y + 8 * s], fill=col)
    d.ellipse([x + 20 * s, y - 2 * s, x + 44 * s, y + 10 * s], fill=col)


def building(d, x, base, w, h, col, lit=(255, 220, 130), dark=(40, 40, 50)):
    """A block with a deterministic lit-window grid (no randomness)."""
    d.rectangle([x, base - h, x + w, base], fill=col)
    d.rectangle([x, base - h, x + w, base], outline=dark, width=1)
    cols = max(1, w // 11)
    rows = max(1, h // 13)
    for r in range(rows):
        for c in range(cols):
            wx = x + 3 + c * 11
            wy = base - h + 4 + r * 13
            if wx + 6 > x + w - 2 or wy + 7 > base - 2:
                continue
            on = ((r * 5 + c * 3) % 4) != 0
            d.rectangle([wx, wy, wx + 6, wy + 7],
                        fill=lit if on else dark)


def tower101(d, x, base, w, h):
    """Taipei 101: stacked tapering tiers, teal-green."""
    tiers = 7
    th = h / tiers
    for i in range(tiers):
        tw = w * (1.0 - 0.09 * i)
        tx = x + (w - tw) / 2
        ty = base - h + i * th
        col = (28, 118, 110) if i % 2 == 0 else (22, 98, 92)
        d.polygon([(tx, ty + th), (tx + 2, ty), (tx + tw - 2, ty),
                   (tx + tw, ty + th)], fill=col)
        d.line([(tx, ty), (tx + tw, ty)], fill=(200, 230, 220), width=1)
    d.rectangle([x + w / 2 - 2, base - h - 8, x + w / 2 + 2, base - h],
                fill=(28, 118, 110))
    d.rectangle([x - 6, base - 4, x + w + 6, base], fill=(60, 60, 60))


def mountains(d, x, y, w, h, col=(110, 140, 110)):
    pts = [(x, y + h), (x + w * 0.18, y + h * 0.25),
           (x + w * 0.36, y + h), (x + w * 0.55, y + h * 0.12),
           (x + w * 0.75, y + h), (x + w * 0.92, y + h * 0.35),
           (x + w, y + h)]
    d.polygon(pts, fill=col)


def status_chip(d, x_right, y, label, bg):
    f = sans_b(9)
    tw = d.textlength(label, font=f)
    w = int(tw) + 12
    x0 = x_right - w
    d.rounded_rectangle([x0, y, x_right, y + 15], radius=3, fill=bg)
    d.text((x0 + 6, y + 2), label, font=f, fill=(255, 255, 255))
    return x0


STATUS = {"CONFIRMED": GREEN, "REPORTED": AMBER,
          "CLAIM": RED, "OFFICIAL": BLUE}


def num_badge(d, x, y, n):
    d.ellipse([x, y, x + 21, y + 21], fill=SCARLET,
              outline=(255, 255, 255), width=2)
    f = sans_b(12)
    t = str(n)
    tw = d.textlength(t, font=f)
    d.text((x + (21 - tw) / 2, y + 3), t, font=f, fill=(255, 255, 255))


def scene_frame(d, box):
    d.rectangle(box, outline=(60, 60, 60), width=1)

# ---------------------------------------------------------------- scenes
# Each scene draws into box (x, y, w, h). All drawing is deterministic.


def sc_taipei(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (255, 205, 140), (190, 220, 240))
    sun(d, x + w - 52, y + 30, 20)
    cloud(d, x + 18, y + 18, 1)
    cloud(d, x + w - 120, y + 62, 1)
    mountains(d, x, y + h * 0.45, w, h * 0.30, (126, 158, 126))
    gy = y + h - 26
    d.rectangle([x, gy, x + w, y + h], fill=(196, 208, 188))
    tower101(d, x + w * 0.42, gy + 2, 52, 96)
    building(d, x + 8, gy + 2, 52, 52, (120, 130, 140))
    building(d, x + 66, gy + 2, 44, 66, (100, 110, 125))
    building(d, x + w - 108, gy + 2, 48, 58, (128, 122, 112))
    building(d, x + w - 56, gy + 2, 46, 74, (96, 108, 122))
    # ballot box, foreground left, clear of the tower
    bx, by = x + 12, gy - 6
    d.rectangle([bx, by - 34, bx + 46, by + 6], fill=(178, 28, 38))
    d.rectangle([bx, by - 34, bx + 46, by + 6], outline=(255, 255, 255),
                width=2)
    d.rectangle([bx + 8, by - 40, bx + 38, by - 34], fill=(120, 14, 20))
    d.line([(bx + 10, by - 14), (bx + 19, by - 5), (bx + 36, by - 26)],
           fill=(255, 255, 255), width=4)
    f = sans_b(10)
    d.text((bx + 2, by + 10), "VOTE", font=f, fill=SCARLET)
    # birds
    for bx2, by2 in [(x + 150, y + 22), (x + 170, y + 30), (x + 190, y + 20)]:
        d.arc([bx2, by2, bx2 + 12, by2 + 7], 200, 340, fill=(60, 60, 60),
              width=2)


def sc_kunar(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (255, 226, 170), (200, 226, 240))
    sun(d, x + 46, y + 28, 18)
    cloud(d, x + w - 110, y + 20, 1)
    mountains(d, x, y + h * 0.42, w, h * 0.32, (140, 132, 110))
    gy = y + h - 24
    d.rectangle([x, gy, x + w, y + h], fill=(198, 188, 160))
    # school: long low block, red roof, SCHOOL sign
    sx, sy = x + 30, gy - 46
    d.rectangle([sx, sy, sx + 150, gy + 2], fill=(238, 232, 214))
    d.polygon([(sx - 6, sy), (sx + 156, sy), (sx + 140, sy - 16),
               (sx + 10, sy - 16)], fill=(172, 40, 40))
    d.rectangle([sx + 52, sy + 2, sx + 98, sy + 14], fill=(30, 70, 130))
    f = sans_b(9)
    d.text((sx + 56, sy + 3), "SCHOOL", font=f, fill=(255, 255, 255))
    for wx in range(sx + 10, sx + 145, 22):
        d.rectangle([wx, sy + 22, wx + 12, sy + 36], fill=(70, 110, 150))
    d.rectangle([sx + 66, sy + 40, sx + 84, gy + 2], fill=(90, 60, 40))
    # ambulance, foreground right
    ax, ay = x + w - 108, gy - 26
    d.rectangle([ax, ay, ax + 92, ay + 26], fill=(255, 255, 255))
    d.rectangle([ax, ay, ax + 92, ay + 26], outline=(180, 30, 30), width=2)
    d.rectangle([ax + 36, ay + 5, ax + 56, ay + 21], fill=(200, 30, 30))
    d.rectangle([ax + 42, ay + 9, ax + 50, ay + 17], fill=(255, 255, 255))
    d.rectangle([ax + 40, ay + 11, ax + 52, ay + 15], fill=(255, 255, 255))
    d.ellipse([ax + 10, ay + 20, ax + 24, ay + 32], fill=(30, 30, 30))
    d.ellipse([ax + 66, ay + 20, ax + 80, ay + 32], fill=(30, 30, 30))
    # dust / blast cloud behind the school
    for cx, cy, r in [(x + 205, y + 52, 16), (x + 225, y + 42, 20),
                      (x + 248, y + 54, 14)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(232, 200, 140))
    d.ellipse([x + 218, y + 30, x + 236, y + 46], fill=(255, 220, 110))


def sc_kyiv(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (64, 52, 96), (255, 170, 100))
    sun(d, x + w // 2, y + h - 52, 22, col=(255, 190, 90))
    cloud(d, x + 20, y + 16, 1, col=(255, 210, 180))
    cloud(d, x + w - 120, y + 40, 1, col=(255, 200, 170))
    gy = y + h - 22
    d.rectangle([x, gy, x + w, y + h], fill=(52, 48, 66))
    # skyline, windows lit against the dawn
    cols = [(96, 104, 130), (70, 78, 108), (110, 116, 140), (84, 92, 122)]
    bx = x + 6
    heights = [62, 84, 54, 96, 70, 88, 58, 78]
    for i, hh in enumerate(heights):
        bw = (w - 12) // len(heights) - 4
        building(d, bx, gy + 2, bw, hh, cols[i % 4])
        bx += bw + 4
    # drone silhouettes in the dawn sky
    for dx, dy, s in [(x + 60, y + 26, 1.0), (x + 150, y + 44, 0.8),
                      (x + 240, y + 22, 1.1), (x + 290, y + 56, 0.7)]:
        d.ellipse([dx - 7 * s, dy - 3 * s, dx + 7 * s, dy + 3 * s],
                  fill=(30, 28, 40))
        d.line([(dx - 12 * s, dy - 6 * s), (dx + 12 * s, dy - 6 * s)],
               fill=(30, 28, 40), width=2)
        d.line([(dx - 12 * s, dy + 6 * s), (dx + 12 * s, dy + 6 * s)],
               fill=(30, 28, 40), width=2)
        d.line([(dx, dy + 3 * s), (dx, dy + 12 * s)], fill=(30, 28, 40),
               width=2)


def sc_melbourne(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), SKY_DAY_TOP, SKY_DAY_BOT)
    sun(d, x + w - 34, y + 24, 15)
    cloud(d, x + 14, y + 14, 1)
    gy = y + h - 20
    d.rectangle([x, gy, x + w, y + h], fill=(150, 190, 130))
    # parliament: colonnade + pediment
    px, py = x + 22, gy - 52
    d.rectangle([px, py, px + 130, gy + 2], fill=(232, 224, 200))
    d.polygon([(px - 6, py), (px + 136, py), (px + 65, py - 18)],
              fill=(200, 52, 52))
    for cx in range(px + 12, px + 125, 20):
        d.rectangle([cx, py + 12, cx + 8, gy - 2], fill=(250, 246, 230))
    d.rectangle([px, py + 40, px + 130, py + 46], fill=(180, 170, 150))
    # VOTE sign, foreground
    vx, vy = x + w - 62, gy - 30
    d.rectangle([vx, vy, vx + 46, vy + 30], fill=(255, 255, 255))
    d.rectangle([vx, vy, vx + 46, vy + 30], outline=NAVY, width=2)
    f = sans_b(10)
    d.text((vx + 6, vy + 8), "VOTE", font=f, fill=NAVY)
    d.rectangle([vx + 20, vy + 30, vx + 24, gy + 2], fill=(90, 90, 90))


def sc_crete(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (140, 200, 235), (210, 235, 245))
    sun(d, x + 30, y + 22, 14)
    cloud(d, x + w - 100, y + 16, 1)
    # sea
    sy = y + h * 0.42
    d.rectangle([x, sy, x + w, y + h], fill=SEA)
    for wy in range(int(sy) + 8, y + h - 4, 14):
        d.line([(x + 8, wy), (x + 34, wy)], fill=(200, 230, 245), width=2)
        d.line([(x + w - 40, wy + 6), (x + w - 12, wy + 6)],
               fill=(200, 230, 245), width=2)
    # orange rescue boat with people
    bx, by = x + 34, int(sy) + 18
    d.polygon([(bx, by), (bx + 116, by), (bx + 104, by + 18),
               (bx + 12, by + 18)], fill=(232, 110, 30))
    d.rectangle([bx + 10, by - 12, bx + 106, by], fill=(250, 140, 60))
    for px in range(bx + 16, bx + 104, 14):
        d.ellipse([px, by - 22, px + 8, by - 14], fill=(40, 40, 60))
    # rocky shore, right
    d.polygon([(x + w - 52, y + h), (x + w - 46, int(sy) + 6),
               (x + w - 20, int(sy) + 22), (x + w, int(sy) + 30),
               (x + w, y + h)], fill=(150, 138, 120))
    for gx, gy2 in [(x + 30, y + 16), (x + 60, y + 10)]:
        d.arc([gx, gy2, gx + 10, gy2 + 6], 200, 340, fill=(60, 60, 60),
              width=2)


def sc_magway(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (255, 210, 150), (190, 225, 240))
    sun(d, x + w - 36, y + 26, 16)
    cloud(d, x + 16, y + 14, 1)
    mountains(d, x, y + h * 0.48, w, h * 0.26, (130, 150, 110))
    gy = y + h - 20
    d.rectangle([x, gy, x + w, y + h], fill=(170, 200, 140))
    # golden pagoda
    px = x + w // 2 - 16
    d.polygon([(px - 14, gy + 2), (px + 46, gy + 2), (px + 30, gy - 34),
               (px + 2, gy - 34)], fill=(214, 164, 60))
    d.polygon([(px + 4, gy - 34), (px + 28, gy - 34), (px + 16, gy - 58)],
              fill=(232, 184, 80))
    d.line([(px + 16, gy - 58), (px + 16, gy - 70)], fill=(180, 140, 50),
           width=3)
    d.ellipse([px + 12, gy - 74, px + 20, gy - 66], fill=(240, 200, 100))
    # school block, left
    d.rectangle([x + 12, gy - 30, x + 62, gy + 2], fill=(238, 230, 210))
    d.polygon([(x + 8, gy - 30), (x + 66, gy - 30), (x + 56, gy - 42),
               (x + 18, gy - 42)], fill=(172, 40, 40))
    for wx in range(x + 18, x + 58, 12):
        d.rectangle([wx, gy - 22, wx + 7, gy - 10], fill=(70, 110, 150))
    # palm trees, right
    for tx in (x + w - 34, x + w - 56):
        d.line([(tx, gy + 2), (tx, gy - 30)], fill=(110, 80, 50), width=3)
        for dx, dy in [(-12, -8), (12, -8), (-10, -14), (10, -14)]:
            d.line([(tx, gy - 30), (tx + dx, gy - 30 + dy)],
                   fill=(40, 120, 60), width=2)


def sc_jerusalem(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (150, 200, 235), (225, 235, 245))
    sun(d, x + 30, y + 22, 14)
    cloud(d, x + w - 100, y + 14, 1)
    gy = y + h - 20
    d.rectangle([x, gy, x + w, y + h], fill=(210, 196, 164))
    # old-city wall + houses
    d.rectangle([x + 6, gy - 26, x + w - 6, gy + 2], fill=(214, 190, 150))
    for hx in range(x + 12, x + w - 30, 26):
        d.rectangle([hx, gy - 40, hx + 20, gy - 26], fill=(228, 208, 170))
    # Dome of the Rock: octagon + gold dome
    dx = x + w // 2 - 34
    d.rectangle([dx, gy - 44, dx + 68, gy - 26], fill=(40, 90, 160))
    for wx in range(dx + 6, dx + 64, 12):
        d.rectangle([wx, gy - 40, wx + 6, gy - 30], fill=(220, 230, 240))
    d.pieslice([dx + 8, gy - 78, dx + 60, gy - 26], 180, 360,
               fill=(232, 178, 60))
    d.line([(dx + 34, gy - 78), (dx + 34, gy - 88)], fill=(200, 160, 50),
           width=3)
    d.ellipse([dx + 30, gy - 92, dx + 38, gy - 84], fill=(240, 200, 100))


def sc_riyadh(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (18, 24, 52), (60, 70, 110))
    for sx, sy in [(x + 24, y + 14), (x + 90, y + 30), (x + 160, y + 12),
                   (x + 60, y + 44), (x + 130, y + 48)]:
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(255, 255, 255))
    gy = y + h - 20
    d.rectangle([x, gy, x + w, y + h], fill=(40, 40, 56))
    building(d, x + 8, gy + 2, 40, 46, (70, 78, 108))
    building(d, x + 54, gy + 2, 34, 62, (88, 94, 124))
    building(d, x + 94, gy + 2, 46, 52, (70, 78, 108))
    building(d, x + w - 52, gy + 2, 42, 70, (96, 100, 130))
    # intercept burst high in the sky
    cx, cy = x + w // 2, y + 34
    for ang in range(0, 360, 30):
        import math
        r = 26
        ex = cx + r * math.cos(math.radians(ang))
        ey = cy + r * math.sin(math.radians(ang)) * 0.7
        d.line([(cx, cy), (ex, ey)], fill=(255, 210, 90), width=2)
    d.ellipse([cx - 12, cy - 8, cx + 12, cy + 8], fill=(255, 230, 150))
    d.ellipse([cx - 5, cy - 4, cx + 5, cy + 4], fill=(255, 255, 255))
    # smoke trails
    d.line([(cx - 30, cy + 26), (cx - 10, cy + 8)], fill=(200, 200, 210),
           width=3)
    d.line([(cx + 34, cy + 30), (cx + 12, cy + 10)], fill=(200, 200, 210),
           width=3)


def sc_blackfriday(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (255, 240, 210), (240, 214, 190))
    sun(d, x + w - 30, y + 20, 13)
    gy = y + h - 18
    d.rectangle([x, gy, x + w, y + h], fill=(120, 100, 90))
    # storefront awning
    d.rectangle([x + 8, gy - 44, x + w - 8, gy - 30], fill=(178, 28, 38))
    for ax in range(x + 8, x + w - 8, 18):
        d.rectangle([ax, gy - 44, ax + 9, gy - 30], fill=(255, 255, 255))
    d.rectangle([x + 8, gy - 30, x + w - 8, gy + 2], fill=(240, 230, 210))
    # shopping bags, big and bright
    bags = [(x + 22, (232, 60, 50)), (x + 74, (40, 130, 70)),
            (x + 126, (240, 150, 40))]
    for bx, col in bags:
        d.polygon([(bx, gy - 34), (bx + 42, gy - 34), (bx + 38, gy + 2),
                   (bx + 4, gy + 2)], fill=col)
        d.arc([bx + 10, gy - 48, bx + 32, gy - 28], 180, 360,
              fill=(60, 60, 60), width=3)
    # SALE tag
    tx, ty = x + 34, y + 8
    d.polygon([(tx, ty), (tx + 48, ty), (tx + 48, ty + 20),
               (tx + 38, ty + 28), (tx, ty + 20)], fill=(255, 210, 60))
    f = sans_b(10)
    d.text((tx + 4, ty + 4), "SALE", font=f, fill=(150, 20, 20))
    f2 = sans_b(11)


def sc_entebbe(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), SKY_DAY_TOP, SKY_DAY_BOT)
    sun(d, x + 30, y + 20, 14)
    cloud(d, x + w - 96, y + 16, 1)
    gy = y + h - 18
    d.rectangle([x, gy, x + w, y + h], fill=(150, 190, 130))
    # lab building with UVRI LAB sign
    lx, ly = x + 18, gy - 48
    d.rectangle([lx, ly, lx + 120, gy + 2], fill=(238, 238, 244))
    d.rectangle([lx, ly, lx + 120, gy + 2], outline=(90, 90, 110), width=1)
    d.rectangle([lx + 8, ly + 4, lx + 112, ly + 16], fill=(30, 110, 70))
    f = sans_b(9)
    d.text((lx + 12, ly + 5), "UVRI LAB", font=f, fill=(255, 255, 255))
    for wx in range(lx + 10, lx + 112, 20):
        d.rectangle([wx, ly + 22, wx + 12, ly + 36], fill=(90, 150, 190))
    d.rectangle([lx + 50, ly + 40, lx + 70, gy + 2], fill=(70, 70, 90))
    # vial, foreground right
    vx, vy = x + w - 44, gy - 40
    d.rectangle([vx + 8, vy, vx + 24, vy + 8], fill=(60, 60, 80))
    d.polygon([(vx, vy + 8), (vx + 32, vy + 8), (vx + 28, vy + 40),
               (vx + 4, vy + 40)], fill=(120, 200, 230))
    d.rectangle([vx + 4, vy + 22, vx + 28, vy + 40], fill=(40, 140, 180))
    # tree
    d.line([(x + w - 62, gy + 2), (x + w - 62, gy - 26)],
           fill=(110, 80, 50), width=3)
    d.ellipse([x + w - 76, gy - 42, x + w - 48, gy - 22], fill=(50, 130, 70))


def sc_falklands(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (150, 200, 235), (215, 235, 245))
    sun(d, x + w - 32, y + 20, 14)
    cloud(d, x + 14, y + 14, 1)
    sy = y + h * 0.45
    d.rectangle([x, sy, x + w, y + h], fill=SEA)
    for wy in range(int(sy) + 8, y + h - 4, 14):
        d.line([(x + 8, wy), (x + 32, wy)], fill=(200, 230, 245), width=2)
    # oil rig: platform + derrick
    rx, ry = x + 52, int(sy) + 6
    d.rectangle([rx, ry, rx + 92, ry + 12], fill=(70, 70, 80))
    d.line([(rx + 8, ry + 12), (rx + 8, y + h - 4)], fill=(60, 60, 70),
           width=4)
    d.line([(rx + 84, ry + 12), (rx + 84, y + h - 4)], fill=(60, 60, 70),
           width=4)
    d.polygon([(rx + 30, ry), (rx + 62, ry), (rx + 54, ry - 40),
               (rx + 38, ry - 40)], fill=(90, 90, 100))
    d.line([(rx + 46, ry - 40), (rx + 46, ry - 52)], fill=(90, 90, 100),
           width=3)
    for wy2 in range(ry - 36, ry - 2, 10):
        d.line([(rx + 36, wy2), (rx + 56, wy2)], fill=(200, 210, 220),
               width=2)
    # gulls
    for gx, gy2 in [(x + 20, y + 18), (x + 150, y + 12)]:
        d.arc([gx, gy2, gx + 10, gy2 + 6], 200, 340, fill=(60, 60, 60),
              width=2)


def sc_macys(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), SKY_DAY_TOP, SKY_DAY_BOT)
    sun(d, x + 30, y + 20, 14)
    gy = y + h - 18
    d.rectangle([x, gy, x + w, y + h], fill=(200, 200, 190))
    building(d, x + 6, gy + 2, 34, 40, (150, 140, 130))
    building(d, x + 44, gy + 2, 28, 54, (130, 120, 140))
    building(d, x + w - 78, gy + 2, 36, 48, (140, 135, 125))
    building(d, x + w - 38, gy + 2, 30, 62, (120, 130, 140))
    # three big balloons with strings
    balloons = [(x + 62, y + 34, (232, 60, 50)), (x + 108, y + 24, (50, 110, 200)),
                (x + 152, y + 36, (40, 150, 80))]
    for bx, by, col in balloons:
        d.ellipse([bx - 15, by, bx + 15, by + 34], fill=col)
        d.polygon([(bx - 15, by + 28), (bx + 15, by + 28), (bx, by + 40)],
                  fill=col)
        d.line([(bx, by + 40), (bx - 4, gy - 2)], fill=(80, 80, 80), width=1)
    # confetti
    for cx, cy, col in [(x + 20, y + 60, RED), (x + 90, y + 70, GOLD),
                        (x + 170, y + 60, BLUE), (x + 140, y + 78, GREEN)]:
        d.rectangle([cx, cy, cx + 5, cy + 3], fill=col)


def sc_peru(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (255, 214, 160), (190, 220, 240))
    sun(d, x + w - 34, y + 24, 16)
    mountains(d, x, y + h * 0.40, w, h * 0.34, (120, 140, 120))
    mountains(d, x + 40, y + h * 0.55, w - 40, h * 0.24, (90, 115, 95))
    gy = y + h - 18
    d.rectangle([x, gy, x + w, y + h], fill=(150, 180, 130))
    # helicopter, centre sky
    hx, hy = x + w // 2 - 30, y + 34
    d.ellipse([hx, hy, hx + 60, hy + 18], fill=(60, 90, 60))
    d.ellipse([hx + 44, hy + 3, hx + 58, hy + 15], fill=(180, 220, 240))
    d.line([(hx - 26, hy + 6), (hx + 86, hy + 6)], fill=(50, 50, 50),
           width=3)
    d.line([(hx + 58, hy + 9), (hx + 84, hy + 2)], fill=(50, 50, 50),
           width=2)
    d.line([(hx + 28, hy + 18), (hx + 22, hy + 30)], fill=(50, 50, 50),
           width=3)
    d.line([(hx + 28, hy + 18), (hx + 34, hy + 30)], fill=(50, 50, 50),
           width=3)
    # rescue clearing below
    d.ellipse([x + w // 2 - 34, gy - 8, x + w // 2 + 34, gy + 8],
              fill=(210, 190, 150))


# ---------------------------------------------------------------- world map
# Simplified continents as polygons in a 360x160 box (equirectangular,
# lon -180..180 -> x 0..360, lat 75..-55 -> y 0..160).
N_AMERICA = [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73),
             (-60, 60), (-55, 47), (-70, 42), (-75, 35), (-80, 26),
             (-90, 21), (-97, 16), (-105, 20), (-117, 33), (-125, 40),
             (-125, 49), (-140, 60), (-155, 58), (-165, 60)]
S_AMERICA = [(-80, 10), (-60, 8), (-50, 0), (-35, -8), (-40, -20),
             (-48, -28), (-58, -35), (-65, -45), (-70, -55), (-73, -40),
             (-70, -20), (-77, -12), (-80, -3)]
AFRICA = [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31),
          (35, 28), (43, 12), (51, 11), (48, 0), (40, -10), (35, -20),
          (30, -30), (20, -35), (15, -27), (12, -18), (13, -5), (9, 4),
          (-8, 5), (-13, 8)]
EURASIA = [(-10, 36), (0, 40), (-2, 44), (-5, 48), (0, 50), (5, 53),
           (8, 57), (10, 59), (18, 56), (21, 55), (24, 58), (28, 60),
           (30, 62), (40, 68), (50, 70), (70, 72), (90, 75), (110, 76),
           (130, 72), (150, 70), (170, 66), (178, 65), (170, 60),
           (162, 55), (158, 50), (150, 45), (140, 40), (130, 35),
           (127, 33), (122, 30), (118, 25), (110, 20), (105, 10),
           (100, 8), (95, 15), (90, 22), (85, 20), (80, 13), (77, 8),
           (75, 12), (72, 20), (68, 23), (62, 25), (57, 26), (52, 28),
           (48, 30), (44, 29), (40, 32), (36, 36), (30, 36), (26, 38),
           (22, 37), (18, 40), (12, 44), (8, 38), (3, 37), (-2, 37)]
AUSTRALIA = [(114, -22), (122, -14), (132, -12), (142, -11), (147, -19),
             (150, -22), (153, -27), (150, -37), (140, -38), (132, -32),
             (124, -33), (115, -35), (113, -26)]

# Pin positions (x, y) inside the 360x160 map box, hand-spread so no two
# pins overlap (checked by an assertion in build()).
PINS = {
    1: (303, 60),    # Taipei
    2: (252, 70),    # Kunar
    3: (211, 29),    # Kyiv
    4: (325, 139),   # Melbourne
    5: (196, 44),    # Crete
    6: (277, 66),    # Magway
    7: (216, 54),    # Jerusalem
    8: (229, 64),    # Riyadh
    9: (106, 42),    # New York (Black Friday)
    10: (212, 92),   # Entebbe
    11: (122, 140),  # Falklands
    12: (106, 108),  # New York (Macy's)
    13: (120, 118),  # Peru -- nudged south-east of New York pins
}
PIN_NAMES = ["1 Taipei", "2 Kunar", "3 Kyiv", "4 Melbourne", "5 Crete",
             "6 Magway", "7 Jerusalem", "8 Riyadh", "9 New York",
             "10 Entebbe", "11 Falklands", "12 New York", "13 Peru"]


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(208, 228, 238))
    d.rectangle([x, y, x + w, y + h], outline=(90, 90, 90), width=1)

    def proj(lon, lat):
        return (x + (lon + 180.0) / 360.0 * w,
                y + (75.0 - lat) / 130.0 * h)

    for poly in (N_AMERICA, S_AMERICA, AFRICA, EURASIA, AUSTRALIA):
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=(90, 120, 90))
    for n, (px, py) in sorted(PINS.items()):
        cx, cy = x + px, y + py
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=SCARLET,
                  outline=(255, 255, 255), width=2)
        f = sans_b(8)
        t = str(n)
        tw = d.textlength(t, font=f)
        d.text((cx - tw / 2, cy - 5), t, font=f, fill=(255, 255, 255))

# ---------------------------------------------------------------- page data
LEADS = [
    dict(n=1, place="TAIPEI", field="EAST ASIA · ELECTION",
         status="CONFIRMED",
         headline="KMT keeps Taipei and 11 posts; DPP doubles to 10",
         dek=("Chiang takes about 53.7% to Shen's 45.7%; the DPP takes "
              "Taichung. 33 warplanes circled the island."),
         why="WHY IT MATTERS — a verdict on Taipei, watched in Beijing.",
         scene=sc_taipei, seats=(11, 1, 10)),
    dict(n=2, place="KUNAR", field="SOUTH ASIA · DISASTER",
         status="REPORTED",
         headline="Blast beside Afghan school kills 10",
         dek=("A mining-explosives depot blew up beside a school in "
              "Asadabad at 10am. Officials blame negligence."),
         why="WHY IT MATTERS — most of the 110 hurt are children.",
         scene=sc_kunar, seats=None),
    dict(n=3, place="KYIV", field="RUSSIA–UKRAINE · WAR",
         status="CLAIM",
         headline="Russia says it downed 1,246 Ukrainian drones",
         dek=("Moscow claims a near-record night: 1,246 downed, 460+ "
              "bound for the capital. Kyiv says 162 launched."),
         why="WHY IT MATTERS — the claim cannot be verified independently.",
         scene=sc_kyiv, seats=None),
]

MIDS = [
    dict(n=4, place="MELBOURNE", field="ELECTION", status="CONFIRMED",
         headline="Labor loses Victoria after 12 years",
         dek="Coalition landslide; Wilson, 36, premier. Carroll loses his seat.",
         src="ABC / REUTERS", scene=sc_melbourne),
    dict(n=5, place="CRETE", field="MIGRATION", status="CONFIRMED",
         headline="Greece rescues ~1,000 off Crete in one day",
         dek="Coast guard runs a dozen operations; 41 rescued, two bodies found.",
         src="REUTERS", scene=sc_crete),
    dict(n=6, place="MAGWAY", field="WAR", status="REPORTED",
         headline="Airstrike on village school kills 30 or more",
         dek="Jet hit a school and monastery; the NUG reported it Saturday.",
         src="REUTERS / NUG", scene=sc_magway),
    dict(n=7, place="JERUSALEM", field="POLITICS", status="CONFIRMED",
         headline="Netanyahu offers rival first turn as PM",
         dek="Rotation deal offered; no answer yet. Mandate runs to 6 Dec.",
         src="TIMES OF ISRAEL / HAARETZ", scene=sc_jerusalem),
    dict(n=8, place="RIYADH", field="WAR", status="REPORTED",
         headline="Saudi intercepts Houthi missile aimed at Riyadh",
         dek="Cruise missile aimed at Riyadh downed; a second aimed south.",
         src="SPA / REUTERS", scene=sc_riyadh),
    dict(n=9, place="NEW YORK", field="BUSINESS", status="CONFIRMED",
         headline="Black Friday spend hits record $13.1bn",
         dek="Online spend up 11.1% on year, beating Adobe's $12.9bn forecast.",
         src="REUTERS / ADOBE", scene=sc_blackfriday),
    dict(n=10, place="ENTEBBE", field="HEALTH", status="OFFICIAL",
         headline="Uganda starts first mRNA Ebola trial",
         dek="Phase I trial of an mRNA vaccine, with Moderna; 224 volunteers.",
         src="REUTERS", scene=sc_entebbe),
    dict(n=11, place="FALKLANDS", field="LAW", status="OFFICIAL",
         headline="Tribunal rejects Argentina bid to halt oil",
         dek="ITLOS rules 18–3 it cannot decide sovereignty; Sea Lion goes ahead.",
         src="UN NEWS / REUTERS", scene=sc_falklands),
    dict(n=12, place="NEW YORK", field="CULTURE", status="CONFIRMED",
         headline="Macy's 100th parade marches two days late",
         dek="100 balloons, two days late after a storm grounded them.",
         src="AP", scene=sc_macys),
    dict(n=13, place="PERU", field="DISASTER", status="REPORTED",
         headline="Military helicopter crash kills eight",
         dek="Mi-17 crash kills eight; the pilot is the sole survivor.",
         src="BBC / AFP", scene=sc_peru),
]

BRIEFS = [
    (14, "PARIS", "S&P cuts France's outlook to negative", "France 24"),
    (15, "PARIS", "France in recession; Q3 GDP -0.2%", "France 24"),
    (16, "TIRANA", "Student protests turn violent; water cannon", "Reuters"),
    (17, "IBIZA", "Spain races to contain oil spill", "France 24"),
    (18, "BRUSSELS", "EU defence chief warns on budget cuts", "France 24"),
    (19, "DÜSSELDORF", "Kabayel stops Hysa in two; keeps belt", "Reuters"),
    (20, "CANARY IS.", "Fourteen dead on migrant boat", "Reuters"),
    (21, "GAZA CITY", "Funerals for two MSF guards killed", "MSF / Reuters"),
    (22, "BAGHDAD", "Iran urges Iraq to reject US interference", "Reuters"),
    (23, "BEIRUT", "Eight nations urge Palestinian vote in 2027", "Reuters"),
    (24, "ANKARA", "IMF warns Türkiye faces tough year", "IMF"),
    (25, "BRASILIA", "Lula picks banker to head central bank", "La Nación"),
    (26, "CARACAS", "Venezuela to repeal opposition ban law", "Al Jazeera"),
    (27, "MEXICO CITY", "Albanese lands after Costa Rica bar", "Reuters"),
    (28, "TOKYO", "Births rise for first time in 11 years", "Japan Times"),
    (29, "SHANGHAI", "Composite +3.73%, Hang Seng +2.1%", "CNBC"),
    (30, "SEOUL", "S. Korea breaks ground on AI data centre", "Yonhap"),
    (31, "WASHINGTON", "Iran used Starlink in US attacks: WaPo", "Reuters"),
    (32, "MANSFIELD", "USWNT seal World Cup spot, 8-0 win", "AP"),
    (33, "SAN FRANCISCO", "OpenAI countersues Apple", "Reuters"),
    (34, "BANGKOK", "Thailand to ban Myanmar mine chemicals", "Reuters"),
    (35, "BOLOGNA", "Spain reach Davis Cup final; Alcaraz wins", "BBC"),
    (36, "SPACE", "Telescope images black hole's jet", "Phys.org"),
]

REGIONS = [("EUROPE", 9, (30, 70, 130)), ("N. AMERICA", 6, (150, 40, 40)),
           ("MIDDLE EAST", 6, (120, 90, 20)), ("E. ASIA", 4, (160, 30, 60)),
           ("LATIN AM.", 3, (30, 120, 70)), ("S. ASIA", 1, (90, 60, 140)),
           ("SE ASIA", 2, (30, 130, 130)), ("AFRICA", 1, (180, 120, 20)),
           ("OCEANIA", 1, (90, 90, 160)), ("S. ATLANTIC", 1, (40, 90, 130)),
           ("RUSSIA–UKR.", 1, (120, 60, 60)), ("SPACE", 1, (70, 70, 70))]

NUMBERS = [("1,246", "drones Russia says it downed"),
           ("$13.1bn", "record Black Friday online spend"),
           ("110", "hurt in the Kunar school blast"),
           ("~1,000", "rescued off Crete in one day"),
           ("100", "balloons in the 100th parade"),
           ("53.7%", "Chiang's share in Taipei")]

TIMELINE = ("SATURDAY IN UTC   04:27 Houthi missile downed  •  05:30 "
            "Kunar blast  •  07:00 Victoria polls close  •  08:00 Taiwan "
            "polls close  •  13:30 Macy's steps off  •  15:48 Black Friday "
            "$13.1bn")

DATECHECK = ("NOT ON THIS PAGE — Friday's news, left out on purpose: "
             "Germany's €556bn budget (Fri 27) · Kenya cult verdict "
             "(Fri 27) · ICJ Rohingya ruling (21 Nov) · $6.3bn crypto "
             "theft (29 Oct) · Spain votes (Sun 29) · COP31 collapse "
             "(Sun 22).  CORRECTION: the Myanmar strike hit a school and "
             "monastery, not a wedding; the Kunar toll was updated 7 → 10.")


# ---------------------------------------------------------------- build
def draw_seat_bar(d, x, y, w, seats):
    kmt, ind, dpp = seats
    total = kmt + ind + dpp
    assert total == 22, "seat bar must total 22"
    cw = w / total
    cx = x
    for i in range(total):
        col = (30, 70, 160) if i < kmt else (
            (150, 150, 150) if i < kmt + ind else (30, 130, 70))
        d.rectangle([cx, y, cx + cw - 1, y + 12], fill=col)
        cx += cw
    f = sans_b(9)
    d.text((x, y + 14), "KMT 11  ·  Indep. 1  ·  DPP 10 (5 in 2022)  ·  of 22",
           font=f, fill=INK)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # --- count assertions (a counted story must be provably drawn)
    assert len(LEADS) == 3 and len(MIDS) == 10, "13 pictured stories"
    assert [s["n"] for s in LEADS + MIDS] == list(range(1, 14)), "1..13"
    assert len(BRIEFS) == 23, "23 briefs"
    assert [b[0] for b in BRIEFS] == list(range(14, 37)), "briefs 14..36"
    assert len(LEADS) + len(MIDS) + len(BRIEFS) == 36, "36 stories"
    assert sum(c for _, c, _ in REGIONS) == 36, "regions sum to 36"
    assert len(REGIONS) == 12, "12 regions"
    assert len(PINS) == 13, "13 map pins"
    for a in PINS:
        for b in PINS:
            if a < b:
                dx = PINS[a][0] - PINS[b][0]
                dy = PINS[a][1] - PINS[b][1]
                assert dx * dx + dy * dy >= 14 * 14, \
                    "pins %d and %d overlap" % (a, b)
    assert len(NUMBERS) == 6, "6 numbers"

    y = 0
    # --- top strip
    d.rectangle([0, y, W, y + 16], fill=NAVY)
    f = sans_b(10)
    top = ("THE WORLD IN ONE DAY  •  36 DATED STORIES  •  12 REGIONS  •  "
           "23 FIELDS  •  13 DRAWN SCENES  •  ALL FROM SATURDAY "
           "28 NOVEMBER 2026")
    d.text(((W - text_w(d, top, f)) / 2, y + 3), top, font=f,
           fill=(255, 255, 255))
    y += 16
    # --- scarlet masthead: brand + BIG gold date (criterion 1)
    d.rectangle([0, y, W, y + 50], fill=SCARLET)
    d.rectangle([0, y, W, y + 2], fill=GOLD)
    d.rectangle([0, y + 48, W, y + 50], fill=GOLD)
    f = serif_b(34)
    brand = "THE SCARLET MERIDIAN"
    d.text(((W - text_w(d, brand, f)) / 2, y + 2), brand, font=f,
           fill=(255, 255, 255))
    f = sans_b(17)
    date = "SATURDAY, 28 NOVEMBER 2026"
    d.text(((W - text_w(d, date, f)) / 2, y + 31), date, font=f, fill=GOLD_L)
    y += 50
    # --- deck
    f = serif_i(14)
    deck = ("Taiwan and Victoria vote, a blast beside an Afghan school "
            "kills ten, Russia claims 1,246 drones downed")
    d.text(((W - text_w(d, deck, f)) / 2, y + 1), deck, font=f, fill=RED)
    y += 16
    # --- region chips
    f = sans_b(10)
    chips = []
    for name, count, col in REGIONS:
        t = "%s %d" % (name, count)
        chips.append((t, text_w(d, t, f) + 12, col))
    total_w = sum(w for _, w, _ in chips) + 6 * (len(chips) - 1)
    cx = (W - total_w) / 2
    for t, w, col in chips:
        d.rounded_rectangle([cx, y + 1, cx + w, y + 16], radius=7, fill=col)
        d.text((cx + 6, y + 3), t, font=f, fill=(255, 255, 255))
        cx += w + 6
    y += 16
    # --- UTC timeline bar
    d.rectangle([0, y, W, y + 15], fill=NAVY)
    f = sans(10)
    d.text(((W - text_w(d, TIMELINE, f)) / 2, y + 2), TIMELINE, font=f,
           fill=(255, 255, 255))
    y += 15
    # --- leads
    lead_w = 324
    lead_xs = [MX, MX + lead_w + 12, MX + 2 * (lead_w + 12)]
    scene_h, text_h = 136, 118
    for lead, lx in zip(LEADS, lead_xs):
        ly = y
        lead["scene"](d, lx, ly, lead_w, scene_h)
        scene_frame(d, (lx, ly, lx + lead_w, ly + scene_h))
        num_badge(d, lx + 6, ly + 6, lead["n"])
        status_chip(d, lx + lead_w - 6, ly + 6, lead["status"],
                    STATUS[lead["status"]])
        ty = ly + scene_h + 6
        # kicker + status word
        f = sans_b(11)
        kick = "%s — %s" % (lead["place"], lead["field"])
        d.text((lx, ty), kick, font=f, fill=RED)
        ty += 15
        # headline, max 2 lines
        f = serif_b(17)
        lines = fit_lines(d, lead["headline"], f, lead_w, 2, "lead headline")
        ty = draw_lines(d, lx, ty, lines, f, INK, 19)
        # dek, max 2 lines
        f = sans(11)
        lines = fit_lines(d, lead["dek"], f, lead_w, 2, "lead dek")
        ty = draw_lines(d, lx, ty, lines, f, (50, 50, 50), 12)
        # WHY IT MATTERS, 1 line
        f = sans_o(10)
        lines = fit_lines(d, lead["why"], f, lead_w, 1, "lead why")
        ty = draw_lines(d, lx, ty, lines, f, RED, 11)
        # seat bar (Taipei only) -- included in the overflow check
        if lead["seats"]:
            draw_seat_bar(d, lx, ty + 2, lead_w, lead["seats"])
            ty += 24
        if ty > ly + scene_h + text_h:
            raise Overflow("lead %d text overflows its block" % lead["n"])
    y += scene_h + text_h + 2
    # --- numbers strip
    d.rectangle([0, y, W, y + 50], fill=NAVY)
    d.rectangle([0, y, W, y + 2], fill=GOLD)
    d.rectangle([0, y + 48, W, y + 50], fill=GOLD)
    f = sans_b(11)
    d.text((MX, y + 8), "THE DAY", font=f, fill=GOLD_L)
    d.text((MX, y + 21), "IN NUMBERS", font=f, fill=GOLD_L)
    seg_w = (W - 130) / 6
    for i, (val, cap) in enumerate(NUMBERS):
        sx = 130 + i * seg_w
        if i:
            d.line([(sx - 6, y + 5), (sx - 6, y + 45)], fill=GOLD, width=1)
        f = serif_b(19)
        d.text((sx, y + 4), val, font=f, fill=(255, 255, 255))
        f = sans(9)
        lines = fit_lines(d, cap, f, seg_w - 12, 2, "number caption")
        draw_lines(d, sx, y + 25, lines, f, GOLD_L, 10)
    y += 50
    # --- mids, 2 rows x 5 cols
    mid_w = 190
    mid_xs = [MX + i * (mid_w + 11) for i in range(5)]
    mscene_h, mtext_h = 94, 84
    for row in range(2):
        for col in range(5):
            mid = MIDS[row * 5 + col]
            mx = mid_xs[col]
            my = y + row * (mscene_h + mtext_h + 6)
            mid["scene"](d, mx, my, mid_w, mscene_h)
            scene_frame(d, (mx, my, mx + mid_w, my + mscene_h))
            num_badge(d, mx + 5, my + 5, mid["n"])
            status_chip(d, mx + mid_w - 5, my + 5, mid["status"],
                        STATUS[mid["status"]])
            ty = my + mscene_h + 5
            f = sans_b(10)
            kick = "%s — %s" % (mid["place"], mid["field"])
            d.text((mx, ty), kick, font=f, fill=RED)
            ty += 13
            f = serif_b(14)
            lines = fit_lines(d, mid["headline"], f, mid_w, 2,
                              "mid headline %d" % mid["n"])
            ty = draw_lines(d, mx, ty, lines, f, INK, 16)
            f = sans(10)
            lines = fit_lines(d, mid["dek"], f, mid_w, 2,
                              "mid dek %d" % mid["n"])
            ty = draw_lines(d, mx, ty, lines, f, (50, 50, 50), 12)
            f = sans(9)
            d.text((mx, ty + 1), mid["src"], font=f, fill=GREY)
            if ty + 9 > my + mscene_h + mtext_h:
                raise Overflow("mid %d text overflows" % mid["n"])
    y += 2 * (mscene_h + mtext_h) + 6
    # --- briefs (left) + map (right)
    row_y = y
    row_h = 188
    d.line([(0, row_y), (W, row_y)], fill=(150, 150, 150), width=1)
    f = sans_b(12)
    d.text((MX, row_y + 4), "ALSO ON SATURDAY — 23 MORE DATED STORIES",
           font=f, fill=RED)
    # two brief columns, 12 + 11
    brief_w = 312
    bx0 = MX
    bx1 = MX + brief_w + 12
    f_b = sans_b(9)
    f_r = sans(9)
    for i, (num, place, text, src) in enumerate(BRIEFS):
        bx = bx0 if i < 12 else bx1
        by = row_y + 22 + (i if i < 12 else i - 12) * 13
        head = "%d %s — " % (num, place)
        full = head + text + "  (" + src + ")"
        if text_w(d, full, f_r) > brief_w:
            raise Overflow("brief %d too long for one line: %r"
                           % (num, full))
        d.text((bx, by), head, font=f_b, fill=INK)
        d.text((bx + text_w(d, head, f_b), by), text + "  (" + src + ")",
               font=f_r, fill=(50, 50, 50))
    # map
    map_x = 650
    map_w = 360
    f = sans_b(11)
    d.text((map_x, row_y + 4), "WHERE IT HAPPENED — pins = picture numbers",
           font=f, fill=RED)
    draw_map(d, map_x, row_y + 20, map_w, 150)
    f = sans(8)
    leg1 = "  ".join(PIN_NAMES[:7])
    leg2 = "  ".join(PIN_NAMES[7:])
    d.text((map_x, row_y + 172), leg1, font=f, fill=(50, 50, 50))
    d.text((map_x, row_y + 181), leg2, font=f, fill=(50, 50, 50))
    y = row_y + row_h
    # --- DATE CHECK band
    d.rounded_rectangle([MX, y + 2, W - MX, y + 28], radius=3,
                        outline=RED, width=2)
    d.rectangle([MX, y + 2, MX + 92, y + 28], fill=RED)
    f = sans_b(11)
    d.text((MX + 10, y + 10), "DATE CHECK", font=f, fill=(255, 255, 255))
    f = sans(10)
    lines = fit_lines(d, DATECHECK, f, W - MX - 92 - 16, 2, "date check")
    draw_lines(d, MX + 100, y + 4, lines, f, INK, 12)
    y += 30
    # --- footer: HOW SURE legend + sources
    f = sans_b(9)
    fx = MX
    d.text((fx, y + 2), "HOW SURE:", font=f, fill=INK)
    fx += text_w(d, "HOW SURE:  ", f)
    for label, col, note in [("CONFIRMED", GREEN, "two or more wires"),
                             ("REPORTED", AMBER, "one named outlet"),
                             ("CLAIM", RED, "one side's word"),
                             ("OFFICIAL", BLUE, "an authority's word")]:
        wch = text_w(d, label, f) + 10
        d.rounded_rectangle([fx, y + 1, fx + wch, y + 14], radius=3, fill=col)
        d.text((fx + 5, y + 3), label, font=f, fill=(255, 255, 255))
        fx += wch + 4
        f2 = sans(9)
        d.text((fx, y + 3), note, font=f2, fill=GREY)
        fx += text_w(d, note, f2) + 12
    f = sans(9)
    d.text((W - MX - text_w(d, "Drawn illustrations, not photographs.", f),
            y + 3), "Drawn illustrations, not photographs.", font=f,
           fill=GREY)
    y += 14
    f = sans(8)
    srcs = ("SOURCES: AP · REUTERS · BBC · ABC · AFP · AL JAZEERA · MSF · "
            "UN NEWS · ADOBE · FRANCE 24 · TIMES OF ISRAEL · HAARETZ · "
            "SPORTSTAR · PHYS.ORG  —  THE SCARLET MERIDIAN · Saturday "
            "28 November 2026")
    d.text(((W - text_w(d, srcs, f)) / 2, y + 1), srcs, font=f, fill=GREY)
    y += 8
    if y > H:
        raise Overflow("page overflows by %dpx (y=%d)" % (y - H, y))
    print("page height used: %d / %d (bottom margin %d)" % (y, H, H - y))
    out = os.path.join(HERE, "entry.png")
    img.save(out, optimize=True)
    print("wrote %s" % out)
    return out


if __name__ == "__main__":
    path = build()
    data = open(path, "rb").read()
    print("bytes: %d  md5: %s" % (len(data), hashlib.md5(data).hexdigest()))
    assert len(data) <= 1048576, "entry.png over 1 MiB"
