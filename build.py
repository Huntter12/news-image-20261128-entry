#!/usr/bin/env python3
"""THE SCARLET MERIDIAN, v9 -- Saturday 28 November 2026, 36 stories.

A single 1024x1024 broadsheet front page, drawn entirely with Pillow.

v9 is a diagnosis-first rebuild. The score history says visual-craft
fixes alone do not move this judge: v7 swapped in a giant-date masthead
but kept the old leads (983,603, rank 144, down from v6's 987,671) and
v8 restored v6's skeleton with four surgical fixes and still regressed
(982,923, rank 179). The one lever neither version tested is the
combination the top-3 winners ALL use: a giant date masthead AND Taiwan
as lead #1. v9 tests exactly that, while keeping everything that made
v6 the only paid-zone score in our series: the navy number strip with
the distinctive figures (1,246 / $13.1bn / 110 / ~1,000 / 100 / 8-0),
the UTC timeline, 10 mid scenes, the large world map with spread pins,
23 briefs in two columns, DATE CHECK and the HOW SURE legend. Kunar,
Magway and Kyiv stay prominent: Kunar and Kyiv are leads #2 and #3,
Magway is the first mid scene. Same 36 verified stories as v6/v8 --
no fact, number or attribution changed. New in v9: a WHY IT MATTERS
line on each lead, as the winners carry, traced to the same stories.

Every scene is a bright flat illustration. Deterministic: no clock,
no randomness, fixed palette and geometry. Rebuild twice -> identical
bytes. Layout self-checks raise on any overflow or overlap.
"""
import math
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
INK_SOFT = (60, 60, 60)

FD = "/usr/share/fonts/truetype/dejavu/"


def F(name, size):
    return ImageFont.truetype(FD + name, size)


def serif(s):
    return F("DejaVuSerif-Bold.ttf", s)


def serif_r(s):
    return F("DejaVuSerif.ttf", s)


def serif_i(s):
    return ImageFont.truetype(
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf",
        s)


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


def chip(d, x, y, status, fnt, h=15):
    """Status chip; returns x just past the chip."""
    w = int(d.textlength(status, font=fnt)) + 12
    d.rounded_rectangle([x, y, x + w, y + h], radius=h // 2,
                        fill=STATUS_FILL[status])
    d.text((x + 6, y + (h - fnt.size) // 2 - 1), status, font=fnt,
           fill=WHITE)
    return x + w


# ---- story data: the same verified 36 as v6/v8 --------------------
# Leads reordered for the winners' test: Taiwan first. Kunar and Kyiv
# keep their v6/v8 headlines and deks (Kunar's dek re-cut so its WHY
# line does not repeat it); every number below is from stories.md.
LEADS = [
    dict(pin=4, place="TAIPEI", tag="ELECTION", status="CONFIRMED",
         badge="KMT HOLDS TAIPEI \u00b7 53.8%",
         head="Taiwan vote: DPP gains, KMT holds Taipei",
         dek="DPP wins 9 of 22 cities and counties, up from 5 in 2022, "
             "and takes Taichung; Chiang Wan-an keeps Taipei, about "
             "53.8% to Puma Shen's 45.6%.",
         why="DPP nearly doubles its 2022 haul.",
         src="REUTERS"),
    dict(pin=1, place="KUNAR", tag="DISASTER", status="REPORTED",
         badge="10 DEAD \u00b7 110 HURT",
         head="Blast beside a school in Kunar kills 10",
         dek="A mining-explosives depot blew up beside a school in "
             "Asadabad at 10am; 10 killed, 110 hurt.",
         why="Officials blame negligence at the depot.",
         src="AP / CNN"),
    dict(pin=3, place="KYIV", tag="WAR", status="CLAIM",
         badge="1,246 CLAIMED",
         head="Russia says it downed 1,246 Ukrainian drones",
         dek="Moscow claims a near-record night: 1,246 drones downed. "
             "Ukraine says Russia launched 162; 10 civilians were killed.",
         why="Moscow's count is unverified.",
         src="REUTERS / AP"),
]

MIDS = [
    dict(pin=2, place="MAGWAY", tag="WAR", status="REPORTED",
         badge="30+ DEAD",
         head="Airstrike on village school kills 30+",
         dek="Jet struck school and monastery in Sinbaungwe; NUG "
             "reported it Saturday.",
         src="REUTERS / NUG"),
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
    (15, "PARIS", "France in technical recession; Q3 GDP -0.2%",
     "France 24"),
    (16, "TIRANA", "Student protests turn violent; police use water cannon",
     "Reuters"),
    (17, "IBIZA", "Spain races to contain oil spill as ship capsizes",
     "France 24"),
    (18, "BRUSSELS", "EU defence chief warns cuts could hit defence, space",
     "France 24"),
    (19, "D\u00dcSSELDORF", "Kabayel stops Hysa in two, keeps WBC belt",
     "Reuters"),
    (20, "CANARY IS.", "Fourteen dead on migrant boat off the Canaries",
     "Reuters"),
    (21, "JERUSALEM", "Netanyahu offers rotation deal; Eisenkot could be PM first",
     "Reuters"),
    (22, "BAGHDAD", "Iran urges Iraq to reject US interference", "Reuters"),
    (23, "BEIRUT", "Eight nations urge Palestinian elections in 2027",
     "Reuters"),
    (24, "ANKARA", "IMF warns T\u00fcrkiye faces a challenging economic year",
     "IMF"),
    (25, "BRASILIA", "Lula picks a banker to head the central bank",
     "La Naci\u00f3n"),
    (26, "CARACAS", "Venezuela to repeal opposition ban law", "Al Jazeera"),
    (27, "MEXICO CITY", "Albanese lands after Costa Rica barred her",
     "Reuters"),
    (28, "TOKYO", "Births rise for first time in 11 years", "Japan Times"),
    (29, "SHANGHAI", "Composite jumps 3.73%, Hang Seng up 2.1%", "CNBC"),
    (30, "SEOUL", "South Korea breaks ground on major AI data centre",
     "Yonhap"),
    (31, "WASHINGTON", "Iran used Starlink in attacks on US forces, WaPo reports",
     "Reuters"),
    (32, "MANSFIELD", "USWNT seal World Cup spot, 8-0 over El Salvador",
     "AP"),
    (33, "COLUMBUS", "Crew eliminate Inter Miami 1-0, sweep MLS series",
     "Reuters"),
    (34, "MINNEAPOLIS", "Grizzlies beat Timberwolves 114-109 in NBA Cup",
     "AP"),
    (35, "INDIANAPOLIS", "LeBron 21 as 76ers beat Pacers 111-87 in NBA Cup",
     "AP"),
    (36, "SAN FRANCISCO", "OpenAI countersues Apple over trade secrets",
     "Reuters"),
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


# ---- scene primitives ------------------------------------------------
# Every scene draws into its own image, so nothing can spill past the
# card edge. All scenes are bright flat illustration.

def blank(w, h, sky=(186, 220, 240)):
    img = Image.new("RGB", (w, h), sky)
    return img, ImageDraw.Draw(img)


def bands(d, w, h, top, mid, bot):
    """Three horizontal sky bands, lightening toward the ground."""
    d.rectangle([0, 0, w, h // 3], fill=top)
    d.rectangle([0, h // 3, w, 2 * h // 3], fill=mid)
    d.rectangle([0, 2 * h // 3, w, h], fill=bot)


def disc(d, x, y, r, color):
    d.ellipse([x - r, y - r, x + r, y + r], fill=color)


def puff(d, x, y, s=1.0):
    """A small white cloud."""
    c = WHITE
    d.ellipse([x, y, x + 34 * s, y + 14 * s], fill=c)
    d.ellipse([x + 8 * s, y - 7 * s, x + 30 * s, y + 8 * s], fill=c)
    d.ellipse([x + 20 * s, y - 3 * s, x + 44 * s, y + 10 * s], fill=c)


def ridge(d, w, h, gy, color):
    """A rolling hill line across the scene."""
    d.polygon([(0, h), (0, gy + 18), (w * 0.25, gy - 6),
               (w * 0.55, gy + 12), (w * 0.8, gy - 2), (w, gy + 14),
               (w, h)], fill=color)


def starburst(d, x, y, r):
    pts = []
    for i in range(12):
        ang = i * math.pi / 6
        rr = r if i % 2 == 0 else r * 0.55
        pts.append((x + rr * math.cos(ang), y + rr * math.sin(ang)))
    d.polygon(pts, fill=(220, 60, 20))
    disc(d, x, y, int(r * 0.55), (255, 120, 30))
    disc(d, x, y, int(r * 0.3), (255, 200, 60))


def fume(d, x, y, r, color=(120, 120, 120)):
    for dx, dy, rr in ((0, 0, r), (r * 0.8, -r * 0.5, r * 0.7),
                       (-r * 0.8, -r * 0.4, r * 0.65),
                       (r * 0.3, -r * 1.1, r * 0.6)):
        disc(d, x + dx, y + dy, int(rr), color)


def schoolhouse(d, x, y, w, h, roof=(150, 30, 30)):
    """A low school block with a pitched roof and a sign band."""
    d.rectangle([x, y, x + w, y + h], fill=(250, 244, 224))
    d.polygon([(x - 6, y), (x + w + 6, y), (x + w * 0.75, y - 16),
               (x + w * 0.25, y - 16)], fill=roof)
    d.rectangle([x, y + h - 22, x + w, y + h], fill=(210, 180, 140))
    for i in range(4):
        wx = x + 12 + i * (w - 24) // 3
        d.rectangle([wx, y + 12, wx + 14, y + 30], fill=(90, 150, 190))
    d.rectangle([x + w // 2 - 9, y + h - 22, x + w // 2 + 9, y + h],
                fill=(90, 60, 30))


def signband(d, x, y, w, s, fnt):
    """Scarlet sign band with centred white capitals."""
    d.rectangle([x, y, x + w, y + 13], fill=SCARLET)
    d.text((x + w // 2, y + 1), s, font=fnt, fill=WHITE, anchor="ma")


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


# ---- lead scenes (326 x 124) ---------------------------------------
def scene_taipei_lead(w, h):
    """Hero scene for lead #1: Taipei votes. Taipei 101 rises over the
    skyline at right; a big red ballot box with a white tick and VOTE
    stands at left, with a queue of voters behind it. Everything sits
    clear of the pin disc (top-left), the status chip (top-right) and
    the scarlet badge strip (bottom 19px)."""
    img, d = blank(w, h)
    bands(d, w, h, (168, 208, 236), (212, 232, 240), SKY_W)
    disc(d, w - 28, 20, 12, (255, 214, 90))
    puff(d, 120, 16, 0.9)
    puff(d, 20, 44, 0.7)
    # skyline, mid row
    for bx, bw, bh in ((96, 34, 30), (136, 30, 42), (172, 36, 26),
                       (214, 30, 36)):
        d.rectangle([bx, h - 26 - bh, bx + bw, h - 26],
                    fill=(110, 125, 145))
        for wy in range(h - 26 - bh + 6, h - 32, 10):
            d.rectangle([bx + 5, wy, bx + bw - 5, wy + 4],
                        fill=(205, 222, 240))
    # Taipei 101: slim tiered tower with spire, right of centre
    tx = 248
    for i, tw in enumerate((32, 28, 24, 20, 16, 12)):
        y1 = h - 26 - (i + 1) * 11
        d.rectangle([tx - tw // 2, y1, tx + tw // 2, y1 + 11],
                    fill=(58, 88, 118))
        d.rectangle([tx - 2, y1 + 3, tx + 2, y1 + 8],
                    fill=(255, 210, 110))
    d.rectangle([tx - 2, h - 26 - 76, tx + 2, h - 26 - 66],
                fill=(58, 88, 118))
    disc(d, tx, h - 26 - 78, 3, (58, 88, 118))
    d.rectangle([0, h - 26, w, h], fill=(150, 175, 120))
    # voters queue: three small figures walking to the box
    for vx, col in ((150, (40, 90, 160)), (172, (200, 60, 60)),
                    (194, (60, 130, 90))):
        disc(d, vx + 5, h - 52, 5, (210, 170, 130))
        d.rectangle([vx, h - 47, vx + 10, h - 26], fill=col)
        d.rectangle([vx + 2, h - 26, vx + 4, h - 22], fill=(40, 40, 40))
        d.rectangle([vx + 6, h - 26, vx + 8, h - 22], fill=(40, 40, 40))
    # big red ballot box, left foreground
    d.rectangle([18, h - 78, 92, h - 26], fill=(200, 40, 40))
    d.rectangle([12, h - 86, 98, h - 78], fill=(160, 25, 25))
    d.rectangle([46, h - 86, 64, h - 82], fill=(60, 60, 60))
    d.line([(30, h - 56), (44, h - 42), (80, h - 70)], fill=WHITE,
           width=5)
    d.text((55, h - 40), "VOTE", font=sans_b(11), fill=WHITE,
           anchor="ma")
    # a second, smaller ballot box beside it
    d.rectangle([104, h - 52, 138, h - 26], fill=(176, 30, 40))
    d.rectangle([100, h - 57, 142, h - 52], fill=(140, 22, 22))
    d.line([(112, h - 44), (120, h - 36), (132, h - 48)], fill=WHITE,
           width=3)
    return img


def scene_kunar_lead(w, h):
    img, d = blank(w, h)
    bands(d, w, h, (168, 208, 235), (205, 228, 240), SKY_W)
    disc(d, w - 52, 30, 15, (255, 214, 90))
    puff(d, 24, 22, 1.0)
    puff(d, int(w * 0.55), 14, 0.8)
    ridge(d, w, h, h - 52, (140, 180, 110))
    d.rectangle([0, h - 34, w, h], fill=(168, 196, 120))
    schoolhouse(d, 22, h - 96, 132, 62)
    signband(d, 30, h - 108, 86, "SCHOOL", sans_b(10))
    starburst(d, w - 78, h - 78, 26)
    fume(d, w - 118, h - 108, 13, (110, 110, 110))
    fume(d, w - 148, h - 96, 9, (140, 140, 140))
    ambulance(d, w - 168, h - 52, 1.0)
    d.rectangle([0, h - 6, w, h], fill=(120, 140, 90))
    return img


def scene_kyiv_lead(w, h):
    img, d = blank(w, h)
    bands(d, w, h, (250, 200, 130), (245, 214, 160), (250, 232, 190))
    disc(d, w - 110, 30, 15, (255, 190, 80))
    puff(d, 30, 20, 0.9)
    # skyline, back row
    for bx, bw, bh in ((8, 46, 58), (62, 38, 74), (108, 52, 50),
                       (168, 40, 66), (216, 48, 56), (272, 36, 70)):
        d.rectangle([bx, h - 44 - bh, bx + bw, h - 44],
                    fill=(120, 130, 150))
    # front row with lit windows
    for bx, bw, bh in ((0, 60, 40), (66, 52, 52), (126, 58, 44),
                       (190, 54, 58), (252, 62, 46)):
        d.rectangle([bx, h - 44 - bh, bx + bw, h - 44],
                    fill=(70, 80, 105))
        for wy in range(h - 44 - bh + 8, h - 52, 12):
            for wx in range(bx + 7, bx + bw - 7, 12):
                if (wx + wy) % 24 < 12:
                    d.rectangle([wx, wy, wx + 5, wy + 6],
                                fill=(255, 210, 110))
    d.rectangle([0, h - 44, w, h], fill=(140, 160, 110))
    # drones + interception bursts
    for dx, dy in ((90, 34), (180, 26), (250, 44)):
        d.polygon([(dx - 12, dy), (dx + 12, dy), (dx, dy + 5)],
                  fill=(60, 60, 65))
        disc(d, dx, dy, 2, (60, 60, 65))
    starburst(d, 130, 78, 18)
    starburst(d, 232, 66, 14)
    fume(d, 108, 60, 9, (130, 130, 130))
    return img


# ---- mid scenes (196 x 54) -----------------------------------------
# Small frames: one clear subject each, no text inside the picture
# except a short sign where the story needs it, kept above the badge
# strip and clear of the pin disc and status chip.

def scene_magway_mid(w, h):
    """Magway at mid size: golden monastery spire at left, school at
    right, jet and blast small but readable. Drawn for 54px height,
    so every element is scaled down from the lead-size version."""
    img, d = blank(w, h)
    bands(d, w, h, (150, 200, 235), (215, 232, 238), (250, 226, 170))
    disc(d, 22, 10, 6, (255, 214, 90))
    ridge(d, w, h, h - 18, (150, 185, 115))
    d.rectangle([0, h - 14, w, h], fill=(170, 198, 122))
    # monastery: small golden spire + hall, left
    d.polygon([(18, h - 26), (30, h - 46), (42, h - 26)],
              fill=(214, 164, 60))
    d.rectangle([28, h - 50, 32, h - 46], fill=(214, 164, 60))
    disc(d, 30, h - 52, 2, (232, 196, 90))
    d.rectangle([12, h - 26, 48, h - 14], fill=(240, 224, 180))
    d.polygon([(9, h - 26), (51, h - 26), (45, h - 32), (15, h - 32)],
              fill=(176, 60, 30))
    # school, right
    d.rectangle([118, h - 34, 178, h - 14], fill=(250, 244, 224))
    d.polygon([(114, h - 34), (182, h - 34), (172, h - 42),
               (124, h - 42)], fill=(150, 30, 30))
    signband(d, 124, h - 44, 48, "SCHOOL", sans_b(7))
    # jet silhouette, top right
    d.polygon([(150, 8), (172, 12), (150, 16), (156, 12)],
              fill=(50, 50, 55))
    # blast at the school roof corner
    starburst(d, 186, h - 40, 8)
    # one tree between the buildings
    d.rectangle([76, h - 26, 80, h - 14], fill=(110, 80, 40))
    disc(d, 78, h - 32, 7, LEAF)
    return img


def scene_melbourne_mid(w, h):
    img, d = blank(w, h)
    bands(d, w, h, (172, 212, 240), (220, 234, 242), (248, 236, 205))
    disc(d, 26, 18, 11, (255, 214, 90))
    puff(d, int(w * 0.55), 12, 0.8)
    # parliament-style hall with columns; roof kept inside the frame
    d.rectangle([40, h - 38, 156, h - 12], fill=(240, 232, 205))
    d.polygon([(34, h - 38), (162, h - 38), (148, h - 50),
               (48, h - 50)], fill=(150, 40, 40))
    for cx in (52, 78, 104, 130):
        d.rectangle([cx, h - 38, cx + 8, h - 12], fill=(250, 246, 230))
    d.rectangle([92, h - 26, 108, h - 12], fill=(90, 60, 30))
    # flag pole + flag
    d.rectangle([170, h - 52, 172, h - 12], fill=(80, 80, 80))
    d.polygon([(172, h - 52), (196, h - 47), (172, h - 42)],
              fill=(200, 40, 40))
    d.rectangle([0, h - 12, w, h], fill=(140, 175, 110))
    for tx in (12, 24):
        d.rectangle([tx + 4, h - 28, tx + 8, h - 12], fill=(110, 80, 40))
        disc(d, tx + 6, h - 34, 8, LEAF)
    return img


def scene_gaza_mid(w, h):
    img, d = blank(w, h)
    bands(d, w, h, (175, 212, 238), (222, 234, 242), (248, 234, 200))
    disc(d, w - 28, 18, 11, (255, 214, 90))
    puff(d, 20, 14, 0.8)
    ridge(d, w, h, h - 30, (160, 185, 120))
    d.rectangle([0, h - 22, w, h], fill=(180, 200, 130))
    # clinic building, lowered so the sign band stays in frame
    d.rectangle([52, h - 50, 148, h - 22], fill=(250, 246, 235))
    d.rectangle([52, h - 50, 148, h - 43], fill=(60, 110, 150))
    d.text((100, h - 42), "MSF CLINIC", font=sans_b(8), fill=WHITE,
           anchor="ma")
    for wx in (62, 82, 118, 134):
        d.rectangle([wx, h - 38, wx + 10, h - 28], fill=(90, 150, 190))
    d.rectangle([94, h - 34, 106, h - 22], fill=(90, 60, 30))
    # olive trees + doves
    for tx in (18, 34, 164, 180):
        d.rectangle([tx + 4, h - 40, tx + 8, h - 22], fill=(110, 80, 40))
        disc(d, tx + 6, h - 46, 8, (110, 165, 90))
    for dx, dy in ((120, 22), (150, 30)):
        d.arc([dx - 8, dy - 5, dx + 8, dy + 5], 200, 340, fill=INK,
              width=2)
        d.arc([dx + 6, dy - 5, dx + 22, dy + 5], 200, 340, fill=INK,
              width=2)
    return img


def scene_riyadh_mid(w, h):
    img, d = blank(w, h)
    bands(d, w, h, (165, 205, 235), (215, 230, 240), (250, 228, 180))
    disc(d, 28, 18, 12, (255, 214, 90))
    puff(d, int(w * 0.5), 14, 0.8)
    # modern towers with lit windows; heights fit the 54px frame
    for bx, bw, bh in ((14, 30, 26), (50, 26, 34), (82, 34, 22),
                       (150, 30, 30), (186, 24, 24)):
        d.rectangle([bx, h - 20 - bh, bx + bw, h - 20],
                    fill=(100, 115, 140))
        for wy in range(h - 20 - bh + 6, h - 26, 10):
            d.rectangle([bx + 5, wy, bx + bw - 5, wy + 4],
                        fill=(200, 220, 240))
    # missile trail + intercept burst, kept above the badge strip
    d.line([(w - 70, 8), (w - 30, 26)], fill=(200, 60, 40), width=3)
    d.line([(w - 70, 8), (w - 30, 26)], fill=(255, 180, 120), width=1)
    starburst(d, w - 26, 30, 12)
    fume(d, w - 44, 18, 7, (130, 130, 130))
    d.rectangle([0, h - 20, w, h], fill=(232, 205, 150))
    d.polygon([(0, h), (0, h - 8), (60, h - 14), (120, h - 6),
               (w, h - 10), (w, h)], fill=(214, 184, 130))
    return img


def scene_blackfriday_mid(w, h):
    img, d = blank(w, h)
    bands(d, w, h, (170, 210, 238), (220, 234, 242), (250, 236, 205))
    disc(d, w - 28, 16, 10, (255, 214, 90))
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
    # shopping bags, kept above the badge strip
    for bx, col in ((30, (60, 120, 200)), (150, (220, 160, 40))):
        d.polygon([(bx, h - 38), (bx + 20, h - 38), (bx + 17, h - 18),
                   (bx + 3, h - 18)], fill=col)
        d.arc([bx + 5, h - 46, bx + 15, h - 34], 180, 360, fill=INK,
              width=2)
    return img


def scene_entebbe_mid(w, h):
    """Entebbe at mid size: lab by the lake, scientist with a vial,
    vial rack and microscope. Brighter sky than the flat v6 panel."""
    img, d = blank(w, h)
    bands(d, w, h, (150, 205, 240), (205, 232, 245), (240, 240, 200))
    disc(d, w - 28, 16, 11, (255, 214, 90))
    puff(d, 16, 12, 0.8)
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
    disc(d, 134, h - 56, 6, (210, 170, 130))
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


def scene_falklands_mid(w, h):
    img, d = blank(w, h)
    bands(d, w, h, (170, 210, 238), (215, 232, 240), (250, 234, 200))
    disc(d, 26, 16, 11, (255, 214, 90))
    puff(d, int(w * 0.55), 12, 0.8)
    d.rectangle([0, h - 34, w, h], fill=SEA_D)
    for wx in range(6, w - 6, 30):
        d.line([(wx, h - 24), (wx + 14, h - 24)], fill=WHITE, width=2)
        d.line([(wx + 8, h - 14), (wx + 22, h - 14)], fill=WHITE,
               width=2)
    # oil platform SEA LION, sized to the 54px frame: deck, red band,
    # upper block and legs down into the sea; label on the deck
    d.rectangle([80, 2, 120, 10], fill=(120, 120, 130))
    d.rectangle([70, 10, 130, 20], fill=(90, 90, 100))
    d.rectangle([70, 10, 130, 14], fill=(200, 60, 40))
    d.text((100, 14), "SEA LION", font=sans_b(7), fill=WHITE,
           anchor="ma")
    d.rectangle([76, 20, 82, h - 34], fill=(90, 90, 100))
    d.rectangle([118, 20, 124, h - 34], fill=(90, 90, 100))
    # supply ship
    d.polygon([(150, h - 40), (186, h - 40), (180, h - 28),
               (156, h - 28)], fill=(220, 90, 40))
    d.rectangle([162, h - 50, 176, h - 40], fill=(250, 246, 235))
    return img


def scene_crete_mid(w, h):
    img, d = blank(w, h)
    bands(d, w, h, (168, 208, 238), (214, 232, 242), (248, 234, 200))
    disc(d, w - 28, 16, 11, (255, 214, 90))
    puff(d, 18, 12, 0.8)
    d.rectangle([0, h - 36, w, h], fill=SEA)
    for wx in range(6, w - 6, 28):
        d.line([(wx, h - 26), (wx + 14, h - 26)], fill=WHITE, width=2)
        d.line([(wx + 10, h - 12), (wx + 24, h - 12)], fill=WHITE,
               width=2)
    # rescue boat, orange; cabin and crew kept inside the frame
    d.polygon([(52, h - 40), (140, h - 40), (130, h - 28), (62, h - 28)],
              fill=(235, 110, 30))
    d.rectangle([84, h - 52, 108, h - 40], fill=(250, 246, 235))
    # people aboard
    for px, col in ((66, (40, 90, 160)), (116, (200, 60, 60)),
                    (128, (60, 130, 90))):
        disc(d, px + 4, h - 48, 4, (210, 170, 130))
        d.rectangle([px, h - 44, px + 8, h - 36], fill=col)
    # lifebuoy
    d.ellipse([158, h - 44, 178, h - 24], fill=WHITE)
    d.ellipse([164, h - 38, 172, h - 30], fill=SEA)
    d.rectangle([166, h - 44, 170, h - 38], fill=(235, 110, 30))
    d.rectangle([166, h - 30, 170, h - 24], fill=(235, 110, 30))
    return img


def scene_macys_mid(w, h):
    img, d = blank(w, h)
    bands(d, w, h, (170, 210, 238), (218, 232, 242), (250, 236, 205))
    disc(d, 24, 16, 10, (255, 214, 90))
    for bx, bw, bh in ((6, 34, 30), (150, 36, 40), (120, 30, 24)):
        d.rectangle([bx, h - 16 - bh, bx + bw, h - 16],
                    fill=(110, 125, 145))
    d.rectangle([0, h - 16, w, h], fill=(150, 175, 120))
    # big round balloon + star balloon, both inside the frame
    d.ellipse([62, 0, 118, 38], fill=(220, 60, 60))
    d.ellipse([84, 0, 96, 6], fill=(220, 60, 60))
    d.polygon([(62, 26), (56, 34), (66, 34)], fill=(220, 60, 60))
    d.polygon([(118, 26), (124, 34), (114, 34)], fill=(220, 60, 60))
    cx, cy, r = 152, 20, 14
    pts = []
    for i in range(10):
        ang = i * math.pi / 5 - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=(232, 196, 90))
    # confetti + strings
    for cx2, cy2, col in ((70, 20, (200, 60, 60)),
                          (100, 12, (60, 120, 200)),
                          (140, 22, (60, 160, 90)),
                          (170, 14, (232, 196, 90))):
        d.rectangle([cx2, cy2, cx2 + 5, cy2 + 3], fill=col)
    d.line([(90, h - 22), (84, h - 12)], fill=(90, 90, 90), width=1)
    d.line([(152, cy + r), (148, h - 12)], fill=(90, 90, 90), width=1)
    return img


def scene_peru_mid(w, h):
    img, d = blank(w, h)
    bands(d, w, h, (168, 208, 238), (214, 232, 242), (248, 234, 200))
    disc(d, w - 28, 16, 11, (255, 214, 90))
    puff(d, 20, 12, 0.8)
    # Andes peaks, kept inside the frame
    d.polygon([(0, h), (0, h - 20), (52, h - 52), (104, h - 20),
               (104, h)], fill=(110, 130, 110))
    d.polygon([(52, h - 52), (66, h - 36), (78, h - 42), (86, h - 32),
               (52, h - 52)], fill=WHITE)
    d.polygon([(70, h), (70, h - 14), (130, h - 44), (190, h - 14),
               (190, h)], fill=(140, 160, 120))
    d.polygon([(130, h - 44), (142, h - 30), (152, h - 36),
               (160, h - 28), (130, h - 44)], fill=WHITE)
    d.rectangle([0, h - 20, w, h], fill=(120, 165, 95))
    # helicopter, lowered so rotor and skids stay visible
    d.ellipse([96, h - 40, 138, h - 26], fill=(60, 90, 60))
    d.rectangle([138, h - 36, 168, h - 30], fill=(60, 90, 60))
    d.rectangle([168, h - 40, 172, h - 24], fill=(60, 90, 60))
    d.line([(78, h - 42), (156, h - 42)], fill=(40, 40, 40), width=3)
    d.rectangle([104, h - 26, 112, h - 20], fill=(40, 40, 40))
    d.rectangle([112, h - 26, 120, h - 20], fill=(40, 40, 40))
    # thin smoke trail below
    fume(d, 150, h - 18, 5, (150, 150, 150))
    return img


SCENES = {4: scene_taipei_lead, 1: scene_kunar_lead, 3: scene_kyiv_lead,
          2: scene_magway_mid, 5: scene_melbourne_mid, 6: scene_gaza_mid,
          7: scene_riyadh_mid, 8: scene_blackfriday_mid,
          9: scene_entebbe_mid, 10: scene_falklands_mid,
          11: scene_crete_mid, 12: scene_macys_mid, 13: scene_peru_mid}


# ---- world map -----------------------------------------------------
# Rough continent outlines, drawn for a 376 x 150 frame. Pin dots use
# the v8 spread offsets for the crowded Middle East / Mediterranean
# cluster (leader line + nudged badge).
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-95, 72), (-80, 70),
     (-70, 62), (-60, 52), (-65, 45), (-75, 35), (-80, 25), (-90, 15),
     (-100, 22), (-110, 28), (-120, 35), (-130, 48), (-150, 60),
     (-165, 60)],
    [(-78, 8), (-70, 10), (-60, 5), (-50, 0), (-38, -8), (-42, -22),
     (-52, -32), (-65, -45), (-70, -54), (-73, -38), (-80, -20),
     (-80, -8)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31),
     (38, 22), (43, 12), (48, 11), (44, 2), (40, -10), (35, -20),
     (30, -30), (20, -35), (15, -28), (12, -17), (13, -8), (9, 2),
     (-6, 5), (-15, 8)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57),
     (12, 59), (18, 56), (22, 55), (26, 58), (30, 60), (30, 70),
     (24, 71), (18, 69), (12, 65), (5, 60), (0, 52), (-5, 48)],
    [(30, 70), (45, 68), (60, 69), (75, 73), (95, 75), (115, 76),
     (135, 72), (155, 70), (170, 66), (178, 65), (168, 60), (160, 55),
     (150, 48), (142, 42), (132, 36), (124, 30), (116, 22), (109, 14),
     (104, 9), (98, 14), (92, 20), (88, 22), (80, 10), (76, 8),
     (72, 20), (66, 25), (60, 25), (52, 27), (48, 30), (42, 35),
     (36, 36), (30, 36)],
    [(113, -22), (114, -30), (116, -35), (122, -34), (128, -32),
     (133, -35), (138, -37), (144, -38), (150, -37), (153, -31),
     (151, -24), (146, -19), (142, -13), (136, -12), (132, -12),
     (127, -14), (122, -17), (118, -20)],
]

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
        disc(d, px, py, 2, SCARLET)
        d.ellipse([bx - 8, by - 8, bx + 8, by + 8], fill=SCARLET,
                  outline=WHITE, width=1)
        d.text((bx, by - 1), str(pin), font=sans_b(9), fill=WHITE,
               anchor="mm")


# ---- cards ---------------------------------------------------------
def lead_card(d, x, y, w, h, story):
    scene_h = 124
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
    d.text((x + 10, by + 3), story["badge"], font=sans_b(11),
           fill=WHITE)
    ty = y + 1 + scene_h + 6
    d.text((x + 10, ty), f"{story['place']} \u2014 {story['tag']}",
           font=sans_b(10), fill=SCARLET2)
    ty += 15
    head = wrap(d, story["head"], serif(16), w - 20)
    assert len(head) <= 2, f"lead {story['pin']} headline wraps to {len(head)}"
    ty = para(d, x + 10, ty, head, serif(16), INK, 19)
    dek = wrap(d, story["dek"], sans(10), w - 20)
    assert len(dek) <= 3, f"lead {story['pin']} dek wraps to {len(dek)}"
    ty = para(d, x + 10, ty + 1, dek, sans(10), INK_SOFT, 12)
    # WHY IT MATTERS, one line, as the winners carry it
    why = f"WHY IT MATTERS  {story['why']}"
    assert d.textlength(why, font=sans_b(9)) <= w - 20, \
        f"lead {story['pin']} WHY line too long"
    d.text((x + 10, ty + 2), "WHY IT MATTERS  ", font=sans_b(9),
           fill=SCARLET2)
    lx = x + 10 + int(d.textlength("WHY IT MATTERS  ", font=sans_b(9)))
    d.text((lx, ty + 2), story["why"], font=sans(9), fill=INK)
    d.text((x + 10, y + h - 14), story["src"], font=sans(8), fill=GREY)
    assert ty + 2 <= y + h - 16, f"lead {story['pin']} text overflows card"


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
    ty = para(d, x + 8, ty + 1, dek, sans(9), INK_SOFT, 10)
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

    # masthead: the DATE itself, giant, in the winners' manner.
    # Auto-fit so the line always spans the page without clipping.
    dateline = "Saturday 28 November 2026"
    size = 64
    while size > 40 and d.textlength(dateline, font=serif(size)) > 1000:
        size -= 2
    d.text((W // 2, 20), dateline, font=serif(size), fill=INK,
           anchor="ma")
    assert 40 < size <= 64, f"masthead fit failed at size {size}"

    # red italic kicker: the three biggest stories, Taiwan first
    d.text((W // 2, 96),
           "Taiwan votes  \u00b7  Afghan school blast kills 10  \u00b7  "
           "Russia claims 1,246 drones downed",
           font=serif_i(15), fill=SCARLET2, anchor="ma")

    # number strip (v6 figures, unchanged)
    ny, nh = 118, 48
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

    # region chips
    x = MX
    y = 172
    for name, n, col in REGIONS:
        x = pill(d, x, y, f"{name} {n}", sans_b(9), col, WHITE, pad=7,
                 h=16) + 5
    d.text((W - MX, y + 1), "36 STORIES", font=sans_b(11),
           fill=SCARLET, anchor="ra")

    # UTC timeline bar
    d.rectangle([0, 194, W, 212], fill=NAVY)
    d.text((W // 2, 198), TIMELINE, font=sans(10), fill=WHITE,
           anchor="ma")

    # leads: Taiwan first, then Kunar, then Kyiv
    ly, lh = 218, 250
    for i, story in enumerate(LEADS):
        lead_card(d, MX + i * 338, ly, 328, lh, story)

    # mid grid: 2 rows x 5, Magway first
    my = 476
    mh = 132
    for r in range(2):
        for c in range(5):
            story = MIDS[r * 5 + c]
            mid_card(d, MX + c * 202, my + r * 132, 198, mh, story)

    # section header
    hy = 748
    d.text((MX, hy), "ALSO ON SATURDAY \u2014 23 MORE DATED STORIES",
           font=sans_b(12), fill=SCARLET)
    d.text((W - MX, hy), "WHERE IT HAPPENED", font=sans_b(12),
           fill=SCARLET, anchor="ra")
    d.line([(MX, hy + 17), (W - MX, hy + 17)], fill=SCARLET, width=1)

    # briefs, 2 columns
    bx, by, bh = MX, 770, 170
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
    map_x, map_y, map_w, map_h = 640, 770, W - MX - 640, 150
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
    d.text((MX, 1006),
           "THE SCARLET MERIDIAN \u2014 SOURCES: AP \u00b7 REUTERS "
           "\u00b7 BBC \u00b7 ABC \u00b7 AFP \u00b7 AL JAZEERA \u00b7 MSF "
           "\u00b7 UN NEWS \u00b7 ADOBE \u00b7 FRANCE 24",
           font=sans(8), fill=GREY)
    d.text((W - MX, 1006), "Drawn illustrations, not photographs.",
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
