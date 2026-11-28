#!/usr/bin/env python3
"""THE SATURDAY GLOBE -- Saturday 28 November 2026, one page, 41 stories.

Draws a broadsheet front page with Pillow and writes entry.png (1024x1024).
Deterministic: no randomness, no clock, no network. Running it twice produces
byte-identical output.

Layout (y bands, canvas 1024x1024):
  top strip / masthead / date line / red subline / region chips / UTC bar
  lead row: 3 big pictured stories + THE DAY IN NUMBERS column
  mid row: 5 pictured stories
  small row: 5 pictured stories
  ALSO ON SATURDAY: 28 more stories in 4 columns
  world map with 13 numbered pins + DATE CHECK box
  footer: how-sure legend, sources, drawing note
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# ---------------------------------------------------------------- palette
PAPER = (247, 241, 227)
PAPER2 = (250, 246, 236)
INK = (20, 20, 20)
NAVY = (20, 38, 77)
NAVY2 = (28, 52, 102)
RED = (176, 32, 32)
RED_DK = (140, 22, 22)
GOLD = (180, 138, 20)
GREY = (107, 107, 107)
LGREY = (210, 204, 190)
BLUE = (31, 78, 121)
SKY = (176, 208, 226)
SKY_DK = (140, 178, 205)
SEA = (214, 230, 238)
LAND = (168, 178, 142)
GREEN = (96, 128, 80)
BROWN = (122, 90, 60)

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS_I = "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, fnt, width):
    """Greedy word wrap; returns list of lines that fit `width` pixels."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(d, x, y, lines, fnt, fill=INK, leading=None, align="left", width=None):
    """Draw lines; returns y just below the last line."""
    if leading is None:
        leading = fnt.size + 2
    for line in lines:
        if align == "center" and width is not None:
            d.text((x + (width - d.textlength(line, font=fnt)) / 2, y), line,
                   font=fnt, fill=fill)
        else:
            d.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def vgrad(d, box, top, bottom, steps=24):
    """Vertical gradient inside box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    for i in range(steps):
        t = i / (steps - 1)
        col = tuple(int(top[c] + (bottom[c] - top[c]) * t) for c in range(3))
        yy0 = y0 + (y1 - y0) * i // steps
        yy1 = y0 + (y1 - y0) * (i + 1) // steps
        d.rectangle([x0, yy0, x1, yy1], fill=col)


def person(d, x, y, s, shirt, skin=(214, 178, 140), pants=(40, 44, 60)):
    """A small standing figure, s = height in px."""
    d.ellipse([x - s * 0.16, y, x + s * 0.16, y + s * 0.22], fill=skin)
    d.polygon([(x - s * 0.20, y + s * 0.24), (x + s * 0.20, y + s * 0.24),
               (x + s * 0.14, y + s * 0.62), (x - s * 0.14, y + s * 0.62)],
              fill=shirt)
    d.rectangle([x - s * 0.13, y + s * 0.62, x - s * 0.02, y + s], fill=pants)
    d.rectangle([x + s * 0.02, y + s * 0.62, x + s * 0.13, y + s], fill=pants)


def house(d, x, y, w, h, wall, roof, win=(60, 90, 130)):
    """Simple house: wall rect, triangular roof, door, two windows."""
    d.polygon([(x - 4, y), (x + w / 2, y - h * 0.32), (x + w + 4, y),
               (x + w, y), (x, y)], fill=roof)
    d.rectangle([x, y, x + w, y + h], fill=wall)
    d.rectangle([x + w * 0.42, y + h * 0.45, x + w * 0.58, y + h], fill=(70, 52, 38))
    d.rectangle([x + w * 0.10, y + h * 0.16, x + w * 0.30, y + h * 0.42], fill=win)
    d.rectangle([x + w * 0.70, y + h * 0.16, x + w * 0.90, y + h * 0.42], fill=win)


def smoke(d, x, y, r, col=(120, 118, 112)):
    d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    d.ellipse([x - r * 0.6, y - r * 1.7, x + r * 0.8, y - r * 0.3], fill=col)
    d.ellipse([x + r * 0.3, y - r * 2.4, x + r * 1.4, y - r * 1.2], fill=col)


def tree(d, x, y, s, col=GREEN):
    d.rectangle([x - 1, y, x + 1, y + s * 0.3], fill=(90, 66, 44))
    d.polygon([(x - s * 0.35, y + s * 0.1), (x, y - s * 0.55),
               (x + s * 0.35, y + s * 0.1)], fill=col)
    d.polygon([(x - s * 0.28, y - s * 0.2), (x, y - s * 0.75),
               (x + s * 0.28, y - s * 0.2)], fill=col)


def sun(d, x, y, r, col=(240, 196, 60)):
    d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    for a in range(0, 360, 45):
        import math
        x1 = x + int((r + 2) * math.cos(math.radians(a)))
        y1 = y + int((r + 2) * math.sin(math.radians(a)))
        x2 = x + int((r + 6) * math.cos(math.radians(a)))
        y2 = y + int((r + 6) * math.sin(math.radians(a)))
        d.line([x1, y1, x2, y2], fill=col, width=2)


def status_chip(d, x, y, status):
    """Small status tag; returns width used."""
    cols = {"CONFIRMED": (NAVY, (255, 255, 255)),
            "REPORTED": (GOLD, (255, 255, 255)),
            "CLAIM": (RED, (255, 255, 255)),
            "OFFICIAL": ((52, 92, 52), (255, 255, 255))}
    bg, fg = cols[status]
    f = font(SANS_B, 8)
    w = int(d.textlength(status, font=f)) + 8
    d.rounded_rectangle([x, y, x + w, y + 11], radius=2, fill=bg)
    d.text((x + 4, y + 1), status, font=f, fill=fg)
    return w


# ------------------------------------------------------------------- data
# 13 pictured stories: (num, region, kicker, headline, body, why, badge,
#                       source, status, scene)
PICTURED = [
    (1, "S. ASIA", "KUNAR — DISASTER",
     "Blast beside Afghan school kills 10",
     "A mining-explosives depot blew up beside a school in Asadabad at 10am.",
     "The deadliest school blast in years.",
     "10 DEAD · 110 HURT", "AP / CNN", "REPORTED", "kunar"),
    (2, "SE ASIA", "MAGWAY — WAR",
     "Airstrike on village school kills 30 or more",
     "Four 500-lb bombs hit a school and monastery in Sinbaungwe, the opposition says.",
     "Reported Saturday; toll unverified.",
     "30+ DEAD", "REUTERS / NUG", "REPORTED", "myanmar"),
    (3, "EUROPE", "KYIV — WAR",
     "Russia says it downed 1,246 Ukrainian drones",
     "A near-record night: 460+ drones headed for Moscow; Ukraine says 141 of 162 stopped.",
     "Moscow's biggest claimed air battle.",
     "1,246 CLAIMED", "REUTERS / AP", "CLAIM", "drones"),
    (4, "E. ASIA", "TAIPEI — ELECTION",
     "Ruling party gains, KMT holds Taipei",
     "The DPP takes 9 of 22 cities, up from 5, and wins Taichung.",
     "A modest DPP win — watched closely in Beijing.",
     "33 WARPLANES · 8 WARSHIPS", "REUTERS", "CONFIRMED", "taiwan"),
    (5, "OCEANIA", "MELBOURNE — ELECTION",
     "Labor loses Victoria after 12 years",
     "Coalition wins in a landslide; Jess Wilson, 36, first elected female premier.",
     "Labor falls from 54 seats to about five — its worst result.",
     "COALITION WINS", "ABC / REUTERS", "CONFIRMED", "victoria"),
    (6, "MIDDLE EAST", "GAZA CITY — WAR",
     "Funerals for two MSF guards killed in Gaza strike",
     "Hundreds bury two unarmed watchmen killed in a Friday-night drone strike.",
     "The 17th MSF staff killed in Gaza since October 2023.",
     "2 DEAD · CLINIC HIT", "MSF / REUTERS", "REPORTED", "gaza"),
    (7, "MIDDLE EAST", "RIYADH — WAR",
     "Saudi intercepts Houthi missile aimed at Riyadh",
     "Air defences down a cruise missile; strikes on Sanaa wound 13 to 15.",
     "Both capitals hit on the same day — the second time in four days.",
     "MISSILE DOWNED", "SPA / REUTERS", "REPORTED", "riyadh"),
    (8, "N. AMERICA", "NEW YORK — BUSINESS",
     "Black Friday online spend hits record $13.1bn",
     "US shoppers spend 11.1% more online, beating Adobe's $12.9bn forecast.",
     "A record day — and a test of the consumer under inflation.",
     "$13.1BN · +11.1%", "REUTERS / ADOBE", "CONFIRMED", "blackfriday"),
    (9, "AFRICA", "ENTEBBE — HEALTH",
     "Uganda starts Africa's first mRNA Ebola trial",
     "Screening under way for 224 volunteers in a Phase I Moderna trial.",
     "The first trial of its kind in Africa — as the strain rages next door.",
     "FIRST mRNA TRIAL", "REUTERS", "OFFICIAL", "uganda"),
    (10, "LATIN AM.", "FALKLANDS — LAW",
     "Tribunal rejects Argentina bid to halt oil drilling",
     "The tribunal rules 18-3 it cannot decide sovereignty; drilling from March 2027.",
     "A first-round defeat for Buenos Aires — Milei: 'not the final word'.",
     "TRIBUNAL 18–3", "UN NEWS / REUTERS", "OFFICIAL", "falklands"),
    (11, "EUROPE", "CRETE — MIGRATION",
     "Greece rescues about 1,000 off Crete in a day",
     "A dozen-plus operations bring migrants ashore; at Gavdos, 41 rescued, two dead.",
     "One of the biggest single-day rescues in the Aegean this year.",
     "~1,000 RESCUED", "REUTERS", "CONFIRMED", "crete"),
    (12, "N. AMERICA", "NEW YORK — CULTURE",
     "Macy's 100th parade marches two days late",
     "The centennial parade steps off at 8:30am with 100 balloons, two days late.",
     "A century of parades, and the first time weather moved it.",
     "100TH PARADE", "AP", "CONFIRMED", "macys"),
    (13, "LATIN AM.", "PERU — DISASTER",
     "Military helicopter crash kills eight",
     "A Mi-17 goes down on a night rescue in the VRAEM valley; the pilot survives.",
     "Eight dead in the valley where the army fights the drug war.",
     "8 DEAD", "BBC / AFP", "REPORTED", "peru"),
]

# 28 more stories: (num, region, place, text, source)
BRIEFS = [
    (14, "EUROPE", "PARIS", "S&P cuts France's outlook to negative", "France 24"),
    (15, "EUROPE", "PARIS", "France enters technical recession; Q3 GDP revised to -0.2%",
     "France 24"),
    (16, "EUROPE", "TIRANA", "Protests continue across Albania; police use water cannon",
     "Reuters"),
    (17, "EUROPE", "IBIZA", "Spain races to contain oil spill after a ship capsizes",
     "France 24"),
    (18, "EUROPE", "BRUSSELS", "EU defence chief warns budget cuts could hit defence and space",
     "France 24"),
    (19, "MIDDLE EAST", "JERUSALEM", "Netanyahu offers rotation deal; rival Eisenkot could be PM first",
     "Reuters"),
    (20, "MIDDLE EAST", "BAGHDAD", "Iran urges Iraq to reject US interference", "Reuters"),
    (21, "MIDDLE EAST", "BEIRUT", "Eight nations urge Palestinian elections in 2027", "Reuters"),
    (22, "MIDDLE EAST", "ANKARA", "IMF warns Türkiye faces a challenging economic year", "IMF"),
    (23, "AFRICA", "LUBERO", "Uganda to pull troops from eastern DR Congo after row",
     "France 24"),
    (24, "AFRICA", "JOHANNESBURG", "Data delays elections to 2028", "Africanews"),
    (25, "S. ASIA", "NEYSHABUR", "Alcohol poisoning cases reach 241, five dead", "Today.Az"),
    (26, "S. ASIA", "CHENNAI", "Vaz, Savitha Shri sweep junior chess titles", "Sportstar"),
    (27, "SE ASIA", "BANGKOK", "Thailand to ban Myanmar mining chemicals", "Reuters"),
    (28, "SE ASIA", "BANGKOK", "Thailand targets 11m long-haul tourists, $23bn revenue in 2027",
     "Today.Az"),
    (29, "E. ASIA", "TOKYO", "Births rise for first time in 11 years", "Japan Times"),
    (30, "E. ASIA", "SHANGHAI", "Composite jumps 3.73%, Hang Seng up 2.1%", "CNBC"),
    (31, "E. ASIA", "SEOUL", "South Korea breaks ground on a major AI data centre", "Yonhap"),
    (32, "LATIN AM.", "BRASILIA", "Lula picks a banker to head the central bank", "La Nación"),
    (33, "LATIN AM.", "CARACAS", "Venezuela to repeal opposition ban law", "Al Jazeera"),
    (34, "LATIN AM.", "MEXICO CITY", "Albanese lands after Costa Rica barred her", "Reuters"),
    (35, "N. AMERICA", "SAN FRANCISCO", "OpenAI countersues Apple over trade secrets", "Reuters"),
    (36, "N. AMERICA", "NEW YORK", "United Fidelity Bank closes after 112 years", "Today.Az"),
    (37, "OCEANIA", "CHRISTCHURCH", "Akash Deep five-for, NZ win by 396", "Sportstar"),
    (38, "OCEANIA", "MELBOURNE", "One Nation set to win Victorian seats", "ABC"),
    (39, "WORLD", "GENEVA", "Gukesh–Sindarov Game 4 drawn, match level 2–2", "Sportstar"),
    (40, "WORLD", "SPACE", "Telescope images a black hole's jet in detail", "Phys.org"),
    (41, "WORLD", "NEW YORK", "Google eyes extra computing capacity from SpaceX", "Today.Az"),
]

NUMBERS = [
    ("1,246", "drones Russia says it downed overnight"),
    ("$13.1bn", "record US Black Friday online spend"),
    ("110", "hurt in the Kunar school blast"),
    ("~1,000", "rescued off Crete in a single day"),
    ("100", "balloons in Macy's 100th parade"),
]

TIMELINE = ("SATURDAY IN UTC — 04:27 Houthi missile aimed at Riyadh downed · "
            "05:30 Blast beside Kunar school · 07:00 Polls close in Victoria · "
            "08:00 Polls close in Taiwan · 13:30 Macy's 100th parade steps off · "
            "15:48 Black Friday: $13.1bn, a record")

DATE_CHECK = ("NOT ON THIS PAGE — Friday's news: Germany's €556bn budget (27 Nov) · "
              "Kenya cult verdict (27 Nov) · ICJ Rohingya ruling (21 Nov) · "
              "$6.3bn crypto theft (29 Oct)")

REGIONS = [("EUROPE", 7), ("MIDDLE EAST", 6), ("LATIN AM.", 5), ("E. ASIA", 4),
           ("N. AMERICA", 4), ("AFRICA", 3), ("S. ASIA", 3), ("SE ASIA", 3),
           ("OCEANIA", 3), ("WORLD", 3)]

# map pins: (num, name, lon, lat)
PINS = [(1, "Asadabad", 71.1, 34.9), (2, "Sinbaungwe", 94.9, 19.6),
        (3, "Kyiv", 30.5, 50.5), (4, "Taipei", 121.6, 25.0),
        (5, "Melbourne", 145.0, -37.8), (6, "Gaza City", 34.5, 31.5),
        (7, "Riyadh", 46.7, 24.7), (8, "New York", -74.0, 40.7),
        (9, "Entebbe", 32.5, 0.05), (10, "Falklands", -59.0, -51.7),
        (11, "Crete", 25.0, 35.2), (12, "New York", -74.0, 40.7),
        (13, "Peru", -73.9, -12.5)]


# ------------------------------------------------------------------ scenes
def scene_kunar(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (196, 222, 235), (232, 226, 200))
    sun(d, x + w - 26, y + 20, 11)
    d.polygon([(x, y + h * 0.62), (x + w * 0.22, y + h * 0.28),
               (x + w * 0.42, y + h * 0.62)], fill=(96, 110, 128))
    d.polygon([(x + w * 0.55, y + h * 0.62), (x + w * 0.82, y + h * 0.18),
               (x + w, y + h * 0.62)], fill=(70, 82, 104))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(122, 148, 92))
    house(d, x + w * 0.28, y + h * 0.42, w * 0.44, h * 0.24,
          (240, 232, 214), (178, 44, 36))
    smoke(d, x + w * 0.62, y + h * 0.30, 9)
    smoke(d, x + w * 0.72, y + h * 0.18, 7, col=(150, 146, 138))
    d.ellipse([x + w * 0.70, y + h * 0.30, x + w * 0.78, y + h * 0.38],
              fill=(240, 150, 40))
    d.ellipse([x + w * 0.72, y + h * 0.32, x + w * 0.76, y + h * 0.36],
              fill=(250, 210, 90))
    person(d, x + w * 0.14, y + h * 0.72, 16, (176, 32, 32))
    person(d, x + w * 0.22, y + h * 0.76, 13, (31, 78, 121))


def scene_myanmar(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (222, 196, 160), (238, 220, 180))
    sun(d, x + 24, y + 18, 12, col=(240, 190, 70))
    d.polygon([(x, y + h * 0.66), (x + w * 0.18, y + h * 0.34),
               (x + w * 0.36, y + h * 0.66)], fill=(110, 140, 90))
    d.polygon([(x + w * 0.68, y + h * 0.66), (x + w * 0.86, y + h * 0.30),
               (x + w, y + h * 0.66)], fill=(96, 128, 80))
    d.rectangle([x, y + h * 0.66, x + w, y + h], fill=(150, 168, 104))
    house(d, x + w * 0.30, y + h * 0.46, w * 0.40, h * 0.22,
          (238, 228, 205), (122, 84, 48))
    # monastery spire
    d.polygon([(x + w * 0.78, y + h * 0.66), (x + w * 0.82, y + h * 0.30),
               (x + w * 0.86, y + h * 0.66)], fill=(196, 158, 60))
    d.ellipse([x + w * 0.805, y + h * 0.26, x + w * 0.835, y + h * 0.32],
              fill=(240, 196, 60))
    # jet + bomb burst
    d.polygon([(x + w * 0.52, y + h * 0.10), (x + w * 0.66, y + h * 0.16),
               (x + w * 0.52, y + h * 0.20)], fill=(52, 56, 62))
    d.ellipse([x + w * 0.44, y + h * 0.34, x + w * 0.54, y + h * 0.44],
              fill=(240, 150, 40))
    smoke(d, x + w * 0.50, y + h * 0.34, 8)
    person(d, x + w * 0.12, y + h * 0.74, 15, (140, 60, 60))
    person(d, x + w * 0.20, y + h * 0.78, 12, (60, 90, 140))


def scene_drones(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (16, 24, 52), (44, 62, 110))
    d.ellipse([x + w - 30, y + 12, x + w - 8, y + 34], fill=(232, 228, 200))
    d.ellipse([x + w - 26, y + 16, x + w - 12, y + 30], fill=(200, 196, 170))
    # drone silhouettes with lights
    for dx, dy, s in [(0.16, 0.22, 1.0), (0.42, 0.14, 0.8), (0.66, 0.30, 1.1),
                      (0.84, 0.18, 0.7), (0.30, 0.48, 0.9), (0.58, 0.52, 0.75)]:
        cx, cy = x + w * dx, y + h * dy
        d.ellipse([cx - 7 * s, cy - 2, cx + 7 * s, cy + 2], fill=(30, 34, 44))
        d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=(250, 200, 60))
        d.ellipse([cx - 9 * s, cy - 4, cx - 5 * s, cy], fill=(200, 200, 200))
        d.ellipse([cx + 5 * s, cy - 4, cx + 9 * s, cy], fill=(200, 200, 200))
    # explosion over a city skyline
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(24, 28, 44))
    for bx, bw, bh in [(0.04, 0.10, 0.30), (0.18, 0.08, 0.42), (0.30, 0.12, 0.26),
                       (0.46, 0.09, 0.48), (0.60, 0.11, 0.34), (0.76, 0.09, 0.44),
                       (0.88, 0.10, 0.30)]:
        d.rectangle([x + w * bx, y + h * (0.78 - bh * 0.5), x + w * (bx + bw),
                     y + h * 0.78], fill=(38, 44, 64))
    d.ellipse([x + w * 0.66, y + h * 0.52, x + w * 0.80, y + h * 0.66],
              fill=(240, 150, 40))
    d.ellipse([x + w * 0.70, y + h * 0.56, x + w * 0.76, y + h * 0.62],
              fill=(250, 210, 90))
    smoke(d, x + w * 0.73, y + h * 0.52, 8)


def scene_taiwan(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (188, 216, 232), (226, 232, 220))
    # Taipei 101 tower
    tx = x + w * 0.68
    for i in range(6):
        ww = 26 - i * 3
        yy = y + h * 0.18 + i * (h * 0.075)
        d.rectangle([tx - ww / 2, yy, tx + ww / 2, yy + h * 0.075],
                    fill=(52, 78, 110) if i % 2 == 0 else (66, 96, 130))
    d.polygon([(tx - 4, y + h * 0.18), (tx, y + h * 0.06),
               (tx + 4, y + h * 0.18)], fill=(52, 78, 110))
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(140, 164, 120))
    # ballot box + voters
    d.rectangle([x + w * 0.10, y + h * 0.52, x + w * 0.34, y + h * 0.78],
                fill=(240, 240, 235))
    d.rectangle([x + w * 0.10, y + h * 0.52, x + w * 0.34, y + h * 0.58],
                fill=(176, 32, 32))
    d.rectangle([x + w * 0.19, y + h * 0.46, x + w * 0.25, y + h * 0.54],
                fill=(255, 255, 255), outline=(20, 20, 20))
    person(d, x + w * 0.44, y + h * 0.62, 17, (31, 78, 121))
    person(d, x + w * 0.54, y + h * 0.66, 14, (176, 32, 32))
    # warplane silhouettes
    for dx, dy in [(0.18, 0.16), (0.38, 0.10), (0.58, 0.18)]:
        cx, cy = x + w * dx, y + h * dy
        d.polygon([(cx - 12, cy), (cx + 12, cy - 2), (cx + 14, cy + 1),
                   (cx - 8, cy + 3)], fill=(60, 64, 72))


def scene_victoria(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (200, 222, 236), (238, 232, 210))
    sun(d, x + w - 24, y + 18, 11)
    # parliament building with dome
    d.rectangle([x + w * 0.16, y + h * 0.42, x + w * 0.84, y + h * 0.80],
                fill=(232, 224, 200))
    d.ellipse([x + w * 0.42, y + h * 0.16, x + w * 0.58, y + h * 0.44],
              fill=(150, 170, 150))
    d.rectangle([x + w * 0.46, y + h * 0.10, x + w * 0.54, y + h * 0.20],
                fill=(150, 170, 150))
    for i in range(6):
        cx = x + w * (0.22 + i * 0.11)
        d.rectangle([cx - 4, y + h * 0.50, cx + 4, y + h * 0.80],
                    fill=(120, 110, 90))
    d.rectangle([x, y + h * 0.80, x + w, y + h], fill=(120, 148, 92))
    # celebrating crowd + flags
    person(d, x + w * 0.14, y + h * 0.68, 15, (31, 78, 121))
    person(d, x + w * 0.24, y + h * 0.72, 13, (176, 32, 32))
    person(d, x + w * 0.88, y + h * 0.70, 14, (52, 92, 52))
    d.polygon([(x + w * 0.86, y + h * 0.30), (x + w * 0.86, y + h * 0.52),
               (x + w * 0.97, y + h * 0.38)], fill=(31, 78, 121))


def scene_gaza(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (226, 214, 196), (240, 232, 214))
    # clinic building, white with red cross
    d.rectangle([x + w * 0.14, y + h * 0.34, x + w * 0.62, y + h * 0.80],
                fill=(246, 244, 238))
    d.rectangle([x + w * 0.30, y + h * 0.34, x + w * 0.46, y + h * 0.40],
                fill=(176, 32, 32))
    d.rectangle([x + w * 0.36, y + h * 0.28, x + w * 0.40, y + h * 0.46],
                fill=(176, 32, 32))
    d.rectangle([x + w * 0.20, y + h * 0.52, x + w * 0.30, y + h * 0.66],
                fill=(60, 90, 130))
    d.rectangle([x + w * 0.46, y + h * 0.52, x + w * 0.56, y + h * 0.66],
                fill=(60, 90, 130))
    # ambulance
    d.rectangle([x + w * 0.64, y + h * 0.58, x + w * 0.94, y + h * 0.76],
                fill=(255, 255, 255), outline=(176, 32, 32))
    d.rectangle([x + w * 0.74, y + h * 0.62, x + w * 0.78, y + h * 0.66],
                fill=(176, 32, 32))
    d.rectangle([x + w * 0.76, y + h * 0.60, x + w * 0.80, y + h * 0.68],
                fill=(176, 32, 32))
    d.ellipse([x + w * 0.68, y + h * 0.74, x + w * 0.72, y + h * 0.78],
              fill=(20, 20, 20))
    d.ellipse([x + w * 0.88, y + h * 0.74, x + w * 0.92, y + h * 0.78],
              fill=(20, 20, 20))
    d.rectangle([x, y + h * 0.80, x + w, y + h], fill=(170, 160, 140))
    smoke(d, x + w * 0.40, y + h * 0.26, 8)
    person(d, x + w * 0.10, y + h * 0.70, 14, (60, 60, 60))
    person(d, x + w * 0.20, y + h * 0.74, 12, (90, 90, 90))


def scene_riyadh(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (30, 44, 84), (90, 110, 150))
    # city skyline at dusk
    for bx, bw, bh in [(0.02, 0.14, 0.42), (0.20, 0.12, 0.58), (0.36, 0.16, 0.36),
                       (0.56, 0.12, 0.52), (0.72, 0.14, 0.40), (0.88, 0.10, 0.30)]:
        d.rectangle([x + w * bx, y + h * (0.82 - bh * 0.6), x + w * (bx + bw),
                     y + h * 0.82], fill=(52, 62, 96))
        for wy in range(3):
            d.rectangle([x + w * (bx + 0.03), y + h * (0.82 - bh * 0.6) + 6 + wy * 10,
                         x + w * (bx + 0.06), y + h * (0.82 - bh * 0.6) + 12 + wy * 10],
                        fill=(240, 200, 90))
    d.rectangle([x, y + h * 0.82, x + w, y + h], fill=(60, 52, 44))
    # interceptor streak + burst
    d.line([x + w * 0.55, y + h * 0.62, x + w * 0.78, y + h * 0.18],
           fill=(250, 220, 120), width=3)
    d.ellipse([x + w * 0.74, y + h * 0.10, x + w * 0.86, y + h * 0.22],
              fill=(240, 150, 40))
    d.ellipse([x + w * 0.77, y + h * 0.13, x + w * 0.83, y + h * 0.19],
              fill=(250, 220, 120))
    smoke(d, x + w * 0.80, y + h * 0.16, 7)
    d.ellipse([x + w * 0.18, y + h * 0.12, x + w * 0.24, y + h * 0.18],
              fill=(232, 228, 200))


def scene_blackfriday(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (240, 228, 200), (250, 244, 228))
    # storefront with sale signs
    d.rectangle([x + w * 0.08, y + h * 0.30, x + w * 0.92, y + h * 0.78],
                fill=(31, 78, 121))
    d.rectangle([x + w * 0.08, y + h * 0.30, x + w * 0.92, y + h * 0.44],
                fill=(176, 32, 32))
    d.text((x + w * 0.16, y + h * 0.33), "SALE  -30%",
           font=font(SANS_B, 13), fill=(255, 255, 255))
    for i in range(3):
        d.rectangle([x + w * (0.16 + i * 0.26), y + h * 0.52, x + w * (0.34 + i * 0.26),
                     y + h * 0.78], fill=(200, 220, 235))
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(150, 140, 120))
    # shopping bags + shoppers
    d.rectangle([x + w * 0.10, y + h * 0.66, x + w * 0.22, y + h * 0.80],
                fill=(240, 150, 40))
    d.rectangle([x + w * 0.78, y + h * 0.66, x + w * 0.90, y + h * 0.80],
                fill=(52, 92, 52))
    person(d, x + w * 0.44, y + h * 0.62, 16, (176, 32, 32))
    person(d, x + w * 0.56, y + h * 0.66, 13, (31, 78, 121))


def scene_uganda(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (206, 228, 222), (238, 234, 216))
    # clinic tent + vaccine vial
    d.polygon([(x + w * 0.12, y + h * 0.70), (x + w * 0.50, y + h * 0.28),
               (x + w * 0.88, y + h * 0.70)], fill=(255, 255, 255),
              outline=(31, 78, 121))
    d.rectangle([x + w * 0.44, y + h * 0.46, x + w * 0.56, y + h * 0.70],
                fill=(31, 78, 121))
    d.rectangle([x, y + h * 0.70, x + w, y + h], fill=(140, 168, 110))
    # vial with green liquid
    d.rectangle([x + w * 0.66, y + h * 0.30, x + w * 0.78, y + h * 0.58],
                fill=(220, 235, 245), outline=(60, 60, 60))
    d.rectangle([x + w * 0.66, y + h * 0.44, x + w * 0.78, y + h * 0.58],
                fill=(80, 160, 90))
    d.rectangle([x + w * 0.69, y + h * 0.24, x + w * 0.75, y + h * 0.30],
                fill=(120, 120, 120))
    person(d, x + w * 0.20, y + h * 0.66, 15, (176, 32, 32))
    person(d, x + w * 0.30, y + h * 0.70, 12, (52, 92, 52))
    tree(d, x + w * 0.90, y + h * 0.66, 18)


def scene_falklands(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (176, 208, 226), (226, 232, 238))
    # sea + oil rig
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(70, 120, 160))
    for i in range(4):
        d.line([x + w * (0.05 + i * 0.25), y + h * 0.62,
                x + w * (0.10 + i * 0.25), y + h * 0.58],
               fill=(220, 235, 245), width=2)
    d.rectangle([x + w * 0.38, y + h * 0.18, x + w * 0.62, y + h * 0.55],
                fill=(90, 96, 104))
    d.rectangle([x + w * 0.44, y + h * 0.28, x + w * 0.56, y + h * 0.40],
                fill=(240, 196, 60))
    d.line([x + w * 0.50, y + h * 0.18, x + w * 0.50, y + h * 0.06],
           fill=(60, 64, 72), width=3)
    d.polygon([(x + w * 0.50, y + h * 0.06), (x + w * 0.62, y + h * 0.10),
               (x + w * 0.50, y + h * 0.13)], fill=(176, 32, 32))
    # gavel
    d.rectangle([x + w * 0.74, y + h * 0.30, x + w * 0.92, y + h * 0.38],
                fill=(122, 90, 60))
    d.rectangle([x + w * 0.82, y + h * 0.38, x + w * 0.86, y + h * 0.56],
                fill=(90, 66, 44))
    d.ellipse([x + w * 0.74, y + h * 0.56, x + w * 0.94, y + h * 0.62],
              fill=(90, 66, 44))
    sun(d, x + 22, y + 20, 10)


def scene_crete(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (190, 220, 234), (120, 170, 200))
    # rescue boat + people in water
    d.rectangle([x, y + h * 0.52, x + w, y + h], fill=(60, 110, 150))
    d.polygon([(x + w * 0.14, y + h * 0.40), (x + w * 0.86, y + h * 0.40),
               (x + w * 0.78, y + h * 0.58), (x + w * 0.22, y + h * 0.58)],
              fill=(240, 240, 235))
    d.rectangle([x + w * 0.14, y + h * 0.40, x + w * 0.86, y + h * 0.46],
                fill=(176, 32, 32))
    d.rectangle([x + w * 0.44, y + h * 0.24, x + w * 0.56, y + h * 0.40],
                fill=(255, 255, 255), outline=(60, 60, 60))
    person(d, x + w * 0.30, y + h * 0.26, 13, (31, 78, 121))
    person(d, x + w * 0.66, y + h * 0.26, 13, (176, 32, 32))
    # swimmers with orange vests
    for dx in (0.18, 0.82):
        cx = x + w * dx
        d.ellipse([cx - 5, y + h * 0.66, cx + 5, y + h * 0.72], fill=(240, 150, 40))
        d.ellipse([cx - 3, y + h * 0.60, cx + 3, y + h * 0.66], fill=(214, 178, 140))
    sun(d, x + w - 22, y + 18, 10)


def scene_macys(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (196, 220, 238), (240, 234, 214))
    sun(d, x + 22, y + 18, 11)
    # balloon: big round character balloon
    d.ellipse([x + w * 0.30, y + h * 0.10, x + w * 0.70, y + h * 0.52],
              fill=(240, 196, 60))
    d.ellipse([x + w * 0.38, y + h * 0.20, x + w * 0.46, y + h * 0.28],
              fill=(255, 255, 255))
    d.ellipse([x + w * 0.54, y + h * 0.20, x + w * 0.62, y + h * 0.28],
              fill=(255, 255, 255))
    d.ellipse([x + w * 0.41, y + h * 0.23, x + w * 0.44, y + h * 0.26],
              fill=(20, 20, 20))
    d.ellipse([x + w * 0.57, y + h * 0.23, x + w * 0.60, y + h * 0.26],
              fill=(20, 20, 20))
    d.arc([x + w * 0.42, y + h * 0.32, x + w * 0.58, y + h * 0.44],
          start=10, end=170, fill=(20, 20, 20), width=2)
    # handlers with ropes
    d.line([x + w * 0.36, y + h * 0.52, x + w * 0.30, y + h * 0.72],
           fill=(60, 60, 60), width=1)
    d.line([x + w * 0.64, y + h * 0.52, x + w * 0.70, y + h * 0.72],
           fill=(60, 60, 60), width=1)
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(120, 130, 110))
    person(d, x + w * 0.28, y + h * 0.72, 14, (176, 32, 32))
    person(d, x + w * 0.72, y + h * 0.72, 14, (31, 78, 121))
    person(d, x + w * 0.86, y + h * 0.74, 12, (52, 92, 52))
    # buildings
    d.rectangle([x + w * 0.06, y + h * 0.44, x + w * 0.16, y + h * 0.78],
                fill=(120, 130, 150))
    d.rectangle([x + w * 0.86, y + h * 0.40, x + w * 0.96, y + h * 0.78],
                fill=(110, 120, 140))


def scene_peru(d, x, y, w, h):
    vgrad(d, (x, y, x + w, y + h), (210, 200, 180), (150, 160, 120))
    # valley mountains
    d.polygon([(x, y + h * 0.70), (x + w * 0.25, y + h * 0.22),
               (x + w * 0.50, y + h * 0.70)], fill=(96, 120, 88))
    d.polygon([(x + w * 0.40, y + h * 0.70), (x + w * 0.68, y + h * 0.14),
               (x + w, y + h * 0.70)], fill=(76, 100, 70))
    d.rectangle([x, y + h * 0.70, x + w, y + h], fill=(120, 140, 90))
    # helicopter, tilted, with rotor
    cx, cy = x + w * 0.50, y + h * 0.34
    d.line([cx - 26, cy - 12, cx + 26, cy - 16], fill=(40, 40, 40), width=3)
    d.ellipse([cx - 18, cy - 8, cx + 16, cy + 8], fill=(70, 96, 60))
    d.rectangle([cx + 14, cy - 4, cx + 34, cy + 2], fill=(70, 96, 60))
    d.rectangle([cx - 8, cy - 2, cx + 2, cy + 4], fill=(180, 220, 235))
    smoke(d, cx - 6, cy + 14, 7)
    person(d, x + w * 0.16, y + h * 0.74, 14, (140, 60, 60))
    person(d, x + w * 0.82, y + h * 0.76, 12, (31, 78, 121))
    tree(d, x + w * 0.90, y + h * 0.68, 16)


SCENES = {"kunar": scene_kunar, "myanmar": scene_myanmar, "drones": scene_drones,
          "taiwan": scene_taiwan, "victoria": scene_victoria, "gaza": scene_gaza,
          "riyadh": scene_riyadh, "blackfriday": scene_blackfriday,
          "uganda": scene_uganda, "falklands": scene_falklands,
          "crete": scene_crete, "macys": scene_macys, "peru": scene_peru}

# --------------------------------------------------------------------- map
# Dotted world map: land cells on a 60 x 16 grid (6 deg lon, 9 deg lat per
# cell; lat 84..-60). Ranges are (first_col, last_col) inclusive, per row.
DOTMAP = {
    1: [(4, 14), (32, 56)],
    2: [(3, 18), (28, 33), (34, 56)],
    3: [(4, 18), (27, 34), (35, 55)],
    4: [(5, 18), (27, 33), (35, 52), (53, 54)],
    5: [(6, 17), (28, 36), (36, 50), (52, 53)],
    6: [(8, 12), (29, 37), (36, 46)],
    7: [(11, 13), (30, 37), (40, 43), (44, 47)],
    8: [(13, 18), (30, 36), (45, 47)],
    9: [(13, 18), (31, 36)],
    10: [(14, 18), (32, 35), (47, 53)],
    11: [(14, 18), (32, 34), (47, 53)],
    12: [(14, 16), (32, 33), (47, 52)],
    13: [(15, 16), (48, 51)],
    14: [(15, 15)],
}


def draw_map(d, x, y, w, h):
    """World map: pale sea, dotted land, red numbered pins."""
    d.rectangle([x, y, x + w, y + h], fill=SEA)
    d.rectangle([x, y, x + w, y + h], outline=NAVY, width=1)
    dx, dy = w / 60.0, h / 16.0
    for row, ranges in DOTMAP.items():
        cy = y + row * dy + dy / 2
        for c0, c1 in ranges:
            for c in range(c0, c1 + 1):
                cx = x + c * dx + dx / 2
                d.ellipse([cx - 1.8, cy - 1.8, cx + 1.8, cy + 1.8],
                          fill=(90, 104, 78))

    def px(lon, lat):
        return (x + (lon + 180) / 360 * w,
                y + (84 - lat) / 144 * h)

    for num, name, lon, lat in PINS:
        cx, cy = px(lon, lat)
        if num == 12:  # second New York pin, nudged so both show
            cx += 9
            cy -= 7
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=RED,
                  outline=(255, 255, 255), width=1)
        f = font(SANS_B, 8)
        t = str(num)
        d.text((cx - d.textlength(t, font=f) / 2, cy - 4), t, font=f,
               fill=(255, 255, 255))


# ------------------------------------------------------------------ layout
def draw_card(img, d, x, y, w, h, story, tier):
    """One pictured story card: scene on top, text below.
    tier: 'lead' | 'mid' | 'small' -- controls scene height and type sizes."""
    num, region, kicker, headline, body, why, badge, source, status, scene = story
    scene_h = {"lead": 88, "mid": 80, "small": 72}[tier]
    hs = {"lead": 15, "mid": 14, "small": 13}[tier]
    bs = {"lead": 10, "mid": 9, "small": 9}[tier]
    d.rectangle([x, y, x + w, y + h], fill=PAPER2, outline=INK, width=1)
    clip = Image.new("RGB", (w - 2, scene_h), PAPER)
    cd = ImageDraw.Draw(clip)
    SCENES[scene](cd, 0, 0, w - 2, scene_h)
    img.paste(clip, (x + 1, y + 1))
    # status tag on the scene's top-right corner
    chw = int(d.textlength(status, font=font(SANS_B, 8))) + 8
    status_chip(d, x + w - 6 - chw, y + 5, status)
    d.rectangle([x, y + scene_h + 1, x + w, y + scene_h + 2], fill=INK)
    ty = y + scene_h + 5
    d.ellipse([x + 5, ty, x + 17, ty + 12], fill=RED)
    fnum = font(SANS_B, 8)
    d.text((x + 11 - d.textlength(str(num), font=fnum) / 2, ty + 1), str(num),
           font=fnum, fill=(255, 255, 255))
    d.text((x + 21, ty + 1), kicker, font=font(SANS_B, 9), fill=RED_DK)
    ty += 13
    hf = font(SERIF, hs)
    hl = wrap(d, headline, hf, w - 12)
    ty = text_block(d, x + 6, ty, hl[:2], hf, leading=hs + 1)
    bf = font(SANS, bs)
    bl = wrap(d, body, bf, w - 12)
    ty = text_block(d, x + 6, ty + 1, bl[:2], bf, leading=bs + 2)
    if tier == "lead":
        wf = font(SANS_I, 9)
        wl = wrap(d, "WHY IT MATTERS  " + why, wf, w - 12)
        text_block(d, x + 6, ty + 1, wl[:1], wf, fill=(60, 60, 60), leading=11)
    # footer: badge + source, pinned to the card bottom
    fy = y + h - 15
    bfont = font(SANS_B, 8)
    bw = int(d.textlength(badge, font=bfont)) + 8
    d.rectangle([x + 5, fy, x + 5 + bw, fy + 11], fill=RED)
    d.text((x + 9, fy + 1), badge, font=bfont, fill=(255, 255, 255))
    sf = font(SANS, 8)
    sw = int(d.textlength(source, font=sf))
    d.text((x + w - 6 - sw, fy + 1), source, font=sf, fill=GREY)


def draw_numbers(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=NAVY, outline=NAVY)
    d.text((x + 10, y + 7), "THE DAY IN NUMBERS", font=font(SANS_B, 11),
           fill=(255, 255, 255))
    d.line([x + 10, y + 26, x + w - 10, y + 26], fill=(120, 140, 180), width=1)
    yy = y + 34
    for val, label in NUMBERS:
        vf = font(SERIF, 19)
        d.text((x + 10, yy), val, font=vf, fill=(255, 255, 255))
        vw = int(d.textlength(val, font=vf))
        lf = font(SANS, 9)
        ll = wrap(d, label, lf, w - vw - 26)
        text_block(d, x + 18 + vw, yy + 4, ll[:2], lf, fill=(200, 208, 224),
                   leading=11)
        yy += 30


def rich_wrap(d, segments, width):
    """Wrap a list of (text, font, fill) segments into lines of
    (word, font, fill) tuples that fit `width`."""
    words = []
    for text, fnt, fill in segments:
        for wd in text.split(" "):
            if wd:
                words.append((wd, fnt, fill))
    lines, cur, cur_w = [], [], 0
    space = 4
    for wd, fnt, fill in words:
        ww = int(d.textlength(wd, font=fnt))
        add = ww if not cur else ww + space
        if cur and cur_w + add > width:
            lines.append(cur)
            cur, cur_w = [(wd, fnt, fill)], ww
        else:
            cur.append((wd, fnt, fill))
            cur_w += add
    if cur:
        lines.append(cur)
    return lines


def draw_rich_line(d, x, y, line):
    cx = x
    for wd, fnt, fill in line:
        d.text((cx, y), wd, font=fnt, fill=fill)
        cx += int(d.textlength(wd, font=fnt)) + 4
    return cx


def draw_briefs(d, x, y, w):
    d.text((x, y), "ALSO ON SATURDAY 28 NOVEMBER", font=font(SERIF, 15),
           fill=INK)
    d.text((x + w - d.textlength("28 MORE STORIES, BY REGION",
                                 font=font(SANS_B, 10)), y + 3),
           "28 MORE STORIES, BY REGION", font=font(SANS_B, 10), fill=RED_DK)
    d.line([x, y + 20, x + w, y + 20], fill=INK, width=1)
    col_w = (w - 3 * 14) // 4
    for ci in range(4):
        cx = x + ci * (col_w + 14)
        items = BRIEFS[ci * 7:(ci + 1) * 7]
        yy = y + 26
        for num, region, place, text, source in items:
            segs = [(str(num), font(SANS_B, 9), RED_DK),
                    (place + " —", font(SANS_B, 9), INK),
                    (text, font(SANS, 9), INK),
                    ("(" + source + ")", font(SANS, 8), GREY)]
            lines = rich_wrap(d, segs, col_w)
            for line in lines[:2]:
                draw_rich_line(d, cx, yy, line)
                yy += 11
            yy += 1


def draw_chips(d, x, y):
    f = font(SANS_B, 9)
    cx = x
    cols = [(31, 78, 121), (176, 32, 32), (52, 92, 52), (122, 90, 60),
            (90, 60, 110), (180, 138, 20), (60, 110, 110), (140, 90, 40),
            (70, 90, 140), (100, 100, 100)]
    for (name, n), col in zip(REGIONS, cols):
        label = "%s %d" % (name, n)
        tw = int(d.textlength(label, font=f)) + 12
        d.rounded_rectangle([cx, y, cx + tw, y + 16], radius=8,
                            outline=col, width=1)
        d.text((cx + 6, y + 3), label, font=f, fill=col)
        cx += tw + 6


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # ---- top strip
    d.line([8, 6, W - 8, 6], fill=INK, width=1)
    d.text((8, 9), "EST. 2026  •  ONE DAY, EVERY CONTINENT",
           font=font(SANS_B, 9), fill=INK)
    right = "41 STORIES  •  10 REGIONS  •  13 DRAWN SCENES  •  18 SOURCES"
    d.text((W - 8 - d.textlength(right, font=font(SANS_B, 9)), 9), right,
           font=font(SANS_B, 9), fill=INK)
    d.line([8, 24, W - 8, 24], fill=INK, width=1)
    # ---- masthead
    mf = font(SERIF, 64)
    title = "THE SATURDAY GLOBE"
    d.text(((W - d.textlength(title, font=mf)) / 2, 26), title, font=mf,
           fill=NAVY)
    # ---- date line
    d.line([8, 98, 300, 98], fill=RED, width=2)
    d.line([724, 98, W - 8, 98], fill=RED, width=2)
    dl = "SATURDAY, 28 NOVEMBER 2026"
    d.text(((W - d.textlength(dl, font=font(SERIF, 17))) / 2, 86), dl,
           font=font(SERIF, 17), fill=RED_DK)
    d.line([8, 108, W - 8, 108], fill=RED, width=2)
    # ---- red subline
    sub = ("A blast beside an Afghan school kills 10  •  Taiwan and Victoria vote  •  "
           "Black Friday hits a record $13.1bn")
    sf = font(SERIF_I, 14)
    d.text(((W - d.textlength(sub, font=sf)) / 2, 112), sub, font=sf,
           fill=RED_DK)
    # ---- region chips
    draw_chips(d, 8, 132)
    # ---- UTC timeline bar
    d.rectangle([8, 154, W - 8, 172], fill=NAVY)
    tf = font(SANS, 9)
    d.text((14, 159), TIMELINE, font=tf, fill=(255, 255, 255))
    # ---- lead row: 3 big cards + numbers column
    ly, lh = 178, 190
    lw = 232
    for i, story in enumerate(PICTURED[:3]):
        draw_card(img, d, 8 + i * (lw + 6), ly, lw, lh, story, "lead")
    draw_numbers(d, 8 + 3 * (lw + 6), ly, W - 8 - (8 + 3 * (lw + 6)), lh)
    # ---- mid row: 5 cards
    my, mh = 374, 170
    mw = 196
    for i, story in enumerate(PICTURED[3:8]):
        draw_card(img, d, 8 + i * (mw + 7), my, mw, mh, story, "mid")
    # ---- small row: 5 cards
    sy, sh = 550, 158
    for i, story in enumerate(PICTURED[8:13]):
        draw_card(img, d, 8 + i * (mw + 7), sy, mw, sh, story, "small")
    # ---- also today
    draw_briefs(d, 8, 712, W - 16)
    # ---- map + date check
    myy, mhh = 914, 78
    d.text((8, myy - 14), "WHERE IT HAPPENED — 13 PINS, ONE DAY",
           font=font(SANS_B, 10), fill=INK)
    draw_map(d, 8, myy, 560, mhh)
    lf = font(SANS, 8)
    legend = ("1 Asadabad · 2 Sinbaungwe · 3 Kyiv · 4 Taipei · 5 Melbourne · "
              "6 Gaza City · 7 Riyadh · 8/12 New York · 9 Entebbe · "
              "10 Falklands · 11 Crete · 13 Peru")
    d.text((8, myy + mhh + 2), legend, font=lf, fill=GREY)
    bx = 584
    d.rectangle([bx, myy, W - 8, myy + mhh], fill=(250, 238, 226),
                outline=RED, width=1)
    d.text((bx + 8, myy + 6), "DATE CHECK", font=font(SANS_B, 11), fill=RED_DK)
    df = font(SANS, 9)
    dl2 = wrap(d, DATE_CHECK, df, W - 8 - bx - 16)
    text_block(d, bx + 8, myy + 22, dl2[:5], df, leading=11)
    d.text((bx + 8, myy + mhh - 12),
           "Every story happened or was first reported Sat 28 Nov 2026 (UTC).",
           font=font(SANS_I, 8), fill=GREY)
    # ---- footer
    fy = 1008
    d.line([8, fy - 3, W - 8, fy - 3], fill=INK, width=1)
    d.text((8, fy), "HOW SURE:  ● CONFIRMED  ◐ REPORTED  ○ CLAIMED",
           font=font(SANS_B, 8), fill=INK)
    src = ("SOURCES: AP · REUTERS · BBC · ABC · AFP · AL JAZEERA · MSF · "
           "UN NEWS · ADOBE")
    d.text((W - 8 - d.textlength(src, font=font(SANS, 8)), fy), src,
           font=font(SANS, 8), fill=GREY)
    img.save(OUT, "PNG", optimize=True)
    return OUT


if __name__ == "__main__":
    path = build()
    print("wrote", path, os.path.getsize(path), "bytes")
