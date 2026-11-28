# build.py — draws "THE WORLD DESK", a one-page broadsheet of
# Saturday 28 November 2026, and writes entry.png (1024x1024).
# All facts verified from AP / Reuters / BBC / The Guardian / France 24 /
# Al Jazeera / NPR reporting of 28 Nov 2026. Claims are marked as claims.
# Written fresh in this session; stdlib only (draw.py + zlib/struct).
import hashlib
import math

from draw import Canvas, draw_text, draw_para, text_width, write_png

W, H = 1024, 1024
PAPER = (247, 242, 231)
INK = (20, 18, 16)
RED = (163, 30, 30)
BLUE = (31, 58, 95)
SLATE = (110, 124, 140)
GRAY = (107, 101, 90)
LIGHT = (233, 226, 210)
SKY = (205, 222, 236)
SKY2 = (226, 236, 243)
GOLD = (176, 124, 30)
NAVY = (24, 32, 54)
ORANGE = (214, 110, 40)

MX = 28            # side margin
CW = W - 2 * MX    # content width = 968


def rule(cv, x, y, w, color=INK, thick=1):
    cv.fill_rect(x, y, w, thick, color)


def kicker(cv, x, y, text, size=13, color=RED):
    draw_text(cv, x, y, text, size, color, weight=0.20)


def headline(cv, x, y, lines, size, color=INK, weight=0.22, leading=None):
    if leading is None:
        leading = size * 1.12
    for ln in lines:
        draw_text(cv, x, y, ln, size, color, weight=weight)
        y += leading
    return y


# ---------------------------------------------------------------- hero art
def draw_hero(cv, x, y, w, h):
    """Ballot box in Taipei, warplanes overhead. Flat vector scene."""
    cv.fill_rect(x, y, w, h, SKY)
    cv.fill_rect(x, y + h - 96, w, 96, SKY2)
    cv.fill_rect(x, y + h - 60, w, 60, (238, 232, 214))
    # sun
    sx, sy = x + w - 78, y + 52
    cv.circle(sx, sy, 24, GOLD)
    for k in range(8):
        a = math.pi * k / 4
        cv.line(sx + 32 * math.cos(a), sy + 32 * math.sin(a),
                sx + 42 * math.cos(a), sy + 42 * math.sin(a), 3, GOLD)
    # jets with contrails (dark delta silhouettes, flying right)
    jets = [(x + 300, y + 62, 30), (x + 385, y + 98, 24), (x + 225, y + 110, 20)]
    for jx, jy, js in jets:
        cv.line(jx - js * 3.4, jy + 6, jx - js * 0.6, jy + 2, 2, (255, 255, 255))
        cv.polygon([(jx, jy), (jx + js, jy + js * 0.28), (jx + js * 0.55, jy + js * 0.42),
                    (jx + js * 0.28, jy + js * 0.62), (jx + js * 0.12, jy + js * 0.30)],
                   (52, 58, 72))
    # skyline silhouette (Taipei 101 centre-right)
    base = y + h - 60
    cv.fill_rect(x, base - 34, 52, 34, (58, 72, 96))
    cv.fill_rect(x + 60, base - 22, 40, 22, (58, 72, 96))
    cv.fill_rect(x + 108, base - 44, 46, 44, (58, 72, 96))
    # Taipei 101: stacked narrowing tiers, ~154 px tall in total
    tx = x + w - 190
    tiers = [(46, 42), (40, 34), (34, 28), (28, 22), (22, 16), (16, 12)]
    ty = base
    for tw, th in tiers:
        cv.fill_rect(tx - tw // 2, ty - th, tw, th, (58, 72, 96))
        ty -= th
    cv.line(tx, ty, tx, ty - 12, 3, (58, 72, 96))
    cv.fill_rect(x + w - 120, base - 28, 44, 28, (58, 72, 96))
    cv.fill_rect(x + w - 66, base - 18, 40, 18, (58, 72, 96))
    for row in range(6):
        wy = base - 20 - row * 24
        cv.fill_rect(tx - 14, wy, 28, 3, (205, 222, 236))
    # ballot box (foreground left)
    bx, by = x + 64, base - 118
    bw, bh = 150, 118
    cv.polygon([(bx, by + 16), (bx + 18, by), (bx + bw - 18, by), (bx + bw, by + 16),
                (bx + bw, by + bh), (bx, by + bh)], RED)
    cv.fill_rect(bx, by, bw, 14, (120, 20, 20))
    cv.fill_rect(bx + 52, by + 4, 46, 5, INK)  # slot
    # ballot paper rising from the slot, with a check
    cv.polygon([(bx + 66, by - 34), (bx + 104, by - 42), (bx + 112, by + 2),
                (bx + 74, by + 8)], (255, 255, 255))
    cv.line(bx + 82, by - 18, bx + 90, by - 8, 4, RED)
    cv.line(bx + 90, by - 8, bx + 104, by - 30, 4, RED)
    draw_text(cv, bx + 30, by + 52, "VOTE", 26, (255, 255, 255), weight=0.22)
    # ground line
    cv.fill_rect(x, base, w, 3, INK)


def draw_night(cv, x, y, w, h):
    """Record drone night: dark sky, drone dots, bursts over a skyline."""
    cv.fill_rect(x, y, w, h, NAVY)
    import random as _r
    _r.seed(28)
    for _ in range(16):
        dx = x + 8 + _r.random() * (w - 16)
        dy = y + 5 + _r.random() * (h * 0.40)
        cv.disc(dx, dy, 1.6, (255, 255, 255))
    for bx, by, br in [(x + w * 0.72, y + 14, 8), (x + w * 0.30, y + 22, 6)]:
        cv.circle(bx, by, br, ORANGE)
        cv.circle(bx, by, br * 0.55, (240, 190, 90))
        for k in range(6):
            a = math.pi * k / 3 + 0.3
            cv.line(bx, by, bx + br * 1.7 * math.cos(a), by + br * 1.7 * math.sin(a),
                    2, ORANGE)
    base = y + h
    for hx, hw, hh in [(0, 34, 14), (40, 26, 20), (70, 44, 11), (120, 30, 17),
                       (156, 38, 13), (200, 30, 19), (236, 42, 12), (282, 26, 16)]:
        cv.fill_rect(x + hx, base - hh, hw, hh, (12, 16, 30))


def draw_school(cv, x, y, w, h):
    """Kunar: school building, smoke plume rising. Fits a 56 px panel."""
    cv.fill_rect(x, y, w, h, (226, 214, 186))
    cv.fill_rect(x, y + h - 18, w, 18, (206, 192, 164))
    # school block, 38 tall
    cv.fill_rect(x + 16, y + h - 38, 150, 38, (250, 246, 236))
    cv.polygon([(x + 8, y + h - 38), (x + 91, y + h - 50), (x + 174, y + h - 38)],
               (120, 20, 20))
    for wx in range(4):
        cv.fill_rect(x + 30 + wx * 34, y + h - 30, 18, 12, SLATE)
    cv.fill_rect(x + 78, y + h - 18, 26, 18, INK)
    # smoke plume, kept inside the panel
    for sx, sy, sr in [(x + 236, y + h - 26, 8), (x + 246, y + h - 38, 10),
                       (x + 232, y + h - 48, 8)]:
        cv.circle(sx, sy, sr, (120, 116, 108))
    cv.circle(x + 236, y + h - 26, 5, ORANGE)


def draw_wedding(cv, x, y, w, h):
    """Myanmar: village houses at dusk, jet above, burst. Fits a 56 px panel."""
    cv.fill_rect(x, y, w, h, (238, 214, 178))
    cv.fill_rect(x, y + h - 12, w, 12, (214, 186, 148))
    for hx, hw, hh in [(16, 62, 26), (92, 54, 32), (160, 66, 24), (240, 52, 30)]:
        cv.fill_rect(x + hx, y + h - 12 - hh, hw, hh, (250, 244, 230))
        cv.polygon([(x + hx - 4, y + h - 12 - hh), (x + hx + hw // 2, y + h - 12 - hh - 12),
                    (x + hx + hw + 4, y + h - 12 - hh)], (120, 20, 20))
    # jet
    jx, jy = x + w - 70, y + 10
    cv.polygon([(jx, jy), (jx + 26, jy + 7), (jx + 14, jy + 10), (jx + 6, jy + 15),
                (jx + 3, jy + 7)], (52, 58, 72))
    # burst over the village
    bx, by = x + 150, y + h - 34
    cv.circle(bx, by, 9, ORANGE)
    cv.circle(bx, by, 5, (240, 190, 90))
    for k in range(6):
        a = math.pi * k / 3
        cv.line(bx, by, bx + 18 * math.cos(a), by + 18 * math.sin(a), 2, ORANGE)


# ---------------------------------------------------------------- world map
# Continents as (lon, lat) polygons; mapped into the map panel.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 72), (-80, 70), (-60, 60), (-55, 47),
     (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 16), (-105, 20), (-115, 28),
     (-125, 40), (-125, 49), (-140, 60), (-155, 58), (-165, 60)],
    [(-55, 60), (-40, 64), (-30, 70), (-45, 76), (-58, 74), (-60, 68)],
    [(-80, 10), (-70, 12), (-60, 8), (-50, 0), (-35, -8), (-40, -20), (-48, -28),
     (-58, -35), (-65, -45), (-70, -52), (-73, -40), (-75, -25), (-80, -15), (-80, 5)],
    [(-17, 15), (-10, 31), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28),
     (43, 12), (48, 11), (40, 0), (35, -18), (30, -30), (20, -35), (15, -27),
     (12, -18), (9, 4), (0, 6), (-8, 5), (-13, 9)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (10, 59), (18, 56),
     (21, 55), (24, 58), (28, 60), (30, 62), (32, 68), (40, 68), (45, 66), (40, 60),
     (35, 55), (30, 50), (28, 45), (23, 40), (19, 42), (12, 44), (8, 44), (3, 43),
     (-2, 37), (-6, 36)],
    [(32, 68), (45, 68), (55, 70), (70, 72), (90, 75), (110, 76), (130, 72),
     (150, 70), (162, 66), (170, 66), (178, 65), (170, 60), (162, 58), (158, 52),
     (150, 45), (142, 42), (135, 35), (130, 33), (127, 35), (122, 30), (120, 25),
     (115, 22), (108, 18), (105, 10), (100, 8), (98, 12), (95, 16), (92, 21),
     (88, 22), (85, 19), (80, 13), (77, 8), (75, 12), (70, 20), (66, 25),
     (60, 25), (57, 26), (52, 28), (50, 30), (48, 30), (44, 29), (42, 15),
     (40, 15), (38, 20), (35, 28), (33, 31), (30, 36), (28, 40), (27, 45),
     (30, 50), (32, 55), (32, 62)],
    [(114, -22), (114, -30), (115, -35), (120, -34), (125, -32), (129, -32),
     (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (150, -22), (146, -19), (142, -15), (142, -11),
     (136, -12), (132, -12), (130, -13), (126, -14), (122, -17), (118, -20)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51)],
    [(130, 31), (132, 33), (135, 34), (138, 35), (140, 36), (141, 39), (142, 42),
     (144, 44), (142, 44), (140, 40), (138, 37), (135, 34)],
    [(109, 1), (113, 4), (117, 0), (119, -3), (116, -4), (111, -3)],
    [(131, -1), (136, -2), (141, -3), (146, -6), (150, -8), (147, -9), (142, -8),
     (136, -5), (132, -2)],
]

PINS = [
    (1, 121, 25),
    (2, 30.5, 50.4),
    (3, 71, 35),
    (4, 96, 21),
    (5, -3.7, 40.4),
    (6, 145, -37.8),
    (7, 34.5, 31.5),
    (8, 58, 24),
]


def draw_map(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, LIGHT)
    lon0, lon1, lat0, lat1 = -170, 190, -55, 75

    def px(lon, lat):
        return (x + (lon - lon0) / (lon1 - lon0) * w,
                y + (lat1 - lat) / (lat1 - lat0) * h)

    for poly in CONTINENTS:
        cv.polygon([px(lon, lat) for lon, lat in poly], SLATE)
    for num, lon, lat in PINS:
        px_, py_ = px(lon, lat)
        cv.circle(px_, py_, 9, RED)
        draw_text(cv, px_, py_ - 5, str(num), 11, (255, 255, 255),
                  weight=0.22, align="center")
    cv.line(x, y, x + w, y, 1, INK)
    cv.line(x, y + h, x + w, y + h, 1, INK)
    cv.line(x, y, x, y + h, 1, INK)
    cv.line(x + w, y, x + w, y + h, 1, INK)


# ---------------------------------------------------------------- page
def build():
    cv = Canvas(W, H, PAPER)

    # ---- top bar (14..38)
    draw_text(cv, MX, 16, "SATURDAY 28 NOVEMBER 2026", 14, INK, weight=0.20)
    draw_text(cv, W - MX, 16, "THE DAY IN ONE PAGE", 14, INK, weight=0.20,
              align="right")
    rule(cv, MX, 38, CW, INK, 2)

    # ---- masthead (48..125), rules 130/136
    draw_text(cv, W // 2, 48, "THE WORLD DESK", 70, INK, weight=0.20,
              align="center")
    rule(cv, MX, 130, CW, INK, 4)
    rule(cv, MX, 136, CW, INK, 1)

    # ---- day line (144), rule 166
    draw_text(cv, W // 2, 144,
              "Taiwan voted under circling jets  ·  a record night of drones",
              14, INK, weight=0.16, align="center")
    rule(cv, MX, 166, CW, INK, 1)

    # ---- LEAD (172..472)
    hero_x, hero_y, hero_w, hero_h = MX, 172, 572, 300
    draw_hero(cv, hero_x, hero_y, hero_w, hero_h)
    cv.fill_rect(hero_x, hero_y + hero_h - 26, hero_w, 26, INK)
    draw_text(cv, hero_x + 10, hero_y + hero_h - 19,
              "TAIPEI — Voting as 33 warplanes circled the island",
              11, (255, 255, 255), weight=0.16)

    lx = hero_x + hero_w + 16   # lead text column x = 616
    lw = W - MX - lx            # 380
    kicker(cv, lx, 172, "TAIWAN VOTES · TAIPEI", 14, RED)
    draw_text(cv, lx, 196, "BALLOTS", 54, INK, weight=0.22)
    draw_text(cv, lx, 258, "UNDER FIRE", 34, RED, weight=0.22)
    draw_para(cv, lx, 306,
              "Taiwan voted in local elections as China sent 33 warplanes "
              "and eight warships around the island.",
              15, INK, lw, leading=23)
    rule(cv, lx, 406, lw, RED, 2)
    draw_text(cv, lx, 414, "THE RESULT", 12, RED, weight=0.20)
    draw_para(cv, lx, 431,
              "KMT holds Taipei and New Taipei; the DPP nearly doubles "
              "its seats.",
              12.5, INK, lw, leading=17.5)
    rule(cv, MX, 480, CW, INK, 2)

    # ---- BAND 2: three stories (488..740)
    cols = [(MX, 312), (MX + 328, 312), (MX + 656, 312)]
    stories = [
        ("UKRAINE · THE DRONE WAR", ["1,246 DRONES", "IN ONE NIGHT"], draw_night,
         "Russia says it downed 1,246 Ukrainian drones overnight — a "
         "record claim, unverified. Nine civilians were killed in Ukraine."),
        ("AFGHANISTAN · KUNAR", ["BLAST BESIDE", "A SCHOOL"], draw_school,
         "An explosion at a mining-explosives depot beside a middle "
         "school in Asadabad killed 10 people, most of them children, "
         "and hurt about 110."),
        ("MYANMAR · CIVIL WAR", ["WEDDING HIT", "BY AIRSTRIKE"], draw_wedding,
         "An airstrike hit a wedding venue in a conflict area. Witnesses "
         "said about 20 people died, including children; a rights group "
         "said at least 21."),
    ]
    by = 488
    for (cx, cw), (kick, head, art, body) in zip(cols, stories):
        kicker(cv, cx, by, kick, 12, RED)
        hy = headline(cv, cx, by + 18, head, 24, INK, weight=0.22, leading=27)
        art(cv, cx, hy + 6, cw, 56)
        draw_para(cv, cx, hy + 70, body, 13, INK, cw, leading=21)
    rule(cv, MX, 748, CW, INK, 2)

    # ---- BAND 3: map + numbers (756..922)
    my = 756
    draw_text(cv, MX, my, "WHERE IT HAPPENED", 13, INK, weight=0.20)
    draw_text(cv, MX + 628, my, "THE DAY IN NUMBERS", 13, INK, weight=0.20)
    draw_map(cv, MX, my + 20, 612, 116)
    draw_text(cv, MX, my + 140,
              "1 TAIPEI · 2 KYIV · 3 KUNAR · 4 MYANMAR",
              9, GRAY, weight=0.16)
    draw_text(cv, MX, my + 153,
              "5 MADRID · 6 MELBOURNE · 7 GAZA · 8 GULF",
              9, GRAY, weight=0.16)
    nx = MX + 628
    numbers = [
        ("1,246", "drones Russia claims downed"),
        ("33", "warplanes around Taiwan"),
        ("10", "killed at the Kunar school"),
        ("~20", "killed at a Myanmar wedding"),
    ]
    for i, (num, label) in enumerate(numbers):
        cx = nx + (i % 2) * 175
        ry = my + 28 + (i // 2) * 47
        draw_text(cv, cx, ry, num, 16, RED, weight=0.22)
        draw_para(cv, cx, ry + 21, label, 11, INK, 165, leading=14.5)
    rule(cv, MX, 922, CW, INK, 2)

    # ---- BAND 4: also today (928..1004)
    ay = 928
    draw_text(cv, MX, ay, "ALSO TODAY", 13, INK, weight=0.20)
    briefs = [
        ("VICTORIA", "Labor loses; Wilson to be first woman premier."),
        ("GULF", "US disables a second ship at Iran's blockade."),
        ("BRUSSELS", "EU fails to agree a 45bn-euro Ukraine loan."),
        ("FALKLANDS", "Tribunal rejects bid to halt Falklands drilling."),
        ("KENYA", "Cult leader convicted over 123 more deaths."),
        ("MARKETS", "Black Friday online sales $13.1bn, up 11%."),
    ]
    for i, (lead, rest) in enumerate(briefs):
        cx = MX + (i % 3) * 328
        cy = ay + 14 + (i // 3) * 29
        words = [(lead + " —", True)] + [(w_, False) for w_ in rest.split(" ")]
        lines = []
        cur, cur_w = [], 0.0
        for wtext, bold in words:
            ww = text_width(wtext, 10.5) + text_width(" ", 10.5)
            if cur and cur_w + ww > 312:
                lines.append(cur)
                cur, cur_w = [], 0.0
            cur.append((wtext, bold))
            cur_w += ww
        if cur:
            lines.append(cur)
        ly = cy
        for line in lines:
            lx2 = cx
            for wtext, bold in line:
                draw_text(cv, lx2, ly, wtext, 10.5, RED if bold else INK,
                          weight=0.20 if bold else 0.16)
                lx2 += text_width(wtext + " ", 10.5)
            ly += 14.5
    rule(cv, MX, 1004, CW, INK, 1)

    # ---- footer (1009)
    draw_text(cv, MX, 1009,
              "Sources: AP, Reuters, BBC, Guardian, France 24, Al Jazeera, NPR. "
              "Figures as reported on 28 Nov 2026.",
              10, GRAY, weight=0.16)

    rgb = cv.downsample()
    n = write_png("entry.png", rgb, W, H)
    with open("entry.png", "rb") as fh:
        data = fh.read()
    print("entry.png bytes:", n)
    print("md5:", hashlib.md5(data).hexdigest())
    print("sha256:", hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    build()
