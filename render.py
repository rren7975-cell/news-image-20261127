"""Render 'The World in One Day' — Friday 27 November 2026.

Draws a 1024x1024 newspaper front page with PIL only: masthead, 3 leads,
a schematic world map with 10 pins, 30 briefs with pictograms, a 17-item
ALSO strip, a 6-item UTC timeline and a date-check strip. Deterministic:
same bytes on every run (fixed layout, no randomness, no time, no network).
"""
import hashlib
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (26, 26, 26)
RED = (176, 42, 32)
BLUE = (31, 78, 121)
MUTED = (107, 101, 88)
LIGHT = (232, 226, 210)
GRID = (200, 192, 172)
GOLD = (176, 132, 32)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_TITLE = font("DejaVuSerif-Bold.ttf", 46)
F_KICK = font("DejaVuSans-Bold.ttf", 11)
F_HEAD = font("DejaVuSans-Bold.ttf", 17)
F_DECK = font("DejaVuSans.ttf", 12)
F_SLUG = font("DejaVuSans-Bold.ttf", 12)
F_TXT = font("DejaVuSans.ttf", 11)
F_SMALL = font("DejaVuSans.ttf", 10)
F_TINY = font("DejaVuSans.ttf", 9)
F_MAPN = font("DejaVuSans-Bold.ttf", 10)

# ---------------------------------------------------------------- stories
LEADS = [
    {
        "kicker": "UKRAINE  ·  KYIV",
        "head": "Zelenskyy warns of imminent Russian attack on power grid",
        "deck": "Kyiv braces for blackouts as Russia masses missiles; air defences on alert.",
        "scene": "grid",
    },
    {
        "kicker": "EUROPE  ·  BRUSSELS",
        "head": "EU split on €45–49bn Ukraine loan as summit enters day two",
        "deck": "Leaders divide over the bloc-backed loan and a €1.6tn budget.",
        "scene": "summit",
    },
    {
        "kicker": "BRITAIN  ·  LONDON",
        "head": "UK net migration falls to 77,000, lowest since 1997",
        "deck": "ONS figures show the sharpest drop on record as arrivals fall and emigration rises.",
        "scene": "chart",
    },
]

# (slug, icon, text) — 30 briefs, 2 columns x 15 rows.
BRIEFS = [
    ("STORM, US EAST", "storm", "Thanksgiving storm batters the East Coast: 56mph gusts at LaGuardia, New Jersey in emergency."),
    ("BLACK FRIDAY", "cart", "Shoppers buy essentials as well as gifts; Salesforce reports deeper November discounts than last year."),
    ("NFL", "ball", "Steelers release QB Aaron Rodgers after 10 starts; Mason Rudolph to start against Denver."),
    ("SPACE", "rocket", "Musk: two SpaceX shares for every child in America, a giveaway worth about $18bn."),
    ("UKRAINE AID", "jet", "US approves a $622m contract to keep Ukraine\u2019s F-16s flying, paid for by four European allies."),
    ("EUROPE · ECB", "bank", "Ex-Spain central bank chief named next ECB president as Lagarde era ends."),
    ("MEDIA", "scale", "BBC appeals in Trump\u2019s Florida defamation case over a documentary, arguing lack of jurisdiction."),
    ("GAMES", "pad", "Staff at the GTA studio in Britain vote against union recognition."),
    ("LONDON", "train", "Man guilty of attempting to murder 14 people, 10 of them on a London-bound train."),
    ("EU BUDGET", "cut", "Macron calls proposed $223bn cuts to the EU\u2019s long-term budget \u2018a strategic error\u2019."),
    ("BRUSSELS", "gavel", "European Parliament leader warns it will not \u2018rubber-stamp\u2019 the next extended budget."),
    ("ROME", "warn", "Meloni warns Kyiv against expanding the war with Moscow to the Mediterranean."),
    ("RIYADH", "shield", "Saudis shoot down missiles targeting Riyadh anew in the Red Sea exchange."),
    ("GULF", "tanker", "Adnoc limits oil tanker entry after attacks in the Gulf."),
    ("SAUDI ARABIA", "flame", "Assault on Saudi Arabia\u2019s Jazan refinery kills one and halts operations."),
    ("ISRAEL", "crown", "Netanyahu tells aides an \u2018extraordinary event\u2019 is needed to stop Eisenkot forming a government."),
    ("ANKARA", "hands", "Erdogan welcomes longtime opponent Khalifa Haftar in Ankara, shifting Libya\u2019s balance."),
    ("VIETNAM", "trade", "Vietnam seeks to finish a US trade deal as tariffs of up to 35% threaten clothing and footwear."),
    ("INDONESIA", "pick", "Rescuers search for workers trapped in an illegal gold mine; 13 deaths confirmed."),
    ("NEPAL", "mount", "Nepal begins declaring 213 Indians missing in floods presumed dead."),
    ("DHAKA", "shirt", "Bangladesh raises garment workers\u2019 minimum wage 36% after weeks of protests."),
    ("TOKYO", "ship", "Japan warns Chinese ships to leave waters near disputed islands."),
    ("PYONGYANG", "missile", "Kim Jong Un vows more warheads on a tour of missile plants after Trump outreach."),
    ("CAIRO", "car", "Egypt detains the driver suspected of causing the tanker crash that killed 31."),
    ("ABUJA", "anchor", "Nigeria starts building naval ships to reduce foreign dependence."),
    ("ACCRA", "note", "Ghana unveils \u2018Heritage Series\u2019 banknotes honouring Nkrumah, Kofi Annan and Makola traders."),
    ("KINSHASA", "virus", "Ebola outbreak in DR Congo crosses 12,000 confirmed cases."),
    ("BOGOTÁ", "flag", "Colombia suspends its bid to join BRICS and its bank, seeking closer ties with the US."),
    ("MEXICO CITY", "mega", "Protests erupt in Mexico as the US refuses to extradite a former TV personality."),
    ("BUENOS AIRES", "coin", "Argentina bars its central bank from issuing currency to fund government spending."),
]

ALSO = [
    "Trump to visit Arizona on 4 Dec for TSMC chip-factory groundbreaking",
    "Vance: Nvidia chief Jensen Huang does not need a pardon",
    "Europa League game in Batumi halted ~30 min after fan clashes",
    "Temu commits to changing its commercial practices in the EU",
    "Germany plans a new return scheme for Syrian refugees",
    "Gérard Depardieu to face trial on sexual-assault charge",
    "Georgia: Russia preparing to incorporate seized regions",
    "Gaza journalist killed in strike wins Rory Peck Prize",
    "NZ coalition just below a majority, needs centrist party",
    "Karachi building collapse: 4 dead, 17 missing",
    "Bangladesh police tear-gas garment-workers\u2019 protests",
    "Gukesh–Sindarov draw game 2 of World Chess Championship",
    "Sinner out of Australian Open 2027 with knee injury",
    "Marie-Antoinette \u2018nipple bowl\u2019 sells for record $3.1m",
    "Kenya secures 293,600 job opportunities in Saudi Arabia",
    "Al-Shabaab claims ambush killed hundreds of Somali troops",
    "South Africa flood clean-up continues into a second week",
]

TIMELINE = [
    ("02:52", "Colombia suspends BRICS bid"),
    ("02:54", "US backs F-16s; NJ emergency"),
    ("03:13", "Mexico protests erupt"),
    ("03:18", "Karachi collapse; train verdict"),
    ("03:40", "Germany refugee plan"),
    ("03:53", "Parliament budget warning"),
]

DATE_CHECK = ("DATE CHECK — 27 NOV ONLY: Cairo crash (31 dead), Bangkok fire, Macy\u2019s parade "
              "postponement, India tariffs, Ramaphosa win are all 26 Nov — only Cairo\u2019s driver detention is today\u2019s news.")

# (name, lon, lat)
PINS = [
    ("KYIV", 30.5, 50.5), ("BRUSSELS", 4.4, 50.9), ("LONDON", -0.1, 51.5),
    ("RIYADH", 46.7, 24.6), ("CAIRO", 31.2, 30.0), ("BOGOTÁ", -74.1, 4.7),
    ("MEXICO CITY", -99.1, 19.4), ("NEW DELHI", 77.2, 28.6),
    ("JAKARTA", 106.8, -6.2), ("BEIJING", 116.4, 39.9),
]

# Rough schematic continent outlines (lon, lat).
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 73), (-65, 60), (-55, 52), (-60, 47), (-70, 44), (-75, 40),
     (-80, 32), (-85, 29), (-90, 21), (-97, 16), (-94, 17), (-86, 13),
     (-83, 9), (-79, 9), (-85, 11), (-92, 15), (-97, 16), (-105, 20),
     (-110, 24), (-117, 33), (-125, 40), (-124, 48), (-135, 58),
     (-150, 60), (-165, 60)],
    # South America
    [(-79, 9), (-72, 12), (-64, 10), (-55, 6), (-50, 0), (-44, -3),
     (-35, -8), (-40, -20), (-48, -28), (-58, -35), (-65, -41),
     (-68, -50), (-70, -55), (-73, -45), (-73, -35), (-71, -25),
     (-70, -18), (-75, -15), (-80, -5), (-81, 0)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (3, 52), (8, 55), (10, 58),
     (18, 56), (21, 55), (24, 59), (30, 60), (28, 62), (20, 65), (18, 70),
     (25, 71), (30, 70), (40, 68), (44, 66), (40, 60), (35, 55), (30, 50),
     (28, 45), (30, 41), (26, 40), (23, 36), (20, 40), (15, 44), (12, 45),
     (8, 44), (3, 42), (-2, 37), (-6, 36), (-10, 37)],
    # Africa
    [(-6, 35), (0, 36), (10, 37), (11, 34), (20, 32), (30, 31), (32, 31),
     (35, 28), (38, 22), (43, 12), (48, 11), (51, 10), (44, 0), (40, -10),
     (35, -20), (32, -29), (28, -33), (20, -35), (16, -28), (12, -18),
     (9, -2), (9, 4), (0, 6), (-8, 5), (-13, 8), (-17, 15), (-16, 20),
     (-15, 27), (-10, 31)],
    # Asia
    [(30, 70), (40, 68), (50, 69), (60, 69), (70, 72), (80, 73), (90, 75),
     (100, 77), (110, 74), (120, 73), (130, 72), (140, 72), (150, 70),
     (158, 66), (162, 60), (160, 55), (155, 50), (150, 45), (142, 42),
     (140, 38), (135, 35), (130, 32), (127, 35), (122, 38), (120, 32),
     (115, 25), (110, 20), (108, 12), (105, 9), (103, 2), (100, 7),
     (98, 10), (95, 15), (92, 21), (90, 22), (88, 22), (85, 20), (80, 15),
     (77, 8), (75, 12), (72, 20), (68, 23), (65, 25), (61, 25), (58, 26),
     (55, 26), (52, 28), (50, 29), (48, 30), (44, 29), (40, 28), (38, 22),
     (35, 28), (35, 31), (33, 31), (30, 36), (28, 41), (28, 45), (30, 50),
     (35, 55)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (120, -34), (125, -32), (130, -32),
     (132, -30), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (150, -22), (146, -19), (142, -15),
     (142, -11), (137, -12), (135, -15), (132, -12), (130, -13),
     (126, -14), (122, -17), (118, -20)],
    # New Zealand
    [(167, -45), (170, -42), (174, -40), (178, -38), (176, -40),
     (173, -42), (168, -46)],
]


def wrap(draw, text, fnt, width):
    """Wrap text to fit width; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- pictograms
def icon(draw, kind, x, y, s=22):
    """Draw a tiny pictogram in a s x s box at (x, y)."""
    c = BLUE
    r = RED
    g = (46, 110, 60)
    if kind == "storm":
        draw.ellipse([x + 2, y + 4, x + 15, y + 13], fill=(120, 130, 145))
        draw.ellipse([x + 8, y + 2, x + 20, y + 11], fill=(140, 150, 165))
        draw.line([x + 6, y + 14, x + 4, y + 20], fill=r, width=2)
        draw.line([x + 12, y + 14, x + 10, y + 20], fill=r, width=2)
        draw.polygon([(x + 15, y + 12), (x + 11, y + 19), (x + 15, y + 19),
                      (x + 12, y + 22)], fill=GOLD)
    elif kind == "cart":
        draw.rectangle([x + 2, y + 6, x + 19, y + 8], outline=c, width=2)
        draw.line([x + 4, y + 8, x + 6, y + 17], fill=c, width=2)
        draw.line([x + 17, y + 8, x + 15, y + 17], fill=c, width=2)
        draw.line([x + 3, y + 17, x + 18, y + 17], fill=c, width=2)
        draw.ellipse([x + 5, y + 18, x + 8, y + 21], fill=r)
        draw.ellipse([x + 13, y + 18, x + 16, y + 21], fill=r)
    elif kind == "ball":
        draw.ellipse([x + 3, y + 5, x + 19, y + 17], outline=c, width=2)
        draw.line([x + 6, y + 7, x + 16, y + 15], fill=c, width=1)
        draw.line([x + 16, y + 7, x + 6, y + 15], fill=c, width=1)
        draw.line([x + 11, y + 5, x + 11, y + 17], fill=c, width=1)
    elif kind == "rocket":
        draw.polygon([(x + 11, y + 1), (x + 16, y + 10), (x + 11, y + 15),
                      (x + 6, y + 10)], fill=c)
        draw.ellipse([x + 9, y + 7, x + 13, y + 11], fill=PAPER)
        draw.polygon([(x + 8, y + 14), (x + 6, y + 20), (x + 10, y + 16)],
                     fill=r)
        draw.polygon([(x + 14, y + 14), (x + 16, y + 20), (x + 12, y + 16)],
                     fill=r)
        draw.polygon([(x + 10, y + 15), (x + 12, y + 15), (x + 11, y + 21)],
                     fill=GOLD)
    elif kind == "jet":
        draw.polygon([(x + 1, y + 11), (x + 18, y + 6), (x + 21, y + 10),
                      (x + 18, y + 13), (x + 8, y + 14)], fill=c)
        draw.polygon([(x + 9, y + 6), (x + 13, y + 6), (x + 11, y + 11)],
                     fill=c)
        draw.polygon([(x + 9, y + 14), (x + 12, y + 14), (x + 10, y + 18)],
                     fill=c)
    elif kind == "boom":
        for dx, dy in [(0, -6), (5, -4), (6, 1), (3, 5), (-3, 5), (-6, 1),
                       (-5, -4)]:
            draw.line([x + 11, y + 11, x + 11 + dx, y + 11 + dy],
                      fill=GOLD, width=2)
        draw.ellipse([x + 7, y + 7, x + 15, y + 15], fill=r)
    elif kind == "bank":
        draw.polygon([(x + 1, y + 9), (x + 11, y + 2), (x + 21, y + 9)],
                     fill=c)
        draw.rectangle([x + 3, y + 10, x + 19, y + 12], fill=c)
        draw.line([x + 5, y + 13, x + 5, y + 19], fill=c, width=2)
        draw.line([x + 11, y + 13, x + 11, y + 19], fill=c, width=2)
        draw.line([x + 17, y + 13, x + 17, y + 19], fill=c, width=2)
        draw.line([x + 2, y + 19, x + 20, y + 19], fill=c, width=2)
    elif kind == "scale":
        draw.line([x + 11, y + 2, x + 11, y + 18], fill=c, width=2)
        draw.line([x + 4, y + 4, x + 18, y + 4], fill=c, width=2)
        draw.line([x + 5, y + 4, x + 3, y + 10], fill=c, width=1)
        draw.line([x + 5, y + 4, x + 7, y + 10], fill=c, width=1)
        draw.line([x + 17, y + 4, x + 15, y + 10], fill=c, width=1)
        draw.line([x + 17, y + 4, x + 19, y + 10], fill=c, width=1)
        draw.arc([x + 2, y + 9, x + 8, y + 13], 0, 180, fill=c, width=1)
        draw.arc([x + 14, y + 9, x + 20, y + 13], 0, 180, fill=c, width=1)
        draw.line([x + 4, y + 19, x + 18, y + 19], fill=c, width=2)
    elif kind == "pad":
        draw.rounded_rectangle([x + 2, y + 6, x + 20, y + 16], radius=4,
                               outline=c, width=2)
        draw.line([x + 6, y + 9, x + 6, y + 13], fill=c, width=2)
        draw.line([x + 4, y + 11, x + 8, y + 11], fill=c, width=2)
        draw.ellipse([x + 14, y + 9, x + 16, y + 11], fill=r)
        draw.ellipse([x + 17, y + 11, x + 19, y + 13], fill=r)
    elif kind == "train":
        draw.rounded_rectangle([x + 4, y + 2, x + 18, y + 17], radius=3,
                               outline=c, width=2)
        draw.rectangle([x + 7, y + 5, x + 10, y + 8], fill=BLUE)
        draw.rectangle([x + 12, y + 5, x + 15, y + 8], fill=BLUE)
        draw.line([x + 2, y + 20, x + 20, y + 20], fill=INK, width=2)
        draw.line([x + 6, y + 18, x + 6, y + 21], fill=INK, width=1)
        draw.line([x + 16, y + 18, x + 16, y + 21], fill=INK, width=1)
    elif kind == "cut":
        draw.line([x + 4, y + 4, x + 14, y + 14], fill=r, width=2)
        draw.line([x + 14, y + 4, x + 4, y + 14], fill=r, width=2)
        draw.ellipse([x + 15, y + 15, x + 20, y + 20], outline=c, width=2)
        draw.line([x + 17, y + 17, x + 12, y + 12], fill=c, width=1)
    elif kind == "gavel":
        draw.line([x + 4, y + 18, x + 18, y + 4], fill=(120, 84, 40),
                  width=3)
        draw.rectangle([x + 13, y + 2, x + 20, y + 8], fill=(120, 84, 40))
        draw.line([x + 3, y + 20, x + 12, y + 20], fill=c, width=2)
    elif kind == "warn":
        draw.polygon([(x + 11, y + 2), (x + 21, y + 19), (x + 1, y + 19)],
                     outline=r, width=2)
        draw.line([x + 11, y + 8, x + 11, y + 14], fill=r, width=2)
        draw.ellipse([x + 10, y + 16, x + 12, y + 18], fill=r)
    elif kind == "shield":
        draw.polygon([(x + 11, y + 2), (x + 19, y + 5), (x + 19, y + 11),
                      (x + 11, y + 20), (x + 3, y + 11), (x + 3, y + 5)],
                     outline=c, width=2)
        draw.line([x + 7, y + 11, x + 10, y + 14], fill=g, width=2)
        draw.line([x + 10, y + 14, x + 15, y + 8], fill=g, width=2)
    elif kind == "tanker":
        draw.polygon([(x + 2, y + 12), (x + 20, y + 12), (x + 17, y + 18),
                      (x + 5, y + 18)], fill=c)
        draw.rectangle([x + 9, y + 6, x + 14, y + 12], fill=c)
        draw.line([x + 12, y + 2, x + 12, y + 6], fill=c, width=2)
        draw.line([x + 2, y + 20, x + 20, y + 20], fill=BLUE, width=1)
    elif kind == "flame":
        draw.polygon([(x + 11, y + 1), (x + 16, y + 8), (x + 19, y + 13),
                      (x + 15, y + 19), (x + 7, y + 19), (x + 3, y + 13),
                      (x + 6, y + 8)], fill=r)
        draw.polygon([(x + 11, y + 10), (x + 14, y + 14), (x + 11, y + 18),
                      (x + 8, y + 14)], fill=GOLD)
    elif kind == "crown":
        draw.polygon([(x + 3, y + 16), (x + 3, y + 6), (x + 8, y + 11),
                      (x + 11, y + 4), (x + 14, y + 11), (x + 19, y + 6),
                      (x + 19, y + 16)], fill=GOLD)
        draw.ellipse([x + 9, y + 18, x + 13, y + 21], fill=r)
    elif kind == "hands":
        draw.ellipse([x + 3, y + 8, x + 9, y + 14], outline=c, width=2)
        draw.ellipse([x + 13, y + 8, x + 19, y + 14], outline=c, width=2)
        draw.line([x + 9, y + 11, x + 13, y + 11], fill=c, width=2)
        draw.arc([x + 6, y + 13, x + 16, y + 20], 0, 180, fill=c, width=2)
    elif kind == "trade":
        draw.rectangle([x + 2, y + 8, x + 9, y + 14], outline=c, width=2)
        draw.rectangle([x + 13, y + 8, x + 20, y + 14], outline=c, width=2)
        draw.line([x + 9, y + 11, x + 13, y + 11], fill=c, width=2)
        draw.polygon([(x + 13, y + 9), (x + 13, y + 13), (x + 16, y + 11)],
                     fill=c)
        draw.line([x + 2, y + 17, x + 20, y + 17], fill=GOLD, width=2)
    elif kind == "pick":
        draw.line([x + 5, y + 18, x + 16, y + 4], fill=(120, 84, 40),
                  width=2)
        draw.arc([x + 4, y + 2, x + 18, y + 10], 180, 360, fill=INK,
                 width=2)
        draw.polygon([(x + 3, y + 18), (x + 8, y + 15), (x + 12, y + 19),
                      (x + 18, y + 16)], fill=MUTED)
    elif kind == "mount":
        draw.polygon([(x + 1, y + 19), (x + 8, y + 5), (x + 13, y + 13),
                      (x + 16, y + 7), (x + 21, y + 19)], outline=c,
                     width=2)
        draw.polygon([(x + 6, y + 8), (x + 8, y + 5), (x + 10, y + 8)],
                     fill=PAPER)
        draw.line([x + 2, y + 20, x + 20, y + 20], fill=BLUE, width=2)
    elif kind == "shirt":
        draw.polygon([(x + 7, y + 3), (x + 15, y + 3), (x + 20, y + 7),
                      (x + 17, y + 11), (x + 15, y + 9), (x + 15, y + 19),
                      (x + 7, y + 19), (x + 7, y + 9), (x + 5, y + 11),
                      (x + 2, y + 7)], outline=c, width=2)
    elif kind == "ship":
        draw.polygon([(x + 11, y + 2), (x + 11, y + 12)], fill=INK, width=1)
        draw.polygon([(x + 11, y + 3), (x + 18, y + 10), (x + 11, y + 10)],
                     fill=c)
        draw.polygon([(x + 2, y + 13), (x + 20, y + 13), (x + 17, y + 19),
                      (x + 5, y + 19)], fill=(120, 84, 40))
        draw.line([x + 2, y + 21, x + 20, y + 21], fill=BLUE, width=1)
    elif kind == "missile":
        draw.polygon([(x + 10, y + 1), (x + 14, y + 6), (x + 14, y + 14),
                      (x + 10, y + 18), (x + 6, y + 14), (x + 6, y + 6)],
                     fill=(90, 90, 90))
        draw.polygon([(x + 6, y + 13), (x + 2, y + 18), (x + 6, y + 16)],
                     fill=r)
        draw.polygon([(x + 14, y + 13), (x + 18, y + 18), (x + 14, y + 16)],
                     fill=r)
        draw.polygon([(x + 9, y + 18), (x + 11, y + 18), (x + 10, y + 21)],
                     fill=GOLD)
    elif kind == "car":
        draw.polygon([(x + 3, y + 13), (x + 5, y + 7), (x + 9, y + 7),
                      (x + 12, y + 4), (x + 16, y + 4), (x + 19, y + 13)],
                     outline=c, width=2)
        draw.ellipse([x + 5, y + 13, x + 9, y + 17], fill=INK)
        draw.ellipse([x + 13, y + 13, x + 17, y + 17], fill=INK)
    elif kind == "anchor":
        draw.ellipse([x + 8, y + 2, x + 14, y + 8], outline=c, width=2)
        draw.line([x + 11, y + 5, x + 11, y + 19], fill=c, width=2)
        draw.line([x + 5, y + 8, x + 17, y + 8], fill=c, width=2)
        draw.arc([x + 4, y + 12, x + 18, y + 21], 0, 180, fill=c, width=2)
    elif kind == "note":
        draw.rectangle([x + 4, y + 3, x + 18, y + 19], outline=c, width=2)
        draw.line([x + 7, y + 7, x + 15, y + 7], fill=c, width=1)
        draw.line([x + 7, y + 11, x + 15, y + 11], fill=c, width=1)
        draw.line([x + 7, y + 15, x + 12, y + 15], fill=c, width=1)
        draw.ellipse([x + 14, y + 13, x + 18, y + 17], fill=GOLD)
    elif kind == "virus":
        draw.ellipse([x + 6, y + 6, x + 16, y + 16], fill=(110, 60, 110))
        for dx, dy in [(0, -6), (5, -4), (6, 1), (4, 5), (-1, 6), (-5, 4),
                       (-6, -1), (-4, -5)]:
            draw.line([x + 11, y + 11, x + 11 + dx, y + 11 + dy],
                      fill=(110, 60, 110), width=2)
    elif kind == "flag":
        draw.line([x + 5, y + 3, x + 5, y + 20], fill=INK, width=2)
        draw.polygon([(x + 5, y + 3), (x + 19, y + 6), (x + 5, y + 10)],
                     fill=GOLD)
        draw.polygon([(x + 5, y + 10), (x + 19, y + 13), (x + 5, y + 16)],
                     fill=c)
    elif kind == "mega":
        draw.polygon([(x + 2, y + 8), (x + 16, y + 4), (x + 16, y + 13),
                      (x + 2, y + 16)], fill=c)
        draw.line([x + 16, y + 8, x + 20, y + 8], fill=c, width=2)
        draw.arc([x + 15, y + 5, x + 21, y + 11], -90, 90, fill=c, width=1)
        draw.line([x + 5, y + 16, x + 5, y + 20], fill=c, width=2)
    elif kind == "coin":
        draw.ellipse([x + 4, y + 13, x + 18, y + 19], fill=GOLD)
        draw.ellipse([x + 4, y + 9, x + 18, y + 15], fill=(200, 160, 60))
        draw.ellipse([x + 4, y + 5, x + 18, y + 11], fill=GOLD)
        draw.text((x + 9, y + 5), "$", font=F_TINY, fill=INK)
    else:
        draw.rectangle([x + 2, y + 2, x + 20, y + 20], outline=c, width=2)
        draw.text((x + 8, y + 6), "?", font=F_SLUG, fill=c)


def lead_scene(draw, kind, x, y, w, h):
    """Small drawn scene strip at the top of a lead box."""
    if kind == "grid":
        # Night sky, pylon, lightning, dark city.
        draw.rectangle([x, y, x + w, y + h], fill=(28, 34, 54))
        for sx, sy in [(20, 12), (90, 8), (180, 16), (260, 10)]:
            draw.ellipse([x + sx, y + sy, x + sx + 3, y + sy + 3],
                         fill=(240, 230, 180))
        draw.line([x + 60, y + h, x + 80, y + 12], fill=(150, 150, 160),
                  width=3)
        draw.line([x + 110, y + h, x + 90, y + 12], fill=(150, 150, 160),
                  width=3)
        draw.line([x + 50, y + 22, x + 120, y + 22], fill=(150, 150, 160),
                  width=2)
        draw.line([x + 56, y + 36, x + 114, y + 36], fill=(150, 150, 160),
                  width=2)
        draw.polygon([(x + 200, y + 8), (x + 188, y + 30), (x + 198, y + 30),
                      (x + 184, y + 56), (x + 206, y + 26),
                      (x + 196, y + 26)], fill=GOLD)
        for bx in range(0, w, 34):
            draw.rectangle([x + bx + 8, y + h - 12, x + bx + 26, y + h],
                           fill=(60, 66, 84))
            draw.rectangle([x + bx + 12, y + h - 8, x + bx + 15, y + h - 5],
                           fill=(240, 200, 90))
    elif kind == "summit":
        # EU circle of stars over a table.
        draw.rectangle([x, y, x + w, y + h], fill=(31, 78, 121))
        cx, cy = x + w // 2, y + h // 2 - 4
        for k in range(12):
            import math
            a = math.pi * 2 * k / 12 - math.pi / 2
            sx = cx + int(26 * math.cos(a))
            sy = cy + int(26 * math.sin(a))
            draw.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=GOLD)
        draw.rectangle([x + 20, y + h - 14, x + w - 20, y + h - 8],
                       fill=(120, 84, 40))
        draw.text((x + w - 78, y + h - 26), "€45–49bn", font=F_SLUG,
                  fill=(255, 255, 255))
    elif kind == "chart":
        # Falling bar chart to 77,000.
        draw.rectangle([x, y, x + w, y + h], fill=(232, 226, 210))
        draw.text((x + 8, y + 3), "77,000", font=F_HEAD, fill=RED)
        draw.text((x + 8, y + 21), "1997 → 2026", font=F_TINY,
                  fill=MUTED)
        bars = [16, 14, 12, 10, 8, 5, 3]
        bw = (w - 40) // len(bars)
        for i, bh in enumerate(bars):
            bx = x + 20 + i * bw
            col = RED if i == len(bars) - 1 else BLUE
            draw.rectangle([bx, y + h - 6 - bh, bx + bw - 6, y + h - 6],
                           fill=col)


# ---------------------------------------------------------------- layout
def draw_map(draw, x0, y0, w, h):
    """Schematic world map with numbered pins."""
    def px(lon, lat):
        # lon -170..190 -> x0..x0+w ; lat 78..-58 -> y0..y0+h
        px_ = x0 + (lon + 170) / 360.0 * w
        py_ = y0 + (78 - lat) / 136.0 * h
        return px_, py_

    draw.rectangle([x0, y0, x0 + w, y0 + h], fill=(214, 228, 238))
    for poly in CONTINENTS:
        pts = [px(lon, lat) for lon, lat in poly]
        draw.polygon(pts, fill=(226, 214, 178), outline=(140, 130, 105))
    for i, (name, lon, lat) in enumerate(PINS, 1):
        # Display nudge: London and Brussels sit ~5 degrees apart and
        # would overlap at this scale; spread them a little.
        if name == "LONDON":
            lon -= 3.0
        elif name == "BRUSSELS":
            lon += 3.0
        px_, py_ = px(lon, lat)
        draw.ellipse([px_ - 6, py_ - 6, px_ + 6, py_ + 6], fill=RED,
                     outline=(255, 255, 255), width=1)
        draw.text((px_ - 3, py_ - 5), str(i), font=F_MAPN,
                  fill=(255, 255, 255))


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    x0, x1 = 16, 1008

    # Masthead
    d.text((x0, 8), "THE WORLD IN ONE DAY", font=F_TITLE, fill=INK)
    d.text((x0, 62), "FRIDAY 27 NOVEMBER 2026  ·  50 STORIES  ·  10 REGIONS",
           font=F_KICK, fill=RED)
    d.text((x1 - d.textlength("ONE DAY — ONE PAGE", font=F_KICK), 62),
           "ONE DAY — ONE PAGE", font=F_KICK, fill=MUTED)
    d.line([x0, 82, x1, 82], fill=INK, width=2)

    # Leads: 3 columns.
    colw, gap = 325, 8
    y = 88
    lead_h = 176
    for i, lead in enumerate(LEADS):
        cx = x0 + i * (colw + gap)
        d.rectangle([cx, y, cx + colw, y + lead_h], outline=GRID, width=1)
        lead_scene(d, lead["scene"], cx + 1, y + 1, colw - 2, 54)
        d.text((cx + 8, y + 62), lead["kicker"], font=F_KICK, fill=RED)
        ty = y + 80
        for line in wrap(d, lead["head"], F_HEAD, colw - 16):
            d.text((cx + 8, ty), line, font=F_HEAD, fill=INK)
            ty += 20
        for line in wrap(d, lead["deck"], F_DECK, colw - 16):
            d.text((cx + 8, ty), line, font=F_DECK, fill=MUTED)
            ty += 15

    # Map band.
    my = 272
    d.line([x0, my - 4, x1, my - 4], fill=INK, width=1)
    d.text((x0, my + 2), "WHERE IT HAPPENED — 10 PLACES",
           font=F_KICK, fill=INK)
    map_x, map_y, map_w, map_h = x0, my + 18, 620, 104
    draw_map(d, map_x, map_y, map_w, map_h)
    lx = 652
    for i, (name, lon, lat) in enumerate(PINS, 1):
        row, col = divmod(i - 1, 2)
        px_ = lx + col * 180
        py_ = my + 20 + row * 20
        d.ellipse([px_, py_, px_ + 12, py_ + 12], fill=RED)
        d.text((px_ + 4, py_ + 1), str(i), font=F_MAPN,
               fill=(255, 255, 255))
        d.text((px_ + 17, py_ + 1), name, font=F_TXT, fill=INK)
    d.text((lx, my + 126), "Schematic map — pins mark the places in today\u2019s leads and briefs.",
           font=F_TINY, fill=MUTED)

    # Briefs.
    by = 412
    d.line([x0, by, x1, by], fill=INK, width=1)
    d.text((x0, by + 6), "THE DAY IN BRIEF — 30 STORIES",
           font=F_KICK, fill=INK)
    d.text((x1 - d.textlength("ALL EVENTS OF 27 NOVEMBER 2026", font=F_KICK),
            by + 6), "ALL EVENTS OF 27 NOVEMBER 2026", font=F_KICK,
           fill=MUTED)
    row_h, rows_y = 26, by + 26
    cell_w = (x1 - x0 - 16) // 2
    for idx, (slug, ic, text) in enumerate(BRIEFS):
        row, col = divmod(idx, 2)
        cx = x0 + col * (cell_w + 16)
        cy = rows_y + row * row_h
        if row % 2 == 0 and col == 0:
            # Row band drawn once, before either column's text, so the
            # second column's pass cannot paint over the first's.
            d.rectangle([x0, cy - 1, x1, cy + row_h - 1], fill=(242, 238, 226))
        icon(d, ic, cx, cy + 1)
        tx = cx + 27
        tw = cell_w - 27
        head = slug + " — "
        d.text((tx, cy), head, font=F_SLUG, fill=RED)
        hw = d.textlength(head, font=F_SLUG)
        rest = text
        lines = wrap(d, rest, F_TXT, tw - hw)
        first = lines[0] if lines else ""
        d.text((tx + hw, cy), first, font=F_TXT, fill=INK)
        if len(lines) > 1:
            d.text((tx, cy + 12), lines[1], font=F_TXT, fill=INK)
            if len(lines) > 2:
                tail = lines[1]
                d.text((tx + d.textlength(tail, font=F_TXT), cy + 12),
                       " …", font=F_TXT, fill=INK)

    # ALSO strip.
    ay = 834
    d.line([x0, ay, x1, ay], fill=INK, width=1)
    d.text((x0, ay + 5), "ALSO ON 27 NOVEMBER", font=F_KICK, fill=INK)
    acol_w = (x1 - x0 - 24) // 3
    for idx, item in enumerate(ALSO):
        col, row = divmod(idx, 6)
        cx = x0 + col * (acol_w + 12)
        cy = ay + 22 + row * 13
        d.text((cx, cy), "· " + item, font=F_TINY, fill=INK)

    # Timeline.
    ty = 936
    d.line([x0, ty, x1, ty], fill=INK, width=1)
    d.text((x0, ty + 5), "THE DAY AS REPORTED — UTC",
           font=F_KICK, fill=INK)
    tcol_w = (x1 - x0) // 6
    for i, (t, label) in enumerate(TIMELINE):
        cx = x0 + i * tcol_w
        d.text((cx, ty + 18), t, font=F_SLUG, fill=RED)
        d.text((cx, ty + 31), label, font=F_TINY, fill=INK)

    # Date-check strip.
    dy = 982
    d.rectangle([x0, dy, x1, dy + 20], fill=(26, 26, 26))
    for j, line in enumerate(wrap(d, DATE_CHECK, F_TINY, x1 - x0 - 16)):
        d.text((x0 + 8, dy + 4 + j * 10), line, font=F_TINY,
               fill=(247, 243, 232))
        break  # one line only; the string is sized to fit
    return img


def main():
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "entry.png")
    img = render()
    img.save(out, "PNG", optimize=True)
    data = open(out, "rb").read()
    print("entry.png", len(data), "bytes",
          "sha256", hashlib.sha256(data).hexdigest()[:16])


if __name__ == "__main__":
    main()
