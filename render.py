#!/usr/bin/env python3
"""render.py — news-image-20261127 entry.

Code-renders a 1024x1024 newspaper front page summing up Friday 27 November
2026 (UTC) from the verified research file. Python + PIL only, no AI image
generation. Deterministic: no randomness, no timestamps, no network.

Layout follows the winner spec: masthead advertising the numbers, 3 detailed
leads with WHY IT MATTERS, 12 illustrated cards, 35 briefs, region + field
strips, IN NUMBERS, UTC timeline, world map with numbered pins, prominent
red DATE CHECK box, source footer. Every fact comes from the research file.
"""

import math

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (246, 241, 227)
INK = (25, 25, 25)
RED = (163, 29, 21)
BLUE = (39, 75, 115)
GREY = (96, 90, 78)
LIGHT = (233, 226, 208)
SEA = (203, 222, 231)
LAND = (233, 221, 192)
LAND_LINE = (140, 124, 92)
DATE_BG = (253, 237, 233)
GREEN = (31, 110, 60)

FDIR = "/usr/share/fonts/truetype/dejavu/"
SERIF = "DejaVuSerif.ttf"
SERIF_B = "DejaVuSerif-Bold.ttf"
SANS = "DejaVuSans.ttf"
SANS_B = "DejaVuSans-Bold.ttf"


def F(name, size):
    return ImageFont.truetype(FDIR + name, size)


def wrap(d, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(d, x, y, text, fnt, max_w, fill=INK, leading=None,
                  max_lines=None):
    lines = wrap(d, text, fnt, max_w)
    if max_lines is not None:
        lines = lines[:max_lines]
    lh = leading if leading is not None else int(fnt.size * 1.18)
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def center(d, y, text, fnt, fill=INK, cx=W // 2):
    w = d.textlength(text, font=fnt)
    d.text((cx - w / 2, y), text, font=fnt, fill=fill)
    return y + fnt.size


def fit_font(d, text, name, start_size, max_w, min_size=7):
    size = start_size
    while size > min_size:
        fnt = F(name, size)
        if d.textlength(text, font=fnt) <= max_w:
            return fnt
        size -= 1
    return F(name, min_size)


def rule(d, y, x0=14, x1=W - 14, width=2, fill=INK):
    d.line([(x0, y), (x1, y)], fill=fill, width=width)


# ---------------------------------------------------------------- data ----
# All facts verbatim from research-20261127.md (Reuters/AP/AFP/BBC/Xinhua).

LEADS = [
    {
        "n": 1, "region": "Middle East", "tag": "CONFIRMED",
        "src": "Reuters / AP",
        "head": "GULF WIDENS",
        "deck": "US disables Pacific Archer; Kuwait summons envoy",
        "body": "US warplanes disabled the Palau-flagged Pacific Archer in the "
                "Gulf of Oman \u2014 the 6th ship hit since July. Kuwait "
                "summoned Iran\u2019s envoy after a drone killed two Italian "
                "technicians. Tehran vows Hormuz stays shut.",
        "why": "The US\u2013Iran war now meets at sea daily \u2014 blockade, "
               "mines, drones.",
    },
    {
        "n": 2, "region": "N. America", "tag": "CONFIRMED",
        "src": "AP / CNBC / Reuters",
        "head": "DOW\u2019S BEST WEEK SINCE 2022",
        "deck": "Dow +5.5% in a week; record $365.3B imports",
        "body": "Dow +591.99 (+1.18%) to 50,774.94; S&P +1.6%; Nasdaq +2.31% "
                "in the short Black Friday session. Week: Dow +5.5%, best "
                "since Oct 2022. The goods deficit widened to $149.5B on "
                "record $365.3B imports.",
        "why": "Markets closed their best week in a year as shoppers tested "
               "Black Friday.",
    },
    {
        "n": 3, "region": "Global", "tag": "REPORTED / CONFIRMED",
        "src": "Reuters / BBC",
        "head": "CYBER FRIDAY",
        "deck": "Four hacks in one day: USAF, SAP, FIFA, UK benefits",
        "body": "Hackers breached Cloud One, the US Air Force\u2019s main cloud "
                "(Reuters, three sources). SAP confirmed an incident; FIFA "
                "confirmed a breach, 12 GB claimed; UK benefits services "
                "went offline.",
        "why": "In 24 hours hackers hit the US military, SAP, FIFA and the "
               "UK state.",
    },
]

CARDS = [
    {
        "n": 4, "scene": "power", "tag": "CONFIRMED", "src": "AP / BBC",
        "head": "Zelenskyy: Russia readies new strike on power grid",
        "body": "155 drones overnight, 110 downed; strikes at 27 sites.",
    },
    {
        "n": 5, "scene": "eu", "tag": "CONFIRMED", "src": "Xinhua / AP",
        "head": "EU summit ends with no budget; 24 back \u20ac45B Ukraine loan",
        "body": "\u20ac25B military + \u20ac20B budget for 2027; decision 17\u201318 Dec.",
    },
    {
        "n": 6, "scene": "court", "tag": "CONFIRMED", "src": "Reuters / BBC",
        "head": "Kenya cult leader guilty of 123 manslaughter counts",
        "body": "Mackenzie ordered followers to fast to death; 29 convicted.",
    },
    {
        "n": 7, "scene": "parliament", "tag": "CONFIRMED", "src": "Reuters / AP",
        "head": "NZ coalition one seat short; centrist party holds key",
        "body": "Luxon takes 65 of 130 seats; Opportunity (7) decides govt.",
    },
    {
        "n": 8, "scene": "leaf", "tag": "CONFIRMED", "src": "Reuters / AP",
        "head": "Canada top court upholds Quebec symbols ban",
        "body": "Public servants barred from hijab, kippa, cross on duty.",
    },
    {
        "n": 9, "scene": "bank", "tag": "CONFIRMED", "src": "Reuters",
        "head": "Lula names banker Trabuco finance minister",
        "body": "Bradesco chairman, 75, starts Jan 2027; stocks rose ~6%.",
    },
    {
        "n": 10, "scene": "rubble", "tag": "CONFIRMED", "src": "AP / AFP",
        "head": "Karachi building collapse: toll rises to 8",
        "body": "~10 still feared trapped; 14 injured; officials sacked.",
    },
    {
        "n": 11, "scene": "ballot", "tag": "CONFIRMED", "src": "Reuters / BBC",
        "head": "Spain heads to snap vote Sunday; S\u00e1nchez defies polls",
        "body": "Vox tipped as kingmaker; ~39M voters registered.",
    },
    {
        "n": 12, "scene": "storm", "tag": "CONFIRMED", "src": "AP / Reuters",
        "head": "Thanksgiving storm: 500,000+ still without power",
        "body": "601 flights cancelled, 2,286 delayed; parade moved to Sat.",
    },
    {
        "n": 13, "scene": "gavel", "tag": "CONFIRMED", "src": "BBC / Reuters",
        "head": "ICC Duterte trial opens Monday; Sara Duterte won\u2019t quit",
        "body": "Drug-war crimes case in The Hague; impeachment looms.",
    },
    {
        "n": 14, "scene": "moto", "tag": "CONFIRMED", "src": "Reuters / MotoGP",
        "head": "M\u00e1rquez retires after 8th MotoGP title",
        "body": "Valencia GP is his last race; equals Agostini.",
    },
    {
        "n": 15, "scene": "stadium", "tag": "CONFIRMED", "src": "AP / UEFA",
        "head": "Europa League violence: 5 in hospital, 11 arrested",
        "body": "Marseille fans storm Levski end; Villa 2-0, away fans banned.",
    },
]

# (number, text, badge, source) — badge: C confirmed, R reported, CL claim.
BRIEFS = [
    (16, "Pakistan & Turki back Saudi against Houthi attacks", "C", "AP"),
    (17, "Lebanon PM: proposal to keep UN peacekeepers in place", "C", "AP"),
    (18, "IRGC claims tanker hit a mine in Hormuz", "CL", "AP"),
    (19, "UN: hunger risk rising, hunger hotspots growing", "C", "Reuters"),
    (20, "Iraq negotiates higher OPEC oil quota", "C", "Reuters"),
    (21, "Oil: Brent $95.44, WTI $83.08 ahead of OPEC+", "C", "Reuters"),
    (22, "Ukrainian children returned Friday, mediated by Melania Trump", "C", "AP"),
    (23, "Serbia students propose chemistry professor for president", "C", "AP"),
    (24, "Spain raises contributory pensions 3.5% in 2027", "C", "Pollar"),
    (25, "Dutch PM discusses MATCH Act chip controls with Trump at G20", "C", "Reuters"),
    (26, "Costa Rica bars UN rapporteur Francesca Albanese", "C", "Reuters"),
    (27, "Venezuela repeals law barring opposition from public office", "C", "BBC"),
    (28, "Peru\u2019s Fujimori hosts Bolivia\u2019s Paz, first joint cabinet in 5 years", "C", "Reuters"),
    (29, "Mexico condemns DEA tip hotline as foreign interference", "C", "AP"),
    (30, "Bangladesh loses $254M garment orders amid wage unrest", "C", "Reuters"),
    (31, "India busts cyberfraud ring, rescues 164 foreigners", "C", "BBC"),
    (32, "VW India $1.2B tax dispute could spread across auto industry", "C", "Reuters"),
    (33, "Five killed in fuel tanker crash near Cairo", "C", "AP"),
    (34, "Uganda pulls troops from town in DR Congo amid diplomatic row", "C", "BBC"),
    (35, "Ex-Kenya governor Obado jailed 25 years for murder", "C", "BBC"),
    (36, "New satellite data: African cities sinking fast", "C", "BBC"),
    (37, "Myanmar refuses part of ICJ Rohingya genocide ruling", "C", "AJP"),
    (38, "Nusantara capital move shadowed by reversals", "C", "PiQ"),
    (39, "Japan Tobacco shares jump on Altria cooperation hopes", "C", "Reuters"),
    (40, "Malinin breaks Chen\u2019s short-program world record (114.81)", "C", "Reuters"),
    (41, "Forest beat Chelsea 3-2; Fernandes extends Man Utd deal", "C", "BBC"),
    (42, "Arsenal coach Slegers leaves 18 months after Champions League title", "C", "BBC"),
    (43, "LA schools block Google AI features, may drop products", "C", "AP"),
    (44, "Strobe Talbott, ex-US deputy secretary of state, dies at 80", "C", "AP"),
    (45, "Dan Carney, Pizza Hut co-founder, dies", "C", "AP"),
    (46, "NY Senate leader Stewart-Cousins dies at 76", "C", "AP"),
    (47, "GTA 6 tops music charts after record launch", "C", "BBC"),
    (48, "Catherine\u2019s cancer documentary airs: \u201cstrip away the stiff upper lip\u201d", "C", "BBC"),
    (49, "Erin Patterson files final appeal to High Court", "C", "BBC"),
    (50, "Trump: would welcome Putin at G20 in Florida next month", "C", "AJP"),
]

NUMBERS = [
    ("155", "Russian drones at Ukraine overnight"),
    ("123", "Mackenzie manslaughter counts"),
    ("+5.5%", "Dow weekly gain, best since 2022"),
    ("$149.5B", "US goods deficit; record imports"),
    ("8", "Dead in Karachi building collapse"),
    ("500,000+", "Still without power after storm"),
]

TIMELINE = [
    ("~02:00", "EU summit ends, no budget deal; 24 back \u20ac45B loan"),
    ("~05:00", "Russia launches 155 drones; NATO jets scrambled"),
    ("13:33", "Karachi collapse toll rises to 8"),
    ("14:30", "US markets open, short Black Friday session"),
    ("17:57", "US disables Pacific Archer, Gulf of Oman"),
    ("18:00", "Markets close; Dow +5.5% week; Zelenskyy on BBC"),
    ("20:42", "UK benefits services offline after cyber incident"),
]

REGION_STRIP = ("N. AMERICA 8 \u00b7 LATIN AMERICA 5 \u00b7 EUROPE 12 \u00b7 "
                "MIDDLE EAST 5 \u00b7 N. AFRICA 1 \u00b7 SUB-SAHARAN AFRICA 4 \u00b7 "
                "SOUTH ASIA 4 \u00b7 EAST & SE ASIA 4 \u00b7 OCEANIA 2 \u00b7 GLOBAL 5")
FIELD_STRIP = ("21 FIELDS \u2014 War 3 \u00b7 Markets 1 \u00b7 Economy 3 \u00b7 "
               "Energy 2 \u00b7 Cyber 1 \u00b7 Security 1 \u00b7 Diplomacy 7 \u00b7 "
               "Justice 6 \u00b7 Politics 6 \u00b7 Elections 1 \u00b7 Disaster 2 \u00b7 "
               "Weather 1 \u00b7 Sport 5 \u00b7 Culture 2 \u00b7 Tech 1 \u00b7 "
               "Crime 1 \u00b7 Business 2 \u00b7 Science 1 \u00b7 Health 1 \u00b7 "
               "Trade 1 \u00b7 Obituary 2")

# Map pins: (number, lon, lat, display-x nudge, display-y nudge, place)
PINS = [
    (1, 58, 24, 0, 0, "Gulf of Oman"),
    (2, -74, 40.7, -8, 5, "New York"),
    (3, 0, 51.5, -6, -4, "London"),
    (4, 30.5, 50.4, 4, -2, "Kyiv"),
    (5, 4.35, 50.85, 2, 8, "Brussels"),
    (6, 39.7, -4.05, 0, 0, "Mombasa"),
    (7, 174.8, -41.3, -10, -6, "Wellington"),
    (8, -75.7, 45.4, 4, -8, "Ottawa"),
    (9, -47.9, -15.8, 0, 0, "Bras\u00edlia"),
    (10, 67, 24.9, 0, 0, "Karachi"),
    (11, -3.7, 40.4, -12, 4, "Madrid"),
    (12, -90, 42, 0, 0, "US Midwest"),
    (13, 4.3, 52.1, 8, -8, "The Hague"),
    (14, -0.38, 39.5, 0, 16, "Valencia"),
    (15, 5.4, 43.3, 16, 12, "Marseille"),
]

# Rough continent outlines in (lon, lat); equirectangular, good enough for
# a newspaper locator map.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 73), (-65, 62), (-55, 52), (-60, 47), (-70, 42), (-75, 35),
     (-80, 26), (-84, 30), (-90, 21), (-97, 16), (-94, 17), (-105, 20),
     (-110, 23), (-117, 32), (-125, 40), (-124, 48), (-135, 58),
     (-155, 58), (-165, 60), (-168, 66)],
    # South America
    [(-80, 9), (-75, 11), (-62, 10), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-40, -20), (-48, -28), (-58, -38), (-65, -45),
     (-68, -52), (-70, -55), (-73, -50), (-73, -37), (-70, -20),
     (-77, -12), (-80, -5), (-80, 9)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (0, 51), (3, 53), (8, 57),
     (10, 59), (5, 60), (5, 62), (12, 65), (18, 69), (25, 71), (30, 70),
     (40, 68), (45, 66), (40, 60), (35, 55), (30, 50), (28, 45), (23, 40),
     (26, 38), (22, 37), (19, 42), (12, 44), (8, 44), (3, 43), (-2, 37),
     (-6, 36), (-10, 36)],
    # Africa
    [(-6, 35), (0, 36), (10, 37), (11, 34), (20, 32), (30, 31), (32, 31),
     (35, 28), (37, 22), (39, 18), (43, 12), (48, 11), (51, 10), (44, 0),
     (40, -10), (35, -18), (32, -26), (28, -33), (20, -35), (16, -28),
     (12, -18), (9, -1), (9, 4), (-8, 5), (-13, 8), (-17, 15), (-17, 21),
     (-15, 27), (-10, 31), (-6, 35)],
    # Asia (incl. Middle East)
    [(40, 36), (43, 38), (48, 38), (50, 40), (55, 42), (60, 44), (65, 45),
     (70, 45), (75, 45), (80, 50), (85, 55), (90, 60), (95, 65), (100, 68),
     (110, 70), (120, 72), (130, 72), (140, 72), (150, 70), (160, 70),
     (170, 66), (178, 65), (170, 60), (162, 55), (158, 50), (150, 45),
     (142, 40), (140, 35), (135, 33), (130, 30), (127, 35), (122, 38),
     (120, 32), (118, 25), (112, 22), (108, 18), (105, 10), (103, 7),
     (100, 8), (98, 12), (95, 16), (92, 21), (90, 22), (88, 22), (85, 20),
     (80, 15), (77, 8), (75, 12), (72, 20), (68, 22), (65, 25), (60, 25),
     (57, 26), (54, 27), (50, 29), (48, 30), (45, 32), (42, 35), (40, 36)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (120, -34), (124, -33),
     (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
     (145, -38), (150, -37), (153, -32), (153, -27), (150, -23),
     (146, -19), (142, -11), (140, -17), (136, -15), (132, -12),
     (130, -13), (126, -14), (122, -17), (118, -20), (113, -22)],
    # New Zealand
    [(167, -45), (170, -43), (173, -41), (175, -38), (177, -38),
     (175, -40), (172, -43), (167, -45)],
    # Japan
    [(130, 31), (133, 34), (137, 35), (140, 38), (141, 41), (143, 43),
     (141, 45), (140, 42), (138, 37), (135, 34), (132, 33), (130, 31)],
    # UK
    [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (0, 53), (1, 51), (-3, 50),
     (-5, 50)],
    # Indonesia (schematic)
    [(95, 5), (105, 6), (115, -2), (125, -1), (135, -3), (140, -8),
     (130, -8), (120, -10), (110, -7), (100, -2), (95, 5)],
]

# ------------------------------------------------------------- scenes -----
# Each lead scene is drawn with flat PIL shapes, >= 5 elements.

def scene_lead1(d, x, y, w, h):
    """Gulf of Oman: tanker, jet strike, mine badge. h = 100."""
    d.rectangle([x, y, x + w, y + h], fill=(198, 214, 224))
    d.rectangle([x, y, x + w, y + 44], fill=(226, 232, 235))
    # sun + clouds
    d.ellipse([x + w - 52, y + 8, x + w - 22, y + 38], fill=(240, 200, 90))
    for cx in (x + 18, x + 60):
        d.ellipse([cx, y + 14, cx + 42, y + 26], fill=(255, 255, 255))
    # sea + waves
    sea_y = y + 44
    d.rectangle([x, sea_y, x + w, y + h], fill=(74, 112, 142))
    for wy in (sea_y + 34, sea_y + 48):
        for wx in range(x + 8, x + w - 20, 34):
            d.arc([wx, wy, wx + 26, wy + 10], 180, 360, fill=(255, 255, 255))
    # tanker: hull + containers + bridge
    hx, hy = x + 26, sea_y + 10
    d.polygon([(hx, hy), (hx + 210, hy), (hx + 196, hy + 22),
               (hx + 10, hy + 22)], fill=(38, 42, 48))
    d.text((hx + 60, hy + 7), "PACIFIC ARCHER", font=F(SANS_B, 9),
           fill=(255, 255, 255))
    cols = [(163, 29, 21), (39, 75, 115), (31, 110, 60), (200, 150, 40)]
    for i, c in enumerate(cols):
        d.rectangle([hx + 14 + i * 30, hy - 20, hx + 40 + i * 30, hy - 2],
                    fill=c, outline=INK)
    d.rectangle([hx + 140, hy - 20, hx + 166, hy - 2], fill=(200, 150, 40),
                outline=INK)
    d.rectangle([hx + 178, hy - 32, hx + 204, hy - 2], fill=(240, 240, 235),
                outline=INK)
    for wy in range(hy - 28, hy - 4, 7):
        d.line([(hx + 182, wy), (hx + 200, wy)], fill=BLUE, width=2)
    # jet + strike lines + burst at stern
    jx, jy = x + w - 108, y + 46
    d.polygon([(jx, jy), (jx + 34, jy + 6), (jx, jy + 12)], fill=(40, 40, 44))
    d.polygon([(jx + 8, jy - 6), (jx + 16, jy + 6), (jx + 8, jy + 12)],
              fill=(70, 70, 76))
    for k in range(3):
        d.line([(jx + 6 + k * 8, jy + 14), (hx + 22 + k * 10, hy - 2)],
               fill=(255, 120, 40), width=2)
    bx, by = hx + 18, hy - 4
    for ang in range(0, 360, 45):
        dx = math.cos(math.radians(ang)) * 12
        dy = math.sin(math.radians(ang)) * 12
        d.line([(bx, by), (bx + dx, by + dy)], fill=(255, 140, 30), width=3)
    d.ellipse([bx - 5, by - 5, bx + 5, by + 5], fill=(255, 200, 60))
    # badges
    d.ellipse([x + 8, y + 76, x + 30, y + 98], fill=RED)
    d.text((x + 11, y + 81), "6TH", font=F(SANS_B, 9), fill=(255, 255, 255))
    d.rectangle([x + 36, y + 78, x + 142, y + 96], fill=INK)
    d.text((x + 41, y + 82), "158 SHIPS DIVERTED", font=F(SANS_B, 9),
           fill=(255, 255, 255))
    d.text((x + w - 118, y + 82), "GULF OF OMAN", font=F(SANS_B, 9),
           fill=(255, 255, 255))


def scene_lead2(d, x, y, w, h):
    """Dow rally: rising chart, chip, shopping bag, deficit tag. h = 100."""
    d.rectangle([x, y, x + w, y + h], fill=(250, 247, 238))
    # axes (lowered so the DEFICIT tag clears the bar labels)
    ax, ay = x + 34, y + 76
    d.line([(ax, y + 12), (ax, ay)], fill=INK, width=2)
    d.line([(ax, ay), (x + w - 12, ay)], fill=INK, width=2)
    # bars
    bars = [("DOW", 30, GREEN, "+5.5%"), ("S&P", 33, BLUE, "+5.6%"),
            ("NDQ", 40, RED, "+6.7%")]
    for i, (lbl, bh, col, pct) in enumerate(bars):
        bx = ax + 20 + i * 50
        d.rectangle([bx, ay - bh, bx + 32, ay], fill=col)
        d.text((bx + 1, ay - bh - 12), pct, font=F(SANS_B, 9), fill=col)
        d.text((bx + 2, ay + 4), lbl, font=F(SANS_B, 9), fill=INK)
    # rising line across
    pts = [(ax + 4, ay - 10), (ax + 56, ay - 20), (ax + 104, ay - 15),
           (ax + 150, ay - 28), (ax + 196, ay - 36)]
    d.line(pts, fill=GREEN, width=3)
    for px, py in pts:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=GREEN)
    d.polygon([(ax + 196, ay - 36), (ax + 182, ay - 32), (ax + 192, ay - 24)],
              fill=GREEN)
    # chip
    cx, cy = x + w - 76, y + 8
    d.rectangle([cx, cy, cx + 50, cy + 36], fill=(38, 42, 48))
    for k in range(4):
        d.line([(cx + 8 + k * 12, cy - 4), (cx + 8 + k * 12, cy)],
               fill=(38, 42, 48), width=2)
        d.line([(cx + 8 + k * 12, cy + 36), (cx + 8 + k * 12, cy + 40)],
               fill=(38, 42, 48), width=2)
    d.text((cx + 9, cy + 10), "CHIP", font=F(SANS_B, 11), fill=(255, 255, 255))
    d.text((cx + 1, cy + 38), "SanDisk +16%", font=F(SANS_B, 9), fill=INK)
    # shopping bag (Black Friday) — below the SanDisk label, clear of it
    bx, by = x + w - 80, y + 64
    d.rectangle([bx, by, bx + 36, by + 26], fill=RED)
    d.arc([bx + 9, by - 7, bx + 27, by + 9], 180, 360, fill=RED, width=3)
    d.text((bx + 10, by + 7), "BF", font=F(SANS_B, 12), fill=(255, 255, 255))
    # deficit tag + online sales note
    d.rectangle([x + 8, y + 8, x + 148, y + 30], fill=INK)
    d.text((x + 13, y + 12), "DEFICIT $149.5B", font=F(SANS_B, 10),
           fill=(255, 255, 255))
    d.text((x + 8, y + 90), "$12.9B online on Black Friday",
           font=F(SANS, 9), fill=INK)


def scene_lead3(d, x, y, w, h):
    """Cyber Friday: dark screen, code, lock, four targets."""
    d.rectangle([x, y, x + w, y + h], fill=(24, 28, 38))
    # code lines (3 lines only — the 4th would collide with the USAF icon)
    for i, txt in enumerate(("> breach cloud-one", "0101 1100 1010",
                             "> token stolen")):
        d.text((x + 10, y + 10 + i * 14), txt, font=F(SANS, 9),
               fill=(90, 200, 120))
    # padlock centre
    lx, ly = x + w // 2 - 22, y + 34
    d.arc([lx + 8, ly - 12, lx + 36, ly + 14], 180, 360, fill=(255, 200, 60),
          width=4)
    d.rectangle([lx, ly, lx + 44, ly + 34], fill=(255, 200, 60))
    d.ellipse([lx + 18, ly + 10, lx + 26, ly + 18], fill=(24, 28, 38))
    d.rectangle([lx + 20, ly + 16, lx + 24, ly + 26], fill=(24, 28, 38))
    # four targets: plane/cloud, gear, ball, building
    tx, ty = x + 14, y + h - 46
    d.ellipse([tx, ty, tx + 34, ty + 18], fill=(120, 160, 200))
    d.ellipse([tx + 8, ty - 6, tx + 30, ty + 10], fill=(150, 185, 215))
    d.text((tx + 2, ty + 22), "USAF", font=F(SANS_B, 8), fill=(255, 255, 255))
    gx = tx + 62
    d.ellipse([gx, ty, gx + 26, ty + 26], fill=(140, 140, 150))
    d.ellipse([gx + 8, ty + 8, gx + 18, ty + 18], fill=(24, 28, 38))
    d.text((gx + 2, ty + 28), "SAP", font=F(SANS_B, 8), fill=(255, 255, 255))
    bx = tx + 122
    d.ellipse([bx, ty + 2, bx + 26, ty + 28], fill=(255, 255, 255))
    d.line([(bx + 4, ty + 15), (bx + 22, ty + 15)], fill=INK, width=1)
    d.text((bx - 2, ty + 30), "FIFA", font=F(SANS_B, 8), fill=(255, 255, 255))
    dx = tx + 182
    d.rectangle([dx, ty + 2, dx + 26, ty + 28], fill=(180, 180, 190))
    for wy in range(ty + 8, ty + 26, 6):
        d.line([(dx + 4, wy), (dx + 22, wy)], fill=(24, 28, 38), width=1)
    d.text((dx - 4, ty + 30), "UK DWP", font=F(SANS_B, 8), fill=(255, 255, 255))
    # warning triangle + 12 GB tag
    wx, wy = x + w - 66, y + 10
    d.polygon([(wx + 14, wy), (wx + 28, wy + 24), (wx, wy + 24)], fill=RED)
    d.text((wx + 11, wy + 8), "!", font=F(SANS_B, 12), fill=(255, 255, 255))
    d.rectangle([x + w - 128, y + 38, x + w - 8, y + 56], fill=RED)
    d.text((x + w - 122, y + 41), "4 TARGETS, 1 DAY", font=F(SANS_B, 9),
           fill=(255, 255, 255))


# --------------------------------------------------------- card scenes ----
# Mini scenes, each a tinted panel with 3+ drawn elements + tiny label.

def _panel(d, x, y, w, h, fill):
    d.rectangle([x, y, x + w, y + h], fill=fill)
    d.rectangle([x, y, x + w, y + h], outline=GREY)


def card_scene(d, kind, x, y, w, h):
    """Mini scenes, h = 26. Every branch stays inside the panel."""
    if kind == "power":
        _panel(d, x, y, w, h, (222, 228, 240))
        d.line([(x + 10, y + 5), (x + 10, y + h - 3)], fill=INK, width=2)
        d.line([(x + w - 12, y + 5), (x + w - 12, y + h - 3)], fill=INK,
               width=2)
        d.line([(x + 6, y + 7), (x + w - 6, y + 7)], fill=INK, width=2)
        d.polygon([(x + w // 2 + 5, y + 3), (x + w // 2 - 7, y + h // 2 + 1),
                   (x + w // 2 + 1, y + h // 2 + 1),
                   (x + w // 2 - 5, y + h - 3),
                   (x + w // 2 + 8, y + h // 2 - 1),
                   (x + w // 2, y + h // 2 - 1)], fill=(240, 200, 40))
        d.text((x + 4, y + h - 11), "155 DRONES", font=F(SANS_B, 8), fill=RED)
    elif kind == "eu":
        _panel(d, x, y, w, h, (218, 226, 240))
        cx, cy = x + 24, y + h // 2
        d.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], fill=BLUE)
        for k in range(12):
            a = math.radians(k * 30)
            sx, sy = cx + 8 * math.cos(a), cy + 8 * math.sin(a)
            d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(255, 220, 60))
        d.text((x + 44, y + 2), "\u20ac45B", font=F(SERIF_B, 13), fill=BLUE)
        d.text((x + 44, y + 16), "24 STATES", font=F(SANS_B, 8), fill=INK)
    elif kind == "court":
        _panel(d, x, y, w, h, (236, 228, 210))
        for cx in (x + 14, x + 34, x + 54):
            d.rectangle([cx, y + 8, cx + 8, y + h - 6], fill=(120, 100, 70))
        d.polygon([(x + 6, y + 5), (x + w // 2, y + 1), (x + w - 6, y + 5)],
                  fill=(120, 100, 70))
        d.text((x + 74, y + 1), "123", font=F(SERIF_B, 15), fill=RED)
        d.text((x + 74, y + 17), "GUILTY", font=F(SANS_B, 8), fill=INK)
    elif kind == "parliament":
        _panel(d, x, y, w, h, (228, 236, 222))
        d.rectangle([x + 10, y + 10, x + 52, y + h - 6], fill=(90, 110, 90))
        d.polygon([(x + 6, y + 10), (x + 31, y + 1), (x + 56, y + 10)],
                  fill=(70, 90, 70))
        d.rectangle([x + 66, y + 14, x + 92, y + h - 6], fill=INK)
        d.rectangle([x + 70, y + 7, x + 88, y + 14], fill=RED)
        d.text((x + 100, y + 1), "65/130", font=F(SERIF_B, 12), fill=INK)
        d.text((x + 100, y + 15), "1 SHORT", font=F(SANS_B, 8), fill=RED)
    elif kind == "leaf":
        _panel(d, x, y, w, h, (238, 226, 226))
        d.ellipse([x + 12, y + 5, x + 40, y + h - 5], fill=(200, 40, 40))
        d.text((x + 20, y + 6), "*", font=F(SANS_B, 12), fill=(255, 255, 255))
        d.text((x + 48, y + 1), "BAN", font=F(SERIF_B, 14), fill=RED)
        d.text((x + 48, y + 16), "UPHELD", font=F(SANS_B, 8), fill=INK)
    elif kind == "bank":
        _panel(d, x, y, w, h, (226, 232, 222))
        d.rectangle([x + 10, y + 10, x + 50, y + h - 4], fill=(90, 100, 110))
        for cx in (x + 16, x + 26, x + 36):
            d.rectangle([cx, y + 14, cx + 6, y + h - 8], fill=(255, 255, 255))
        d.polygon([(x + 6, y + 10), (x + 30, y + 2), (x + 54, y + 10)],
                  fill=(70, 80, 90))
        d.line([(x + 62, y + h - 6), (x + 84, y + 10), (x + 96, y + 4)],
               fill=GREEN, width=3)
        d.polygon([(x + 96, y + 4), (x + 86, y + 2), (x + 92, y + 14)],
                  fill=GREEN)
        d.text((x + 100, y + 12), "+6%", font=F(SANS_B, 9), fill=GREEN)
    elif kind == "rubble":
        _panel(d, x, y, w, h, (232, 226, 214))
        for bx, by, bw in ((x + 8, y + 14, 26), (x + 38, y + 17, 22),
                           (x + 64, y + 12, 24)):
            d.rectangle([bx, by, bx + bw, y + h - 6], fill=(150, 140, 120))
        d.line([(x + 100, y + 4), (x + 100, y + h - 6)], fill=INK, width=2)
        d.line([(x + 100, y + 4), (x + 132, y + 10)], fill=INK, width=2)
        d.line([(x + 132, y + 10), (x + 132, y + 13)], fill=RED, width=2)
        d.text((x + 106, y + 14), "8 DEAD", font=F(SANS_B, 9), fill=RED)
    elif kind == "ballot":
        _panel(d, x, y, w, h, (232, 226, 238))
        d.rectangle([x + 12, y + 10, x + 48, y + h - 6], fill=(200, 190, 160))
        d.rectangle([x + 20, y + 4, x + 40, y + 10], fill=INK)
        d.text((x + 56, y + 1), "SUN 29", font=F(SERIF_B, 12), fill=RED)
        d.text((x + 56, y + 15), "39M VOTERS", font=F(SANS_B, 8), fill=INK)
        d.line([(x + 96, y + 6), (x + 104, y + 14), (x + 116, y + 2)],
               fill=GREEN, width=3)
    elif kind == "storm":
        _panel(d, x, y, w, h, (214, 222, 232))
        d.ellipse([x + 10, y + 4, x + 44, y + 18], fill=(90, 100, 120))
        d.ellipse([x + 26, y + 0, x + 58, y + 14], fill=(110, 120, 140))
        d.polygon([(x + 34, y + 14), (x + 26, y + 22), (x + 34, y + 22),
                   (x + 28, y + h - 4), (x + 44, y + 20), (x + 38, y + 20)],
                  fill=(240, 200, 40))
        d.line([(x + 84, y + 5), (x + 84, y + h - 5)], fill=INK, width=2)
        d.line([(x + 84, y + 5), (x + 106, y + 12)], fill=INK, width=2)
        d.text((x + 110, y + h - 13), "500K+", font=F(SANS_B, 9), fill=RED)
    elif kind == "gavel":
        _panel(d, x, y, w, h, (236, 228, 210))
        d.rectangle([x + 10, y + h - 11, x + 60, y + h - 5],
                    fill=(120, 100, 70))
        d.line([(x + 24, y + 5), (x + 52, y + 20)], fill=(120, 90, 50),
               width=4)
        d.rectangle([x + 48, y + 16, x + 64, y + 24], fill=(120, 90, 50))
        d.text((x + 74, y + 1), "MON", font=F(SERIF_B, 13), fill=INK)
        d.text((x + 74, y + 16), "THE HAGUE", font=F(SANS_B, 8), fill=INK)
    elif kind == "moto":
        _panel(d, x, y, w, h, (232, 228, 224))
        d.ellipse([x + 12, y + 12, x + 24, y + 24], fill=INK)
        d.ellipse([x + 46, y + 12, x + 58, y + 24], fill=INK)
        d.line([(x + 18, y + 18), (x + 35, y + 8), (x + 52, y + 18)],
               fill=RED, width=3)
        d.line([(x + 35, y + 8), (x + 50, y + 5)], fill=RED, width=3)
        for i in range(4):
            d.rectangle([x + 84 + (i % 2) * 8, y + 5 + (i // 2) * 8,
                         x + 92 + (i % 2) * 8, y + 13 + (i // 2) * 8],
                        fill=INK)
        d.text((x + 104, y + 1), "8th", font=F(SERIF_B, 13), fill=RED)
        d.text((x + 104, y + 15), "TITLE", font=F(SANS_B, 8), fill=INK)
    elif kind == "stadium":
        _panel(d, x, y, w, h, (226, 232, 228))
        d.rectangle([x + 8, y + 4, x + w - 8, y + 14], fill=(90, 110, 90))
        d.rectangle([x + 8, y + 16, x + w - 8, y + h - 4], fill=(60, 130, 60))
        for sx in (x + 20, x + 48, x + 76):
            d.ellipse([sx, y + 6, sx + 6, y + 12], fill=(255, 255, 255))
        d.polygon([(x + 110, y + 3), (x + 116, y + 14), (x + 104, y + 14)],
                  fill=(255, 140, 30))
        d.text((x + 122, y + 1), "5 HURT", font=F(SANS_B, 8), fill=RED)
        d.text((x + 122, y + 13), "11 HELD", font=F(SANS_B, 8), fill=INK)

# ------------------------------------------------------------- layout -----

REGION_COLORS = {
    "N. America": (163, 29, 21), "Latin America": (200, 110, 20),
    "Europe": (39, 75, 115), "Middle East": (120, 40, 40),
    "N. Africa": (31, 110, 60), "Sub-Saharan Africa": (110, 60, 140),
    "South Asia": (0, 130, 130), "East & SE Asia": (200, 60, 120),
    "Oceania": (180, 140, 0), "Global": (90, 90, 90),
}
PIN_REGIONS = {1: "Middle East", 2: "N. America", 3: "Global", 4: "Europe",
               5: "Europe", 6: "Sub-Saharan Africa", 7: "Oceania",
               8: "N. America", 9: "Latin America", 10: "South Asia",
               11: "Europe", 12: "N. America", 13: "Europe", 14: "Europe",
               15: "Europe"}


def project(lon, lat, box):
    x0, y0, w, h = box
    return (x0 + (lon + 170) / 350.0 * w, y0 + (75 - lat) / 120.0 * h)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = 4

    # ---- header: kicker, count line, masthead, subhead
    center(d, y, "THE WORLD IN ONE DAY", F(SANS_B, 12), fill=RED)
    y += 14
    center(d, y, "50 STORIES \u00b7 10 REGIONS \u00b7 21 FIELDS \u00b7 ALL FIRST "
                 "REPORTED ON FRIDAY 27 NOVEMBER 2026", F(SANS_B, 12))
    y += 14
    center(d, y, "Friday 27 November 2026", F(SERIF_B, 40))
    y += 42
    center(d, y, "Gulf widens \u00b7 Dow\u2019s best week since 2022 \u00b7 "
                 "Cyber Friday", F(SERIF_B, 15), fill=RED)
    y += 18
    rule(d, y)
    y += 4

    # ---- region + field strips
    fnt = fit_font(d, REGION_STRIP, SANS_B, 11, W - 28)
    center(d, y, REGION_STRIP, fnt)
    y += 13
    fnt = fit_font(d, FIELD_STRIP, SANS_B, 10, W - 28)
    center(d, y, FIELD_STRIP, fnt)
    y += 12
    rule(d, y, width=1)
    y += 4

    # ---- IN NUMBERS
    d.text((14, y), "IN NUMBERS", font=F(SANS_B, 10), fill=RED)
    y += 12
    bw = (W - 28 - 5 * 6) // 6
    for i, (num, lbl) in enumerate(NUMBERS):
        bx = 14 + i * (bw + 6)
        d.rectangle([bx, y, bx + bw, y + 36], fill=(255, 255, 255),
                    outline=GREY)
        fnt = fit_font(d, num, SERIF_B, 19, bw - 8)
        d.text((bx + 4, y + 2), num, font=fnt, fill=RED)
        draw_wrapped(d, bx + 4, y + 21, lbl, F(SANS, 8), bw - 8,
                     fill=INK, leading=9, max_lines=2)
    y += 36
    rule(d, y, width=1)
    y += 4

    # ---- timeline UTC
    d.text((14, y), "THE DAY IN UTC", font=F(SANS_B, 10), fill=RED)
    y += 13
    tw = (W - 28) // 7
    for i, (t, txt) in enumerate(TIMELINE):
        tx = 14 + i * tw
        d.text((tx, y), t, font=F(SANS_B, 10), fill=RED)
        draw_wrapped(d, tx, y + 12, txt, F(SANS, 8), tw - 8, leading=10,
                     max_lines=3)
        if i:
            d.line([(tx - 4, y), (tx - 4, y + 30)], fill=GREY, width=1)
    y += 34
    rule(d, y)
    y += 5

    # ---- 3 leads
    lw = (W - 28 - 2 * 10) // 3
    lead_top = y
    for i, lead in enumerate(LEADS):
        lx = 14 + i * (lw + 10)
        scene = (scene_lead1, scene_lead2, scene_lead3)[i]
        scene(d, lx, y, lw, 100)
        ty = y + 104
        d.text((lx, ty), f"{lead['n']}.  {lead['head']}",
               font=F(SERIF_B, 17), fill=INK)
        ty += 20
        draw_wrapped(d, lx, ty, lead["deck"], F(SERIF, 11), lw, fill=GREY,
                     leading=12, max_lines=1)
        ty += 12
        ty = draw_wrapped(d, lx, ty, lead["body"], F(SANS, 11), lw,
                          leading=12, max_lines=4)
        ty += 2
        d.text((lx, ty), "WHY IT MATTERS \u2014 ", font=F(SANS_B, 10),
               fill=RED)
        wlen = d.textlength("WHY IT MATTERS \u2014 ", font=F(SANS_B, 10))
        draw_wrapped(d, lx + wlen, ty, lead["why"], F(SANS, 10), lw - wlen,
                     leading=12, max_lines=2)
        ty += 24
        d.text((lx, ty), f"{lead['tag']} \u00b7 {lead['src']}",
               font=F(SANS, 8), fill=GREY)
    y = lead_top + 224
    rule(d, y, width=1)
    y += 4

    # ---- 12 cards, 6 x 2
    cw = (W - 28 - 5 * 8) // 6
    for row in range(2):
        for col in range(6):
            c = CARDS[row * 6 + col]
            cx = 14 + col * (cw + 8)
            cy = y + row * 82
            card_scene(d, c["scene"], cx, cy, cw, 26)
            ty = cy + 29
            ty = draw_wrapped(d, cx, ty, f"{c['n']}. {c['head']}",
                              F(SERIF_B, 10), cw, leading=11, max_lines=2)
            ty = draw_wrapped(d, cx, ty, c["body"], F(SANS, 9), cw,
                              leading=10, max_lines=2)
            d.text((cx, ty + 1), f"{c['tag']} \u00b7 {c['src']}",
                   font=F(SANS, 8), fill=GREY)
    y += 164
    rule(d, y, width=1)
    y += 4

    # ---- briefs 16-50, two columns
    d.text((14, y), "ALSO ON FRIDAY 27 NOVEMBER", font=F(SANS_B, 10),
           fill=RED)
    y += 12
    col_w = (W - 28 - 12) // 2
    for col in range(2):
        items = BRIEFS[:18] if col == 0 else BRIEFS[18:]
        bx = 14 + col * (col_w + 12)
        by = y
        for n, txt, badge, src in items:
            fnt_n = F(SANS_B, 10)
            d.text((bx, by), f"{n}.", font=fnt_n, fill=RED)
            nw = d.textlength(f"{n}. ", font=fnt_n)
            line = f"{txt}  [{badge}] {src}"
            fnt = fit_font(d, line, SANS, 10, col_w - nw)
            d.text((bx + nw, by), line, font=fnt, fill=INK)
            by += 11
    y += 18 * 11
    rule(d, y, width=1)
    y += 4

    # ---- map + pin list
    d.text((14, y), "WHERE IT HAPPENED", font=F(SANS_B, 10), fill=RED)
    y += 12
    map_box = (14, y, 676, 92)
    d.rectangle([map_box[0], map_box[1], map_box[0] + map_box[2],
                 map_box[1] + map_box[3]], fill=SEA, outline=GREY)
    for poly in CONTINENTS:
        pts = [project(lon, lat, map_box) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_LINE)
    for n, lon, lat, dx, dy, place in PINS:
        px, py = project(lon, lat, map_box)
        px += dx
        py += dy
        col = REGION_COLORS[PIN_REGIONS[n]]
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=col,
                  outline=(255, 255, 255))
        fnt = F(SANS_B, 8)
        tw2 = d.textlength(str(n), font=fnt)
        d.text((px - tw2 / 2, py - 6), str(n), font=fnt,
               fill=(255, 255, 255))
    # pin list, right panel
    px0 = 14 + 676 + 10
    pw = W - 14 - px0
    d.text((px0, y), "1\u201315 BY PLACE", font=F(SANS_B, 9), fill=RED)
    for i, (n, lon, lat, dx, dy, place) in enumerate(PINS):
        col = i // 8
        row = i % 8
        ex = px0 + col * (pw // 2)
        ey = y + 12 + row * 10
        d.ellipse([ex, ey + 1, ex + 8, ey + 9],
                  fill=REGION_COLORS[PIN_REGIONS[n]])
        d.text((ex + 11, ey), f"{n} {place}", font=F(SANS, 9), fill=INK)
    y += 92
    rule(d, y, width=1)
    y += 4

    # ---- DATE CHECK (red box)
    box_top = y
    d.rectangle([14, y, W - 14, y + 58], fill=DATE_BG, outline=RED, width=2)
    d.text((22, y + 4), "DATE CHECK \u2014 EVERY STORY ABOVE HAPPENED OR WAS "
                        "FIRST REPORTED ON FRIDAY 27 NOVEMBER 2026",
           font=F(SANS_B, 10), fill=RED)
    left = ("LEFT OUT, NOT 27 NOVEMBER:  \u00d7 Macy\u2019s parade postponed "
            "(Wed 25)  \u00d7 Drone kills 2 Italian technicians in Kuwait "
            "(Thu 26)  \u00d7 Houthi strike on Jazan Aramco refinery, 1 dead "
            "(Thu 26)  \u00d7 Gukesh\u2013Sindarov Game 3 drawn in 60 moves "
            "(Thu 26)  \u00d7 18 years since Mumbai 26/11, 166 dead (Thu 26)  "
            "\u00d7 UK net migration 77,000, lowest since 1997 (Thu 26)")
    ty = draw_wrapped(d, 22, y + 17, left, F(SANS, 9), W - 44, leading=11,
                      max_lines=2)
    notyet = ("NOT YET:  Taiwan local elections (Sat 28)  \u00b7  Macy\u2019s "
              "parade rescheduled (Sat 28, 08:30 ET)  \u00b7  Gukesh\u2013Sindarov "
              "Game 4 (Sat 28)  \u00b7  Victoria state election (Sat 28)  "
              "\u00b7  Spain election (Sun 29)  \u00b7  ICC Duterte trial opens "
              "(Mon 30)")
    draw_wrapped(d, 22, ty + 2, notyet, F(SANS, 9), W - 44, leading=11,
                 max_lines=2)
    y = box_top + 60

    # ---- footer
    center(d, y, "Sources: Reuters, AP, AFP, BBC, Xinhua, ONS, UEFA, "
                 "MotoGP, CNBC. Every story happened or was first reported "
                 "on Friday 27 November 2026. Every drawing original.",
           F(SANS, 8), fill=GREY)
    y += 10
    return img, y


def main():
    assert len(LEADS) == 3 and len(CARDS) == 12 and len(BRIEFS) == 35, \
        "story counts must be 3 + 12 + 35"
    assert len(LEADS) + len(CARDS) + len(BRIEFS) == 50
    img, end_y = build()
    assert end_y <= 1022, f"layout overflow: end_y={end_y}"
    img.save("entry.png")
    print(f"rendered entry.png, content ends at y={end_y}")


if __name__ == "__main__":
    main()
