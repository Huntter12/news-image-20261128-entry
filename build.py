#!/usr/bin/env python3
"""Render a classic broadsheet front page for Saturday 28 November 2026.

v11: serif date masthead as the title (no brand banner), Taiwan election
as the lead with a seat bar chart, world map top-right with numbered pins,
13 pictured stories with verification badges, 26 sourced briefs, a UTC
timeline, THE DAY IN NUMBERS, and a DATE CHECK that names other days'
news left off on purpose. 1024x1024, deterministic, PIL only.

Run:  python3 build.py   (writes entry.png next to this file)
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
M = 14                      # page margin
CW = W - 2 * M              # 996 content width

PAPER = (250, 246, 236)
INK = (24, 24, 24)
RED = (178, 34, 34)
NAVY = (18, 38, 66)
GOLD = (176, 141, 60)
GREY = (90, 88, 84)
RULE = (120, 116, 108)
PALE = (238, 232, 220)
SKY = (196, 222, 235)
LAND = (168, 196, 150)
SEA = (205, 226, 238)

FDIR = "/usr/share/fonts/truetype/dejavu"


def _font(name, size):
    for cand in (os.path.join(FDIR, name),):
        if os.path.exists(cand):
            return ImageFont.truetype(cand, size)
    return ImageFont.load_default()


def serif(size):
    return _font("DejaVuSerif-Bold.ttf", size)


def serif_reg(size):
    return _font("DejaVuSerif.ttf", size)


def serif_it(size):
    return _font("DejaVuSerif-Italic.ttf", size)


def sans(size):
    return _font("DejaVuSans.ttf", size)


def sans_b(size):
    return _font("DejaVuSans-Bold.ttf", size)


def tw(d, text, font):
    return d.textlength(text, font=font)


def wrap(d, text, font, width):
    """Greedy wrap; returns list of lines, each fitting width."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if tw(d, trial, font) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit(d, text, font, width, max_lines, label):
    lines = wrap(d, text, font, width)
    assert len(lines) <= max_lines, "%s needs %d lines (max %d): %r" % (
        label, len(lines), max_lines, text)
    return lines


def text(d, x, y, s, font, fill=INK, anchor="la"):
    d.text((x, y), s, font=font, fill=fill, anchor=anchor)


def centre(d, cx, y, s, font, fill=INK):
    d.text((cx, y), s, font=font, fill=fill, anchor="ma")


def badge(d, x, y, label, fill):
    """Small verification badge; returns width used."""
    f = sans_b(8)
    w = int(tw(d, label, f)) + 10
    d.rounded_rectangle([x, y, x + w, y + 13], radius=2, fill=fill)
    d.text((x + 5, y + 2), label, font=f, fill=(255, 255, 255))
    return w


BADGE_FILL = {
    "CONFIRMED": (31, 120, 62),
    "REPORTED": (176, 118, 20),
    "CLAIM": (178, 34, 34),
    "OFFICIAL": (18, 38, 66),
}

# ---------------------------------------------------------------- stories
# (place, field, badge, headline, body, source, scene kind)
PIC = [
    ("KUNAR", "DISASTER", "REPORTED",
     "Blast beside an Afghan school kills 10",
     "A mining-explosives depot blew up beside a school in Asadabad; "
     "officials blame negligence.",
     "AP / CNN", "school"),
    ("KYIV", "WAR", "CLAIM",
     "Russia says it downed 1,246 Ukrainian drones",
     "Moscow claims a near-record night; 460+ drones were bound for the "
     "capital. The 1,246 is Moscow's own count, unverified.",
     "REUTERS / AP", "drones"),
    ("MELBOURNE", "ELECTION", "CONFIRMED",
     "Labor loses Victoria after 12 years",
     "The Liberal–National Coalition wins in a landslide; Jess Wilson, "
     "36, becomes the first elected female premier.",
     "ABC / REUTERS", "parliament"),
    ("CRETE", "MIGRATION", "CONFIRMED",
     "About 1,000 migrants reach Crete in one day",
     "The coast guard runs a dozen-plus rescues; at Gavdos, 41 are saved "
     "and two bodies found on a rocky shore.",
     "REUTERS", "boat"),
    ("MAGWAY", "WAR", "REPORTED",
     "Airstrike on village school kills 30 or more",
     "A jet struck a school and monastery in Sinbaungwe on Thursday; the "
     "NUG reported it Saturday. Toll unverified.",
     "REUTERS / NUG", "monastery"),
    ("JERUSALEM", "POLITICS", "CONFIRMED",
     "Netanyahu offers rival Eisenkot first turn as PM",
     "A rotation deal is offered; no answer yet. Eisenkot holds the "
     "mandate to 6 December.",
     "TIMES OF ISRAEL", "dome"),
    ("RIYADH", "WAR", "REPORTED",
     "Saudi intercepts Houthi missile aimed at Riyadh",
     "Air defences destroy a cruise missile aimed at the capital, and a "
     "ballistic missile aimed south.",
     "SPA / REUTERS", "missile"),
    ("NEW YORK", "BUSINESS", "CONFIRMED",
     "Black Friday online spend hits record $13.1bn",
     "US online spending rises 11.1% on the year, beating Adobe's "
     "$12.9bn forecast; discounts peak near 30%.",
     "REUTERS / ADOBE", "market"),
    ("ENTEBBE", "HEALTH", "OFFICIAL",
     "Uganda starts Africa's first mRNA Ebola trial",
     "Phase I trial of an mRNA vaccine against Bundibugyo Ebola; "
     "screening of about 224 volunteers is under way.",
     "REUTERS", "lab"),
    ("FALKLANDS", "LAW", "OFFICIAL",
     "Tribunal rejects Argentina bid to halt oil drilling",
     "The sea court rules 18–3 it cannot decide sovereignty, so it "
     "refuses measures against the Sea Lion project.",
     "UN NEWS / REUTERS", "rig"),
    ("NEW YORK", "CULTURE", "CONFIRMED",
     "Macy's 100th parade marches two days late",
     "The centennial parade steps off with 100 balloons after its "
     "first-ever weather postponement.",
     "AP", "balloons"),
    ("PERU", "DISASTER", "REPORTED",
     "Military helicopter crash kills eight",
     "A Peruvian Air Force Mi-17 goes down on a Thursday-night rescue "
     "extraction; the pilot survives.",
     "BBC / AFP", "heli"),
]

BRIEFS = [
    (14, "PARIS", "S&P cuts France's outlook to negative", "France 24"),
    (15, "PARIS", "France enters technical recession; Q3 GDP -0.2%",
     "France 24"),
    (16, "TIRANA", "Student protests turn violent on Independence Day",
     "Reuters"),
    (17, "IBIZA", "Spain races to contain oil spill after ship capsizes",
     "France 24"),
    (18, "BRUSSELS", "EU defence chief warns budget cuts could hit defence",
     "France 24"),
    (19, "DÜSSELDORF", "Kabayel stops Hysa in two, keeps WBC belt",
     "Reuters"),
    (20, "CANARY IS.", "Fourteen found dead on migrant boat off Canaries",
     "Reuters"),
    (21, "GAZA CITY", "Funerals for two MSF guards killed in Gaza strike",
     "MSF / Reuters"),
    (22, "BAGHDAD", "Iran urges Iraq to reject US interference", "Reuters"),
    (23, "BEIRUT", "Eight nations urge Palestinian elections in 2027",
     "Reuters"),
    (24, "ANKARA", "IMF warns Türkiye faces a challenging economic year",
     "IMF"),
    (25, "BRASILIA", "Lula picks a banker to head the central bank",
     "La Nación"),
    (26, "CARACAS", "Venezuela to repeal opposition ban law", "Al Jazeera"),
    (27, "MEXICO CITY", "Albanese lands after Costa Rica barred her",
     "Reuters"),
    (28, "TOKYO", "Births rise for first time in 11 years", "Japan Times"),
    (29, "SHANGHAI", "Composite jumps 3.73%, Hang Seng up 2.1%", "CNBC"),
    (30, "SEOUL", "South Korea breaks ground on a major AI data centre",
     "Yonhap"),
    (31, "WASHINGTON", "Iran used Starlink in attacks on US forces, "
     "Post reports", "Reuters"),
    (32, "MANSFIELD", "USWNT seal World Cup spot with 8-0 win over "
     "El Salvador", "AP"),
    (33, "COLUMBUS", "Crew eliminate Inter Miami 1-0, sweep MLS series",
     "Reuters"),
    (34, "MINNEAPOLIS", "Grizzlies beat Timberwolves 114-109 in NBA Cup",
     "AP"),
    (35, "SAN FRANCISCO", "OpenAI countersues Apple over trade secrets",
     "Reuters"),
    (36, "BANGKOK", "Thailand to ban Myanmar mining chemicals", "Reuters"),
    (37, "CHRISTCHURCH", "Akash Deep five-for, NZ win by 396 runs",
     "Sportstar"),
    (38, "BOLOGNA", "Spain reach Davis Cup final; Alcaraz wins 6-2 6-1",
     "BBC"),
    (39, "SPACE", "Telescope images a black hole's jet in detail",
     "Phys.org"),
]

NUMBERS = [
    ("1,246", "drones Russia says it downed"),
    ("$13.1bn", "record US Black Friday online spend"),
    ("110", "hurt in the Kunar school blast"),
    ("~1,000", "rescued off Crete in a single day"),
    ("100", "balloons in Macy's 100th parade"),
    ("53.7%", "Chiang's share of the Taipei vote"),
]

TIMELINE = ("SATURDAY IN UTC   "
            "04:27 Houthi missile downed   "
            "05:30 Kunar blast   "
            "07:00 Victoria polls close   "
            "08:00 Taiwan polls close   "
            "13:30 Macy's parade   "
            "15:48 Black Friday $13.1bn")

# lon/lat of the 13 pictured stories, in picture order
PINS = [
    (121.5, 25.0, "Taipei"), (71.0, 34.8, "Kunar"), (30.5, 50.5, "Kyiv"),
    (145.0, -37.8, "Melbourne"), (25.0, 35.2, "Crete"),
    (95.0, 20.1, "Magway"), (35.2, 31.8, "Jerusalem"),
    (46.7, 24.6, "Riyadh"), (-74.0, 40.7, "New York"),
    (32.5, 0.05, "Entebbe"), (-58.0, -51.7, "Falklands"),
    (-74.0, 40.7, "New York — parade"), (-77.0, -12.0, "Peru"),
]

CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
     (-80, 62), (-76, 45), (-75, 35), (-80, 26), (-85, 20), (-90, 15),
     (-95, 16), (-105, 20), (-115, 28), (-125, 40), (-125, 49),
     (-140, 60), (-165, 60)],
    [(-80, 10), (-75, 5), (-60, 0), (-50, -5), (-40, -10), (-35, -20),
     (-45, -30), (-55, -35), (-65, -40), (-70, -50), (-70, -55),
     (-75, -40), (-80, -20), (-80, -5)],
    [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31),
     (35, 28), (40, 15), (48, 11), (51, 10), (45, 0), (40, -10),
     (35, -20), (30, -30), (20, -35), (15, -30), (12, -18), (8, 4),
     (-8, 4), (-15, 8)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 55), (10, 57), (18, 56),
     (21, 55), (25, 60), (30, 62), (40, 68), (55, 68), (70, 72), (90, 75),
     (110, 76), (130, 72), (150, 70), (170, 66), (178, 65), (170, 60),
     (160, 55), (150, 45), (140, 40), (130, 35), (122, 30), (110, 20),
     (105, 10), (100, 8), (95, 15), (90, 22), (80, 15), (75, 10),
     (70, 20), (60, 25), (55, 26), (50, 29), (45, 30), (40, 36),
     (35, 36), (30, 36), (25, 35), (20, 38), (15, 38), (10, 37),
     (5, 36), (0, 36), (-5, 35)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (125, -32),
     (130, -32), (135, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (150, -22), (146, -19), (142, -15),
     (142, -11), (137, -12), (135, -15), (132, -12), (130, -13),
     (126, -14), (122, -17), (118, -20)],
]


# ---------------------------------------------------------------- scenes
def scene(d, x, y, w, h, kind):
    """One small bright flat-illustration scene inside (x, y, w, h)."""
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    cx, cy = x + w // 2, y + h // 2
    if kind == "taipei":
        # Taipei 101 as a tall tapered tower filling the box, ballot box
        # and a low skyline at its foot.
        d.rectangle([x, y + h - 16, x + w, y + h], fill=(110, 165, 110))
        d.rectangle([x, y + h - 16, x + w, y + h - 12], fill=(90, 145, 95))
        tiers = (64, 58, 52, 46, 40, 34, 28)
        th = (h - 20) // len(tiers)
        for i, tw_ in enumerate(tiers):
            bx = cx - tw_ // 2
            d.rectangle([bx, y + 4 + i * th, bx + tw_,
                         y + 4 + (i + 1) * th - 2], fill=(28, 68, 110))
            d.rectangle([bx, y + 4 + i * th, bx + tw_, y + 6 + i * th],
                        fill=(70, 110, 150))
        d.rectangle([cx - 4, y, cx + 4, y + 6], fill=(28, 68, 110))
        d.rectangle([x + 8, y + h - 46, x + 62, y + h - 16],
                    fill=(255, 255, 255), outline=(150, 60, 60))
        d.rectangle([x + 8, y + h - 54, x + 62, y + h - 46], fill=RED)
        d.text((x + 14, y + h - 53), "VOTE ✓", font=sans_b(9),
               fill=(255, 255, 255))
        d.rectangle([x + w - 46, y + h - 44, x + w - 8, y + h - 16],
                    fill=(90, 110, 140))
        d.rectangle([x + w - 46, y + h - 50, x + w - 8, y + h - 44],
                    fill=(28, 68, 110))
        d.ellipse([x + w - 34, y + 6, x + w - 12, y + 28], fill=(240, 200, 80))
    elif kind == "school":
        d.rectangle([x, y + h - 12, x + w, y + h], fill=(110, 165, 110))
        d.rectangle([x + 16, y + 12, x + w - 52, y + h - 12],
                    fill=(255, 255, 255), outline=(150, 60, 60))
        d.polygon([(x + 10, y + 12), (x + w // 2 - 14, y + 2),
                   (x + w - 46, y + 12)], fill=RED)
        for i in range(4):
            d.rectangle([x + 24 + i * 20, y + 18, x + 36 + i * 20, y + 28],
                        fill=(28, 68, 110))
        d.rectangle([x + w - 44, y + h - 26, x + w - 10, y + h - 12],
                    fill=(255, 255, 255), outline=RED, width=2)
        d.text((x + w - 37, y + h - 26), "+", font=sans_b(12), fill=RED)
        d.ellipse([x + 8, y + 4, x + 24, y + 18], fill=(245, 220, 120))
        for px, py in ((90, 6), (130, 10), (170, 5)):
            d.ellipse([x + px, y + py, x + px + 12, y + py + 8],
                      fill=(190, 190, 190))
    elif kind == "drones":
        d.rectangle([x, y, x + w, y + h], fill=(22, 34, 58))
        for bx in range(x + 4, x + w - 4, 16):
            d.rectangle([bx, y + h - 24, bx + 11, y + h - 8],
                        fill=(70, 82, 110))
            d.rectangle([bx + 2, y + h - 32, bx + 9, y + h - 24],
                        fill=(70, 82, 110))
        for px, py in ((18, 8), (48, 5), (78, 10), (108, 6), (140, 9),
                       (170, 7), (200, 10)):
            d.ellipse([x + px, y + py, x + px + 5, y + py + 5],
                      fill=(240, 200, 80))
        d.ellipse([x + w - 28, y + 3, x + w - 10, y + 21], fill=(245, 235, 200))
        d.polygon([(cx - 16, y + 20), (cx + 16, y + 20), (cx, y + 34)],
                  fill=(240, 200, 80))
        d.line([x + 10, y + h - 6, x + w - 10, y + h - 6], fill=(240, 200, 80),
               width=2)
    elif kind == "parliament":
        d.rectangle([x, y + h - 12, x + w, y + h], fill=(110, 165, 110))
        d.rectangle([x + 16, y + 14, x + w - 16, y + h - 12],
                    fill=(232, 220, 190), outline=(28, 68, 110))
        d.polygon([(x + 10, y + 14), (cx, y + 2), (x + w - 10, y + 14)],
                  fill=(28, 68, 110))
        for i in range(6):
            d.rectangle([x + 24 + i * 30, y + 18, x + 32 + i * 30, y + h - 12],
                        fill=(255, 255, 255), outline=(28, 68, 110))
        d.rectangle([x + w - 44, y + h - 24, x + w - 12, y + h - 12],
                    fill=(255, 255, 255), outline=RED, width=2)
        d.text((x + w - 40, y + h - 24), "✓", font=sans_b(11), fill=RED)
    elif kind == "boat":
        d.rectangle([x, y, x + w, y + h], fill=(140, 200, 228))
        d.ellipse([x + w - 30, y + 3, x + w - 12, y + 21], fill=(245, 220, 120))
        d.rectangle([cx - 2, y + 4, cx + 2, y + 22], fill=(90, 60, 40))
        d.polygon([(cx + 3, y + 6), (cx + 44, y + 22), (cx + 3, y + 22)],
                  fill=(255, 255, 255))
        d.polygon([(cx - 3, y + 6), (cx - 40, y + 22), (cx - 3, y + 22)],
                  fill=(235, 235, 235))
        d.ellipse([x + 8, y + h - 16, x + w - 8, y + h - 4], fill=(110, 85, 55))
        for px in (28, 62, 96, 130, 164, 198):
            d.ellipse([x + px, y + h - 26, x + px + 8, y + h - 18],
                      fill=(28, 68, 110))
    elif kind == "monastery":
        d.rectangle([x, y + h - 12, x + w, y + h], fill=(110, 165, 110))
        d.rectangle([x + 14, y + 16, x + w - 14, y + h - 12],
                    fill=(232, 220, 190), outline=(150, 120, 60))
        d.polygon([(x + 8, y + 16), (cx, y + 4), (x + w - 8, y + 16)],
                  fill=(200, 150, 50))
        d.ellipse([cx - 12, y, cx + 12, y + 12], fill=(220, 170, 60))
        for i in range(4):
            d.rectangle([x + 24 + i * 34, y + 22, x + 36 + i * 34, y + 32],
                        fill=(28, 68, 110))
        for px, py in ((16, 6), (190, 8)):
            d.ellipse([x + px, y + py, x + px + 16, y + py + 10],
                      fill=(185, 185, 185))
    elif kind == "dome":
        d.rectangle([x, y + h - 12, x + w, y + h], fill=(210, 190, 150))
        d.rectangle([x + 18, y + 20, x + w - 18, y + h - 12],
                    fill=(240, 230, 210), outline=(150, 120, 60))
        d.pieslice([cx - 22, y + 2, cx + 22, y + 30], 180, 360,
                   fill=(220, 170, 60))
        d.rectangle([cx - 2, y, cx + 2, y + 5], fill=(220, 170, 60))
        for i in range(5):
            d.rectangle([x + 26 + i * 32, y + 24, x + 36 + i * 32, y + h - 12],
                        fill=(255, 255, 255), outline=(150, 120, 60))
    elif kind == "missile":
        d.rectangle([x, y + h - 12, x + w, y + h], fill=(150, 160, 140))
        for bx in range(x + 6, x + w - 6, 18):
            d.rectangle([bx, y + h - 26, bx + 13, y + h - 12], fill=(80, 86, 100))
            d.rectangle([bx + 3, y + h - 32, bx + 10, y + h - 26],
                        fill=(80, 86, 100))
        d.line([x + 16, y + h - 18, cx, y + 6, x + w - 16, y + h - 22],
               fill=(90, 90, 90), width=3)
        d.polygon([(cx - 10, y + 4), (cx + 10, y + 4), (cx, y + 16)],
                  fill=RED)
        d.ellipse([cx - 16, y + 16, cx + 16, y + 30], fill=(240, 200, 80))
        for px, py in ((24, 8), (60, 5), (170, 8), (205, 6)):
            d.ellipse([x + px, y + py, x + px + 6, y + py + 6],
                      fill=(255, 255, 255))
    elif kind == "market":
        d.rectangle([x, y, x + w, y + h], fill=(250, 225, 180))
        for i, col in enumerate(((200, 60, 60), (60, 120, 200), (60, 160, 90),
                                 (220, 150, 40))):
            bx = x + 10 + i * 52
            d.rectangle([bx, y + 14, bx + 40, y + h - 6], fill=col)
            d.arc([bx + 10, y + 4, bx + 30, y + 20], 180, 360, fill=INK, width=3)
        d.ellipse([x + w - 34, y + 2, x + w - 6, y + 28], fill=RED)
        d.text((x + w - 28, y + 7), "%", font=sans_b(12), fill=(255, 255, 255))
    elif kind == "lab":
        d.rectangle([x, y, x + w, y + h], fill=(215, 238, 222))
        d.polygon([(cx - 18, y + 8), (cx + 18, y + 8), (cx + 26, y + h - 6),
                   (cx - 26, y + h - 6)], fill=(200, 230, 240),
                  outline=(28, 68, 110), width=2)
        d.rectangle([cx - 21, y + h - 18, cx + 21, y + h - 8],
                    fill=(80, 180, 120))
        d.rectangle([x + 8, y + 6, x + 38, y + 34], fill=(255, 255, 255),
                    outline=(28, 68, 110), width=2)
        d.text((x + 16, y + 10), "+", font=sans_b(14), fill=(31, 120, 62))
        d.rectangle([x + w - 48, y + 6, x + w - 18, y + 30],
                    fill=(255, 255, 255), outline=(28, 68, 110), width=2)
        d.rectangle([x + w - 42, y + 12, x + w - 24, y + 24], fill=(80, 180, 120))
    elif kind == "rig":
        d.rectangle([x, y, x + w, y + h], fill=(140, 200, 228))
        d.rectangle([x + 24, y + 10, x + w - 24, y + 20], fill=(80, 86, 100))
        for i in range(4):
            d.line([x + 34 + i * 44, y + 20, x + 28 + i * 44, y + h - 8],
                   fill=(80, 86, 100), width=4)
        d.rectangle([cx - 5, y + 2, cx + 5, y + 10], fill=(200, 60, 60))
        for px in (14, 60, 110, 160, 205):
            d.arc([x + px, y + h - 18, x + px + 18, y + h - 6], 0, 180,
                  fill=(255, 255, 255), width=3)
    elif kind == "balloons":
        d.rectangle([x, y + h - 12, x + w, y + h], fill=(110, 165, 110))
        for i, col in enumerate(((200, 60, 60), (60, 120, 200), (240, 200, 80),
                                 (60, 160, 90), (180, 80, 180))):
            bx = x + 10 + i * 42
            d.ellipse([bx, y + 2, bx + 32, y + 24], fill=col)
            d.line([bx + 16, y + 24, bx + 10, y + h - 12], fill=INK, width=2)
        for i in range(4):
            d.rectangle([x + 14 + i * 50, y + h - 24, x + 30 + i * 50, y + h - 12],
                        fill=(80, 86, 100))
    elif kind == "heli":
        d.rectangle([x, y + h - 12, x + w, y + h], fill=(110, 165, 110))
        d.polygon([(x + 6, y + 12), (cx, y + 2), (x + w - 6, y + 12)],
                  fill=(90, 140, 90))
        d.ellipse([cx - 34, y + 12, cx + 22, y + 30], fill=(200, 60, 60))
        d.rectangle([cx + 20, y + 16, x + w - 10, y + 24], fill=(200, 60, 60))
        d.line([cx - 40, y + 10, cx + 30, y + 10], fill=INK, width=4)
        d.line([cx, y + 30, cx, y + h - 12], fill=INK, width=3)
        d.ellipse([cx - 8, y + 16, cx + 4, y + 26], fill=(200, 230, 240))
        d.ellipse([x + w - 30, y + 3, x + w - 12, y + 19], fill=(245, 220, 120))
    d.rectangle([x, y, x + w, y + h], outline=RULE)


# ---------------------------------------------------------------- page
def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # --- top strip
    centre(d, W // 2, 6,
           "39 STORIES  ·  12 REGIONS  ·  23 FIELDS  ·  13 DRAWN SCENES  ·  "
           "ALL HAPPENED OR FIRST REPORTED ON SAT 28 NOV 2026",
           sans_b(11), INK)
    d.line([M, 24, W - M, 24], fill=INK, width=2)

    # --- masthead: the date IS the title
    centre(d, W // 2, 28, "Saturday 28 November 2026", serif(50), INK)
    centre(d, W // 2, 88,
           "Taipei votes under warplanes' shadow, Victoria turns after "
           "twelve years, and a blast beside an Afghan school kills ten",
           serif_it(15), RED)
    d.line([M, 110, W - M, 110], fill=RULE, width=1)

    # --- UTC timeline strip
    d.rectangle([M, 114, W - M, 132], fill=PALE)
    centre(d, W // 2, 118, TIMELINE, sans(10), INK)

    # --- lead row: Taipei (left) + map (right)
    ly, lh = 138, 196
    lw, mx = 588, M + 588 + 8
    mw = W - M - mx
    # lead card
    d.rectangle([M, ly, M + lw, ly + lh], outline=INK, width=1)
    d.rectangle([M, ly, M + lw, ly + 20], fill=NAVY)
    text(d, M + 8, ly + 4, "1", sans_b(11), (255, 255, 255))
    text(d, M + 26, ly + 4, "TAIPEI  ·  EAST ASIA  ·  ELECTION",
         sans_b(10), (255, 255, 255))
    badge(d, M + lw - 78, ly + 3, "CONFIRMED", BADGE_FILL["CONFIRMED"])
    scene(d, M + 8, ly + 28, 168, 158, "taipei")
    tx = M + 184
    tw_ = M + lw - 8 - tx
    for i, ln in enumerate(fit(d, "KMT holds Taipei as DPP doubles its haul",
                               serif(19), tw_, 2, "lead headline")):
        text(d, tx, ly + 28 + i * 22, ln, serif(19), INK)
    # seat bar chart: 22 squares KMT 11 / Indep 1 / DPP 10
    cy0 = ly + 78
    sq, gap = 13, 2
    x0 = tx
    for i in range(22):
        col = (28, 68, 110) if i < 11 else ((150, 150, 150) if i == 11
                                            else (31, 120, 62))
        d.rectangle([x0 + i * (sq + gap), cy0, x0 + i * (sq + gap) + sq,
                     cy0 + sq], fill=col)
    text(d, tx, cy0 + 16, "22 CITIES AND COUNTIES — UNOFFICIAL COUNT",
         sans_b(8), GREY)
    text(d, tx, cy0 + 28, "KMT 11", sans_b(9), (28, 68, 110))
    text(d, tx + 52, cy0 + 28, "Indep. 1", sans_b(9), GREY)
    text(d, tx + 116, cy0 + 28, "DPP 10  (5 in 2022)", sans_b(9),
         (31, 120, 62))
    # vote share bars
    by = cy0 + 46
    text(d, tx, by, "Chiang, KMT: 53.7%", sans_b(9), INK)
    d.rectangle([tx + 128, by + 1, tx + 128 + 107, by + 10], fill=(28, 68, 110))
    text(d, tx, by + 14, "Shen, DPP: 45.7%", sans_b(9), INK)
    d.rectangle([tx + 128, by + 15, tx + 128 + 91, by + 24], fill=(31, 120, 62))
    for i, ln in enumerate(fit(
            d, "33 Chinese warplanes and 8 warships circled the island in "
               "the 24 hours before the vote; the DPP takes Taichung.",
            sans(9), tw_, 2, "lead dek")):
        text(d, tx, ly + 152 + i * 11, ln, sans(9), INK)
    text(d, tx, ly + 176, "08:00 UTC polls close · REUTERS / AP",
         sans(8), GREY)

    # map card
    d.rectangle([mx, ly, mx + mw, ly + lh], outline=INK, width=1)
    centre(d, mx + mw // 2, ly + 4, "WHERE IT HAPPENED  —  pins = picture "
           "numbers", sans_b(10), INK)
    mapx, mapy, mapw, maph = mx + 8, ly + 22, mw - 16, 108
    d.rectangle([mapx, mapy, mapx + mapw, mapy + maph], fill=SEA)
    def proj(lon, lat):
        return (mapx + (lon + 180) / 360.0 * mapw,
                mapy + (90 - lat) / 180.0 * maph)
    for poly in CONTINENTS:
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=LAND,
                  outline=(120, 150, 110))
    for i, (lon, lat, _name) in enumerate(PINS, 1):
        px, py = proj(lon, lat)
        if i == 12:
            px += 18
            py += 10
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                  outline=(255, 255, 255))
        d.text((px, py - 5), str(i), font=sans_b(8), fill=(255, 255, 255),
               anchor="ma")
    # map legend, two columns
    lf = sans(8)
    for i, (_lon, _lat, name) in enumerate(PINS, 1):
        col = 0 if i <= 7 else 1
        row = (i - 1) % 7
        lx = mx + 10 + col * (mw // 2)
        ly2 = ly + 136 + row * 8
        text(d, lx, ly2, "%d %s" % (i, name), lf, INK)

    # --- THE DAY IN NUMBERS
    ny, nh = 340, 42
    d.rectangle([M, ny, W - M, ny + nh], fill=NAVY)
    cw = CW // 6
    for i, (num, label) in enumerate(NUMBERS):
        cx0 = M + i * cw
        if i:
            d.line([cx0, ny + 6, cx0, ny + nh - 6], fill=(90, 110, 140), width=1)
        centre(d, cx0 + cw // 2, ny + 4, num, serif(19), (255, 255, 255))
        centre(d, cx0 + cw // 2, ny + 27, label, sans(7), (200, 210, 225))
    text(d, M + 4, ny - 13, "", sans(8))

    # --- pictured grid: 12 stories, 4 x 3
    gy = 384
    cellw, cellh, gap = 243, 122, 8
    for idx, (place, field, bdg, head, body, src, kind) in enumerate(PIC):
        r, c = divmod(idx, 4)
        x = M + c * (cellw + gap)
        y = gy + r * (cellh + 5)
        d.rectangle([x, y, x + cellw, y + cellh], outline=RULE, width=1)
        scene(d, x + 1, y + 1, cellw - 2, 40, kind)
        num = idx + 2
        d.ellipse([x + 5, y + 44, x + 19, y + 58], fill=RED)
        d.text((x + 12, y + 46), str(num), font=sans_b(8),
               fill=(255, 255, 255), anchor="ma")
        badge(d, x + 23, y + 45, bdg, BADGE_FILL[bdg])
        text(d, x + 23, y + 60, "%s — %s · %s" % (place, field, src), sans_b(8), RED)
        for i, ln in enumerate(fit(d, head, serif(11), cellw - 10, 2,
                                   "grid headline %d" % num)):
            text(d, x + 5, y + 71 + i * 11, ln, serif(11), INK)
        for i, ln in enumerate(fit(d, body, sans(8), cellw - 10, 3,
                                   "grid body %d" % num)):
            text(d, x + 5, y + 71 + 2 * 11 + i * 9, ln, sans(8), GREY)

    # --- ALSO ON SATURDAY: 26 briefs, two columns
    ay = gy + 3 * cellh + 2 * 5 + 4
    text(d, M, ay, "ALSO ON SATURDAY  —  26 MORE STORIES, EACH WITH ITS "
         "SOURCE", sans_b(12), RED)
    d.line([M, ay + 16, W - M, ay + 16], fill=RED, width=1)
    bf = sans(9)
    colw = (CW - 16) // 2
    for i, (num, place, head, src) in enumerate(BRIEFS):
        col = 0 if i < 13 else 1
        row = i % 13
        bx = M + col * (colw + 16)
        by = ay + 22 + row * 12
        line = "%d  %s — %s  ·  %s" % (num, place, head, src)
        assert tw(d, line, bf) <= colw, "brief too wide: %r" % line
        text(d, bx, by, line, bf, INK)

    # --- DATE CHECK
    dy = ay + 22 + 13 * 12 + 8
    d.rectangle([M, dy, W - M, dy + 30], outline=RED, width=2)
    d.rectangle([M, dy, M + 92, dy + 30], fill=RED)
    centre(d, M + 46, dy + 9, "DATE CHECK", sans_b(10), (255, 255, 255))
    text(d, M + 100, dy + 3,
         "Other days' news, left out on purpose:  Germany's €556bn budget "
         "(Fri 27)  ·  Kenya cult verdict (Fri 27)  ·  ICJ Rohingya ruling "
         "(21 Nov)", sans(9), INK)
    text(d, M + 100, dy + 16,
         "$6.3bn crypto theft (29 Oct)  ·  Spain votes (Sun 29)  ·  COP31 "
         "collapse (Sun 22)  ·  CORRECTION: the Myanmar strike hit a school "
         "and monastery, not a wedding; Kunar toll updated 7 → 10 dead.",
         sans(9), INK)

    # --- footer: HOW SURE legend + sources
    fy = dy + 34
    text(d, M, fy, "HOW SURE:", sans_b(9), INK)
    fx = M + 62
    for label, note in (("CONFIRMED", "2+ outlets"),
                        ("REPORTED", "one named outlet"),
                        ("CLAIM", "one side, unverified"),
                        ("OFFICIAL", "an authority's own word")):
        w = badge(d, fx, fy, label, BADGE_FILL[label])
        fx += w + 4
        text(d, fx, fy + 1, note, sans(8), GREY)
        fx += int(tw(d, note, sans(8))) + 14
    src_line = ("SOURCES: AP · REUTERS · ABC · BBC · AFP · FRANCE 24 · "
                "TIMES OF ISRAEL · HAARETZ · MSF · UN NEWS · SPA · ADOBE · "
                "IMF · LA NACIÓN · AL JAZEERA · JAPAN TIMES · CNBC · "
                "YONHAP · SPORTSTAR · PHYS.ORG")
    assert tw(d, src_line, sans(8)) <= CW, "sources line too wide"
    text(d, M, fy + 14, src_line, sans(8), GREY)
    centre(d, W // 2, fy + 26,
           "Saturday 28 November 2026  ·  The world in one day  ·  39 stories  ·  all art drawn, no photographs",
           serif_it(10), GREY)
    assert fy + 36 <= H - 4, "page overflow: footer ends %d" % (fy + 36)
    return img


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    img = render()
    out = os.path.join(here, "entry.png")
    img.save(out, "PNG")
    print("wrote %s %dx%d" % (out, img.width, img.height))
