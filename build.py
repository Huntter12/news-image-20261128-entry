#!/usr/bin/env python3
"""THE SATURDAY GLOBE, COMPLETE -- Saturday 28 November 2026 in one page.

A broadsheet front page drawn from scratch with Pillow: 53 stories from
Saturday 28 November 2026 (UTC), 13 of them pictured as original drawings,
a UTC timeline, THE DAY IN NUMBERS, a dotted world map with 13 numbered
pins, and a DATE CHECK that keeps Friday's news off the page.

Deterministic: no clock, no network, no randomness. Two runs of this file
write byte-identical entry.png (1024x1024, under 1 MB).

Canvas bands (1024 x 1024):
  6-24    top strip      26-106  masthead + date line
  110     red subline    130     region chips
  152-170 UTC timeline   176-360 lead row (3 cards + numbers column)
  366-530 mid row (5)    536-688 small row (5)
  692-902 ALSO ON SATURDAY (40 briefs, 5 columns)
  906-1001 map + DATE CHECK + footer
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
TARGET = os.path.join(HERE, "entry.png")
CANVAS_W, CANVAS_H = 1024, 1024
MARGIN = 8

# ---------------------------------------------------------------- palette
PAPER = (247, 241, 227)
CARD = (250, 246, 236)
INK = (20, 20, 20)
NAVY = (20, 38, 77)
NAVY_LT = (28, 52, 102)
CRIMSON = (176, 32, 32)
CRIMSON_DK = (140, 22, 22)
OCHRE = (180, 138, 20)
MUTE = (107, 107, 107)
RULE = (210, 204, 190)
STEEL = (31, 78, 121)
PALE_SKY = (176, 208, 226)
PALE_SEA = (214, 230, 238)
LEAF = (96, 128, 80)
EARTH = (122, 90, 60)
SKIN = (214, 178, 140)
GOLD = (240, 196, 60)

FONT_DIR = "/usr/share/fonts/truetype/liberation"
SERIF_B = FONT_DIR + "/LiberationSerif-Bold.ttf"
SERIF_R = FONT_DIR + "/LiberationSerif-Regular.ttf"
SERIF_I = FONT_DIR + "/LiberationSerif-Italic.ttf"
SANS_R = FONT_DIR + "/LiberationSans-Regular.ttf"
SANS_B = FONT_DIR + "/LiberationSans-Bold.ttf"
SANS_I = FONT_DIR + "/LiberationSans-Italic.ttf"

_cache = {}


def F(path, size):
    """Cached font loader."""
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, size)
    return _cache[key]


def flow(draw, words, fnt, maxw):
    """Greedy wrap of `words` into lines no wider than maxw pixels."""
    lines, current = [], ""
    for word in words:
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=fnt) <= maxw or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def para(draw, x, y, lines, fnt, fill=INK, step=None):
    """Draw each line; return the y below the last one."""
    if step is None:
        step = fnt.size + 2
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += step
    return y


def fade(draw, box, top, bottom):
    """Cheap vertical gradient: 28 flat bands from top colour to bottom."""
    x0, y0, x1, y1 = box
    bands = 28
    for i in range(bands):
        t = i / (bands - 1)
        col = tuple(round(top[c] + (bottom[c] - top[c]) * t) for c in range(3))
        yy0 = y0 + (y1 - y0) * i // bands
        yy1 = y0 + (y1 - y0) * (i + 1) // bands
        draw.rectangle([x0, yy0, x1, yy1], fill=col)


def figure(draw, x, y, h, top, skin=SKIN, legs=(40, 44, 60)):
    """One standing person, h px tall, feet at (x, y + h)."""
    draw.ellipse([x - h * 0.15, y, x + h * 0.15, y + h * 0.20], fill=skin)
    draw.polygon([(x - h * 0.19, y + h * 0.22), (x + h * 0.19, y + h * 0.22),
                  (x + h * 0.13, y + h * 0.60), (x - h * 0.13, y + h * 0.60)],
                 fill=top)
    draw.rectangle([x - h * 0.12, y + h * 0.60, x - h * 0.02, y + h], fill=legs)
    draw.rectangle([x + h * 0.02, y + h * 0.60, x + h * 0.12, y + h], fill=legs)


def cottage(draw, x, y, w, h, wall, roof):
    """A house: wall, pitched roof, door, two lit windows."""
    draw.polygon([(x - 3, y), (x + w / 2, y - h * 0.34), (x + w + 3, y),
                  (x + w, y), (x, y)], fill=roof)
    draw.rectangle([x, y, x + w, y + h], fill=wall)
    draw.rectangle([x + w * 0.44, y + h * 0.48, x + w * 0.58, y + h],
                   fill=(70, 52, 38))
    for wx in (0.12, 0.70):
        draw.rectangle([x + w * wx, y + h * 0.18, x + w * (wx + 0.18),
                        y + h * 0.44], fill=(70, 100, 140))


def plume(draw, x, y, r, col=(120, 118, 112)):
    """A curl of smoke: three overlapping grey discs rising right."""
    draw.ellipse([x - r, y - r, x + r, y + r], fill=col)
    draw.ellipse([x - r * 0.5, y - r * 1.6, x + r * 0.9, y - r * 0.2],
                 fill=col)
    draw.ellipse([x + r * 0.4, y - r * 2.3, x + r * 1.5, y - r * 1.1],
                 fill=col)


def pine(draw, x, y, h, col=LEAF):
    """A small conifer, trunk + two triangles, base at y."""
    draw.rectangle([x - 1, y - h * 0.28, x + 1, y], fill=(90, 66, 44))
    draw.polygon([(x - h * 0.32, y - h * 0.22), (x, y - h * 0.72),
                  (x + h * 0.32, y - h * 0.22)], fill=col)
    draw.polygon([(x - h * 0.26, y - h * 0.48), (x, y - h * 0.95),
                  (x + h * 0.26, y - h * 0.48)], fill=col)


def disc(draw, x, y, r, col=GOLD):
    """Sun disc with eight short rays."""
    draw.ellipse([x - r, y - r, x + r, y + r], fill=col)
    for a in range(0, 360, 45):
        rad = math.radians(a)
        x1, y1 = x + (r + 2) * math.cos(rad), y + (r + 2) * math.sin(rad)
        x2, y2 = x + (r + 6) * math.cos(rad), y + (r + 6) * math.sin(rad)
        draw.line([x1, y1, x2, y2], fill=col, width=2)


def tag(draw, x, y, label):
    """Coloured status tag (CONFIRMED / REPORTED / CLAIM / OFFICIAL)."""
    palette = {"CONFIRMED": (NAVY, (255, 255, 255)),
               "REPORTED": (OCHRE, (255, 255, 255)),
               "CLAIM": (CRIMSON, (255, 255, 255)),
               "OFFICIAL": ((52, 92, 52), (255, 255, 255))}
    bg, fg = palette[label]
    fnt = F(SANS_B, 8)
    w = int(draw.textlength(label, font=fnt)) + 8
    draw.rounded_rectangle([x, y, x + w, y + 11], radius=2, fill=bg)
    draw.text((x + 4, y + 1), label, font=fnt, fill=fg)
    return w

# ------------------------------------------------------------------- data
# Pictured stories: n, region, kicker, headline, deck, why-it-matters,
# badge, source, verdict, art key. All 13 happened or were first reported
# on Saturday 28 November 2026 (UTC); where the event itself was earlier,
# the deck says so.
PICTURED = [
    {"n": 1, "region": "S. ASIA", "kicker": "KUNAR — DISASTER",
     "head": "Blast beside Afghan school kills 10",
     "deck": "A mining-explosives depot blew up beside a school in Asadabad at 10am.",
     "why": "The deadliest school blast in years.",
     "badge": "10 DEAD · 110 HURT", "src": "AP / CNN", "verdict": "REPORTED",
     "art": "kunar"},
    {"n": 2, "region": "SE ASIA", "kicker": "MAGWAY — WAR",
     "head": "Airstrike on village school kills 30 or more",
     "deck": "Four 500-lb bombs hit a school and monastery in Sinbaungwe, the opposition says.",
     "why": "Reported Saturday; toll unverified.",
     "badge": "30+ DEAD", "src": "REUTERS / NUG", "verdict": "REPORTED",
     "art": "magway"},
    {"n": 3, "region": "EUROPE", "kicker": "KYIV — WAR",
     "head": "Russia says it downed 1,246 Ukrainian drones",
     "deck": "A near-record night: 460+ drones headed for Moscow; Ukraine says 141 of 162 stopped.",
     "why": "Moscow's biggest claimed battle.",
     "badge": "1,246 CLAIMED", "src": "REUTERS / AP", "verdict": "CLAIM",
     "art": "drones"},
    {"n": 4, "region": "E. ASIA", "kicker": "TAIPEI — ELECTION",
     "head": "Ruling party gains, KMT holds Taipei",
     "deck": "The DPP takes 9 of 22 cities, up from 5, and wins Taichung.",
     "why": "A modest DPP win — watched closely in Beijing.",
     "badge": "33 WARPLANES · 8 WARSHIPS", "src": "REUTERS",
     "verdict": "CONFIRMED", "art": "taiwan"},
    {"n": 5, "region": "OCEANIA", "kicker": "MELBOURNE — ELECTION",
     "head": "Labor loses Victoria after 12 years",
     "deck": "Coalition wins in a landslide; Jess Wilson, 36, first elected female premier.",
     "why": "Labor falls from 54 seats to about five — its worst result.",
     "badge": "COALITION WINS", "src": "ABC / REUTERS", "verdict": "CONFIRMED",
     "art": "victoria"},
    {"n": 6, "region": "MIDDLE EAST", "kicker": "GAZA CITY — WAR",
     "head": "Funerals for two MSF guards killed in Gaza strike",
     "deck": "Hundreds bury two unarmed watchmen killed in a Friday-night drone strike.",
     "why": "The 17th MSF staff killed in Gaza since October 2023.",
     "badge": "2 DEAD · CLINIC HIT", "src": "MSF / REUTERS", "verdict": "REPORTED",
     "art": "gaza"},
    {"n": 7, "region": "MIDDLE EAST", "kicker": "RIYADH — WAR",
     "head": "Saudi intercepts Houthi missile aimed at Riyadh",
     "deck": "Air defences down a cruise missile; strikes on Sanaa wound 13 to 15.",
     "why": "Both capitals hit on the same day — the second time in four days.",
     "badge": "MISSILE DOWNED", "src": "SPA / REUTERS", "verdict": "REPORTED",
     "art": "riyadh"},
    {"n": 8, "region": "N. AMERICA", "kicker": "NEW YORK — BUSINESS",
     "head": "Black Friday online spend hits record $13.1bn",
     "deck": "US shoppers spend 11.1% more online, beating Adobe's $12.9bn forecast.",
     "why": "A record day — and a test of the consumer under inflation.",
     "badge": "$13.1BN · +11.1%", "src": "REUTERS / ADOBE", "verdict": "CONFIRMED",
     "art": "blackfriday"},
    {"n": 9, "region": "AFRICA", "kicker": "ENTEBBE — HEALTH",
     "head": "Uganda starts Africa's first mRNA Ebola trial",
     "deck": "Screening under way for 224 volunteers in a Phase I Moderna trial.",
     "why": "The first trial of its kind in Africa — as the strain rages next door.",
     "badge": "FIRST mRNA TRIAL", "src": "REUTERS", "verdict": "OFFICIAL",
     "art": "uganda"},
    {"n": 10, "region": "LATIN AM.", "kicker": "FALKLANDS — LAW",
     "head": "Tribunal rejects Argentina bid to halt oil drilling",
     "deck": "The tribunal rules 18-3 it cannot decide sovereignty; drilling from March 2027.",
     "why": "A first-round defeat for Buenos Aires — Milei: 'not the final word'.",
     "badge": "TRIBUNAL 18–3", "src": "UN NEWS / REUTERS", "verdict": "OFFICIAL",
     "art": "falklands"},
    {"n": 11, "region": "EUROPE", "kicker": "CRETE — MIGRATION",
     "head": "Greece rescues about 1,000 off Crete in a day",
     "deck": "A dozen-plus operations bring migrants ashore; at Gavdos, 41 rescued, two dead.",
     "why": "One of the biggest single-day rescues in the Aegean this year.",
     "badge": "~1,000 RESCUED", "src": "REUTERS", "verdict": "CONFIRMED",
     "art": "crete"},
    {"n": 12, "region": "N. AMERICA", "kicker": "NEW YORK — CULTURE",
     "head": "Macy's 100th parade marches two days late",
     "deck": "The centennial parade steps off at 8:30am with 100 balloons, two days late.",
     "why": "A century of parades, and the first time weather moved it.",
     "badge": "100TH PARADE", "src": "AP", "verdict": "CONFIRMED",
     "art": "macys"},
    {"n": 13, "region": "LATIN AM.", "kicker": "PERU — DISASTER",
     "head": "Military helicopter crash kills eight",
     "deck": "A Mi-17 goes down on a night rescue in the VRAEM valley; the pilot survives.",
     "why": "Eight dead in the valley where the army fights the drug war.",
     "badge": "8 DEAD", "src": "BBC / AFP", "verdict": "REPORTED",
     "art": "peru"},
]

# 40 more stories, in display order: five columns of eight, grouped by
# region so each column reads as one part of the world.
BRIEFS = [
    # column 1: Europe (7) + Middle East (1)
    {"n": 14, "region": "EUROPE", "place": "PARIS",
     "text": "S&P cuts France's outlook to negative", "src": "France 24"},
    {"n": 15, "region": "EUROPE", "place": "PARIS",
     "text": "France enters technical recession; Q3 GDP revised to -0.2%",
     "src": "France 24"},
    {"n": 16, "region": "EUROPE", "place": "TIRANA",
     "text": "Student protests turn violent on Independence Day; police use water cannon",
     "src": "Reuters"},
    {"n": 17, "region": "EUROPE", "place": "IBIZA",
     "text": "Spain races to contain oil spill after a ship capsizes",
     "src": "France 24"},
    {"n": 18, "region": "EUROPE", "place": "BRUSSELS",
     "text": "EU defence chief warns budget cuts could hit defence and space",
     "src": "France 24"},
    {"n": 19, "region": "EUROPE", "place": "DÜSSELDORF",
     "text": "Kabayel stops Hysa in two to keep the WBC heavyweight belt",
     "src": "Reuters"},
    {"n": 20, "region": "EUROPE", "place": "CANARY IS.",
     "text": "Fourteen found dead on migrant boat off Spain's Canaries",
     "src": "Reuters"},
    {"n": 21, "region": "MIDDLE EAST", "place": "JERUSALEM",
     "text": "Netanyahu offers rotation deal; rival Eisenkot could be PM first",
     "src": "Reuters"},
    # column 2: Middle East (3) + Latin America (3) + E. Asia (2)
    {"n": 22, "region": "MIDDLE EAST", "place": "BAGHDAD",
     "text": "Iran urges Iraq to reject US interference", "src": "Reuters"},
    {"n": 23, "region": "MIDDLE EAST", "place": "BEIRUT",
     "text": "Eight nations urge Palestinian elections in 2027", "src": "Reuters"},
    {"n": 24, "region": "MIDDLE EAST", "place": "ANKARA",
     "text": "IMF warns Türkiye faces a challenging economic year", "src": "IMF"},
    {"n": 25, "region": "LATIN AM.", "place": "BRASILIA",
     "text": "Lula picks a banker to head the central bank", "src": "La Nación"},
    {"n": 26, "region": "LATIN AM.", "place": "CARACAS",
     "text": "Venezuela to repeal opposition ban law", "src": "Al Jazeera"},
    {"n": 27, "region": "LATIN AM.", "place": "MEXICO CITY",
     "text": "Albanese lands after Costa Rica barred her", "src": "Reuters"},
    {"n": 28, "region": "E. ASIA", "place": "TOKYO",
     "text": "Births rise for first time in 11 years", "src": "Japan Times"},
    {"n": 29, "region": "E. ASIA", "place": "SHANGHAI",
     "text": "Composite jumps 3.73%, Hang Seng up 2.1%", "src": "CNBC"},
    # column 3: E. Asia (1) + N. America (7)
    {"n": 30, "region": "E. ASIA", "place": "SEOUL",
     "text": "South Korea breaks ground on a major AI data centre", "src": "Yonhap"},
    {"n": 31, "region": "N. AMERICA", "place": "WASHINGTON",
     "text": "Iran used Starlink in attacks on US forces, Washington Post reports",
     "src": "Reuters"},
    {"n": 32, "region": "N. AMERICA", "place": "MANSFIELD",
     "text": "USWNT seal World Cup spot with 8-0 win over El Salvador",
     "src": "AP"},
    {"n": 33, "region": "N. AMERICA", "place": "COLUMBUS",
     "text": "Crew eliminate Inter Miami 1-0, sweep the MLS playoff series",
     "src": "Reuters"},
    {"n": 34, "region": "N. AMERICA", "place": "MINNEAPOLIS",
     "text": "Grizzlies beat Timberwolves 114-109 to win NBA Cup group",
     "src": "AP"},
    {"n": 35, "region": "N. AMERICA", "place": "INDIANAPOLIS",
     "text": "LeBron scores 21 as 76ers beat Pacers 111-87 in NBA Cup",
     "src": "AP"},
    {"n": 36, "region": "N. AMERICA", "place": "SAN FRANCISCO",
     "text": "OpenAI countersues Apple over trade secrets", "src": "Reuters"},
    {"n": 37, "region": "N. AMERICA", "place": "ALASKA",
     "text": "Pilot asks Supreme Court to return seaplane seized over beer",
     "src": "Reuters"},
    # column 4: N. America (1) + Africa (2) + S. Asia (3) + SE Asia (2)
    {"n": 38, "region": "N. AMERICA", "place": "NEW YORK",
     "text": "United Fidelity Bank closes after 112 years", "src": "Today.Az"},
    {"n": 39, "region": "AFRICA", "place": "LUBERO",
     "text": "Uganda to pull troops from eastern DR Congo after row",
     "src": "France 24"},
    {"n": 40, "region": "AFRICA", "place": "JOHANNESBURG",
     "text": "Data delays elections to 2028", "src": "Africanews"},
    {"n": 41, "region": "S. ASIA", "place": "NEYSHABUR",
     "text": "Alcohol poisoning cases reach 241, five dead", "src": "Today.Az"},
    {"n": 42, "region": "S. ASIA", "place": "CHENNAI",
     "text": "Vaz, Savitha Shri sweep junior chess titles", "src": "Sportstar"},
    {"n": 43, "region": "S. ASIA", "place": "BHOPAL",
     "text": "India beat China 3-1 to win Women's Asian Champions Trophy",
     "src": "Sportstar"},
    {"n": 44, "region": "SE ASIA", "place": "BANGKOK",
     "text": "Thailand to ban Myanmar mining chemicals", "src": "Reuters"},
    {"n": 45, "region": "SE ASIA", "place": "BANGKOK",
     "text": "Thailand targets 11m long-haul tourists, $23bn revenue in 2027",
     "src": "Today.Az"},
    # column 5: Oceania (4) + World (4)
    {"n": 46, "region": "OCEANIA", "place": "CHRISTCHURCH",
     "text": "Akash Deep five-for, NZ win by 396", "src": "Sportstar"},
    {"n": 47, "region": "OCEANIA", "place": "MELBOURNE",
     "text": "One Nation set to win Victorian seats", "src": "ABC"},
    {"n": 48, "region": "OCEANIA", "place": "CANBERRA",
     "text": "Matildas beat Colombia 3-1 in friendly", "src": "ABC"},
    {"n": 49, "region": "OCEANIA", "place": "MELBOURNE",
     "text": "Tryon's 56 off 17 sends Renegades into WBBL finals", "src": "ABC"},
    {"n": 50, "region": "WORLD", "place": "DAVIS CUP",
     "text": "Spain reach the final as Alcaraz beats Fery 6-2 6-1", "src": "BBC"},
    {"n": 51, "region": "WORLD", "place": "GENEVA",
     "text": "Gukesh–Sindarov Game 4 drawn, match level 2–2", "src": "Sportstar"},
    {"n": 52, "region": "WORLD", "place": "SPACE",
     "text": "Telescope images a black hole's jet in detail", "src": "Phys.org"},
    {"n": 53, "region": "WORLD", "place": "NEW YORK",
     "text": "Google eyes extra computing capacity from SpaceX", "src": "Today.Az"},
]

NUMBERS = [
    ("1,246", "drones Russia says it downed overnight"),
    ("$13.1bn", "record US Black Friday online spend"),
    ("110", "hurt in the Kunar school blast"),
    ("~1,000", "rescued off Crete in a single day"),
    ("100", "balloons in Macy's 100th parade"),
    ("8–0", "USWNT rout El Salvador, reach World Cup"),
]

TIMELINE = ("SATURDAY IN UTC — 04:27 Houthi missile aimed at Riyadh downed · "
            "05:30 Blast beside Kunar school · 07:00 Polls close in Victoria · "
            "08:00 Polls close in Taiwan · 13:30 Macy's 100th parade steps off · "
            "15:48 Black Friday: $13.1bn, a record")

DATE_CHECK = ("NOT ON THIS PAGE — Friday's news: Germany's €556bn budget (27 Nov) · "
              "Kenya cult verdict (27 Nov) · ICJ Rohingya ruling (21 Nov) · "
              "$6.3bn crypto theft (29 Oct)")

REGIONS = [("EUROPE", 9), ("MIDDLE EAST", 6), ("LATIN AM.", 5),
           ("E. ASIA", 4), ("N. AMERICA", 10), ("AFRICA", 3),
           ("S. ASIA", 4), ("SE ASIA", 3), ("OCEANIA", 5), ("WORLD", 4)]

# Map pins: (story no, lon, lat). New York appears twice (stories 8, 12).
PINS = [(1, 71.1, 34.9), (2, 94.9, 19.6), (3, 30.5, 50.5), (4, 121.6, 25.0),
        (5, 145.0, -37.8), (6, 34.5, 31.5), (7, 46.7, 24.7),
        (8, -74.0, 40.7), (9, 32.5, 0.05), (10, -59.0, -51.7),
        (11, 25.0, 35.2), (12, -74.0, 40.7), (13, -73.9, -12.5)]
# Nudges (dx, dy) in px so clustered pins do not cover each other.
NUDGE = {3: (-7, -7), 6: (9, 6), 11: (-9, 5), 12: (10, -8)}

# Dotted world map: 16 rows x 60 cols, '#' = land, '.' = sea.
# Rows run lat 84 down to -60 (9 deg each); cols run lon -180 to 180 (6 deg).
DOTMAP = [
    "....###########.................#########################...",
    "...################.........#############################...",
    "....###############........#############################....",
    ".....##############........#######.####################.....",
    "......############..........#######################.##......",
    "........#####................##################.............",
    "...........###................########..########............",
    ".............######...........#######........###............",
    ".............######............######.......................",
    "..............#####.............####...........#######......",
    "..............#####.............###............#######......",
    "..............###...............##.............######.......",
    "...............##...............................####.....#..",
    "...............#.........................................#..",
    ".................##.........................................",
    ".................#..........................................",
]

# ------------------------------------------------------------------ scenes
# Each painter draws one original scene into (x, y, w, h). All figures are
# simple shapes; no photographs, no copied artwork.

def art_kunar(d, x, y, w, h):
    fade(d, (x, y, x + w, y + h), (196, 222, 235), (232, 226, 200))
    disc(d, x + w - 26, y + 20, 11)
    d.polygon([(x, y + h * 0.62), (x + w * 0.22, y + h * 0.28),
               (x + w * 0.42, y + h * 0.62)], fill=(96, 110, 128))
    d.polygon([(x + w * 0.55, y + h * 0.62), (x + w * 0.82, y + h * 0.18),
               (x + w, y + h * 0.62)], fill=(70, 82, 104))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(122, 148, 92))
    cottage(d, x + w * 0.28, y + h * 0.42, w * 0.44, h * 0.24,
            (240, 232, 214), (178, 44, 36))
    plume(d, x + w * 0.62, y + h * 0.30, 9)
    plume(d, x + w * 0.72, y + h * 0.18, 7, col=(150, 146, 138))
    d.ellipse([x + w * 0.70, y + h * 0.30, x + w * 0.78, y + h * 0.38],
              fill=(240, 150, 40))
    d.ellipse([x + w * 0.72, y + h * 0.32, x + w * 0.76, y + h * 0.36],
              fill=(250, 210, 90))
    figure(d, x + w * 0.14, y + h * 0.72, 16, (176, 32, 32))
    figure(d, x + w * 0.22, y + h * 0.76, 13, (31, 78, 121))


def art_magway(d, x, y, w, h):
    # REDESIGNED for v5: wide empty sky, schoolhouse left, spire right,
    # jet small and high, one burst, two figures with room around them.
    fade(d, (x, y, x + w, y + h), (232, 214, 178), (242, 230, 200))
    disc(d, x + 24, y + 18, 12, col=(240, 190, 70))
    d.polygon([(x, y + h * 0.68), (x + w * 0.16, y + h * 0.40),
               (x + w * 0.32, y + h * 0.68)], fill=(110, 140, 90))
    d.rectangle([x, y + h * 0.68, x + w, y + h], fill=(150, 168, 104))
    # schoolhouse, left of centre, with a veranda roof of its own
    cottage(d, x + w * 0.06, y + h * 0.46, w * 0.38, h * 0.22,
            (238, 228, 205), (122, 84, 48))
    # monastery spire, far right, tall and slim, clear of the house
    d.polygon([(x + w * 0.82, y + h * 0.68), (x + w * 0.86, y + h * 0.22),
               (x + w * 0.90, y + h * 0.68)], fill=(196, 158, 60))
    d.ellipse([x + w * 0.845, y + h * 0.18, x + w * 0.875, y + h * 0.24],
              fill=(240, 196, 60))
    # jet, small, high in the empty sky
    d.polygon([(x + w * 0.60, y + h * 0.08), (x + w * 0.72, y + h * 0.13),
               (x + w * 0.60, y + h * 0.17)], fill=(52, 56, 62))
    # single burst low over the middle ground, smoke curling up
    d.ellipse([x + w * 0.50, y + h * 0.52, x + w * 0.60, y + h * 0.62],
              fill=(240, 150, 40))
    d.ellipse([x + w * 0.53, y + h * 0.55, x + w * 0.57, y + h * 0.59],
              fill=(250, 210, 90))
    plume(d, x + w * 0.55, y + h * 0.52, 7)
    figure(d, x + w * 0.14, y + h * 0.74, 15, (140, 60, 60))
    figure(d, x + w * 0.26, y + h * 0.78, 12, (60, 90, 140))


def art_drones(d, x, y, w, h):
    fade(d, (x, y, x + w, y + h), (16, 24, 52), (44, 62, 110))
    d.ellipse([x + w - 30, y + 12, x + w - 8, y + 34], fill=(232, 228, 200))
    d.ellipse([x + w - 26, y + 16, x + w - 12, y + 30], fill=(200, 196, 170))
    for dx, dy, s in [(0.16, 0.22, 1.0), (0.42, 0.14, 0.8), (0.66, 0.30, 1.1),
                      (0.84, 0.18, 0.7), (0.30, 0.48, 0.9), (0.58, 0.52, 0.75)]:
        cx, cy = x + w * dx, y + h * dy
        d.ellipse([cx - 7 * s, cy - 2, cx + 7 * s, cy + 2], fill=(30, 34, 44))
        d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=(250, 200, 60))
        d.ellipse([cx - 9 * s, cy - 4, cx - 5 * s, cy], fill=(200, 200, 200))
        d.ellipse([cx + 5 * s, cy - 4, cx + 9 * s, cy], fill=(200, 200, 200))
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(24, 28, 44))
    for bx, bw, bh in [(0.04, 0.10, 0.30), (0.18, 0.08, 0.42),
                       (0.30, 0.12, 0.26), (0.46, 0.09, 0.48),
                       (0.60, 0.11, 0.34), (0.76, 0.09, 0.44),
                       (0.88, 0.10, 0.30)]:
        d.rectangle([x + w * bx, y + h * (0.78 - bh * 0.5),
                     x + w * (bx + bw), y + h * 0.78], fill=(38, 44, 64))
    d.ellipse([x + w * 0.66, y + h * 0.52, x + w * 0.80, y + h * 0.66],
              fill=(240, 150, 40))
    d.ellipse([x + w * 0.70, y + h * 0.56, x + w * 0.76, y + h * 0.62],
              fill=(250, 210, 90))
    plume(d, x + w * 0.73, y + h * 0.52, 8)


def art_taiwan(d, x, y, w, h):
    fade(d, (x, y, x + w, y + h), (188, 216, 232), (226, 232, 220))
    tx = x + w * 0.68
    for i in range(6):
        ww = 26 - i * 3
        yy = y + h * 0.18 + i * (h * 0.075)
        d.rectangle([tx - ww / 2, yy, tx + ww / 2, yy + h * 0.075],
                    fill=(52, 78, 110) if i % 2 == 0 else (66, 96, 130))
    d.polygon([(tx - 4, y + h * 0.18), (tx, y + h * 0.06),
               (tx + 4, y + h * 0.18)], fill=(52, 78, 110))
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(140, 164, 120))
    d.rectangle([x + w * 0.10, y + h * 0.52, x + w * 0.34, y + h * 0.78],
                fill=(240, 240, 235))
    d.rectangle([x + w * 0.10, y + h * 0.52, x + w * 0.34, y + h * 0.58],
                fill=(176, 32, 32))
    d.rectangle([x + w * 0.19, y + h * 0.46, x + w * 0.25, y + h * 0.54],
                fill=(255, 255, 255), outline=(20, 20, 20))
    figure(d, x + w * 0.44, y + h * 0.62, 17, (31, 78, 121))
    figure(d, x + w * 0.54, y + h * 0.66, 14, (176, 32, 32))
    for dx, dy in [(0.18, 0.16), (0.38, 0.10), (0.58, 0.18)]:
        cx, cy = x + w * dx, y + h * dy
        d.polygon([(cx - 12, cy), (cx + 12, cy - 2), (cx + 14, cy + 1),
                   (cx - 8, cy + 3)], fill=(60, 64, 72))


def art_victoria(d, x, y, w, h):
    fade(d, (x, y, x + w, y + h), (200, 222, 236), (238, 232, 210))
    disc(d, x + w - 24, y + 18, 11)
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
    figure(d, x + w * 0.14, y + h * 0.68, 15, (31, 78, 121))
    figure(d, x + w * 0.24, y + h * 0.72, 13, (176, 32, 32))
    figure(d, x + w * 0.88, y + h * 0.70, 14, (52, 92, 52))
    d.polygon([(x + w * 0.86, y + h * 0.30), (x + w * 0.86, y + h * 0.52),
               (x + w * 0.97, y + h * 0.38)], fill=(31, 78, 121))


def art_gaza(d, x, y, w, h):
    fade(d, (x, y, x + w, y + h), (226, 214, 196), (240, 232, 214))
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
    plume(d, x + w * 0.40, y + h * 0.26, 8)
    figure(d, x + w * 0.10, y + h * 0.70, 14, (60, 60, 60))
    figure(d, x + w * 0.20, y + h * 0.74, 12, (90, 90, 90))


def art_riyadh(d, x, y, w, h):
    fade(d, (x, y, x + w, y + h), (30, 44, 84), (90, 110, 150))
    for bx, bw, bh in [(0.02, 0.14, 0.42), (0.20, 0.12, 0.58),
                       (0.36, 0.16, 0.36), (0.56, 0.12, 0.52),
                       (0.72, 0.14, 0.40), (0.88, 0.10, 0.30)]:
        d.rectangle([x + w * bx, y + h * (0.82 - bh * 0.6),
                     x + w * (bx + bw), y + h * 0.82], fill=(52, 62, 96))
        for wy in range(3):
            d.rectangle([x + w * (bx + 0.03),
                         y + h * (0.82 - bh * 0.6) + 6 + wy * 10,
                         x + w * (bx + 0.06),
                         y + h * (0.82 - bh * 0.6) + 12 + wy * 10],
                        fill=(240, 200, 90))
    d.rectangle([x, y + h * 0.82, x + w, y + h], fill=(60, 52, 44))
    d.line([x + w * 0.55, y + h * 0.62, x + w * 0.78, y + h * 0.18],
           fill=(250, 220, 120), width=3)
    d.ellipse([x + w * 0.74, y + h * 0.10, x + w * 0.86, y + h * 0.22],
              fill=(240, 150, 40))
    d.ellipse([x + w * 0.77, y + h * 0.13, x + w * 0.83, y + h * 0.19],
              fill=(250, 220, 120))
    plume(d, x + w * 0.80, y + h * 0.16, 7)
    d.ellipse([x + w * 0.18, y + h * 0.12, x + w * 0.24, y + h * 0.18],
              fill=(232, 228, 200))


def art_blackfriday(d, x, y, w, h):
    fade(d, (x, y, x + w, y + h), (240, 228, 200), (250, 244, 228))
    d.rectangle([x + w * 0.08, y + h * 0.30, x + w * 0.92, y + h * 0.78],
                fill=(31, 78, 121))
    d.rectangle([x + w * 0.08, y + h * 0.30, x + w * 0.92, y + h * 0.44],
                fill=(176, 32, 32))
    d.text((x + w * 0.16, y + h * 0.33), "SALE  -30%",
           font=F(SANS_B, 13), fill=(255, 255, 255))
    for i in range(3):
        d.rectangle([x + w * (0.16 + i * 0.26), y + h * 0.52,
                     x + w * (0.34 + i * 0.26), y + h * 0.78],
                    fill=(200, 220, 235))
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(150, 140, 120))
    d.rectangle([x + w * 0.10, y + h * 0.66, x + w * 0.22, y + h * 0.80],
                fill=(240, 150, 40))
    d.rectangle([x + w * 0.78, y + h * 0.66, x + w * 0.90, y + h * 0.80],
                fill=(52, 92, 52))
    figure(d, x + w * 0.44, y + h * 0.62, 16, (176, 32, 32))
    figure(d, x + w * 0.56, y + h * 0.66, 13, (31, 78, 121))


def art_uganda(d, x, y, w, h):
    fade(d, (x, y, x + w, y + h), (206, 228, 222), (238, 234, 216))
    d.polygon([(x + w * 0.12, y + h * 0.70), (x + w * 0.50, y + h * 0.28),
               (x + w * 0.88, y + h * 0.70)], fill=(255, 255, 255),
              outline=(31, 78, 121))
    d.rectangle([x + w * 0.44, y + h * 0.46, x + w * 0.56, y + h * 0.70],
                fill=(31, 78, 121))
    d.rectangle([x, y + h * 0.70, x + w, y + h], fill=(140, 168, 110))
    d.rectangle([x + w * 0.66, y + h * 0.30, x + w * 0.78, y + h * 0.58],
                fill=(220, 235, 245), outline=(60, 60, 60))
    d.rectangle([x + w * 0.66, y + h * 0.44, x + w * 0.78, y + h * 0.58],
                fill=(80, 160, 90))
    d.rectangle([x + w * 0.69, y + h * 0.24, x + w * 0.75, y + h * 0.30],
                fill=(120, 120, 120))
    figure(d, x + w * 0.20, y + h * 0.66, 15, (176, 32, 32))
    figure(d, x + w * 0.30, y + h * 0.70, 12, (52, 92, 52))
    pine(d, x + w * 0.90, y + h * 0.66, 18)


def art_falklands(d, x, y, w, h):
    fade(d, (x, y, x + w, y + h), (176, 208, 226), (226, 232, 238))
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
    d.rectangle([x + w * 0.74, y + h * 0.30, x + w * 0.92, y + h * 0.38],
                fill=(122, 90, 60))
    d.rectangle([x + w * 0.82, y + h * 0.38, x + w * 0.86, y + h * 0.56],
                fill=(90, 66, 44))
    d.ellipse([x + w * 0.74, y + h * 0.56, x + w * 0.94, y + h * 0.62],
              fill=(90, 66, 44))
    disc(d, x + 22, y + 20, 10)


def art_crete(d, x, y, w, h):
    fade(d, (x, y, x + w, y + h), (190, 220, 234), (120, 170, 200))
    d.rectangle([x, y + h * 0.52, x + w, y + h], fill=(60, 110, 150))
    d.polygon([(x + w * 0.14, y + h * 0.40), (x + w * 0.86, y + h * 0.40),
               (x + w * 0.78, y + h * 0.58), (x + w * 0.22, y + h * 0.58)],
              fill=(240, 240, 235))
    d.rectangle([x + w * 0.14, y + h * 0.40, x + w * 0.86, y + h * 0.46],
                fill=(176, 32, 32))
    d.rectangle([x + w * 0.44, y + h * 0.24, x + w * 0.56, y + h * 0.40],
                fill=(255, 255, 255), outline=(60, 60, 60))
    figure(d, x + w * 0.30, y + h * 0.26, 13, (31, 78, 121))
    figure(d, x + w * 0.66, y + h * 0.26, 13, (176, 32, 32))
    for dx in (0.18, 0.82):
        cx = x + w * dx
        d.ellipse([cx - 5, y + h * 0.66, cx + 5, y + h * 0.72],
                  fill=(240, 150, 40))
        d.ellipse([cx - 3, y + h * 0.60, cx + 3, y + h * 0.66],
                  fill=(214, 178, 140))
    disc(d, x + w - 22, y + 18, 10)


def art_macys(d, x, y, w, h):
    fade(d, (x, y, x + w, y + h), (196, 220, 238), (240, 234, 214))
    disc(d, x + 22, y + 18, 11)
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
    d.line([x + w * 0.36, y + h * 0.52, x + w * 0.30, y + h * 0.72],
           fill=(60, 60, 60), width=1)
    d.line([x + w * 0.64, y + h * 0.52, x + w * 0.70, y + h * 0.72],
           fill=(60, 60, 60), width=1)
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(120, 130, 110))
    figure(d, x + w * 0.28, y + h * 0.72, 14, (176, 32, 32))
    figure(d, x + w * 0.72, y + h * 0.72, 14, (31, 78, 121))
    figure(d, x + w * 0.86, y + h * 0.74, 12, (52, 92, 52))
    d.rectangle([x + w * 0.06, y + h * 0.44, x + w * 0.16, y + h * 0.78],
                fill=(120, 130, 150))
    d.rectangle([x + w * 0.86, y + h * 0.40, x + w * 0.96, y + h * 0.78],
                fill=(110, 120, 140))


def art_peru(d, x, y, w, h):
    fade(d, (x, y, x + w, y + h), (210, 200, 180), (150, 160, 120))
    d.polygon([(x, y + h * 0.70), (x + w * 0.25, y + h * 0.22),
               (x + w * 0.50, y + h * 0.70)], fill=(96, 120, 88))
    d.polygon([(x + w * 0.40, y + h * 0.70), (x + w * 0.68, y + h * 0.14),
               (x + w, y + h * 0.70)], fill=(76, 100, 70))
    d.rectangle([x, y + h * 0.70, x + w, y + h], fill=(120, 140, 90))
    cx, cy = x + w * 0.50, y + h * 0.34
    d.line([cx - 26, cy - 12, cx + 26, cy - 16], fill=(40, 40, 40), width=3)
    d.ellipse([cx - 18, cy - 8, cx + 16, cy + 8], fill=(70, 96, 60))
    d.rectangle([cx + 14, cy - 4, cx + 34, cy + 2], fill=(70, 96, 60))
    d.rectangle([cx - 8, cy - 2, cx + 2, cy + 4], fill=(180, 220, 235))
    plume(d, cx - 6, cy + 14, 7)
    figure(d, x + w * 0.16, y + h * 0.74, 14, (140, 60, 60))
    figure(d, x + w * 0.82, y + h * 0.76, 12, (31, 78, 121))
    pine(d, x + w * 0.90, y + h * 0.68, 16)


ART = {"kunar": art_kunar, "magway": art_magway, "drones": art_drones,
       "taiwan": art_taiwan, "victoria": art_victoria, "gaza": art_gaza,
       "riyadh": art_riyadh, "blackfriday": art_blackfriday,
       "uganda": art_uganda, "falklands": art_falklands, "crete": art_crete,
       "macys": art_macys, "peru": art_peru}

# ------------------------------------------------------------------ layout
def draw_card(img, d, x, y, w, h, story, tier):
    """One pictured story: drawn scene on top, text below, badge at foot.
    tier 'lead' | 'mid' | 'small' sets the scene height and type sizes."""
    scene_h = {"lead": 84, "mid": 76, "small": 68}[tier]
    head_size = {"lead": 15, "mid": 14, "small": 13}[tier]
    body_size = {"lead": 10, "mid": 9, "small": 9}[tier]
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=INK, width=1)
    clip = Image.new("RGB", (w - 2, scene_h), PAPER)
    cd = ImageDraw.Draw(clip)
    ART[story["art"]](cd, 0, 0, w - 2, scene_h)
    img.paste(clip, (x + 1, y + 1))
    verdict = story["verdict"]
    tw = int(d.textlength(verdict, font=F(SANS_B, 8))) + 8
    tag(d, x + w - 6 - tw, y + 5, verdict)
    d.rectangle([x, y + scene_h + 1, x + w, y + scene_h + 2], fill=INK)
    ty = y + scene_h + 5
    d.ellipse([x + 5, ty, x + 17, ty + 12], fill=CRIMSON)
    numf = F(SANS_B, 8)
    num = str(story["n"])
    d.text((x + 11 - d.textlength(num, font=numf) / 2, ty + 1), num,
           font=numf, fill=(255, 255, 255))
    d.text((x + 21, ty + 1), story["kicker"], font=F(SANS_B, 9),
           fill=CRIMSON_DK)
    ty += 13
    hf = F(SERIF_B, head_size)
    ty = para(d, x + 6, ty, flow(d, story["head"].split(), hf, w - 12)[:2],
              hf, step=head_size + 1)
    bf = F(SANS_R, body_size)
    ty = para(d, x + 6, ty + 1,
              flow(d, story["deck"].split(), bf, w - 12)[:2], bf,
              step=body_size + 2)
    if tier == "lead":
        wf = F(SANS_I, 9)
        why = "WHY IT MATTERS  " + story["why"]
        wl = flow(d, why.split(), wf, w - 12)
        para(d, x + 6, ty + 1, wl[:1], wf, fill=(60, 60, 60), step=11)
    fy = y + h - 15
    bfont = F(SANS_B, 8)
    bw = int(d.textlength(story["badge"], font=bfont)) + 8
    d.rectangle([x + 5, fy, x + 5 + bw, fy + 11], fill=CRIMSON)
    d.text((x + 9, fy + 1), story["badge"], font=bfont, fill=(255, 255, 255))
    sf = F(SANS_R, 8)
    sw = int(d.textlength(story["src"], font=sf))
    d.text((x + w - 6 - sw, fy + 1), story["src"], font=sf, fill=MUTE)


def draw_numbers(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=NAVY, outline=NAVY)
    d.text((x + 10, y + 7), "THE DAY IN NUMBERS", font=F(SANS_B, 11),
           fill=(255, 255, 255))
    d.line([x + 10, y + 26, x + w - 10, y + 26], fill=(120, 140, 180), width=1)
    yy = y + 32
    for val, label in NUMBERS:
        vf = F(SERIF_B, 18)
        d.text((x + 10, yy), val, font=vf, fill=(255, 255, 255))
        vw = int(d.textlength(val, font=vf))
        lf = F(SANS_R, 9)
        para(d, x + 18 + vw, yy + 3, flow(d, label.split(), lf, w - vw - 26)[:2],
             lf, fill=(200, 208, 224), step=11)
        yy += 25


def rich_lines(d, parts, maxw):
    """Wrap (text, font, fill) segments into lines of (word, font, fill)."""
    words = []
    for text, fnt, fill in parts:
        for wd in text.split(" "):
            if wd:
                words.append((wd, fnt, fill))
    lines, cur, cur_w = [], [], 0
    for wd, fnt, fill in words:
        ww = int(d.textlength(wd, font=fnt))
        add = ww if not cur else ww + 4
        if cur and cur_w + add > maxw:
            lines.append(cur)
            cur, cur_w = [(wd, fnt, fill)], ww
        else:
            cur.append((wd, fnt, fill))
            cur_w += add
    if cur:
        lines.append(cur)
    return lines


def draw_briefs(d, x, y, w):
    d.text((x, y), "ALSO ON SATURDAY 28 NOVEMBER", font=F(SERIF_B, 15),
           fill=INK)
    note = "40 MORE STORIES, BY REGION"
    d.text((x + w - d.textlength(note, font=F(SANS_B, 10)), y + 3), note,
           font=F(SANS_B, 10), fill=CRIMSON_DK)
    d.line([x, y + 20, x + w, y + 20], fill=INK, width=1)
    col_w = (w - 4 * 12) // 5
    for ci in range(5):
        cx = x + ci * (col_w + 12)
        yy = y + 26
        for item in BRIEFS[ci * 8:(ci + 1) * 8]:
            parts = [(str(item["n"]), F(SANS_B, 9), CRIMSON_DK),
                     (item["place"] + " —", F(SANS_B, 9), INK),
                     (item["text"], F(SANS_R, 9), INK),
                     ("(" + item["src"] + ")", F(SANS_R, 8), MUTE)]
            for line in rich_lines(d, parts, col_w)[:2]:
                cx2 = cx
                for wd, fnt, fill in line:
                    d.text((cx2, yy), wd, font=fnt, fill=fill)
                    cx2 += int(d.textlength(wd, font=fnt)) + 4
                yy += 11
            yy += 1


def draw_chips(d, x, y):
    fnt = F(SANS_B, 9)
    cx = x
    cols = [(31, 78, 121), (176, 32, 32), (52, 92, 52), (122, 90, 60),
            (90, 60, 110), (180, 138, 20), (60, 110, 110), (140, 90, 40),
            (70, 90, 140), (100, 100, 100)]
    for (name, n), col in zip(REGIONS, cols):
        label = "%s %d" % (name, n)
        tw = int(d.textlength(label, font=fnt)) + 12
        d.rounded_rectangle([cx, y, cx + tw, y + 16], radius=8,
                            outline=col, width=1)
        d.text((cx + 6, y + 3), label, font=fnt, fill=col)
        cx += tw + 6


def draw_map(d, x, y, w, h):
    """Pale sea, dotted land, big red numbered pins with white rings."""
    d.rectangle([x, y, x + w, y + h], fill=PALE_SEA)
    d.rectangle([x, y, x + w, y + h], outline=NAVY, width=1)
    dx, dy = w / 60.0, h / 16.0
    for row, line in enumerate(DOTMAP):
        cy = y + row * dy + dy / 2
        for c, ch in enumerate(line):
            if ch == "#":
                cx = x + c * dx + dx / 2
                d.ellipse([cx - 1.6, cy - 1.6, cx + 1.6, cy + 1.6],
                          fill=(90, 104, 78))

    def px(lon, lat):
        return (x + (lon + 180) / 360 * w, y + (84 - lat) / 144 * h)

    fnt = F(SANS_B, 9)
    for num, lon, lat in PINS:
        cx, cy = px(lon, lat)
        ox, oy = NUDGE.get(num, (0, 0))
        cx, cy = cx + ox, cy + oy
        d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=CRIMSON,
                  outline=(255, 255, 255), width=2)
        t = str(num)
        d.text((cx - d.textlength(t, font=fnt) / 2, cy - 5), t, font=fnt,
               fill=(255, 255, 255))


def build():
    img = Image.new("RGB", (CANVAS_W, CANVAS_H), PAPER)
    d = ImageDraw.Draw(img)
    # ---- top strip
    d.line([MARGIN, 6, CANVAS_W - MARGIN, 6], fill=INK, width=1)
    d.text((MARGIN, 9), "EST. 2026  •  ONE DAY, EVERY CONTINENT",
           font=F(SANS_B, 9), fill=INK)
    right = "53 STORIES  •  10 REGIONS  •  13 DRAWN SCENES  •  23 SOURCES"
    d.text((CANVAS_W - MARGIN - d.textlength(right, font=F(SANS_B, 9)), 9),
           right, font=F(SANS_B, 9), fill=INK)
    d.line([MARGIN, 24, CANVAS_W - MARGIN, 24], fill=INK, width=1)
    # ---- masthead
    mf = F(SERIF_B, 64)
    title = "THE SATURDAY GLOBE"
    d.text(((CANVAS_W - d.textlength(title, font=mf)) / 2, 26), title,
           font=mf, fill=NAVY)
    # ---- date line
    d.line([MARGIN, 98, 300, 98], fill=CRIMSON, width=2)
    d.line([724, 98, CANVAS_W - MARGIN, 98], fill=CRIMSON, width=2)
    dl = "SATURDAY, 28 NOVEMBER 2026"
    d.text(((CANVAS_W - d.textlength(dl, font=F(SERIF_B, 17))) / 2, 86), dl,
           font=F(SERIF_B, 17), fill=CRIMSON_DK)
    d.line([MARGIN, 108, CANVAS_W - MARGIN, 108], fill=CRIMSON, width=2)
    # ---- red subline
    sub = ("A blast beside an Afghan school kills 10  •  Taiwan and Victoria vote  •  "
           "Black Friday hits a record $13.1bn")
    sf = F(SERIF_I, 14)
    d.text(((CANVAS_W - d.textlength(sub, font=sf)) / 2, 112), sub, font=sf,
           fill=CRIMSON_DK)
    # ---- region chips
    draw_chips(d, MARGIN, 132)
    # ---- UTC timeline bar
    d.rectangle([MARGIN, 154, CANVAS_W - MARGIN, 172], fill=NAVY)
    d.text((14, 159), TIMELINE, font=F(SANS_R, 9), fill=(255, 255, 255))
    # ---- lead row: 3 big cards + numbers column
    ly, lh = 178, 184
    lw = 232
    for i, story in enumerate(PICTURED[:3]):
        draw_card(img, d, MARGIN + i * (lw + 6), ly, lw, lh, story, "lead")
    draw_numbers(d, MARGIN + 3 * (lw + 6), ly,
                 CANVAS_W - MARGIN - (MARGIN + 3 * (lw + 6)), lh)
    # ---- mid row: 5 cards
    my, mh = 368, 164
    mw = 196
    for i, story in enumerate(PICTURED[3:8]):
        draw_card(img, d, MARGIN + i * (mw + 7), my, mw, mh, story, "mid")
    # ---- small row: 5 cards
    sy, sh = 536, 152
    for i, story in enumerate(PICTURED[8:13]):
        draw_card(img, d, MARGIN + i * (mw + 7), sy, mw, sh, story, "small")
    # ---- also today: 40 briefs in 5 columns
    draw_briefs(d, MARGIN, 692, CANVAS_W - 2 * MARGIN)
    # ---- map + date check
    d.text((MARGIN, 906), "WHERE IT HAPPENED — 13 PINS, ONE DAY",
           font=F(SANS_B, 10), fill=INK)
    draw_map(d, MARGIN, 920, 560, 62)
    legend = ("1 Asadabad · 2 Sinbaungwe · 3 Kyiv · 4 Taipei · 5 Melbourne · "
              "6 Gaza City · 7 Riyadh · 8/12 New York · 9 Entebbe · "
              "10 Falklands · 11 Crete · 13 Peru")
    d.text((MARGIN, 984), legend, font=F(SANS_R, 8), fill=MUTE)
    bx = 584
    d.rectangle([bx, 920, CANVAS_W - MARGIN, 982], fill=(250, 238, 226),
                outline=CRIMSON, width=1)
    d.text((bx + 8, 926), "DATE CHECK", font=F(SANS_B, 11), fill=CRIMSON_DK)
    df = F(SANS_R, 9)
    para(d, bx + 8, 942, flow(d, DATE_CHECK.split(), df,
                              CANVAS_W - MARGIN - bx - 16)[:3], df, step=11)
    d.text((bx + 8, 970),
           "Every story happened or was first reported Sat 28 Nov 2026 (UTC).",
           font=F(SANS_I, 8), fill=MUTE)
    # ---- footer
    d.line([MARGIN, 996, CANVAS_W - MARGIN, 996], fill=INK, width=1)
    d.text((MARGIN, 999), "HOW SURE:  ● CONFIRMED  ◐ REPORTED  ○ CLAIMED",
           font=F(SANS_B, 8), fill=INK)
    src = ("SOURCES: AP · REUTERS · BBC · ABC · AFP · AL JAZEERA · MSF · "
           "UN NEWS · ADOBE")
    d.text((CANVAS_W - MARGIN - d.textlength(src, font=F(SANS_R, 8)), 999),
           src, font=F(SANS_R, 8), fill=MUTE)
    img.save(TARGET, "PNG", optimize=True)
    return TARGET


if __name__ == "__main__":
    path = build()
    print("wrote", path, os.path.getsize(path), "bytes")
