"""Render the Saturday 28 November 2026 broadsheet front page (v12).

One deterministic 1024x1024 PNG. Only the standard library and Pillow.
Every scene is drawn with code; no photographs, no network, no fonts
outside the system DejaVu / Liberation sets.
"""

import os
from PIL import Image, ImageDraw, ImageFont

W = 1024
H = 1024
MARGIN = 8
CW = W - 2 * MARGIN  # 1008

PAPER = (247, 242, 231)
INK = (17, 17, 17)
NAVY = (20, 38, 77)
NAVY_LT = (38, 64, 110)
RED = (179, 32, 44)
GREEN = (29, 122, 79)
GOLD = (201, 162, 39)
GRAY = (102, 102, 102)
LINE = (60, 60, 60)
SKY = (178, 214, 235)
SKY_PALE = (205, 228, 240)
GRASS = (126, 178, 110)
GRASS_DK = (96, 148, 88)
SAND = (232, 214, 170)
SEA = (140, 190, 215)

FONT_DIRS = [
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/truetype/liberation",
]


def _load(names, size):
    for name in names:
        for d in FONT_DIRS:
            path = os.path.join(d, name)
            if os.path.exists(path):
                return ImageFont.truetype(path, size)
    return ImageFont.load_default(size)


def serif_b(size):
    return _load(["DejaVuSerif-Bold.ttf", "LiberationSerif-Bold.ttf"], size)


def serif(size):
    return _load(["DejaVuSerif.ttf", "LiberationSerif-Regular.ttf"], size)


def serif_i(size):
    return _load(
        ["DejaVuSerif-Italic.ttf", "LiberationSerif-Italic.ttf",
         "DejaVuSerif.ttf"],
        size,
    )


def sans_b(size):
    return _load(["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"], size)


def sans(size):
    return _load(["DejaVuSans.ttf", "LiberationSans-Regular.ttf"], size)


def text_w(draw, text, font):
    return draw.textlength(text, font=font)


def wrap(draw, text, font, width):
    """Greedy word wrap; returns a list of lines that fit `width`."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if text_w(draw, trial, font) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, font, width, fill=INK, spacing=2,
                 max_lines=None):
    lines = wrap(draw, text, font, width)
    if max_lines:
        lines = lines[:max_lines]
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += font.size + spacing
    return y


def chip(draw, x, y, text, fill, font=None, fg=(255, 255, 255), pad=4):
    """Small filled label; returns its right edge."""
    font = font or sans_b(9)
    w = int(text_w(draw, text, font)) + 2 * pad
    h = font.size + 2 * pad - 1
    draw.rounded_rectangle([x, y, x + w, y + h], radius=2, fill=fill)
    draw.text((x + pad, y + pad - 1), text, font=font, fill=fg)
    return x + w


def badge_num(draw, cx, cy, n, r=11):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
                 outline=(255, 255, 255), width=2)
    font = sans_b(12)
    label = str(n)
    tw = text_w(draw, label, font)
    draw.text((cx - tw / 2, cy - 8), label, font=font, fill=(255, 255, 255))


def sun(draw, x, y, r=9, color=(245, 196, 66)):
    draw.ellipse([x - r, y - r, x + r, y + r], fill=color,
                 outline=(230, 170, 40), width=1)


def birds(draw, x, y, n=3, color=INK):
    for i in range(n):
        bx, by = x + i * 16, y + (i % 2) * 5
        draw.arc([bx, by, bx + 8, by + 6], 200, 340, fill=color, width=1)
        draw.arc([bx + 8, by, bx + 16, by + 6], 200, 340, fill=color,
                 width=1)


def mountains(draw, x, y, w, h, color=GRASS_DK, peaks=3):
    pts = [(x, y + h)]
    step = w / peaks
    for i in range(peaks):
        px = x + step * i + step / 2
        py = y + h - (h * (0.7 if i % 2 == 0 else 1.0))
        pts.append((px, py))
        pts.append((x + step * (i + 1), y + h))
    draw.polygon(pts, fill=color)


def buildings(draw, x, y, w, h, color=(90, 110, 140), windows=(255, 220, 130)):
    """A row of simple towers on a baseline y+h."""
    import random
    rnd = random.Random(7)
    bx = x
    while bx < x + w - 8:
        bw = rnd.randint(12, 22)
        bh = int(h * rnd.uniform(0.45, 1.0))
        draw.rectangle([bx, y + h - bh, bx + bw, y + h], fill=color,
                       outline=(60, 75, 100), width=1)
        for wy in range(y + h - bh + 4, y + h - 3, 7):
            for wx in range(bx + 3, bx + bw - 2, 6):
                if rnd.random() < 0.5:
                    draw.rectangle([wx, wy, wx + 2, wy + 3], fill=windows)
        bx += bw + 3


# ---------------------------------------------------------------- scenes

def scene_taipei(d, x, y, w, h):
    """Taipei 101 against green mountains, birds, ballot box."""
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    sun(d, x + w - 24, y + 16, 10)
    birds(d, x + 14, y + 12, 3)
    mountains(d, x, y + h * 0.42, w, h * 0.38, color=(150, 190, 140))
    mountains(d, x, y + h * 0.58, w, h * 0.30, color=GRASS_DK)
    # Taipei 101: stacked tapering tiers, teal-blue with lit windows
    cx = x + w * 0.52
    base_y = y + h - 14
    top_w, bot_w = 12, 44
    tiers = 7
    tier_h = (h * 0.62) / tiers
    for i in range(tiers):
        t = i / tiers
        tw = bot_w + (top_w - bot_w) * t
        ty0 = base_y - (i + 1) * tier_h
        ty1 = base_y - i * tier_h
        d.polygon([(cx - tw / 2, ty1), (cx + tw / 2, ty1),
                   (cx + (tw * 0.82) / 2, ty0),
                   (cx - (tw * 0.82) / 2, ty0)],
                  fill=(46, 110, 130), outline=(30, 80, 100))
        d.line([cx - tw / 2 + 3, (ty0 + ty1) / 2,
                cx + tw / 2 - 3, (ty0 + ty1) / 2],
               fill=(255, 220, 130), width=1)
    d.rectangle([cx - 4, base_y - h * 0.62 - 12, cx + 4,
                 base_y - h * 0.62], fill=(46, 110, 130))
    # flanking city blocks
    buildings(d, x + 6, base_y - 34, int(w * 0.22), 34,
              color=(110, 130, 155))
    buildings(d, x + w - int(w * 0.30) - 6, base_y - 30, int(w * 0.30), 30,
              color=(100, 122, 148))
    d.rectangle([x, base_y, x + w, y + h], fill=(96, 148, 88))
    # ballot box on the green foreground, clear of the tower blocks
    bx, by = x + 82, y + h - 30
    d.rectangle([bx, by, bx + 30, by + 22], fill=(255, 255, 255),
                outline=INK, width=1)
    d.rectangle([bx + 4, by - 5, bx + 26, by + 2], fill=RED)
    f = sans_b(9)
    d.text((bx + 6, by + 6), "VOTE", font=f, fill=RED)
    d.text((bx + 22, by + 6), "✓", font=f, fill=GREEN)


def scene_kunar(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY_PALE)
    sun(d, x + w - 22, y + 14, 9)
    mountains(d, x, y + h * 0.45, w, h * 0.35, color=(196, 170, 130))
    d.rectangle([x, y + int(h * 0.78), x + w, y + h], fill=(168, 142, 104))
    # school: white walls, red roof
    sx, sy, sw, sh = x + 12, y + int(h * 0.50), 104, 38
    d.polygon([(sx - 4, sy), (sx + sw + 4, sy), (sx + sw - 8, sy - 12),
               (sx + 8, sy - 12)], fill=RED)
    d.rectangle([sx, sy, sx + sw, sy + sh], fill=(255, 255, 255),
                outline=INK, width=1)
    d.rectangle([sx + 42, sy + 18, sx + 60, sy + sh], fill=(70, 90, 120))
    for wx in range(sx + 6, sx + sw - 8, 14):
        d.rectangle([wx, sy + 6, wx + 8, sy + 12], fill=SKY)
    # blast burst at right
    bx, by = x + w - 30, y + int(h * 0.38)
    for r, col in [(18, (245, 160, 40)), (12, (250, 200, 60)),
                   (7, (255, 240, 160))]:
        d.ellipse([bx - r, by - r, bx + r, by + r], fill=col)
    # ambulance van
    vx, vy = x + w - 62, y + h - 20
    d.rectangle([vx, vy, vx + 40, vy + 12], fill=(255, 255, 255),
                outline=INK, width=1)
    d.rectangle([vx + 26, vy - 6, vx + 40, vy + 12], fill=(255, 255, 255),
                outline=INK, width=1)
    d.ellipse([vx + 6, vy + 10, vx + 12, vy + 16], fill=INK)
    d.ellipse([vx + 28, vy + 10, vx + 34, vy + 16], fill=INK)
    d.text((vx + 28, vy - 4), "+", font=sans_b(9), fill=RED)


def scene_kyiv(d, x, y, w, h):
    """Bright daytime skyline: towers, drone dots, interception bursts."""
    d.rectangle([x, y, x + w, y + h], fill=(186, 220, 240))
    sun(d, x + 20, y + 13, 9)
    d.ellipse([x + w - 58, y + 8, x + w - 30, y + 18], fill=(255, 255, 255))
    d.ellipse([x + w - 84, y + 16, x + w - 56, y + 26], fill=(255, 255, 255))
    buildings(d, x + 4, y + int(h * 0.42), w - 8, int(h * 0.42),
              color=(96, 116, 146))
    d.rectangle([x, y + int(h * 0.84), x + w, y + h], fill=GRASS)
    # drones: small dark crosses with burst stars where intercepted
    for dx, dy in [(x + 30, y + 16), (x + 70, y + 10), (x + 110, y + 20),
                   (x + 150, y + 12), (x + 190, y + 18)]:
        d.line([dx - 4, dy, dx + 4, dy], fill=INK, width=2)
        d.line([dx, dy - 3, dx, dy + 3], fill=INK, width=2)
    for bx, by in [(x + 52, y + 26), (x + 132, y + 28), (x + 172, y + 24)]:
        for r, col in [(9, (245, 160, 40)), (5, (250, 210, 80))]:
            d.ellipse([bx - r, by - r, bx + r, by + r], fill=col)


def scene_melbourne(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    sun(d, x + w - 22, y + 14, 9)
    buildings(d, x + 6, y + int(h * 0.45), w - 12, int(h * 0.38),
              color=(120, 135, 160))
    d.rectangle([x, y + int(h * 0.83), x + w, y + h], fill=GRASS)
    # ballot box on the lawn
    bx, by = x + 16, y + h - 26
    d.rectangle([bx, by, bx + 28, by + 18], fill=(255, 255, 255),
                outline=INK, width=1)
    d.rectangle([bx + 4, by - 4, bx + 24, by + 2], fill=GREEN)
    d.text((bx + 5, by + 4), "VOTE", font=sans_b(8), fill=GREEN)
    d.text((bx + 21, by + 4), "✓", font=sans_b(8), fill=GREEN)
    # red ribbon across a small stage at right
    d.rectangle([x + w - 70, y + h - 22, x + w - 8, y + h - 10],
                fill=RED)
    d.text((x + w - 66, y + h - 20), "LABOR OUT", font=sans_b(7),
           fill=(255, 255, 255))


def scene_crete(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY_PALE)
    sun(d, x + 22, y + 13, 9)
    # cliffs left, sea below
    d.polygon([(x, y + int(h * 0.35)), (x + 52, y + int(h * 0.30)),
               (x + 58, y + int(h * 0.62)), (x, y + int(h * 0.62))],
              fill=(188, 164, 130))
    d.rectangle([x, y + int(h * 0.60), x + w, y + h], fill=SEA)
    for wy in (int(h * 0.68), int(h * 0.80), int(h * 0.92)):
        for wx in range(x + 8, x + w - 10, 26):
            d.arc([wx, y + wy, wx + 18, y + wy + 7], 180, 360,
                  fill=(255, 255, 255), width=2)
    # coast-guard boat
    bx, by = x + 78, y + int(h * 0.52)
    d.polygon([(bx, by), (bx + 74, by), (bx + 64, by + 14),
               (bx + 8, by + 14)], fill=(255, 255, 255), outline=INK)
    d.rectangle([bx + 14, by - 12, bx + 40, by], fill=(255, 255, 255),
                outline=INK, width=1)
    d.rectangle([bx, by + 4, bx + 74, by + 8], fill=(230, 90, 40))
    d.line([bx + 26, by - 24, bx + 26, by - 12], fill=INK, width=2)
    d.polygon([(bx + 26, by - 24), (bx + 38, by - 20), (bx + 26, by - 16)],
              fill=RED)
    # small rescue dinghy
    d.ellipse([x + w - 46, y + int(h * 0.74), x + w - 16, y + int(h * 0.82)],
              fill=(240, 120, 40), outline=INK)


def scene_magway(d, x, y, w, h):
    """School and monastery compound in green hills, bright daylight."""
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    sun(d, x + w - 22, y + 14, 9)
    birds(d, x + 12, y + 10, 2)
    mountains(d, x, y + h * 0.40, w, h * 0.34, color=(150, 190, 140))
    d.rectangle([x, y + int(h * 0.72), x + w, y + h], fill=GRASS)
    # monastery: golden pagoda spire
    px, py = x + w - 52, y + int(h * 0.62)
    d.polygon([(px - 16, py), (px + 16, py), (px, py - 26)], fill=GOLD,
              outline=(160, 120, 20))
    d.rectangle([px - 12, py, px + 12, py + 12], fill=(250, 230, 170),
                outline=(160, 120, 20))
    d.rectangle([px - 2, py - 34, px + 2, py - 26], fill=GOLD)
    # school: white walls, red roof, flag
    sx, sy, sw, sh = x + 14, y + int(h * 0.58), 78, 28
    d.polygon([(sx - 4, sy), (sx + sw + 4, sy), (sx + sw - 8, sy - 11),
               (sx + 8, sy - 11)], fill=RED)
    d.rectangle([sx, sy, sx + sw, sy + sh], fill=(255, 255, 255),
                outline=INK, width=1)
    d.rectangle([sx + 30, sy + 13, sx + 44, sy + sh], fill=(70, 90, 120))
    for wx in range(sx + 6, sx + sw - 8, 13):
        d.rectangle([wx, sy + 5, wx + 7, sy + 10], fill=SKY)
    # trees
    for tx in (x + 108, x + 126):
        d.rectangle([tx, y + int(h * 0.66), tx + 3, y + int(h * 0.74)],
                    fill=(120, 80, 40))
        d.ellipse([tx - 6, y + int(h * 0.56), tx + 9, y + int(h * 0.68)],
                  fill=(60, 130, 70))


def scene_jerusalem(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 226, 170))
    sun(d, x + w - 22, y + 14, 9)
    # stone wall
    wy = y + int(h * 0.55)
    d.rectangle([x, wy, x + w, y + h], fill=(214, 186, 140))
    for row in range(3):
        for cx in range(x + 4, x + w - 8, 24):
            d.rectangle([cx, wy + 4 + row * 10, cx + 20, wy + 12 + row * 10],
                        outline=(170, 140, 95), width=1)
    # golden dome
    dx = x + w // 2
    d.rectangle([dx - 26, wy - 6, dx + 26, wy + 2], fill=(90, 130, 180))
    d.pieslice([dx - 24, wy - 30, dx + 24, wy + 18], 180, 360, fill=GOLD,
               outline=(160, 120, 20))
    d.rectangle([dx - 2, wy - 38, dx + 2, wy - 28], fill=GOLD)
    # two flags
    for fx, col in [(x + 16, (40, 90, 180)), (x + w - 30, (255, 255, 255))]:
        d.line([fx, y + 12, fx, y + 30], fill=INK, width=2)
        d.rectangle([fx, y + 12, fx + 18, y + 22], fill=col, outline=INK)


def scene_riyadh(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(252, 226, 178))
    sun(d, x + 20, y + 13, 9)
    # missile arc with interception burst
    d.arc([x + 30, y - 6, x + w - 20, y + 52], 200, 340, fill=INK, width=2)
    bx, by = x + w - 46, y + 18
    for r, col in [(10, (245, 160, 40)), (6, (250, 210, 80))]:
        d.ellipse([bx - r, by - r, bx + r, by + r], fill=col)
    # towers: Kingdom Centre style with arch opening
    d.rectangle([x, y + int(h * 0.72), x + w, y + h], fill=SAND)
    tx = x + 26
    d.rectangle([tx, y + int(h * 0.34), tx + 34, y + int(h * 0.72)],
                fill=(170, 180, 195), outline=(90, 100, 115))
    d.polygon([(tx + 6, y + int(h * 0.34)), (tx + 28, y + int(h * 0.34)),
               (tx + 17, y + int(h * 0.34) + 12)], fill=(252, 226, 178))
    buildings(d, x + 76, y + int(h * 0.52), w - 84, int(h * 0.20),
              color=(150, 160, 175))


def scene_blackfriday(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(245, 235, 220))
    # shop awning
    for i, col in enumerate([(179, 32, 44), (255, 255, 255)] * 5):
        d.rectangle([x + i * 24, y, x + (i + 1) * 24, y + 14], fill=col)
    d.rectangle([x, y + 14, x + w, y + 18], fill=RED)
    sun(d, x + w - 20, y + 30, 8)
    # three shopping bags with % tags
    bags = [(x + 22, (179, 32, 44)), (x + 92, (29, 122, 79)),
            (x + 162, (230, 140, 40))]
    for bx, col in bags:
        d.polygon([(bx, y + 30), (bx + 46, y + 30), (bx + 42, y + h - 8),
                   (bx + 4, y + h - 8)], fill=col, outline=INK)
        d.arc([bx + 12, y + 20, bx + 34, y + 36], 180, 360, fill=INK,
              width=2)
        d.rectangle([bx + 26, y + 40, bx + 52, y + 54], fill=(255, 255, 255),
                    outline=INK)
        d.text((bx + 30, y + 42), "%", font=sans_b(10), fill=RED)
    d.text((x + 8, y + h - 12), "SALE -30%", font=sans_b(8), fill=RED)


def scene_entebbe(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY_PALE)
    sun(d, x + 22, y + 13, 9)
    d.rectangle([x, y + int(h * 0.78), x + w, y + h], fill=GRASS)
    # lab building with green cross
    lx, ly, lw, lh = x + 30, y + int(h * 0.34), 120, 40
    d.rectangle([lx, ly, lx + lw, ly + lh], fill=(255, 255, 255),
                outline=INK, width=1)
    d.rectangle([lx, ly, lx + lw, ly + 10], fill=(40, 110, 160))
    for wx in range(lx + 8, lx + lw - 10, 18):
        d.rectangle([wx, ly + 16, wx + 10, ly + 26], fill=SKY)
    cx, cy = lx + lw // 2, ly + 32
    d.rectangle([cx - 3, cy - 9, cx + 3, cy + 9], fill=GREEN)
    d.rectangle([cx - 9, cy - 3, cx + 9, cy + 3], fill=GREEN)
    # vial + syringe at right
    vx, vy = x + w - 42, y + int(h * 0.42)
    d.rectangle([vx, vy, vx + 14, vy + 26], fill=(200, 230, 250),
                outline=INK, width=1)
    d.rectangle([vx + 2, vy + 6, vx + 12, vy + 22], fill=(90, 160, 220))
    d.rectangle([vx + 4, vy - 6, vx + 10, vy], fill=INK)
    d.text((x + 6, y + h - 12), "UVRI LAB", font=sans_b(8), fill=INK)


def scene_falklands(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY_PALE)
    sun(d, x + w - 22, y + 14, 9)
    d.rectangle([x, y + int(h * 0.58), x + w, y + h], fill=SEA)
    for wy in (int(h * 0.66), int(h * 0.82)):
        for wx in range(x + 8, x + w - 10, 26):
            d.arc([wx, y + wy, wx + 18, y + wy + 7], 180, 360,
                  fill=(255, 255, 255), width=2)
    # oil platform
    px, py = x + 66, y + int(h * 0.52)
    d.polygon([(px, py), (px + 88, py), (px + 78, py - 26),
               (px + 10, py - 26)], fill=(120, 120, 125), outline=INK)
    d.rectangle([px + 16, py - 44, px + 72, py - 26], fill=(200, 200, 205),
                outline=INK, width=1)
    d.line([px + 44, py - 44, px + 44, py - 56], fill=INK, width=2)
    d.polygon([(px + 44, py - 56), (px + 56, py - 52), (px + 44, py - 48)],
              fill=RED)
    d.text((x + 6, y + h - 12), "SEA LION", font=sans_b(8), fill=INK)


def scene_macys(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    sun(d, x + 20, y + 13, 9)
    buildings(d, x + 6, y + int(h * 0.48), w - 12, int(h * 0.34),
              color=(130, 140, 165))
    d.rectangle([x, y + int(h * 0.82), x + w, y + h], fill=(120, 120, 125))
    # balloons on strings
    for bx, col in [(x + 40, (179, 32, 44)), (x + 96, (40, 110, 180)),
                    (x + 152, (230, 140, 40)), (x + 200, (29, 122, 79))]:
        d.ellipse([bx - 13, y + 12, bx + 13, y + 34], fill=col,
                  outline=INK, width=1)
        d.line([bx, y + 34, bx + 6, y + int(h * 0.66)], fill=INK, width=1)
        d.polygon([(bx - 4, y + 34), (bx + 4, y + 34), (bx, y + 40)],
                  fill=col)
    # confetti
    import random
    rnd = random.Random(11)
    for _ in range(18):
        cx = x + rnd.randint(6, w - 6)
        cy = y + rnd.randint(40, h - 14)
        d.rectangle([cx, cy, cx + 3, cy + 2],
                    fill=rnd.choice([(179, 32, 44), (40, 110, 180),
                                     (230, 140, 40), (29, 122, 79)]))


def scene_peru(d, x, y, w, h):
    """Andes slopes and a rescue helicopter, bright daylight."""
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    sun(d, x + w - 22, y + 14, 9)
    birds(d, x + 12, y + 10, 2)
    mountains(d, x, y + h * 0.38, w, h * 0.40, color=(150, 170, 130))
    mountains(d, x, y + h * 0.55, w, h * 0.30, color=(110, 140, 95))
    d.rectangle([x, y + int(h * 0.82), x + w, y + h], fill=GRASS_DK)
    # helicopter: body, tail, rotor, skids
    hx, hy = x + w // 2 - 10, y + int(h * 0.30)
    d.ellipse([hx, hy, hx + 52, hy + 22], fill=(90, 100, 115),
              outline=INK, width=1)
    d.ellipse([hx + 34, hy + 5, hx + 48, hy + 15], fill=SKY,
              outline=INK, width=1)
    d.polygon([(hx, hy + 10), (hx - 34, hy + 4), (hx - 34, hy + 12),
               (hx, hy + 16)], fill=(90, 100, 115), outline=INK)
    d.line([hx - 34, hy - 2, hx - 34, hy + 16], fill=INK, width=2)
    d.line([hx + 2, hy - 4, hx + 52, hy - 4], fill=INK, width=3)
    d.line([hx + 10, hy + 22, hx + 16, hy + 28], fill=INK, width=2)
    d.line([hx + 38, hy + 22, hx + 44, hy + 28], fill=INK, width=2)


SCENES = {
    "taipei": scene_taipei, "kunar": scene_kunar, "kyiv": scene_kyiv,
    "melbourne": scene_melbourne, "crete": scene_crete,
    "magway": scene_magway, "jerusalem": scene_jerusalem,
    "riyadh": scene_riyadh, "blackfriday": scene_blackfriday,
    "entebbe": scene_entebbe, "falklands": scene_falklands,
    "macys": scene_macys, "peru": scene_peru,
}

BADGE_FILL = {
    "CONFIRMED": (29, 122, 79), "REPORTED": (176, 124, 30),
    "CLAIM": (179, 32, 44), "OFFICIAL": (40, 90, 160),
}

# ---------------------------------------------------------------- data

PICTURED = [
    dict(n=2, scene="kunar", badge="REPORTED",
         kicker="KUNAR — DISASTER · AP / CNN",
         head="Blast beside an Afghan school kills 10",
         body="A mining-explosives depot blew up beside a school in "
              "Asadabad. Officials blame negligence.",
         src="05:30 UTC · AP · CNN"),
    dict(n=3, scene="kyiv", badge="CLAIM",
         kicker="KYIV — WAR · REUTERS / AP",
         head="Russia says it downed 1,246 drones",
         body="Moscow claims a near-record night: 1,246 drones downed, "
              "460+ bound for the capital. Unverified.",
         src="≈05:00 UTC · Reuters · AP"),
    dict(n=4, scene="melbourne", badge="CONFIRMED",
         kicker="MELBOURNE — ELECTION · ABC / REUTERS",
         head="Labor loses Victoria after 12 years",
         body="Coalition wins in a landslide; Jess Wilson, 36, becomes "
              "first elected female premier.",
         src="07:00 UTC · ABC · Reuters"),
    dict(n=5, scene="crete", badge="CONFIRMED",
         kicker="CRETE — MIGRATION · REUTERS",
         head="About 1,000 migrants reach Crete in one day",
         body="Coast guard runs a dozen-plus rescues; at Gavdos, 41 "
              "saved, two bodies found ashore.",
         src="Sat · Reuters · AP"),
    dict(n=6, scene="magway", badge="REPORTED",
         kicker="MAGWAY — WAR · REUTERS / NUG",
         head="Airstrike on village school kills 30 or more",
         body="A jet struck a school and monastery in Sinbaungwe; the "
              "NUG reported it on Saturday.",
         src="Thu strike, Sat report · Reuters"),
    dict(n=7, scene="jerusalem", badge="CONFIRMED",
         kicker="JERUSALEM — POLITICS · TIMES OF ISRAEL",
         head="Netanyahu offers rival Eisenkot first turn as PM",
         body="A rotation deal is offered; no answer yet. Eisenkot holds "
              "the mandate to 6 December.",
         src="≈18:00 UTC · Times of Israel · Haaretz"),
    dict(n=8, scene="riyadh", badge="REPORTED",
         kicker="RIYADH — WAR · SPA / REUTERS",
         head="Saudi intercepts Houthi missile aimed at Riyadh",
         body="Air defences destroy a cruise missile aimed at the "
              "capital, and a ballistic missile aimed south.",
         src="04:27 UTC · SPA · Reuters"),
    dict(n=9, scene="blackfriday", badge="CONFIRMED",
         kicker="NEW YORK — BUSINESS · REUTERS / ADOBE",
         head="Black Friday online spend hits record $13.1bn",
         body="US online spending rises 11.1% on the year, beating "
              "Adobe's forecast; discounts near 30%.",
         src="15:48 UTC · Reuters · Adobe"),
    dict(n=10, scene="entebbe", badge="OFFICIAL",
         kicker="ENTEBBE — HEALTH · REUTERS",
         head="Uganda starts Africa's first mRNA Ebola trial",
         body="Phase I trial of an mRNA Ebola vaccine; screening of "
              "224 volunteers is under way.",
         src="Fri launch · Reuters"),
    dict(n=11, scene="falklands", badge="OFFICIAL",
         kicker="FALKLANDS — LAW · UN NEWS / REUTERS",
         head="Tribunal rejects Argentina bid to halt oil drilling",
         body="Sea court rules 18–3 it cannot decide sovereignty, so "
              "it refuses halt measures.",
         src="Sat · UN News · Reuters"),
    dict(n=12, scene="macys", badge="CONFIRMED",
         kicker="NEW YORK — CULTURE · AP",
         head="Macy's 100th parade marches two days late",
         body="The centennial parade steps off with 100 balloons after "
              "its first-ever weather postponement.",
         src="13:30 UTC · AP"),
    dict(n=13, scene="peru", badge="REPORTED",
         kicker="PERU — DISASTER · BBC / AFP",
         head="Military helicopter crash kills eight",
         body="A Peruvian Air Force Mi-17 goes down on a rescue "
              "extraction; the pilot survives.",
         src="Thu crash, Fri confirmed · BBC / AFP"),
]

BRIEFS = [
    "14 PARIS — S&P cuts France's outlook to negative · France 24",
    "15 PARIS — France in technical recession; Q3 GDP -0.2% · France 24",
    "16 TIRANA — Student protests turn violent on Independence Day · Reuters",
    "17 IBIZA — Spain races to contain oil spill after ship capsizes · France 24",
    "18 BRUSSELS — EU defence chief warns of defence budget cuts · France 24",
    "19 DÜSSELDORF — Kabayel stops Hysa in two, keeps WBC belt · Reuters",
    "20 CANARY IS. — Fourteen found dead on boat off Canaries · Reuters",
    "21 GAZA CITY — Funerals for two MSF guards killed in Gaza strike · MSF",
    "22 BAGHDAD — Iran urges Iraq to reject US interference · Reuters",
    "23 BEIRUT — Eight nations urge Palestinian elections in 2027 · Reuters",
    "24 ANKARA — IMF warns Türkiye faces a challenging economic year · IMF",
    "25 BRASILIA — Lula picks a banker to head the central bank · La Nación",
    "26 CARACAS — Venezuela to repeal opposition ban law · Al Jazeera",
    "27 MEXICO CITY — Albanese lands after Costa Rica barred her · Reuters",
    "28 TOKYO — Births rise for first time in 11 years · Japan Times",
    "29 SHANGHAI — Composite jumps 3.73%, Hang Seng up 2.1% · CNBC",
    "30 SEOUL — South Korea breaks ground on a major AI data centre · Yonhap",
    "31 WASHINGTON — Iran used Starlink in attacks on US forces · Reuters",
    "32 MANSFIELD — USWNT seal World Cup spot, 8-0 over El Salvador · AP",
    "33 COLUMBUS — Crew eliminate Inter Miami 1-0, sweep series · Reuters",
    "34 MINNEAPOLIS — Grizzlies beat Timberwolves 114-109 in NBA Cup · AP",
    "35 SAN FRANCISCO — OpenAI countersues Apple · Reuters",
    "36 BANGKOK — Thailand to ban Myanmar mining chemicals · Reuters",
    "37 CHRISTCHURCH — Akash Deep five-for, NZ win by 396 runs · Sportstar",
    "38 BOLOGNA — Spain reach Davis Cup final; Alcaraz wins 6-2 6-1 · BBC",
    "39 SPACE — Telescope images a black hole's jet in detail · Phys.org",
]

NUMBERS = [
    ("1,246", "drones Russia says it downed"),
    ("$13.1bn", "record US Black Friday online spend"),
    ("110", "hurt in the Kunar school blast"),
    ("~1,000", "rescued off Crete in a single day"),
    ("100", "balloons in Macy's 100th parade"),
    ("53.7%", "Chiang's share of the Taipei vote"),
]

TIMELINE = [
    ("04:27", "Houthi missile downed"),
    ("05:30", "Kunar blast"),
    ("07:00", "Victoria polls close"),
    ("08:00", "Taiwan polls close"),
    ("13:30", "Macy's parade"),
    ("15:48", "Black Friday $13.1bn"),
]

# map pin positions inside the map area (absolute page coords)
PINS = {
    1: (968, 196), 2: (908, 186), 3: (852, 168), 4: (972, 226),
    5: (838, 196), 6: (936, 204), 7: (862, 198), 8: (880, 212),
    9: (752, 178), 10: (856, 224), 11: (788, 228), 12: (766, 192),
    13: (762, 218),
}
LEGEND = [
    "1 Taipei", "2 Kunar", "3 Kyiv", "4 Melbourne", "5 Crete",
    "6 Magway", "7 Jerusalem", "8 Riyadh", "9 New York",
    "10 Entebbe", "11 Falklands", "12 New York — parade", "13 Peru",
]


# ---------------------------------------------------------------- map

def draw_map(d, x, y, w, h):
    """Schematic world map: sea, rough continents, numbered pins."""
    d.rectangle([x, y, x + w, y + h], fill=(196, 224, 238))
    # North America
    d.polygon([(x + 8, y + 18), (x + 62, y + 8), (x + 78, y + 22),
               (x + 66, y + 40), (x + 40, y + 52), (x + 18, y + 44),
               (x + 4, y + 30)], fill=(150, 190, 140))
    # South America
    d.polygon([(x + 62, y + 56), (x + 92, y + 58), (x + 96, y + 78),
               (x + 82, y + 96), (x + 68, y + 82), (x + 60, y + 66)],
              fill=(150, 190, 140))
    # Europe
    d.polygon([(x + 138, y + 16), (x + 168, y + 10), (x + 182, y + 22),
               (x + 172, y + 34), (x + 148, y + 36), (x + 136, y + 26)],
              fill=(150, 190, 140))
    # Africa
    d.polygon([(x + 142, y + 44), (x + 176, y + 42), (x + 188, y + 58),
               (x + 178, y + 80), (x + 158, y + 86), (x + 146, y + 64)],
              fill=(150, 190, 140))
    # Asia (large, right)
    d.polygon([(x + 186, y + 10), (x + 262, y + 6), (x + 296, y + 20),
               (x + 288, y + 44), (x + 252, y + 52), (x + 216, y + 46),
               (x + 196, y + 52), (x + 186, y + 30)], fill=(150, 190, 140))
    # SE Asia islands
    d.polygon([(x + 252, y + 56), (x + 268, y + 54), (x + 270, y + 64),
               (x + 254, y + 66)], fill=(150, 190, 140))
    # Australia
    d.polygon([(x + 258, y + 72), (x + 292, y + 70), (x + 298, y + 82),
               (x + 282, y + 90), (x + 260, y + 84)], fill=(150, 190, 140))
    # pins: red disc, white ring, white number
    font = sans_b(9)
    for n, (px, py) in PINS.items():
        r = 8
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED,
                  outline=(255, 255, 255), width=2)
        label = str(n)
        tw = text_w(d, label, font)
        d.text((px - tw / 2, py - 6), label, font=font, fill=(255, 255, 255))


# ---------------------------------------------------------------- page

def draw_pictured(d, x, y, w, h, item):
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255),
                outline=(200, 195, 185), width=1)
    sh = 56
    SCENES[item["scene"]](d, int(x + 1), int(y + 1), int(w - 2), sh)
    d.rectangle([x, y + sh + 1, x + w, y + sh + 2], fill=(200, 195, 185))
    badge_num(d, x + 14, y + 14, item["n"], r=11)
    chip(d, x + w - 74, y + 6, item["badge"], BADGE_FILL[item["badge"]],
         font=sans_b(8))
    ty = y + sh + 6
    d.text((x + 6, ty), item["kicker"], font=sans_b(9), fill=RED)
    ty += 13
    ty = draw_wrapped(d, x + 6, ty, item["head"], sans_b(13), w - 12,
                      spacing=1, max_lines=2)
    ty += 2
    draw_wrapped(d, x + 6, ty, item["body"], sans(9), w - 12, spacing=1,
                 max_lines=2)
    d.text((x + 6, y + h - 13), item["src"], font=sans(8), fill=GRAY)


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    x0, x1 = MARGIN, MARGIN + CW

    # top strap
    strap = ("39 STORIES  ·  12 REGIONS  ·  23 FIELDS  ·  13 DRAWN SCENES  ·  "
             "ALL HAPPENED OR FIRST REPORTED ON SAT 28 NOV 2026")
    f_strap = sans_b(11)
    d.text(((W - text_w(d, strap, f_strap)) / 2, 5), strap, font=f_strap,
           fill=NAVY)
    d.line([x0, 20, x1, 20], fill=LINE, width=1)

    # masthead
    title = "Saturday 28 November 2026"
    f_title = serif_b(52)
    d.text(((W - text_w(d, title, f_title)) / 2, 24), title, font=f_title,
           fill=INK)
    deck = ("Taipei votes under warplanes' shadow, Victoria turns after "
            "twelve years and a blast beside an Afghan school kills ten")
    f_deck = serif_i(15)
    d.text(((W - text_w(d, deck, f_deck)) / 2, 84), deck, font=f_deck,
           fill=RED)
    d.line([x0, 102, x1, 102], fill=LINE, width=1)

    # UTC timeline band
    d.rectangle([x0, 106, x1, 124], fill=(232, 226, 212))
    tx = x0 + 6
    f_tl = sans_b(10)
    d.text((tx, 110), "SATURDAY IN UTC", font=f_tl, fill=INK)
    tx += int(text_w(d, "SATURDAY IN UTC", f_tl)) + 14
    for t, label in TIMELINE:
        d.text((tx, 110), t, font=f_tl, fill=RED)
        tx += int(text_w(d, t, f_tl)) + 5
        d.text((tx, 110), label, font=sans(10), fill=INK)
        tx += int(text_w(d, label, sans(10))) + 14

    # ---- lead row: scene | text | map
    ly, lh = 128, 182
    # lead scene
    SCENES["taipei"](d, x0, ly, 300, lh)
    d.rectangle([x0, ly, x0 + 300, ly + lh], outline=LINE, width=1)
    badge_num(d, x0 + 14, ly + 14, 1, r=11)
    chip(d, x0 + 300 - 82, ly + 6, "LOCAL VOTE", RED, font=sans_b(8))
    # lead text
    lx, lw = x0 + 308, 384
    d.text((lx, ly + 2), "TAIPEI  ·  EAST ASIA  ·  ELECTION",
           font=sans_b(11), fill=RED)
    chip(d, lx + lw - 78, ly + 1, "CONFIRMED", GREEN, font=sans_b(8))
    hy = draw_wrapped(d, lx, ly + 20,
                      "KMT keeps Taipei and 11 posts; DPP doubles to 10",
                      serif_b(24), lw, spacing=1, max_lines=3)
    d.text((lx, hy + 1), "22 CITIES AND COUNTIES — UNOFFICIAL COUNT",
           font=sans_b(10), fill=GRAY)
    sy = hy + 16
    # seat squares: 11 navy, 1 grey, 10 green
    sq, gap = 13, 2
    for i in range(22):
        col = NAVY if i < 11 else ((150, 150, 150) if i == 11 else GREEN)
        d.rectangle([lx + i * (sq + gap), sy, lx + i * (sq + gap) + sq,
                     sy + sq], fill=col)
    ly2 = sy + sq + 3
    d.text((lx, ly2), "■ KMT 11      ■ Indep. 1      ■ DPP 10  (5 in 2022)",
           font=sans_b(11), fill=INK)
    # vote-share bars
    by = ly2 + 17
    for label, pct, col in [("Chiang, KMT: 53.7%", 53.7, NAVY),
                            ("Shen, DPP: 45.7%", 45.7, GREEN)]:
        d.text((lx, by), label, font=sans_b(10), fill=INK)
        bx = lx + 132
        d.rectangle([bx, by + 1, bx + 200, by + 9], fill=(220, 214, 200))
        d.rectangle([bx, by + 1, bx + int(200 * pct / 100), by + 9],
                    fill=col)
        by += 14
    body = ("33 Chinese warplanes and 8 warships circled the island in "
            "the 24 hours before the vote; a nuclear referendum ran "
            "alongside.")
    by = draw_wrapped(d, lx, by + 2, body, sans(10), lw, spacing=1,
                      max_lines=2)
    d.text((lx, by + 2), "08:00 UTC polls close  ·  REUTERS / AP",
           font=sans(9), fill=GRAY)
    # map box
    mx, mw = x0 + 700, 308
    d.rectangle([mx, ly, mx + mw, ly + lh], fill=(255, 255, 255),
                outline=LINE, width=1)
    d.text((mx + 8, ly + 4), "WHERE IT HAPPENED — pins = picture numbers",
           font=sans_b(10), fill=INK)
    draw_map(d, mx + 2, ly + 20, mw - 4, 84)
    # legend: two columns x seven rows, sized to end inside the box
    f_leg = sans(9)
    leg_y = ly + 108
    for i, item in enumerate(LEGEND):
        col_i, row_i = divmod(i, 7)
        lx2 = mx + 8 + col_i * 154
        ly3 = leg_y + row_i * 10
        d.text((lx2, ly3), item, font=f_leg, fill=INK)

    # ---- numbers strip
    ny, nh = 314, 40
    d.rectangle([x0, ny, x1, ny + nh], fill=NAVY)
    cell_w = CW / 6
    for i, (big, label) in enumerate(NUMBERS):
        cx = x0 + i * cell_w
        if i:
            d.line([cx, ny + 5, cx, ny + nh - 5], fill=(255, 255, 255),
                   width=1)
        f_big = serif_b(19)
        bw = text_w(d, big, f_big)
        d.text((cx + (cell_w - bw) / 2, ny + 3), big, font=f_big,
               fill=(255, 255, 255))
        f_lab = sans(8)
        lw2 = text_w(d, label, f_lab)
        d.text((cx + (cell_w - lw2) / 2, ny + 25), label, font=f_lab,
               fill=(210, 215, 230))

    # ---- pictured grid: 4 cols x 3 rows
    gy, gh, gap = 358, 146, 5
    cell_w2 = (CW - 3 * gap) / 4
    for idx, item in enumerate(PICTURED):
        row, col = divmod(idx, 4)
        px = x0 + col * (cell_w2 + gap)
        py = gy + row * (gh + gap)
        draw_pictured(d, px, py, cell_w2, gh, item)

    # ---- also on Saturday
    ay = gy + 3 * gh + 2 * gap + 6
    d.text((x0, ay), "ALSO ON SATURDAY", font=sans_b(12), fill=RED)
    d.text((x0 + 150, ay), "—  26 MORE STORIES, EACH WITH ITS SOURCE",
           font=sans_b(11), fill=INK)
    d.line([x0, ay + 16, x1, ay + 16], fill=RED, width=2)
    col_w = CW / 3
    f_br = sans(8.5)
    for i, brief in enumerate(BRIEFS):
        col_i, row_i = divmod(i, 9)
        bx = x0 + col_i * col_w
        by2 = ay + 21 + row_i * 11
        # bold the number+place prefix up to the em dash
        head, _, rest = brief.partition(" — ")
        d.text((bx, by2), head + " —", font=sans_b(8.5), fill=INK)
        off = text_w(d, head + " — ", sans_b(8.5))
        d.text((bx + off, by2), rest, font=f_br, fill=INK)

    # ---- date check
    dy = ay + 21 + 9 * 11 + 5
    d.rectangle([x0, dy, x1, dy + 40], outline=RED, width=2)
    d.rectangle([x0, dy, x0 + 92, dy + 40], fill=RED)
    d.text((x0 + 10, dy + 5), "DATE", font=sans_b(13),
           fill=(255, 255, 255))
    d.text((x0 + 10, dy + 21), "CHECK", font=sans_b(13),
           fill=(255, 255, 255))
    f_dc = sans(10)
    line1 = ("Other days' news, left out on purpose:  Germany's €556bn "
             "budget (Fri 27)  ·  Kenya cult verdict (Fri 27)  ·  ICJ "
             "Rohingya ruling (21 Nov)")
    line2 = ("$6.3bn crypto theft (29 Oct)  ·  Spain votes (Sun 29)  ·  "
             "COP31 collapse (Sun 22)  ·  CORRECTION: the Myanmar strike "
             "hit a school and monastery, not a wedding; Kunar toll 7 → 10.")
    d.text((x0 + 100, dy + 4), line1, font=f_dc, fill=INK)
    d.text((x0 + 100, dy + 21), line2, font=f_dc, fill=INK)

    # ---- footer
    fy = dy + 46
    d.text((x0, fy), "HOW SURE:", font=sans_b(9), fill=INK)
    fx = x0 + 62
    for label, fill in [("CONFIRMED", GREEN), ("REPORTED", (176, 124, 30)),
                        ("CLAIM", RED), ("OFFICIAL", (40, 90, 160))]:
        fx = chip(d, fx, fy - 1, label, fill, font=sans_b(8)) + 6
        d.text((fx, fy), "", font=sans(8), fill=GRAY)
    d.text((x0, fy + 13),
           "SOURCES: AP · REUTERS · BBC · ABC · AFP · AL JAZEERA · MSF · "
           "UN NEWS · SPA · ADOBE · FRANCE 24 · TIMES OF ISRAEL · "
           "HAARETZ · YONHAP · SPORTSTAR · PHYS.ORG",
           font=sans(8), fill=GRAY)
    return img


def main():
    img = render()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, img.size, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
