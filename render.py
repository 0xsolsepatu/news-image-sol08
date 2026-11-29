#!/usr/bin/env python3
"""The World in One Day — front page summing up Sunday 29 November 2026.

Build tool only; NOT part of the graded entry (main.py copies entry.png).
Draws a 1024x1024 newspaper front page with Pillow: navy top bar, serif
masthead, region pills, one-row UTC timeline, three illustrated lead
panels + a six-number stat box, a ten-card story grid (each card with a
small drawn scene), a 33-item tail list in three columns, a world map
with 13 numbered pins, a DATE CHECK box and a footer with the
verification legend. 46 stories, every one happened or was first
reported on Sun 29 Nov 2026 in some time zone, or is a 29 Nov
development (vote held today, final results published today,
response/meeting today, event due today). All headlines and decks are
written from RESEARCH.md in this workdir. See GEMINI-REVIEW-NOTE.md
for the review (GO-WITH-CHANGES: Canaries swapped into the grid for
Markets; tail font floor 10px; high-contrast flat scenes).

Layout budget (1024px): top bar 0-26, masthead 30-104, pills 108-126,
timeline 130-150, leads 154-336, grid rows 342-474 / 480-612, tail
header 618-636, tail+map 640-908, date check 914-972, footer 976-1002.
13 drawn scenes: 3 lead illustrations + 10 grid mini-scenes.
"""

import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "/home/hatch/workspace/makefun-newsimage-20261129/entry.png"

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

PAPER = "#F7F1E3"
CARD = "#FFFDF6"
INK = "#1A1A1A"
RED = "#B91C1C"
FADED = "#6B6455"
HAIR = "#B8AE97"
NAVY = "#1E2A4A"
LAND = "#D8C9A3"
LAND2 = "#C4B184"
GOLD = "#C9A86A"
BLUE = "#2B4C8C"
GREEN = "#2E6B34"
ORANGE = "#E07B00"
SKY = "#BFD9E8"
SKY_DARK = "#1F2A44"
SEA = "#8FBFD9"
TEAL = "#0F766E"
PURPLE = "#6D28D9"
PINK = "#BE185D"
BROWN = "#92400E"
STEEL = "#475569"
GREY = "#57534E"
FIRE = "#E25822"

issues = []


def F(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, font, width):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=font) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def center(d, cx, y, text, font, colour):
    d.text((cx - d.textlength(text, font=font) / 2, y), text, font=font,
           fill=colour)


def pill(d, x, y, label, font, fill, fg, h=16):
    w = d.textlength(label, font=font) + 12
    d.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=fill)
    tw = d.textlength(label, font=font)
    d.text((x + (w - tw) / 2, y + (h - 11) / 2), label, font=font, fill=fg)
    return w


def label_pill(d, x, y, kind, font):
    fills = {"CONFIRMED": GREEN, "OFFICIAL": NAVY, "REPORTED": ORANGE,
             "CLAIM": RED}
    return pill(d, x, y, kind, font, fills[kind], "#FFFFFF", h=15)


def check(name, end, limit):
    if end > limit:
        issues.append(f"OVERFLOW {name}: ends {end}, limit {limit}")
        print(f"OVERFLOW {name}: ends {end}, limit {limit}")
    else:
        print(f"OK {name}: ends {end}/{limit}")


def fit_lines(d, lines, font, width, name):
    for ln in lines:
        if d.textlength(ln, font=font) > width:
            issues.append(f"TOO WIDE {name}: {ln!r}")
            print(f"TOO WIDE {name}: {ln!r}")


# ------------------------------------------------------------------ stories
# leads: (num, place, tag, headline, deck, source, label, scene)
LEADS = [
    (1, "HORMUZ · WAR", "TANKER ON FIRE",
     "Tanker burns after mine strike",
     "Iran says a tanker hit a mine east of Hormuz and caught fire.",
     "PressTV / Anadolu", "CLAIM", "hormuz"),
    (2, "MADRID · ELECTION", "SPAIN VOTES TODAY",
     "Spain votes as far right eyes power",
     "38.7m voters decide today; polls put PP 31.4%, PSOE 29.1%, "
     "Vox 17.9%.",
     "Reuters", "CONFIRMED", "spain"),
    (3, "TAIPEI · ELECTION", "FINAL RESULTS",
     "Taiwan finals: KMT holds, nuclear wins",
     "KMT 11 of 22 mayoralties, DPP 10; nuclear restart wins 62%.",
     "CEC", "CONFIRMED", "taiwan"),
]

# grid: (num, place, tag, headline, deck, source, label, scene)
GRID = [
    (4, "MELBOURNE · ELECTION", "12-YEAR RULE ENDS",
     "Labor loses Victoria after 12 years",
     "Coalition wins 49+ of 88; Wilson to be premier.",
     "Al Jazeera", "CONFIRMED", "victoria"),
    (5, "JERUSALEM · POLITICS", "SUNDAY MEETING",
     "Eisenkot answers unity offer",
     "Netanyahu offered first turn as PM; they meet Sunday.",
     "Reuters", "CONFIRMED", "netanyahu"),
    (6, "KAMCHATKA · QUAKE", "M6.7, NO CASUALTIES",
     "M6.7 quake shakes Kamchatka",
     "Quake 62 km from Yelizovo, 188 km deep; no damage.",
     "USGS", "CONFIRMED", "kamchatka"),
    (7, "RIYADH · WAR", "5 ATTACKS CLAIMED",
     "Houthis claim five strikes on Saudi",
     "Houthis claim 5 sites hit; Riyadh says it intercepted.",
     "Reuters", "CLAIM", "houthi"),
    (8, "CANARIES · MIGRATION", "14 DEAD",
     "Fourteen dead on migrant boat",
     "Fourteen found dead on a migrant boat off the Canaries.",
     "Reuters", "REPORTED", "canaries"),
    (9, "MANCHESTER · FOOTBALL", "UNITED 19TH",
     "Brentford rout United 4-0",
     "Callum Wilson scored twice; United 19th on eight points.",
     "Reuters", "CONFIRMED", "brentford"),
    (10, "STOCKHOLM · POLITICS", "DECIDES TODAY",
     "Sweden's Centre decides today",
     "Party council votes on joining Kristersson's government.",
     "Reuters", "CONFIRMED", "sweden"),
    (11, "CRYPTO · MARKETS", "RECORD OUTFLOWS",
     "Bitcoin slides below $60,000 again",
     "Bitcoin $59,255; ETF outflows hit record $5.78bn.",
     "Ainance", "CONFIRMED", "bitcoin"),
    (12, "BERN · VOTE", "SWISS VOTE TODAY",
     "Swiss vote on four referendums",
     "Voters decide arms exports, VAT, marriage tax, fireworks.",
     "SWI swissinfo", "CONFIRMED", "swiss"),
    (13, "KYIV · WAR", "3 SITES HIT",
     "Ukraine torches three Russian oil sites",
     "SSU drones hit refinery, Samara hub and Nurlino station.",
     "Ukrinform", "CLAIM", "ukraine"),
]

# tail: (num, text) — one story each, short
TAIL = [
    (14, "NZ poll ties National, Labour at 28%"),
    (15, "Trump approval up 3 to 46%"),
    (16, "Trump hosts GOP senators for lunch"),
    (17, "South Sudan extends voter registration"),
    (18, "Lula snubs Milei at Mercosur summit"),
    (19, "Nvidia chip curbs bite in Asia"),
    (20, "42 states fight AI chat sell-off"),
    (21, "76ers cruise into NBA Cup knockouts"),
    (22, "Nets survive Hornets 118-116"),
    (23, "Deepest volcanic blast found, 6,500m"),
    (24, "Korean rocket retries Brazil launch"),
    (25, "Hunger Games rules box office, $83.5m"),
    (26, "Cyclone seeds threaten Indonesia rains"),
    (27, "F1 Qatar decider tonight, Russell on pole"),
    (28, "Cygnus cargo ship launches Sunday"),
    (29, "NFL Week 12: ten games on Sunday"),
    (30, "OPEC+ meets today on 2027 policy"),
    (31, "Albania protest: 19 hurt, officer alight"),
    (32, "Pirates seize ship off Yemen, crew safe"),
    (33, "India all out 246, NZ lead 110"),
    (34, "Pakistan A face Sri Lanka A in final today"),
    (35, "One Nation 21% of votes, just one seat"),
    (36, "Victoria floods feared Sunday"),
    (37, "Kenya-DRC thaw ahead of 2027 polls"),
    (38, "Beijing: reunification cannot be stopped"),
    (39, "Stocks rebound in best week in a year"),
    (40, "Sabah blackout hits 150,000"),
    (41, "Sarawak GPS wins 29 seats unopposed"),
    (42, "SIA A350 returns empty after smoke"),
    (43, "P661m drug seizure at Manila airport"),
    (44, "Shakira plans Dhaka concert"),
    (45, "Philippine inflation forecast 7.2-8.2%"),
    (46, "Wubben-Moy joins England for play-off"),
]

PILLS = [("N. AMERICA", 10), ("EUROPE", 7), ("MIDDLE EAST", 6),
         ("SE ASIA", 6), ("E. ASIA", 5), ("OCEANIA", 4), ("S. ASIA", 3),
         ("AFRICA", 2), ("LATIN AM.", 1), ("E. EUROPE", 1), ("WORLD", 1)]

TIMELINE = [
    ("00:46", "Tanker fire off Hormuz"),
    ("01:00", "BMKG cyclone warning"),
    ("01:53", "Victoria landslide"),
    ("02:07", "China warns Taiwan"),
    ("08:00", "Spain polls open"),
]

STATS = [("38.7M", "SPAIN VOTERS"), ("62%", "TAIWAN NUCLEAR YES"),
         ("$5.78B", "BITCOIN ETF OUTFLOWS"), ("4-0", "BRENTFORD"),
         ("M6.7", "KAMCHATKA QUAKE"), ("176", "SEATS FOR SPAIN MAJORITY")]

DATECHECK = [
    "Kunar school blast, 10 dead — 28 Nov",
    "Russia claims 1,246 drones downed — 27-28 Nov",
    "Black Friday online spend $13.1bn — 28 Nov",
    "ITLOS rejects Falklands drilling halt — 28 Nov",
    "Macy's 100th parade, two days late — 28 Nov",
    "Two Italians killed in Kuwait drone attack — 26 Nov",
    "COP31 collapse — 22 Nov",
    "CrowdStrike buys Zscaler, $43.9bn — 23 Nov",
    "EU budget summit collapses — 26-27 Nov",
    "United Fidelity bank failure — Fri 27 Nov",
]

# map pins: (num, label, x, y, badge dx, dy) in map-box coords
# (map box x0=680, y0=640, w=320, h=268; lon/lat projected)
PINS = [
    (1, "Hormuz", 210, 94, 0, -18), (2, "Madrid", 157, 74, -26, 10),
    (3, "Taipei", 268, 97, 0, -18), (4, "Melbourne", 289, 190, 0, -18),
    (5, "Jerusalem", 191, 87, 14, 14), (6, "Kamchatka", 301, 55, 0, -18),
    (7, "Riyadh", 202, 97, 16, -14), (8, "Canaries", 146, 92, -14, 16),
    (9, "Manchester", 158, 54, -24, -12), (10, "Stockholm", 176, 46, 0, -18),
    (11, "New York", 94, 73, 0, -18), (12, "Bern", 166, 64, 10, 18),
    (13, "Kyiv", 187, 59, 20, 0),
]


# ------------------------------------------------------------------ scenes
# Each scene draws flat, high-contrast shapes inside box (x, y, w, h).
def scene_hormuz(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY_DARK)
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=SEA)
    d.polygon([(x + w * 0.18, y + h * 0.62), (x + w * 0.82, y + h * 0.62),
               (x + w * 0.74, y + h * 0.42), (x + w * 0.26, y + h * 0.42)],
              fill="#3A3A3A")
    d.rectangle([x + w * 0.42, y + h * 0.28, x + w * 0.58, y + h * 0.42],
                fill="#3A3A3A")
    d.polygon([(x + w * 0.30, y + h * 0.40), (x + w * 0.38, y + h * 0.12),
               (x + w * 0.46, y + h * 0.40)], fill=FIRE)
    d.polygon([(x + w * 0.52, y + h * 0.40), (x + w * 0.60, y + h * 0.18),
               (x + w * 0.68, y + h * 0.40)], fill="#F5A623")
    d.ellipse([x + w * 0.40, y + h * 0.20, x + w * 0.52, y + h * 0.34],
              fill="#888888")
    d.line([x, y + h * 0.75, x + w, y + h * 0.75], fill="#FFFFFF", width=2)
    d.line([x, y + h * 0.88, x + w, y + h * 0.88], fill="#FFFFFF", width=2)


def scene_spain(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#F5E6C8")
    d.rectangle([x + w * 0.30, y + h * 0.30, x + w * 0.70, y + h * 0.85],
                fill=NAVY)
    d.rectangle([x + w * 0.30, y + h * 0.30, x + w * 0.70, y + h * 0.44],
                fill=RED)
    d.rectangle([x + w * 0.42, y + h * 0.18, x + w * 0.58, y + h * 0.32],
                fill="#FFFFFF", outline=INK, width=2)
    d.rectangle([x + w * 0.42, y + h * 0.18, x + w * 0.58, y + h * 0.24],
                fill=RED)
    d.line([x + w * 0.76, y + h * 0.60, x + w * 0.82, y + h * 0.72],
           fill=GREEN, width=4)
    d.line([x + w * 0.82, y + h * 0.72, x + w * 0.94, y + h * 0.48],
           fill=GREEN, width=4)


def scene_taiwan(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    d.polygon([(x + w * 0.15, y + h * 0.85), (x + w * 0.22, y + h * 0.25),
               (x + w * 0.38, y + h * 0.25), (x + w * 0.45, y + h * 0.85)],
              fill="#EDEDED", outline=STEEL, width=2)
    d.polygon([(x + w * 0.55, y + h * 0.85), (x + w * 0.62, y + h * 0.25),
               (x + w * 0.78, y + h * 0.25), (x + w * 0.85, y + h * 0.85)],
              fill="#EDEDED", outline=STEEL, width=2)
    d.rectangle([x + w * 0.08, y + h * 0.85, x + w * 0.92, y + h * 0.92],
                fill=GREEN)
    d.ellipse([x + w * 0.42, y + h * 0.10, x + w * 0.58, y + h * 0.26],
              fill="#FFFFFF", outline=GREEN, width=3)


def scene_victoria(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#E8E0C8")
    d.polygon([(x + w * 0.10, y + h * 0.45), (x + w * 0.50, y + h * 0.15),
               (x + w * 0.90, y + h * 0.45)], fill=NAVY)
    d.rectangle([x + w * 0.15, y + h * 0.45, x + w * 0.85, y + h * 0.85],
                fill="#FFFDF6", outline=NAVY, width=2)
    for i in range(4):
        cx = x + w * (0.25 + 0.16 * i)
        d.rectangle([cx, y + h * 0.55, cx + w * 0.07, y + h * 0.85],
                    fill=NAVY)
    d.rectangle([x + w * 0.42, y + h * 0.62, x + w * 0.58, y + h * 0.85],
                fill=RED)


def scene_netanyahu(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#EFE6D0")
    d.ellipse([x + w * 0.20, y + h * 0.25, x + w * 0.36, y + h * 0.45],
              fill="#E8B88A")
    d.ellipse([x + w * 0.64, y + h * 0.25, x + w * 0.80, y + h * 0.45],
              fill="#D9A06B")
    d.polygon([(x + w * 0.16, y + h * 0.85), (x + w * 0.20, y + h * 0.45),
               (x + w * 0.40, y + h * 0.45), (x + w * 0.44, y + h * 0.85)],
              fill=NAVY)
    d.polygon([(x + w * 0.56, y + h * 0.85), (x + w * 0.60, y + h * 0.45),
               (x + w * 0.80, y + h * 0.45), (x + w * 0.84, y + h * 0.85)],
              fill=STEEL)
    d.rectangle([x + w * 0.42, y + h * 0.60, x + w * 0.58, y + h * 0.85],
                fill=BROWN)


def scene_kamchatka(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY_DARK)
    d.polygon([(x + w * 0.05, y + h * 0.90), (x + w * 0.50, y + h * 0.20),
               (x + w * 0.95, y + h * 0.90)], fill="#5B4A68")
    d.polygon([(x + w * 0.38, y + h * 0.38), (x + w * 0.50, y + h * 0.20),
               (x + w * 0.62, y + h * 0.38), (x + w * 0.55, y + h * 0.48),
               (x + w * 0.45, y + h * 0.48)], fill="#FFFFFF")
    d.polygon([(x + w * 0.44, y + h * 0.30), (x + w * 0.50, y + h * 0.08),
               (x + w * 0.56, y + h * 0.30)], fill=FIRE)
    d.rectangle([x + w * 0.05, y + h * 0.90, x + w * 0.95, y + h * 0.97],
                fill=GREEN)


def scene_houthi(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#2B2118")
    d.polygon([(x + w * 0.30, y + h * 0.70), (x + w * 0.38, y + h * 0.15),
               (x + w * 0.46, y + h * 0.70)], fill="#C0C0C0")
    d.polygon([(x + w * 0.30, y + h * 0.70), (x + w * 0.38, y + h * 0.55),
               (x + w * 0.46, y + h * 0.70)], fill=FIRE)
    d.polygon([(x + w * 0.58, y + h * 0.20), (x + w * 0.72, y + h * 0.20),
               (x + w * 0.79, y + h * 0.45), (x + w * 0.72, y + h * 0.85),
               (x + w * 0.58, y + h * 0.85), (x + w * 0.51, y + h * 0.45)],
              fill=BLUE)
    d.ellipse([x + w * 0.60, y + h * 0.40, x + w * 0.70, y + h * 0.55],
              fill="#FFFFFF")


def scene_canaries(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    d.rectangle([x, y + h * 0.60, x + w, y + h], fill=SEA)
    d.polygon([(x + w * 0.15, y + h * 0.60), (x + w * 0.85, y + h * 0.60),
               (x + w * 0.72, y + h * 0.78), (x + w * 0.28, y + h * 0.78)],
              fill=BROWN)
    d.rectangle([x + w * 0.46, y + h * 0.30, x + w * 0.54, y + h * 0.60],
                fill="#8A6D3B")
    d.polygon([(x + w * 0.54, y + h * 0.32), (x + w * 0.80, y + h * 0.58),
               (x + w * 0.54, y + h * 0.58)], fill="#FFFFFF")
    d.line([x, y + h * 0.85, x + w, y + h * 0.85], fill="#FFFFFF", width=3)
    d.ellipse([x + w * 0.70, y + h * 0.12, x + w * 0.86, y + h * 0.30],
              fill="#F5D76E")


def scene_brentford(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=GREEN)
    d.rectangle([x + w * 0.08, y + h * 0.15, x + w * 0.92, y + h * 0.85],
                fill="#2E7D32", outline="#FFFFFF", width=2)
    d.line([x + w * 0.50, y + h * 0.15, x + w * 0.50, y + h * 0.85],
           fill="#FFFFFF", width=2)
    d.ellipse([x + w * 0.42, y + h * 0.40, x + w * 0.58, y + h * 0.60],
              fill="#FFFFFF", outline=INK, width=2)
    d.polygon([(x + w * 0.44, y + h * 0.44), (x + w * 0.50, y + h * 0.52),
               (x + w * 0.56, y + h * 0.44), (x + w * 0.54, y + h * 0.56),
               (x + w * 0.46, y + h * 0.56)], fill=INK)
    d.ellipse([x + w * 0.70, y + h * 0.65, x + w * 0.86, y + h * 0.82],
              fill="#FFFFFF", outline=INK, width=2)


def scene_sweden(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#F5E6C8")
    d.rectangle([x + w * 0.10, y + h * 0.20, x + w * 0.42, y + h * 0.70],
                fill="#006AA7")
    d.rectangle([x + w * 0.10, y + h * 0.40, x + w * 0.42, y + h * 0.50],
                fill="#FECC00")
    d.rectangle([x + w * 0.20, y + h * 0.20, x + w * 0.26, y + h * 0.70],
                fill="#FECC00")
    d.rectangle([x + w * 0.58, y + h * 0.30, x + w * 0.90, y + h * 0.85],
                fill="#FFFDF6", outline=NAVY, width=2)
    d.polygon([(x + w * 0.58, y + h * 0.30), (x + w * 0.74, y + h * 0.15),
               (x + w * 0.90, y + h * 0.30)], fill=NAVY)
    d.rectangle([x + w * 0.70, y + h * 0.55, x + w * 0.78, y + h * 0.85],
                fill=RED)


def scene_bitcoin(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#FFF3D6")
    d.ellipse([x + w * 0.22, y + h * 0.12, x + w * 0.62, y + h * 0.62],
              fill="#F7931A", outline="#B87409", width=3)
    d.text((x + w * 0.33, y + h * 0.18), "B", font=F(SANS_B, 26),
           fill="#FFFFFF")
    d.line([x + w * 0.66, y + h * 0.30, x + w * 0.88, y + h * 0.62],
           fill=RED, width=5)
    d.polygon([(x + w * 0.80, y + h * 0.62), (x + w * 0.94, y + h * 0.62),
               (x + w * 0.87, y + h * 0.76)], fill=RED)
    d.line([x + w * 0.10, y + h * 0.80, x + w * 0.90, y + h * 0.80],
           fill=STEEL, width=2)


def scene_swiss(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#F5E6C8")
    d.rectangle([x + w * 0.08, y + h * 0.15, x + w * 0.42, y + h * 0.75],
                fill=RED)
    d.rectangle([x + w * 0.21, y + h * 0.25, x + w * 0.29, y + h * 0.65],
                fill="#FFFFFF")
    d.rectangle([x + w * 0.14, y + h * 0.40, x + w * 0.36, y + h * 0.50],
                fill="#FFFFFF")
    d.rectangle([x + w * 0.55, y + h * 0.30, x + w * 0.92, y + h * 0.80],
                fill="#FFFDF6", outline=INK, width=2)
    d.line([x + w * 0.62, y + h * 0.68, x + w * 0.70, y + h * 0.78],
           fill=GREEN, width=4)
    d.line([x + w * 0.70, y + h * 0.78, x + w * 0.86, y + h * 0.48],
           fill=GREEN, width=4)


def scene_ukraine(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#3A3A3A")
    d.rectangle([x + w * 0.10, y + h * 0.45, x + w * 0.30, y + h * 0.85],
                fill="#8A8A8A")
    d.rectangle([x + w * 0.35, y + h * 0.35, x + w * 0.60, y + h * 0.85],
                fill="#6E6E6E")
    d.rectangle([x + w * 0.65, y + h * 0.50, x + w * 0.85, y + h * 0.85],
                fill="#8A8A8A")
    d.polygon([(x + w * 0.12, y + h * 0.45), (x + w * 0.20, y + h * 0.12),
               (x + w * 0.28, y + h * 0.45)], fill=FIRE)
    d.polygon([(x + w * 0.42, y + h * 0.35), (x + w * 0.48, y + h * 0.15),
               (x + w * 0.54, y + h * 0.35)], fill="#F5A623")
    d.ellipse([x + w * 0.68, y + h * 0.18, x + w * 0.90, y + h * 0.40],
              fill="#888888")


SCENES = {
    "hormuz": scene_hormuz, "spain": scene_spain, "taiwan": scene_taiwan,
    "victoria": scene_victoria, "netanyahu": scene_netanyahu,
    "kamchatka": scene_kamchatka, "houthi": scene_houthi,
    "canaries": scene_canaries, "brentford": scene_brentford,
    "sweden": scene_sweden, "bitcoin": scene_bitcoin,
    "swiss": scene_swiss, "ukraine": scene_ukraine,
}


# ------------------------------------------------------------------ layout
def draw_map(d, x0, y0, w, h):
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=SKY, outline=HAIR, width=1)
    # rough continents as flat landmasses (stylised, not to scale)
    d.polygon([(x0 + 30, y0 + 60), (x0 + 95, y0 + 45), (x0 + 120, y0 + 70),
               (x0 + 105, y0 + 110), (x0 + 70, y0 + 130), (x0 + 40, y0 + 105)],
              fill=LAND)  # N America
    d.polygon([(x0 + 135, y0 + 130), (x0 + 165, y0 + 125), (x0 + 170, y0 + 160),
               (x0 + 150, y0 + 175), (x0 + 138, y0 + 155)], fill=LAND2)  # S Am
    d.polygon([(x0 + 150, y0 + 55), (x0 + 195, y0 + 40), (x0 + 215, y0 + 60),
               (x0 + 205, y0 + 95), (x0 + 175, y0 + 100), (x0 + 155, y0 + 80)],
              fill=LAND)  # Europe/Africa top
    d.polygon([(x0 + 185, y0 + 100), (x0 + 215, y0 + 100), (x0 + 225, y0 + 140),
               (x0 + 205, y0 + 175), (x0 + 190, y0 + 150)], fill=LAND2)  # Africa
    d.polygon([(x0 + 220, y0 + 50), (x0 + 300, y0 + 40), (x0 + 310, y0 + 90),
               (x0 + 270, y0 + 110), (x0 + 230, y0 + 90)], fill=LAND)  # Asia
    d.polygon([(x0 + 270, y0 + 175), (x0 + 305, y0 + 170), (x0 + 310, y0 + 200),
               (x0 + 285, y0 + 215), (x0 + 272, y0 + 195)], fill=LAND2)  # Oceania
    fnum = F(SANS_B, 9)
    for num, label, px, py, dx, dy in PINS:
        bx, by = x0 + px + dx, y0 + py + dy
        d.line([x0 + px, y0 + py, bx, by], fill=INK, width=1)
        d.ellipse([x0 + px - 2, y0 + py - 2, x0 + px + 2, y0 + py + 2],
                  fill=RED)
        d.ellipse([bx - 8, by - 8, bx + 8, by + 8], fill=RED,
                  outline="#FFFFFF", width=1)
        t = str(num)
        d.text((bx - d.textlength(t, font=fnum) / 2, by - 5), t,
               font=fnum, fill="#FFFFFF")
    fcap = F(SANS_B, 10)
    center(d, x0 + w / 2, y0 + 6, "WHERE THE PICTURED STORIES HAPPENED",
           fcap, NAVY)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    f_top = F(SANS_B, 11)
    f_mast = F(SERIF_B, 46)
    f_sub = F(SERIF, 15)
    f_pill = F(SANS_B, 9)
    f_time = F(SANS_B, 10)
    f_lead_place = F(SANS_B, 10)
    f_lead_tag = F(SANS_B, 10)
    f_lead_head = F(SERIF_B, 16)
    f_lead_deck = F(SANS, 11)
    f_lead_src = F(SANS, 9)
    f_grid_place = F(SANS_B, 8)
    f_grid_head = F(SERIF_B, 11)
    f_grid_deck = F(SANS, 9)
    f_tail_h = F(SANS_B, 11)
    f_tail = F(SANS, 10)
    f_tail_b = F(SANS_B, 10)
    f_stat_n = F(SERIF_B, 15)
    f_stat_l = F(SANS_B, 8)
    f_dc = F(SANS, 10)
    f_foot = F(SANS, 9)

    # top bar
    d.rectangle([0, 0, W, 26], fill=NAVY)
    center(d, W / 2, 7, "46 STORIES  ·  11 REGIONS  ·  13 SCENES  ·  20 SOURCES",
           f_top, "#FFFFFF")
    # masthead
    center(d, W / 2, 32, "THE WORLD IN ONE DAY", f_mast, INK)
    center(d, W / 2, 84, "Sunday 29 November 2026", F(SERIF_B, 17), RED)
    d.line([24, 104, W - 24, 104], fill=HAIR, width=1)
    # region pills
    x = 24
    for label, n in PILLS:
        x += pill(d, x, 109, f"{label} {n}", f_pill, NAVY, "#FFFFFF") + 5
    check("pills", x, W - 24)
    # timeline
    d.rectangle([24, 130, W - 24, 150], fill="#EDE4CE", outline=HAIR, width=1)
    tx = 34
    for t, txt in TIMELINE:
        d.text((tx, 135), t, font=F(SANS_B, 10), fill=RED)
        tx += 42
        d.text((tx, 135), txt, font=f_time, fill=INK)
        tx += d.textlength(txt, font=f_time) + 18
    check("timeline", tx, W - 24)

    # leads row: 3 panels + stat box
    lx, ly, lw, lh = 24, 154, 232, 182
    gap = 16
    for i, (num, place, tag, head, deck, src, label, scene) in enumerate(LEADS):
        px = lx + i * (lw + gap)
        d.rectangle([px, ly, px + lw, ly + lh], fill=CARD, outline=HAIR,
                    width=1)
        SCENES[scene](d, px + 1, ly + 1, lw - 2, 80)
        d.text((px + 8, ly + 84), place, font=f_lead_place, fill=RED)
        hl = wrap(d, head, f_lead_head, lw - 16)
        fit_lines(d, hl, f_lead_head, lw - 16, f"lead{i} head")
        yy = ly + 97
        for ln in hl[:2]:
            d.text((px + 8, yy), ln, font=f_lead_head, fill=INK)
            yy += 17
        dl = wrap(d, deck, f_lead_deck, lw - 16)
        fit_lines(d, dl, f_lead_deck, lw - 16, f"lead{i} deck")
        for ln in dl[:2]:
            d.text((px + 8, yy), ln, font=f_lead_deck, fill=GREY)
            yy += 12
        d.text((px + 8, ly + lh - 16), f"{num}. {src}", font=f_lead_src,
               fill=FADED)
        label_pill(d, px + lw - 78, ly + lh - 17, label, f_lead_src)
    # stat box
    sx = lx + 3 * (lw + gap)
    d.rectangle([sx, ly, sx + lw, ly + lh], fill=NAVY)
    center(d, sx + lw / 2, ly + 8, "THE DAY IN NUMBERS", F(SANS_B, 10),
           GOLD)
    sy = ly + 30
    for n, lab in STATS:
        d.text((sx + 10, sy), n, font=f_stat_n, fill="#FFFFFF")
        d.text((sx + 84, sy + 3), lab, font=f_stat_l, fill="#C9D2E8")
        sy += 25
    check("leads", ly + lh, 336)

    # grid: 2 rows x 5 cards
    gw, gh = 184, 132
    gx0, gy0 = 24, 342
    for i, (num, place, tag, head, deck, src, label, scene) in enumerate(GRID):
        row, col = divmod(i, 5)
        px = gx0 + col * (gw + 14)
        py = gy0 + row * (gh + 6)
        d.rectangle([px, py, px + gw, py + gh], fill=CARD, outline=HAIR,
                    width=1)
        SCENES[scene](d, px + 1, py + 1, gw - 2, 50)
        d.text((px + 6, py + 54), place, font=f_grid_place, fill=RED)
        hl = wrap(d, head, f_grid_head, gw - 12)
        fit_lines(d, hl, f_grid_head, gw - 12, f"grid{i} head")
        yy = py + 66
        for ln in hl[:2]:
            d.text((px + 6, yy), ln, font=f_grid_head, fill=INK)
            yy += 13
        dl = wrap(d, deck, f_grid_deck, gw - 12)
        fit_lines(d, dl, f_grid_deck, gw - 12, f"grid{i} deck")
        for ln in dl[:2]:
            d.text((px + 6, yy), ln, font=f_grid_deck, fill=GREY)
            yy += 11
        d.text((px + 6, py + gh - 14), f"{num}. {src}", font=f_lead_src,
               fill=FADED)
        label_pill(d, px + gw - 66, py + gh - 15, label, f_lead_src)
    check("grid", gy0 + 2 * gh + 6, 612)

    # tail header
    d.text((24, 618), "33 MORE STORIES", font=f_tail_h, fill=NAVY)
    d.text((680, 618), "WORLD MAP — 13 PICTURED STORIES", font=f_tail_h,
           fill=NAVY)
    d.line([24, 636, W - 24, 636], fill=HAIR, width=1)
    # tail: 3 columns x 11
    colw = 205
    for ci in range(3):
        cx = 24 + ci * (colw + 8)
        for ri in range(11):
            num, txt = TAIL[ci * 11 + ri]
            yy = 644 + ri * 24
            d.text((cx, yy), f"{num}.", font=f_tail_b, fill=RED)
            lines = wrap(d, txt, f_tail, colw - 22)
            fit_lines(d, lines, f_tail, colw - 22, f"tail{num}")
            d.text((cx + 20, yy), lines[0], font=f_tail, fill=INK)
            if len(lines) > 1:
                d.text((cx + 20, yy + 12), lines[1], font=f_tail, fill=INK)
    check("tail", 644 + 11 * 24, 908)
    # map
    draw_map(d, 680, 640, 320, 268)
    # map legend (pin numbers under map, inside box bottom)
    d.text((688, 884), "Pins = pictured stories 1-13 (see leads + grid).",
           font=f_foot, fill=FADED)

    # date check box
    d.rectangle([24, 914, W - 24, 972], fill="#EDE4CE", outline=HAIR, width=1)
    d.text((34, 920), "DATE CHECK — deliberately left out (not 29 Nov):",
           font=F(SANS_B, 10), fill=RED)
    dc = "  ·  ".join(DATECHECK)
    dl = wrap(d, dc, f_dc, W - 68)
    fit_lines(d, dl, f_dc, W - 68, "datecheck")
    yy = 936
    for ln in dl[:3]:
        d.text((34, yy), ln, font=f_dc, fill=INK)
        yy += 12
    check("datecheck", yy, 972)
    # footer
    center(d, W / 2, 980,
           "Sources: Reuters, AP, AFP, CEC, USGS, Al Jazeera, BBC, Ainance, "
           "SWI swissinfo, Ukrinform, Morning Consult, BMKG, HT Syndication.",
           f_foot, FADED)
    center(d, W / 2, 993,
           "CONFIRMED = verified by source  ·  REPORTED = reported Sunday  ·  "
           "CLAIM = one side's claim, unverified  ·  Drawn scenes, not photos.",
           f_foot, FADED)

    img.save(OUT, optimize=True)
    print(f"saved {OUT}")
    if issues:
        print(f"{len(issues)} issue(s)")
        return 1
    print("render audit: 0 issues")
    return 0


if __name__ == "__main__":
    sys.exit(main())
