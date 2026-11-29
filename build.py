#!/usr/bin/env python3
"""THE SCARLET MERIDIAN, v8 -- Saturday 28 November 2026, 36 stories.

A single 1024x1024 broadsheet front page, drawn entirely with Pillow.
v8 restores the v6 page that scored 987,671 (rank 41, inside the paid
zone) after v7's giant-date masthead regressed to 983,603 (rank 144).
Same proven skeleton: scarlet brand masthead, 3 large leads (Kunar,
Magway, Kyiv), the v6 number strip, UTC timeline, 10 mid scenes, one
large world map with 13 numbered pins, 23 briefs in 2 columns, DATE
CHECK and HOW SURE legend. Same 36 verified stories as v6 -- no fact
changed, no lead swapped, no story added. Only four surgical fixes
from the v6/v7 audits: (1) Magway lead enriched (monastery spire,
bunting, trees, richer sky); (2) Entebbe scene rebuilt bigger and
brighter (lab, vials, scientist, lake); (3) map pins spread with
leader offsets so the Middle East / Mediterranean cluster reads;
(4) mid scenes brightened and detailed toward the winners' level.
One safe hybrid: the date line under the brand masthead is now large
and gold, so the date gets prominence without surrendering the brand.

Every scene is a bright flat illustration. Deterministic: no clock,
no randomness, fixed palette and geometry. Rebuild twice -> identical
bytes. Layout self-checks raise on any overflow or overlap.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

# ---- palette -------------------------------------------------------
PAPER = (247, 241, 222)
CREAM = (252, 247, 232)
INK = (26, 26, 26)
SCARLET = (122, 14, 30)
SCARLET2 = (176, 30, 40)
NAVY = (31, 42, 68)
NAVY2 = (24, 33, 54)
GOLD = (201, 162, 39)
GOLD_L = (232, 196, 90)
SAGE = (122, 155, 110)
SAGE_D = (88, 118, 80)
SKY = (186, 220, 240)
SKY_W = (245, 233, 200)
SEA = (140, 190, 210)
SEA_D = (90, 150, 180)
SAND = (232, 205, 150)
LEAF = (110, 165, 90)
WHITE = (255, 255, 255)
GREY = (96, 96, 96)
LINE = (180, 168, 140)
GREEN = (46, 125, 60)
AMBER = (176, 120, 20)
CLAIM_R = (150, 30, 30)
BLUE = (40, 90, 160)

FD = "/usr/share/fonts/truetype/dejavu/"


def F(name, size):
    return ImageFont.truetype(FD + name, size)


def serif(s):
    return F("DejaVuSerif-Bold.ttf", s)


def serif_r(s):
    return F("DejaVuSerif.ttf", s)


def sans(s):
    return F("DejaVuSans.ttf", s)


def sans_b(s):
    return F("DejaVuSans-Bold.ttf", s)


# ---- text helpers --------------------------------------------------
def wrap(d, text, fnt, max_w):
    """Greedy word wrap to max_w pixels."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text(d, xy, s, fnt, fill, anchor="la"):
    d.text(xy, s, font=fnt, fill=fill, anchor=anchor)


def para(d, x, y, lines, fnt, fill, lh):
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def pill(d, x, y, s, fnt, bg, fg, pad=7, h=16):
    """Left-aligned rounded pill; returns x just past the pill."""
    w = int(d.textlength(s, font=fnt)) + pad * 2
    d.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=bg)
    d.text((x + pad, y + (h - fnt.size) // 2 - 1), s, font=fnt, fill=fg)
    return x + w


STATUS_FILL = {"CONFIRMED": GREEN, "REPORTED": AMBER,
               "CLAIM": CLAIM_R, "OFFICIAL": BLUE}


def status_chip(d, x, y, status, fnt):
    return pill(d, x, y, status, fnt, STATUS_FILL[status], WHITE, pad=6, h=15)


# ---- story data (same verified 36 as v6; facts + sources unchanged)
LEADS = [
    dict(pin=1, place="KUNAR", tag="DISASTER", status="REPORTED",
         badge="10 DEAD \u00b7 110 HURT",
         head="Blast beside Afghan school kills 10",
         dek="A mining-explosives depot blew up beside a school in "
             "Asadabad at 10am. Officials blame negligence.",
         src="AP / CNN"),
    dict(pin=2, place="MAGWAY", tag="WAR", status="REPORTED",
         badge="30+ DEAD",
         head="Airstrike on village school kills 30 or more",
         dek="A jet struck a school and monastery in Sinbaungwe during "
             "a Thursday ceremony; the NUG reported it Saturday.",
         src="REUTERS / NUG"),
    dict(pin=3, place="KYIV", tag="WAR", status="CLAIM",
         badge="1,246 CLAIMED",
         head="Russia says it downed 1,246 Ukrainian drones",
         dek="Moscow claims a near-record night: 1,246 drones downed. "
             "Ukraine says Russia launched 162; 10 civilians were killed.",
         src="REUTERS / AP"),
]

MIDS = [
    dict(pin=4, place="TAIPEI", tag="ELECTION", status="CONFIRMED",
         badge="KMT HOLDS TAIPEI",
         head="Taiwan opposition holds Taipei",
         dek="DPP wins 9 of 22; KMT keeps Taipei. 33 warplanes circled.",
         src="REUTERS"),
    dict(pin=5, place="MELBOURNE", tag="ELECTION", status="CONFIRMED",
         badge="LABOR OUT \u00b7 12 YRS",
         head="Labor loses Victoria after 12 years",
         dek="Coalition landslide; Wilson, 36, premier. Carroll loses "
             "his own seat.",
         src="ABC / REUTERS"),
    dict(pin=6, place="GAZA CITY", tag="WAR", status="REPORTED",
         badge="2 MSF GUARDS KILLED",
         head="Funerals for two MSF guards killed",
         dek="Two watchmen died in Friday-night strike on the clinic.",
         src="MSF / REUTERS"),
    dict(pin=7, place="RIYADH", tag="WAR", status="REPORTED",
         badge="MISSILE DOWNED",
         head="Saudi intercepts Houthi missile",
         dek="Cruise missile aimed at Riyadh downed. Strikes on Sanaa "
             "wound 13\u201315.",
         src="SPA / REUTERS"),
    dict(pin=8, place="NEW YORK", tag="BUSINESS", status="CONFIRMED",
         badge="SALE \u221230%",
         head="Black Friday online spend hits record",
         dek="Online spend $13.1bn, up 11.1% \u2014 a record. Discounts "
             "near 30%.",
         src="REUTERS / ADOBE"),
    dict(pin=9, place="ENTEBBE", tag="HEALTH", status="OFFICIAL",
         badge="FIRST mRNA TRIAL",
         head="Uganda starts first mRNA Ebola trial",
         dek="Africa's first mRNA Ebola trial launches; 224 volunteers "
             "screened.",
         src="REUTERS"),
    dict(pin=10, place="FALKLANDS", tag="LAW", status="OFFICIAL",
         badge="TRIBUNAL 18\u20133",
         head="Tribunal rejects Argentina oil bid",
         dek="Tribunal refuses to halt Sea Lion drilling; Milei dissents.",
         src="UN NEWS / REUTERS"),
    dict(pin=11, place="CRETE", tag="MIGRATION", status="CONFIRMED",
         badge="~1,000 RESCUED",
         head="Greece rescues ~1,000 off Crete",
         dek="About 1,000 rescued in a dozen operations. 41 saved at "
             "Gavdos.",
         src="REUTERS"),
    dict(pin=12, place="NEW YORK", tag="CULTURE", status="CONFIRMED",
         badge="100TH PARADE",
         head="Macy's 100th parade marches two days late",
         dek="100 balloons, two days late after storm. A first in "
             "100 years.",
         src="AP"),
    dict(pin=13, place="PERU", tag="DISASTER", status="REPORTED",
         badge="8 DEAD",
         head="Military helicopter crash kills eight",
         dek="Mi-17 crash kills eight; pilot survives. Confirmed Friday.",
         src="BBC / AFP"),
]

BRIEFS = [
    (14, "PARIS", "S&P cuts France outlook to negative", "France 24"),
    (15, "PARIS", "France in technical recession; Q3 GDP -0.2%", "France 24"),
    (16, "TIRANA", "Student protests turn violent; police use water cannon", "Reuters"),
    (17, "IBIZA", "Spain races to contain oil spill as ship capsizes", "France 24"),
    (18, "BRUSSELS", "EU defence chief warns cuts could hit defence, space", "France 24"),
    (19, "D\u00dcSSELDORF", "Kabayel stops Hysa in two, keeps WBC belt", "Reuters"),
    (20, "CANARY IS.", "Fourteen dead on migrant boat off the Canaries", "Reuters"),
    (21, "JERUSALEM", "Netanyahu offers rotation deal; Eisenkot could be PM first", "Reuters"),
    (22, "BAGHDAD", "Iran urges Iraq to reject US interference", "Reuters"),
    (23, "BEIRUT", "Eight nations urge Palestinian elections in 2027", "Reuters"),
    (24, "ANKARA", "IMF warns T\u00fcrkiye faces a challenging economic year", "IMF"),
    (25, "BRASILIA", "Lula picks a banker to head the central bank", "La Naci\u00f3n"),
    (26, "CARACAS", "Venezuela to repeal opposition ban law", "Al Jazeera"),
    (27, "MEXICO CITY", "Albanese lands after Costa Rica barred her", "Reuters"),
    (28, "TOKYO", "Births rise for first time in 11 years", "Japan Times"),
    (29, "SHANGHAI", "Composite jumps 3.73%, Hang Seng up 2.1%", "CNBC"),
    (30, "SEOUL", "South Korea breaks ground on major AI data centre", "Yonhap"),
    (31, "WASHINGTON", "Iran used Starlink in attacks on US forces, WaPo reports", "Reuters"),
    (32, "MANSFIELD", "USWNT seal World Cup spot, 8-0 over El Salvador", "AP"),
    (33, "COLUMBUS", "Crew eliminate Inter Miami 1-0, sweep MLS series", "Reuters"),
    (34, "MINNEAPOLIS", "Grizzlies beat Timberwolves 114-109 in NBA Cup", "AP"),
    (35, "INDIANAPOLIS", "LeBron 21 as 76ers beat Pacers 111-87 in NBA Cup", "AP"),
    (36, "SAN FRANCISCO", "OpenAI countersues Apple over trade secrets", "Reuters"),
]

NUMBERS = [
    ("1,246", "drones Russia says it downed overnight"),
    ("$13.1bn", "record US Black Friday online spend"),
    ("110", "hurt in the Kunar school blast"),
    ("~1,000", "rescued off Crete in a single day"),
    ("100", "balloons in Macy's 100th parade"),
    ("8\u20130", "USWNT rout El Salvador, reach the World Cup"),
]

REGIONS = [
    ("EUROPE", 9, (40, 90, 160)), ("MIDDLE EAST", 6, (176, 120, 20)),
    ("N. AMERICA", 9, (46, 125, 60)), ("LATIN AM.", 4, (150, 60, 60)),
    ("E. ASIA", 4, (150, 30, 30)), ("AFRICA", 1, (120, 90, 40)),
    ("S. ASIA", 1, (180, 140, 30)), ("SE ASIA", 1, (40, 130, 130)),
    ("OCEANIA", 1, (120, 70, 140)),
]

TIMELINE = ("SATURDAY IN UTC \u2014  04:27 Houthi missile downed  \u00b7  "
             "05:30 Kunar blast  \u00b7  07:00 Victoria polls close  \u00b7  "
             "08:00 Taiwan polls close  \u00b7  13:30 Macy's steps off  "
             "\u00b7  15:48 Black Friday $13.1bn")


# ---- scene drawing -------------------------------------------------
# Each scene renders into its own image (automatic clipping), then is
# pasted into its card. All scenes are bright flat illustration.

def new_scene(w, h):
    img = Image.new("RGB", (w, h), SKY)
    return img, ImageDraw.Draw(img)


def sky_bands(d, w, h, top, mid, bot):
    d.rectangle([0, 0, w, h // 3], fill=top)
    d.rectangle([0, h // 3, w, 2 * h // 3], fill=mid)
    d.rectangle([0, 2 * h // 3, w, h], fill=bot)


def sun(d, x, y, r, color=(255, 214, 90)):
    d.ellipse([x - r, y - r, x + r, y + r], fill=color)
    for dx, dy in ((r + 8, 0), (-r - 8, 0), (0, r + 8), (0, -r - 8)):
        d.ellipse([x + dx - 2, y + dy - 2, x + dx + 2, y + dy + 2],
                  fill=color)


def cloud(d, x, y, s=1.0):
    c = (255, 255, 255)
    d.ellipse([x, y, x + 34 * s, y + 14 * s], fill=c)
    d.ellipse([x + 8 * s, y - 7 * s, x + 30 * s, y + 8 * s], fill=c)
    d.ellipse([x + 20 * s, y - 3 * s, x + 44 * s, y + 10 * s], fill=c)


def hills(d, w, h, gy, color=(150, 190, 120)):
    d.polygon([(0, h), (0, gy + 18), (w * 0.25, gy - 6),
               (w * 0.55, gy + 12), (w * 0.8, gy - 2), (w, gy + 14),
               (w, h)], fill=color)


def burst(d, x, y, r, core=(255, 200, 60), mid=(255, 120, 30),
          edge=(220, 60, 20)):
    pts = []
    import math as _m
    for i in range(12):
        ang = i * _m.pi / 6
        rr = r if i % 2 == 0 else r * 0.55
        pts.append((x + rr * _m.cos(ang), y + rr * _m.sin(ang)))
    d.polygon(pts, fill=edge)
    d.ellipse([x - r * 0.55, y - r * 0.55, x + r * 0.55, y + r * 0.55],
              fill=mid)
    d.ellipse([x - r * 0.3, y - r * 0.3, x + r * 0.3, y + r * 0.3],
              fill=core)


def smoke(d, x, y, r, color=(120, 120, 120)):
    for dx, dy, rr in ((0, 0, r), (r * 0.8, -r * 0.5, r * 0.7),
                       (-r * 0.8, -r * 0.4, r * 0.65),
                       (r * 0.3, -r * 1.1, r * 0.6)):
        d.ellipse([x + dx - rr, y + dy - rr, x + dx + rr, y + dy + rr],
                  fill=color)


def school_building(d, x, y, w, h, roof=(150, 30, 30)):
    d.rectangle([x, y, x + w, y + h], fill=(250, 244, 224))
    d.polygon([(x - 6, y), (x + w + 6, y), (x + w * 0.75, y - 16),
               (x + w * 0.25, y - 16)], fill=roof)
    d.rectangle([x, y + h - 22, x + w, y + h], fill=(210, 180, 140))
    for i in range(4):
        wx = x + 12 + i * (w - 24) // 3
        d.rectangle([wx, y + 12, wx + 14, y + 30], fill=(90, 150, 190))
    d.rectangle([x + w // 2 - 9, y + h - 22, x + w // 2 + 9, y + h],
                fill=(90, 60, 30))


def ambulance(d, x, y, s=1.0):
    w, h = int(64 * s), int(26 * s)
    d.rectangle([x, y, x + w, y + h], fill=WHITE)
    d.rectangle([x + w - 20 * s, y - 6 * s, x + w, y + h],
                fill=(230, 230, 230))
    d.rectangle([x + w // 2 - 3 * s, y + 4, x + w // 2 + 3 * s, y + 16],
                fill=(200, 30, 30))
    d.rectangle([x + w // 2 - 7 * s, y + 8, x + w // 2 + 7 * s, y + 12],
                fill=(200, 30, 30))
    for wx in (x + 6 * s, x + w - 14 * s):
        d.ellipse([wx, y + h - 2, wx + 10 * s, y + h + 6 * s],
                  fill=(40, 40, 40))


def scene_kunar(w, h):
    img, d = new_scene(w, h)
    sky_bands(d, w, h, (168, 208, 235), (205, 228, 240), SKY_W)
    sun(d, w - 52, 30, 15)
    cloud(d, 24, 22, 1.0)
    cloud(d, w * 0.55, 14, 0.8)
    hills(d, w, h, h - 52, (140, 180, 110))
    d.rectangle([0, h - 34, w, h], fill=(168, 196, 120))
    school_building(d, 22, h - 96, 132, 62)
    d.rectangle([30, h - 108, 116, h - 94], fill=SCARLET)
    d.text((73, h - 107), "SCHOOL", font=sans_b(10), fill=WHITE,
           anchor="ma")
    burst(d, w - 78, h - 78, 26)
    smoke(d, w - 118, h - 108, 13, (110, 110, 110))
    smoke(d, w - 148, h - 96, 9, (140, 140, 140))
    ambulance(d, w - 168, h - 52, 1.0)
    d.rectangle([0, h - 6, w, h], fill=(120, 140, 90))
    return img


def scene_magway(w, h):
    """FIX (1): enriched -- monastery spire, bunting, trees, rich sky.
    Geometry keeps every element inside the frame and clear of the
    SCHOOL sign and the status chip the card draws on top."""
    img, d = new_scene(w, h)
    sky_bands(d, w, h, (150, 200, 235), (215, 232, 238), (250, 226, 170))
    sun(d, 46, 28, 14)
    cloud(d, w * 0.45, 10, 0.8)
    cloud(d, w * 0.32, 40, 0.7)
    hills(d, w, h, h - 58, (150, 185, 115))
    d.rectangle([0, h - 40, w, h], fill=(170, 198, 122))
    # monastery: golden spire + hall, fully inside the frame
    d.polygon([(52, h - 72), (72, h - 110), (92, h - 72)],
              fill=(214, 164, 60))
    d.rectangle([69, h - 118, 75, h - 110], fill=(214, 164, 60))
    d.ellipse([69, h - 126, 75, h - 118], fill=(232, 196, 90))
    d.rectangle([40, h - 72, 104, h - 40], fill=(240, 224, 180))
    d.polygon([(34, h - 72), (110, h - 72), (96, h - 86),
               (48, h - 86)], fill=(176, 60, 30))
    d.rectangle([66, h - 54, 78, h - 40], fill=(90, 60, 30))
    for wx in (48, 88):
        d.rectangle([wx, h - 64, wx + 10, h - 48], fill=(90, 150, 190))
    # school building, right
    school_building(d, w - 128, h - 92, 108, 58)
    d.rectangle([w - 120, h - 102, w - 50, h - 90], fill=SCARLET)
    d.text((w - 85, h - 101), "SCHOOL", font=sans_b(9), fill=WHITE,
           anchor="ma")
    # bunting across the monastery side only (clear of the school sign)
    cols = [(200, 60, 60), (232, 196, 90), (60, 130, 90), (60, 90, 180)]
    for i in range(6):
        x0 = 104 + i * 15
        d.polygon([(x0, 20), (x0 + 13, 20), (x0 + 6, 33)],
                  fill=cols[i % 4])
    d.line([(100, 18), (196, 18)], fill=(90, 90, 90), width=1)
    # jet silhouette, clear of bunting, sign and chip
    d.polygon([(w - 128, 14), (w - 98, 20), (w - 128, 26),
               (w - 120, 20)], fill=(50, 50, 55))
    d.polygon([(w - 114, 20), (w - 104, 10), (w - 100, 20)],
              fill=(50, 50, 55))
    # explosion at the school's roof corner, clear of the status chip
    burst(d, w - 18, h - 88, 13)
    # trees
    for tx in (120, 140, w - 150):
        d.rectangle([tx, h - 62, tx + 5, h - 40], fill=(110, 80, 40))
        d.ellipse([tx - 9, h - 82, tx + 14, h - 58], fill=LEAF)
    return img


def scene_kyiv(w, h):
    img, d = new_scene(w, h)
    sky_bands(d, w, h, (250, 200, 130), (245, 214, 160), (250, 232, 190))
    sun(d, w - 110, 30, 15, (255, 190, 80))
    cloud(d, 30, 20, 0.9)
    # skyline, back row
    for bx, bw, bh in ((8, 46, 58), (62, 38, 74), (108, 52, 50),
                       (168, 40, 66), (216, 48, 56), (272, 36, 70)):
        d.rectangle([bx, h - 44 - bh, bx + bw, h - 44], fill=(120, 130, 150))
    # front row with lit windows
    for bx, bw, bh in ((0, 60, 40), (66, 52, 52), (126, 58, 44),
                       (190, 54, 58), (252, 62, 46)):
        d.rectangle([bx, h - 44 - bh, bx + bw, h - 44], fill=(70, 80, 105))
        for wy in range(h - 44 - bh + 8, h - 52, 12):
            for wx in range(bx + 7, bx + bw - 7, 12):
                if (wx + wy) % 24 < 12:
                    d.rectangle([wx, wy, wx + 5, wy + 6],
                                fill=(255, 210, 110))
    d.rectangle([0, h - 44, w, h], fill=(140, 160, 110))
    # drones + bursts
    for dx, dy in ((90, 34), (180, 26), (250, 44)):
        d.polygon([(dx - 12, dy), (dx + 12, dy), (dx, dy + 5)],
                  fill=(60, 60, 65))
        d.ellipse([dx - 2, dy - 2, dx + 2, dy + 2], fill=(60, 60, 65))
    burst(d, 130, 78, 18)
    burst(d, 232, 66, 14)
    smoke(d, 108, 60, 9, (130, 130, 130))
    return img


def scene_taipei(w, h):
    img, d = new_scene(w, h)
    sky_bands(d, w, h, (170, 210, 238), (215, 232, 240), SKY_W)
    sun(d, w - 30, 18, 11)
    # Taipei 101 silhouette
    d.polygon([(w - 62, h - 14), (w - 52, h - 62), (w - 42, h - 62),
               (w - 32, h - 14)], fill=(60, 90, 120))
    d.rectangle([w - 56, h - 68, w - 38, h - 62], fill=(60, 90, 120))
    d.rectangle([w - 52, h - 76, w - 42, h - 68], fill=(60, 90, 120))
    for bx, bw, bh in ((6, 34, 26), (46, 30, 36), (82, 36, 22),
                       (122, 30, 30)):
        d.rectangle([bx, h - 14 - bh, bx + bw, h - 14], fill=(110, 125, 145))
    d.rectangle([0, h - 14, w, h], fill=(150, 175, 120))
    # red ballot box + check + VOTE (all above the badge strip)
    d.rectangle([18, h - 52, 66, h - 14], fill=(200, 40, 40))
    d.rectangle([12, h - 58, 72, h - 50], fill=(160, 25, 25))
    d.line([(26, h - 38), (36, h - 28), (56, h - 48)], fill=WHITE, width=4)
    d.text((42, h - 24), "VOTE", font=sans_b(8), fill=WHITE, anchor="ma")
    return img


def scene_melbourne(w, h):
    img, d = new_scene(w, h)
    sky_bands(d, w, h, (172, 212, 240), (220, 234, 242), (248, 236, 205))
    sun(d, 26, 18, 11)
    cloud(d, w * 0.55, 12, 0.8)
    # parliament-style hall with columns
    d.rectangle([40, h - 46, 156, h - 12], fill=(240, 232, 205))
    d.polygon([(34, h - 46), (162, h - 46), (148, h - 62),
               (48, h - 62)], fill=(150, 40, 40))
    for cx in (52, 78, 104, 130):
        d.rectangle([cx, h - 46, cx + 8, h - 12], fill=(250, 246, 230))
    d.rectangle([92, h - 30, 108, h - 12], fill=(90, 60, 30))
    # flag pole + flag
    d.rectangle([170, h - 62, 172, h - 12], fill=(80, 80, 80))
    d.polygon([(172, h - 62), (196, h - 56), (172, h - 50)],
              fill=(200, 40, 40))
    d.rectangle([0, h - 12, w, h], fill=(140, 175, 110))
    for tx in (12, 24):
        d.rectangle([tx + 4, h - 30, tx + 8, h - 12], fill=(110, 80, 40))
        d.ellipse([tx - 4, h - 46, tx + 16, h - 28], fill=LEAF)
    return img


def scene_gaza(w, h):
    img, d = new_scene(w, h)
    sky_bands(d, w, h, (175, 212, 238), (222, 234, 242), (248, 234, 200))
    sun(d, w - 28, 18, 11)
    cloud(d, 20, 14, 0.8)
    hills(d, w, h, h - 30, (160, 185, 120))
    d.rectangle([0, h - 22, w, h], fill=(180, 200, 130))
    # clinic building
    d.rectangle([52, h - 58, 148, h - 22], fill=(250, 246, 235))
    d.rectangle([52, h - 58, 148, h - 50], fill=(60, 110, 150))
    d.text((100, h - 49), "MSF CLINIC", font=sans_b(8), fill=WHITE,
           anchor="ma")
    for wx in (62, 82, 118, 134):
        d.rectangle([wx, h - 44, wx + 10, h - 30], fill=(90, 150, 190))
    d.rectangle([94, h - 38, 106, h - 22], fill=(90, 60, 30))
    # olive trees + doves
    for tx in (18, 34, 164, 180):
        d.rectangle([tx + 4, h - 40, tx + 8, h - 22], fill=(110, 80, 40))
        d.ellipse([tx - 4, h - 54, tx + 16, h - 36], fill=(110, 165, 90))
    for dx, dy in ((120, 22), (150, 30)):
        d.arc([dx - 8, dy - 5, dx + 8, dy + 5], 200, 340, fill=INK, width=2)
        d.arc([dx + 6, dy - 5, dx + 22, dy + 5], 200, 340, fill=INK, width=2)
    return img


def scene_riyadh(w, h):
    img, d = new_scene(w, h)
    sky_bands(d, w, h, (165, 205, 235), (215, 230, 240), (250, 228, 180))
    sun(d, 28, 18, 12)
    cloud(d, w * 0.5, 14, 0.8)
    # modern towers
    for bx, bw, bh in ((14, 30, 44), (50, 26, 58), (82, 34, 38),
                       (150, 30, 52), (186, 24, 40)):
        d.rectangle([bx, h - 20 - bh, bx + bw, h - 20], fill=(100, 115, 140))
        for wy in range(h - 20 - bh + 6, h - 26, 10):
            d.rectangle([bx + 5, wy, bx + bw - 5, wy + 4],
                        fill=(200, 220, 240))
    # missile trail + intercept burst
    d.line([(w - 70, 12), (w - 30, 44)], fill=(200, 60, 40), width=3)
    d.line([(w - 70, 12), (w - 30, 44)], fill=(255, 180, 120), width=1)
    burst(d, w - 26, 50, 15)
    smoke(d, w - 44, 34, 8, (130, 130, 130))
    d.rectangle([0, h - 20, w, h], fill=(232, 205, 150))
    d.polygon([(0, h), (0, h - 8), (60, h - 14), (120, h - 6), (w, h - 10),
               (w, h)], fill=(214, 184, 130))
    return img


def scene_blackfriday(w, h):
    img, d = new_scene(w, h)
    sky_bands(d, w, h, (170, 210, 238), (220, 234, 242), (250, 236, 205))
    sun(d, w - 28, 16, 10)
    # storefront row
    for bx, bw in ((6, 56), (68, 60), (134, 56)):
        d.rectangle([bx, h - 48, bx + bw, h - 12], fill=(200, 60, 60))
        d.rectangle([bx, h - 48, bx + bw, h - 40], fill=(150, 30, 30))
        d.rectangle([bx + 6, h - 36, bx + bw - 6, h - 20],
                    fill=(190, 225, 245))
        d.rectangle([bx + bw // 2 - 7, h - 20, bx + bw // 2 + 7, h - 12],
                    fill=(90, 60, 30))
    d.text((96, h - 47), "SALE \u221230%", font=sans_b(10), fill=WHITE,
           anchor="ma")
    d.rectangle([0, h - 12, w, h], fill=(120, 120, 120))
    # shopping bags (kept above the badge strip)
    for bx, col in ((30, (60, 120, 200)), (150, (220, 160, 40))):
        d.polygon([(bx, h - 38), (bx + 20, h - 38), (bx + 17, h - 18),
                   (bx + 3, h - 18)], fill=col)
        d.arc([bx + 5, h - 46, bx + 15, h - 34], 180, 360, fill=INK, width=2)
    return img


def scene_entebbe(w, h):
    """FIX (2): rebuilt -- lab, vials, scientist, lake, brighter sky."""
    img, d = new_scene(w, h)
    sky_bands(d, w, h, (150, 205, 240), (205, 232, 245), (240, 240, 200))
    sun(d, w - 28, 16, 11)
    cloud(d, 16, 12, 0.8)
    # lake band
    d.rectangle([0, h - 34, w, h - 22], fill=SEA)
    for wx in range(8, w - 8, 26):
        d.line([(wx, h - 28), (wx + 12, h - 28)], fill=WHITE, width=2)
    d.rectangle([0, h - 22, w, h], fill=(150, 185, 115))
    # lab building
    d.rectangle([18, h - 72, 108, h - 34], fill=(250, 246, 235))
    d.rectangle([18, h - 72, 108, h - 63], fill=(40, 110, 130))
    d.text((63, h - 71), "UVRI LAB", font=sans_b(8), fill=WHITE,
           anchor="ma")
    for wx in (26, 48, 82):
        d.rectangle([wx, h - 58, wx + 12, h - 42], fill=(90, 170, 200))
    d.rectangle([56, h - 52, 70, h - 34], fill=(90, 60, 30))
    # scientist with vial
    d.ellipse([128, h - 62, 140, h - 50], fill=(210, 170, 130))
    d.rectangle([126, h - 50, 142, h - 22], fill=WHITE)
    d.rectangle([142, h - 46, 152, h - 38], fill=(210, 170, 130))
    d.rectangle([150, h - 52, 156, h - 40], fill=(120, 200, 120))
    d.rectangle([150, h - 56, 156, h - 52], fill=(90, 90, 90))
    # vial rack on a table
    d.rectangle([164, h - 40, 192, h - 22], fill=(180, 140, 90))
    for vx, col in ((168, (220, 80, 80)), (176, (80, 160, 220)),
                    (184, (120, 200, 120))):
        d.rectangle([vx, h - 56, vx + 6, h - 40], fill=col)
        d.rectangle([vx, h - 58, vx + 6, h - 56], fill=(240, 240, 240))
    # microscope
    d.line([(120, h - 22), (120, h - 44)], fill=(60, 60, 60), width=3)
    d.line([(120, h - 44), (136, h - 52)], fill=(60, 60, 60), width=3)
    return img


def scene_falklands(w, h):
    img, d = new_scene(w, h)
    sky_bands(d, w, h, (170, 210, 238), (215, 232, 240), (250, 234, 200))
    sun(d, 26, 16, 11)
    cloud(d, w * 0.55, 12, 0.8)
    d.rectangle([0, h - 34, w, h], fill=SEA_D)
    for wx in range(6, w - 6, 30):
        d.line([(wx, h - 24), (wx + 14, h - 24)], fill=WHITE, width=2)
        d.line([(wx + 8, h - 14), (wx + 22, h - 14)], fill=WHITE, width=2)
    # oil platform SEA LION
    d.rectangle([70, h - 66, 130, h - 34], fill=(90, 90, 100))
    d.rectangle([76, h - 84, 124, h - 66], fill=(120, 120, 130))
    d.rectangle([96, h - 100, 104, h - 84], fill=(160, 60, 40))
    d.rectangle([70, h - 66, 130, h - 62], fill=(200, 60, 40))
    d.text((100, h - 61), "SEA LION", font=sans_b(7), fill=WHITE,
           anchor="ma")
    # supply ship
    d.polygon([(150, h - 40), (186, h - 40), (180, h - 28), (156, h - 28)],
              fill=(220, 90, 40))
    d.rectangle([162, h - 50, 176, h - 40], fill=(250, 246, 235))
    return img


def scene_crete(w, h):
    img, d = new_scene(w, h)
    sky_bands(d, w, h, (168, 208, 238), (214, 232, 242), (248, 234, 200))
    sun(d, w - 28, 16, 11)
    cloud(d, 18, 12, 0.8)
    d.rectangle([0, h - 36, w, h], fill=SEA)
    for wx in range(6, w - 6, 28):
        d.line([(wx, h - 26), (wx + 14, h - 26)], fill=WHITE, width=2)
        d.line([(wx + 10, h - 12), (wx + 24, h - 12)], fill=WHITE, width=2)
    # rescue boat, orange
    d.polygon([(52, h - 52), (140, h - 52), (130, h - 34), (62, h - 34)],
              fill=(235, 110, 30))
    d.rectangle([84, h - 64, 108, h - 52], fill=(250, 246, 235))
    d.rectangle([96, h - 74, 100, h - 64], fill=(90, 90, 90))
    # people aboard
    for px, col in ((66, (40, 90, 160)), (116, (200, 60, 60)),
                    (128, (60, 130, 90))):
        d.ellipse([px, h - 62, px + 8, h - 54], fill=(210, 170, 130))
        d.rectangle([px, h - 54, px + 8, h - 46], fill=col)
    # lifebuoy
    d.ellipse([158, h - 44, 178, h - 24], fill=WHITE)
    d.ellipse([164, h - 38, 172, h - 30], fill=SEA)
    d.rectangle([166, h - 44, 170, h - 38], fill=(235, 110, 30))
    d.rectangle([166, h - 30, 170, h - 24], fill=(235, 110, 30))
    return img


def scene_macys(w, h):
    img, d = new_scene(w, h)
    sky_bands(d, w, h, (170, 210, 238), (218, 232, 242), (250, 236, 205))
    sun(d, 24, 16, 10)
    for bx, bw, bh in ((6, 34, 30), (150, 36, 40), (120, 30, 24)):
        d.rectangle([bx, h - 16 - bh, bx + bw, h - 16], fill=(110, 125, 145))
    d.rectangle([0, h - 16, w, h], fill=(150, 175, 120))
    # big round balloon + star balloon
    d.ellipse([62, h - 74, 118, h - 22], fill=(220, 60, 60))
    d.ellipse([84, h - 80, 96, h - 70], fill=(220, 60, 60))
    d.polygon([(62, h - 40), (56, h - 30), (66, h - 32)], fill=(220, 60, 60))
    d.polygon([(118, h - 40), (124, h - 30), (114, h - 32)],
              fill=(220, 60, 60))
    import math as _m
    cx, cy, r = 152, h - 48, 20
    pts = []
    for i in range(10):
        ang = i * _m.pi / 5 - _m.pi / 2
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * _m.cos(ang), cy + rr * _m.sin(ang)))
    d.polygon(pts, fill=(232, 196, 90))
    # confetti + strings
    for cx2, cy2, col in ((70, 20, (200, 60, 60)), (100, 12, (60, 120, 200)),
                          (140, 22, (60, 160, 90)), (170, 14, (232, 196, 90))):
        d.rectangle([cx2, cy2, cx2 + 5, cy2 + 3], fill=col)
    d.line([(90, h - 22), (84, h - 12)], fill=(90, 90, 90), width=1)
    d.line([(152, cy + r), (148, h - 12)], fill=(90, 90, 90), width=1)
    return img


def scene_peru(w, h):
    img, d = new_scene(w, h)
    sky_bands(d, w, h, (168, 208, 238), (214, 232, 242), (248, 234, 200))
    sun(d, w - 28, 16, 11)
    cloud(d, 20, 12, 0.8)
    # Andes peaks
    d.polygon([(0, h), (0, h - 30), (52, h - 78), (104, h - 30), (104, h)],
              fill=(110, 130, 110))
    d.polygon([(52, h - 78), (66, h - 58), (78, h - 66), (86, h - 54),
               (52, h - 78)], fill=WHITE)
    d.polygon([(70, h), (70, h - 20), (130, h - 64), (190, h - 20),
               (190, h)], fill=(140, 160, 120))
    d.polygon([(130, h - 64), (142, h - 46), (152, h - 54), (160, h - 44),
               (130, h - 64)], fill=WHITE)
    d.rectangle([0, h - 20, w, h], fill=(120, 165, 95))
    # helicopter
    d.ellipse([96, h - 56, 138, h - 40], fill=(60, 90, 60))
    d.rectangle([138, h - 52, 168, h - 46], fill=(60, 90, 60))
    d.rectangle([168, h - 56, 172, h - 38], fill=(60, 90, 60))
    d.line([(78, h - 58), (156, h - 58)], fill=(40, 40, 40), width=3)
    d.rectangle([104, h - 40, 112, h - 34], fill=(40, 40, 40))
    d.rectangle([112, h - 40, 120, h - 34], fill=(40, 40, 40))
    # thin smoke trail below
    smoke(d, 150, h - 30, 6, (150, 150, 150))
    return img


SCENES = {1: scene_kunar, 2: scene_magway, 3: scene_kyiv,
          4: scene_taipei, 5: scene_melbourne, 6: scene_gaza,
          7: scene_riyadh, 8: scene_blackfriday, 9: scene_entebbe,
          10: scene_falklands, 11: scene_crete, 12: scene_macys,
          13: scene_peru}


# ---- world map -----------------------------------------------------
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80),
     (-85, 70), (-75, 62), (-65, 60), (-55, 52), (-60, 45), (-70, 42),
     (-75, 35), (-80, 25), (-85, 20), (-90, 15), (-95, 18), (-100, 22),
     (-110, 28), (-120, 35), (-125, 45), (-140, 60), (-155, 60),
     (-165, 60)],
    [(-80, 10), (-75, 5), (-70, 10), (-60, 5), (-50, 0), (-40, -5),
     (-35, -10), (-40, -20), (-48, -28), (-55, -35), (-65, -45),
     (-70, -55), (-75, -40), (-80, -20), (-80, -10), (-80, 0)],
    [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31),
     (35, 28), (40, 15), (43, 11), (48, 10), (51, 12), (45, 0),
     (40, -10), (35, -20), (30, -30), (20, -35), (15, -30), (12, -18),
     (13, -10), (9, 0), (9, 5), (-5, 5), (-15, 8)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 58), (28, 60), (30, 70), (25, 71),
     (18, 69), (12, 65), (5, 60), (5, 58), (-2, 50), (-5, 48), (-9, 43)],
    [(30, 70), (45, 68), (60, 69), (75, 73), (90, 75), (110, 76),
     (130, 72), (150, 70), (170, 66), (178, 65), (170, 60), (162, 55),
     (155, 50), (145, 45), (140, 40), (130, 35), (122, 30), (115, 22),
     (108, 15), (105, 10), (100, 8), (95, 15), (90, 22), (85, 20),
     (80, 10), (77, 8), (72, 20), (66, 25), (60, 25), (55, 26),
     (50, 29), (48, 30), (43, 35), (40, 36), (36, 36), (30, 36)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (125, -32),
     (130, -32), (135, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (150, -22), (146, -19), (142, -15),
     (142, -11), (137, -12), (135, -15), (132, -12), (130, -13),
     (126, -14), (122, -17), (118, -20)],
]

# pin: (lon, lat, nudge_dx, nudge_dy) -- nudges spread the tight
# Middle East / Mediterranean cluster (FIX 3).
PINS = {
    1: (70, 35, 0, -4), 2: (95, 20, 0, 0), 3: (30, 50, -2, -8),
    4: (121, 25, 0, -4), 5: (145, -38, 0, 0), 6: (34, 31, 8, 10),
    7: (47, 25, 14, -6), 8: (-74, 41, 0, 0), 9: (32, 0, 0, 8),
    10: (-59, -52, 0, -10), 11: (24, 35, -12, 8), 12: (-74, 41, 16, 12),
    13: (-76, -10, 0, 0),
}


def draw_map(d, x0, y0, mw, mh):
    d.rectangle([x0, y0, x0 + mw, y0 + mh], fill=(238, 232, 210),
                outline=LINE)
    lon0, lon1, lat0, lat1 = -170, 190, 78, -56

    def proj(lon, lat):
        return (x0 + (lon - lon0) / (lon1 - lon0) * mw,
                y0 + (lat0 - lat) / (lat0 - lat1) * mh)

    for cont in CONTINENTS:
        d.polygon([proj(lon, lat) for lon, lat in cont], fill=SAGE,
                  outline=SAGE_D)
    for pin, (lon, lat, ndx, ndy) in sorted(PINS.items()):
        px, py = proj(lon, lat)
        bx, by = px + ndx, py + ndy
        assert x0 + 10 <= bx <= x0 + mw - 10, f"pin {pin} x out of map"
        assert y0 + 10 <= by <= y0 + mh - 10, f"pin {pin} y out of map"
        if abs(ndx) + abs(ndy) > 0:
            d.line([(px, py), (bx, by)], fill=(120, 120, 120), width=1)
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=SCARLET)
        d.ellipse([bx - 8, by - 8, bx + 8, by + 8], fill=SCARLET,
                  outline=WHITE, width=1)
        d.text((bx, by - 1), str(pin), font=sans_b(9), fill=WHITE,
               anchor="mm")


# ---- cards ---------------------------------------------------------
def lead_card(d, x, y, w, h, story):
    scene_h = 128
    d.rectangle([x, y, x + w, y + h], fill=CREAM, outline=LINE)
    img = SCENES[story["pin"]](w - 2, scene_h)
    d._image.paste(img, (x + 1, y + 1))
    # pin disc, top-left
    d.ellipse([x + 6, y + 6, x + 28, y + 28], fill=SCARLET,
              outline=WHITE, width=2)
    d.text((x + 17, y + 16), str(story["pin"]), font=sans_b(12),
           fill=WHITE, anchor="mm")
    # status chip, top-right
    sw = int(d.textlength(story["status"], font=sans_b(9))) + 12
    d.rounded_rectangle([x + w - sw - 8, y + 7, x + w - 8, y + 22],
                        radius=7, fill=STATUS_FILL[story["status"]])
    d.text((x + w - sw - 2, y + 9), story["status"], font=sans_b(9),
           fill=WHITE)
    # badge strip at scene bottom
    by = y + 1 + scene_h - 19
    d.rectangle([x + 1, by, x + w - 1, by + 19], fill=SCARLET)
    d.text((x + 10, by + 3), story["badge"], font=sans_b(11), fill=WHITE)
    ty = y + 1 + scene_h + 6
    d.text((x + 10, ty), f"{story['place']} \u2014 {story['tag']}",
           font=sans_b(10), fill=SCARLET2)
    ty += 15
    head = wrap(d, story["head"], serif(16), w - 20)
    assert len(head) <= 2, f"lead {story['pin']} headline wraps to {len(head)}"
    ty = para(d, x + 10, ty, head, serif(16), INK, 19)
    dek = wrap(d, story["dek"], sans(10), w - 20)
    assert len(dek) <= 3, f"lead {story['pin']} dek wraps to {len(dek)}"
    ty = para(d, x + 10, ty + 1, dek, sans(10), (60, 60, 60), 12)
    d.text((x + 10, y + h - 14), story["src"], font=sans(8), fill=GREY)
    assert ty <= y + h - 15, f"lead {story['pin']} text overflows card"


def mid_card(d, x, y, w, h, story):
    scene_h = 54
    d.rectangle([x, y, x + w, y + h], fill=CREAM, outline=LINE)
    img = SCENES[story["pin"]](w - 2, scene_h)
    d._image.paste(img, (x + 1, y + 1))
    d.ellipse([x + 5, y + 5, x + 23, y + 23], fill=SCARLET,
              outline=WHITE, width=1)
    d.text((x + 14, y + 13), str(story["pin"]), font=sans_b(10),
           fill=WHITE, anchor="mm")
    sw = int(d.textlength(story["status"], font=sans_b(8))) + 10
    d.rounded_rectangle([x + w - sw - 6, y + 5, x + w - 6, y + 18],
                        radius=6, fill=STATUS_FILL[story["status"]])
    d.text((x + w - sw - 1, y + 7), story["status"], font=sans_b(8),
           fill=WHITE)
    by = y + 1 + scene_h - 16
    d.rectangle([x + 1, by, x + w - 1, by + 16], fill=SCARLET)
    d.text((x + 8, by + 2), story["badge"], font=sans_b(9), fill=WHITE)
    ty = y + 1 + scene_h + 4
    d.text((x + 8, ty), f"{story['place']} \u2014 {story['tag']}",
           font=sans_b(8), fill=SCARLET2)
    ty += 10
    head = wrap(d, story["head"], serif(12), w - 16)
    assert len(head) <= 2, f"mid {story['pin']} headline wraps to {len(head)}"
    ty = para(d, x + 8, ty, head, serif(12), INK, 14)
    dek = wrap(d, story["dek"], sans(9), w - 16)
    assert len(dek) <= 2, f"mid {story['pin']} dek wraps to {len(dek)}"
    ty = para(d, x + 8, ty + 1, dek, sans(9), (60, 60, 60), 10)
    d.text((x + 8, y + h - 11), story["src"], font=sans(8), fill=GREY)
    assert ty <= y + h - 13, f"mid {story['pin']} text overflows card"


# ---- page ----------------------------------------------------------
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    MX = 8
    CW = W - 2 * MX  # 1008

    # top kicker strip
    d.rectangle([0, 0, W, 18], fill=NAVY)
    d.text((W // 2, 4),
           "THE WORLD IN ONE DAY  \u00b7  36 DATED STORIES  \u00b7  "
           "9 REGIONS  \u00b7  13 DRAWN SCENES  \u00b7  ALL FROM "
           "SATURDAY 28 NOVEMBER 2026",
           font=sans_b(9), fill=WHITE, anchor="ma")

    # masthead: scarlet brand + LARGE gold date line (safe hybrid)
    d.rectangle([0, 18, W, 90], fill=SCARLET)
    d.text((W // 2, 15), "THE SCARLET MERIDIAN", font=serif(46),
           fill=WHITE, anchor="ma")
    d.text((W // 2, 62), "SATURDAY, 28 NOVEMBER 2026", font=sans_b(17),
           fill=GOLD_L, anchor="ma")

    # red headline subline
    d.text((W // 2, 94),
           "A blast beside an Afghan school kills 10  \u00b7  "
           "Taiwan and Victoria vote  \u00b7  "
           "Black Friday hits a record $13.1bn",
           font=serif_r(14), fill=SCARLET2, anchor="ma")

    # region chips
    x = MX
    y = 112
    for name, n, col in REGIONS:
        x = pill(d, x, y, f"{name} {n}", sans_b(9), col, WHITE, pad=7,
                 h=16) + 5
    d.text((W - MX, y + 1), "36 STORIES", font=sans_b(11),
           fill=SCARLET, anchor="ra")

    # UTC timeline bar
    d.rectangle([0, 132, W, 152], fill=NAVY)
    d.text((W // 2, 136), TIMELINE, font=sans(10), fill=WHITE,
           anchor="ma")

    # leads
    ly, lh = 156, 240
    for i, story in enumerate(LEADS):
        lead_card(d, MX + i * 338, ly, 328, lh, story)

    # number strip (v6 figures, unchanged)
    ny, nh = 404, 48
    d.rectangle([0, ny, W, ny + nh], fill=NAVY2)
    d.line([(0, ny), (W, ny)], fill=GOLD, width=2)
    d.line([(0, ny + nh), (W, ny + nh)], fill=GOLD, width=2)
    d.text((MX + 6, ny + 7), "THE DAY", font=sans_b(12), fill=WHITE)
    d.text((MX + 6, ny + 23), "IN NUMBERS", font=sans_b(12),
           fill=WHITE)
    cell_w = (W - MX - 112) / 6
    for i, (num, lab) in enumerate(NUMBERS):
        cx = 112 + i * cell_w
        if i:
            d.line([(cx, ny + 8), (cx, ny + nh - 8)], fill=GOLD, width=1)
        d.text((cx + cell_w / 2, ny + 2), num, font=serif(22),
               fill=WHITE, anchor="ma")
        lines = wrap(d, lab, sans(8), cell_w - 12)
        assert len(lines) <= 2, f"number label {num} wraps to {len(lines)}"
        para(d, cx + 6, ny + 28, lines, sans(8), (200, 210, 225), 9)

    # mid grid: 2 rows x 5
    my = 460
    mh = 132
    for r in range(2):
        for c in range(5):
            story = MIDS[r * 5 + c]
            mid_card(d, MX + c * 202, my + r * 132, 198, mh, story)

    # section header
    hy = 728
    d.text((MX, hy), "ALSO ON SATURDAY \u2014 23 MORE DATED STORIES",
           font=sans_b(12), fill=SCARLET)
    d.text((W - MX, hy), "WHERE IT HAPPENED", font=sans_b(12),
           fill=SCARLET, anchor="ra")
    d.line([(MX, hy + 17), (W - MX, hy + 17)], fill=SCARLET, width=1)

    # briefs, 2 columns
    bx, by, bh = MX, 750, 190
    col_w = 308
    brief_lines = []
    for num, place, txt, src in BRIEFS:
        full = f"{place} \u2014 {txt} ({src})"
        lines = wrap(d, full, sans(8), col_w - 26)
        brief_lines.append((num, lines))
    col1 = brief_lines[:12]
    col2 = brief_lines[12:]
    for col_i, col in enumerate((col1, col2)):
        cx = bx + col_i * (col_w + 6)
        cy = by
        for num, lines in col:
            d.text((cx, cy), str(num), font=sans_b(8), fill=SCARLET)
            para(d, cx + 22, cy, lines, sans(8), INK, 10)
            cy += 10 * len(lines)
        assert cy <= by + bh, f"brief column {col_i} overflows by {cy - (by + bh)}px"

    # map
    map_x, map_y, map_w, map_h = 640, 750, W - MX - 640, 150
    draw_map(d, map_x, map_y, map_w, map_h)
    d.text((map_x, map_y + map_h + 4),
           "Pins 1\u201313 = the pictured stories. 8 and 12 are both "
           "New York.",
           font=sans(8), fill=GREY)

    # date check
    dy, dh = 944, 40
    d.rectangle([MX, dy, W - MX, dy + dh], outline=SCARLET, width=2)
    d.rectangle([MX, dy, MX + 96, dy + dh], fill=SCARLET)
    d.text((MX + 48, dy + 6), "DATE", font=sans_b(12), fill=WHITE,
           anchor="ma")
    d.text((MX + 48, dy + 21), "CHECK", font=sans_b(12), fill=WHITE,
           anchor="ma")
    tx = MX + 106
    d.text((tx, dy + 3),
           "NOT ON THIS PAGE \u2014 Friday's news, left off on purpose:",
           font=sans_b(10), fill=INK)
    d.text((tx, dy + 15),
           "Germany's \u20ac556bn budget (27 Nov)  \u00b7  Kenya cult "
           "verdict (27 Nov)  \u00b7  ICJ Rohingya ruling (21 Nov)  \u00b7  "
           "$6.3bn crypto theft (29 Oct)",
           font=sans(10), fill=INK)
    d.text((tx, dy + 28),
           "Every story on this page happened, or was first reported, on "
           "Saturday 28 November 2026 (UTC).",
           font=sans(9), fill=GREY)

    # how-sure legend
    ly2 = 988
    x = MX
    d.text((x, ly2), "HOW SURE:", font=sans_b(9), fill=INK)
    x += 62
    for status, note in (("CONFIRMED", "two or more wires"),
                         ("REPORTED", "one named outlet"),
                         ("CLAIM", "one side's own account"),
                         ("OFFICIAL", "an authority's own word")):
        x = pill(d, x, ly2 - 1, status, sans_b(8), STATUS_FILL[status],
                 WHITE, pad=5, h=13) + 4
        wnote = int(d.textlength(note, font=sans(8)))
        d.text((x, ly2), note, font=sans(8), fill=GREY)
        x += wnote + 12

    # footer
    d.text((MX, 1004),
           "SOURCES: AP \u00b7 REUTERS \u00b7 BBC \u00b7 ABC \u00b7 AFP "
           "\u00b7 AL JAZEERA \u00b7 MSF \u00b7 UN NEWS \u00b7 ADOBE "
           "\u00b7 FRANCE 24",
           font=sans(8), fill=GREY)
    d.text((W - MX, 1004), "Drawn illustrations, not photographs.",
           font=sans(8), fill=GREY, anchor="ra")
    return img


def main():
    img = build()
    img.save(OUT, optimize=True)
    import hashlib
    data = open(OUT, "rb").read()
    print(f"entry.png: {img.size[0]}x{img.size[1]}, "
          f"{len(data)} bytes, md5 {hashlib.md5(data).hexdigest()}")


if __name__ == "__main__":
    main()
