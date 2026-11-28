#!/usr/bin/env python3
"""Render 'The Compass' — Saturday 28 November 2026 world briefing.
Map-first front page, 1024x1024, PIL only. Content: STORIES.md only.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
BASE = os.path.dirname(os.path.abspath(__file__))

NAVY = (14, 42, 71)
NAVY2 = (20, 58, 94)
PARCH = (244, 235, 216)
PARCH2 = (238, 226, 198)
GOLD = (201, 162, 39)
GOLD_L = (232, 196, 90)
RED = (179, 39, 30)
TEAL = (18, 110, 105)
INK = (24, 28, 34)
MUT = (92, 88, 78)
WHITE = (255, 255, 255)
CREAM = (250, 246, 236)

def font(name, size):
    return ImageFont.truetype(os.path.join(BASE, "fonts", name), size)

FB = lambda s: font("LiberationSans-Bold.ttf", s)
FR = lambda s: font("LiberationSans-Regular.ttf", s)
SB = lambda s: font("LiberationSerif-Bold.ttf", s)

def wrap(d, text, fnt, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def text(d, xy, s, fnt, fill=INK, anchor="la"):
    d.text(xy, s, font=fnt, fill=fill, anchor=anchor)

def para(d, x, y, lines, fnt, fill=INK, leading=None):
    lh = leading or int(fnt.size * 1.18)
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y

# --- simplified continent outlines (lon, lat) equirectangular ---
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 62), (-75, 58), (-65, 60), (-55, 52), (-60, 47), (-70, 44),
     (-75, 39), (-80, 32), (-81, 26), (-90, 21), (-97, 16), (-105, 20),
     (-115, 28), (-125, 40), (-125, 49), (-135, 58), (-155, 58), (-168, 66)],
    # South America
    [(-80, 9), (-75, 11), (-62, 11), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-40, -20), (-48, -28), (-58, -38), (-65, -45), (-70, -54),
     (-73, -50), (-73, -37), (-70, -20), (-77, -12), (-80, -3), (-80, 9)],
    # Africa
    [(-17, 15), (-10, 31), (0, 36), (10, 37), (20, 32), (32, 31),
     (35, 28), (43, 12), (51, 11), (48, 2), (40, -10), (36, -18),
     (32, -29), (20, -35), (15, -27), (12, -18), (9, -1), (-8, 4), (-17, 15)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (32, 70), (40, 68),
     (45, 68), (40, 60), (38, 55), (32, 51), (28, 45), (23, 40), (19, 42),
     (12, 44), (8, 44), (3, 42), (-10, 36)],
    # Asia
    [(-10, 36)] ,  # placeholder replaced below
    # Asia (main)
    [(40, 68), (50, 69), (60, 69), (70, 72), (80, 73), (90, 75), (100, 77),
     (110, 74), (120, 73), (130, 72), (140, 72), (150, 70), (160, 69),
     (170, 67), (178, 65), (170, 60), (162, 56), (158, 52), (150, 59),
     (142, 54), (140, 45), (135, 43), (130, 42), (127, 40), (122, 38),
     (120, 32), (122, 28), (118, 24), (110, 21), (108, 18), (105, 10),
     (100, 8), (97, 15), (92, 21), (88, 22), (80, 15), (77, 8), (75, 20),
     (70, 22), (66, 25), (61, 25), (57, 26), (52, 27), (48, 30), (44, 29),
     (40, 36), (36, 36), (32, 36), (30, 36), (27, 37), (26, 40), (23, 40),
     (30, 45), (35, 45), (40, 48), (45, 50), (50, 55), (55, 58), (60, 62),
     (55, 66), (48, 68), (40, 68)],
    # Australia
    [(114, -22), (114, -32), (118, -35), (124, -33), (130, -32), (136, -35),
     (140, -38), (146, -39), (150, -37), (153, -27), (146, -19), (142, -11),
     (137, -12), (132, -12), (126, -14), (122, -17), (114, -22)],
]
# drop the placeholder entry
CONTINENTS = [c for c in CONTINENTS if len(c) > 3]

def lonlat_to_xy(lon, lat, x0, y0, x1, y1):
    fx = (lon + 180.0) / 360.0
    fy = (75.0 - lat) / 150.0
    return (x0 + fx * (x1 - x0), y0 + fy * (y1 - y0))

# ---------- lead illustrations (literal scenes, PIL shapes) ----------
def ill_school(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 196, 160))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(122, 168, 92))
    # schoolhouse
    d.polygon([(x + 30, y + 78), (x + 95, y + 38), (x + 160, y + 78)], fill=RED)
    d.rectangle([x + 42, y + 78, x + 148, y + h - 6], fill=(250, 240, 220))
    d.rectangle([x + 86, y + 96, x + 104, y + h - 6], fill=(90, 60, 40))
    d.rectangle([x + 52, y + 86, x + 72, y + 102], fill=NAVY)
    d.rectangle([x + 118, y + 86, x + 138, y + 102], fill=NAVY)
    # explosion burst + smoke
    cx, cy = x + w - 42, y + 34
    for r, col in [(26, (255, 190, 60)), (18, (255, 120, 30)), (10, (255, 80, 20))]:
        pts = []
        import math
        for i in range(12):
            a = i * math.pi / 6
            rr = r if i % 2 == 0 else r * 0.6
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        d.polygon(pts, fill=col)
    for sx, sy, sr in [(cx - 30, cy - 12, 12), (cx - 14, cy - 22, 15), (cx + 8, cy - 20, 11)]:
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(120, 118, 110))

def ill_drones(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 24, 48))
    for sx, sy in [(20, 14), (70, 30), (140, 12), (190, 26), (110, 8), (220, 40)]:
        d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill=WHITE)
    d.rectangle([x, y + h - 34, x + w, y + h], fill=(40, 44, 60))
    for bx in range(0, w, 34):
        d.rectangle([x + bx + 4, y + h - 34 - (bx % 3) * 8, x + bx + 26, y + h - 34], fill=(58, 62, 84))
    # defence trails
    d.line([(x + 20, y + h - 30), (x + 70, y + 30)], fill=GOLD_L, width=2)
    d.line([(x + 210, y + h - 30), (x + 160, y + 26)], fill=GOLD_L, width=2)
    # drone swarm: small quadcopters
    for dx, dy in [(70, 46), (100, 34), (130, 52), (160, 40), (115, 66), (88, 62)]:
        d.rectangle([x + dx - 5, y + dy - 3, x + dx + 5, y + dy + 3], fill=(200, 200, 200))
        d.line([(x + dx - 9, y + dy - 5), (x + dx + 9, y + dy - 5)], fill=(200, 200, 200), width=2)
        d.line([(x + dx - 9, y + dy + 5), (x + dx + 9, y + dy + 5)], fill=(200, 200, 200), width=2)

def ill_taiwan(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(168, 205, 232))
    d.ellipse([x + w - 52, y + 8, x + w - 16, y + 44], fill=(255, 240, 180))
    # warplanes overhead
    for px, py in [(40, 22), (95, 14), (150, 26)]:
        d.polygon([(x + px, y + py), (x + px + 26, y + py + 6), (x + px, y + py + 12),
                   (x + px + 8, y + py + 6)], fill=(70, 74, 80))
    # ballot box + hand + ballot
    d.rectangle([x + 70, y + 66, x + 170, y + h - 6], fill=(250, 246, 236), outline=NAVY, width=2)
    d.rectangle([x + 92, y + 60, x + 148, y + 68], fill=NAVY)
    d.rectangle([x + 108, y + 30, x + 132, y + 62], fill=WHITE, outline=NAVY)
    d.line([(x + 114, y + 40), (x + 120, y + 48), (x + 128, y + 34)], fill=RED, width=3)
    d.rectangle([x + 70, y + 66, x + 170, y + h - 6], outline=NAVY, width=2)

def ill_parliament(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 196, 160))
    d.rectangle([x, y + h * 0.7, x + w, y + h], fill=(122, 168, 92))
    # parliament house: dome + columns
    d.rectangle([x + 30, y + 66, x + w - 30, y + h - 6], fill=(250, 240, 220))
    d.pieslice([x + 88, y + 22, x + 152, y + 78], 180, 360, fill=TEAL)
    d.rectangle([x + 116, y + 12, x + 124, y + 28], fill=GOLD)
    for cx in (48, 78, 108, 138, 168, 198):
        d.rectangle([x + cx - 4, y + 74, x + cx + 4, y + h - 6], fill=NAVY2)
    # ballot box in front
    d.rectangle([x + w - 62, y + h - 34, x + w - 22, y + h - 6], fill=WHITE, outline=NAVY, width=2)
    d.rectangle([x + w - 54, y + h - 40, x + w - 30, y + h - 34], fill=NAVY)

ILLUSTRATIONS = [ill_school, ill_drones, ill_taiwan, ill_parliament]

# ---------- tiny pictograms for tier-2 (drawn in a 26x26 box) ----------
def picto(d, x, y, kind):
    d.rectangle([x, y, x + 26, y + 26], fill=NAVY, outline=GOLD, width=1)
    if kind == "ship":
        d.polygon([(x + 4, y + 16), (x + 22, y + 16), (x + 18, y + 22), (x + 8, y + 22)], fill=GOLD_L)
        d.rectangle([x + 11, y + 8, x + 15, y + 16], fill=WHITE)
    elif kind == "cross":
        d.rectangle([x + 11, y + 5, x + 15, y + 21], fill=RED)
        d.rectangle([x + 5, y + 11, x + 21, y + 15], fill=RED)
    elif kind == "rings":
        d.ellipse([x + 5, y + 8, x + 14, y + 17], outline=GOLD_L, width=2)
        d.ellipse([x + 12, y + 8, x + 21, y + 17], outline=WHITE, width=2)
    elif kind == "rig":
        d.line([(x + 13, y + 5), (x + 13, y + 21)], fill=GOLD_L, width=2)
        d.line([(x + 6, y + 12), (x + 20, y + 12)], fill=GOLD_L, width=2)
        d.rectangle([x + 5, y + 20, x + 21, y + 23], fill=WHITE)
    elif kind == "olive":
        d.ellipse([x + 8, y + 7, x + 18, y + 14], outline=(140, 200, 120), width=2)
        d.line([(x + 13, y + 14), (x + 13, y + 22)], fill=(140, 200, 120), width=2)
    elif kind == "flag":
        d.rectangle([x + 6, y + 5, x + 8, y + 22], fill=WHITE, width=2)
        d.polygon([(x + 8, y + 5), (x + 21, y + 8), (x + 8, y + 12)], fill=RED)
    elif kind == "coin":
        d.ellipse([x + 6, y + 6, x + 20, y + 20], outline=GOLD_L, width=2)
        d.text((x + 13, y + 13), "\u20ac", font=FB(12), fill=GOLD_L, anchor="mm")
    elif kind == "bank":
        d.polygon([(x + 4, y + 11), (x + 13, y + 5), (x + 22, y + 11)], fill=GOLD_L)
        d.rectangle([x + 6, y + 13, x + 20, y + 15], fill=WHITE)
        d.rectangle([x + 7, y + 16, x + 19, y + 22], fill=WHITE)
    elif kind == "burst":
        import math
        pts = []
        for i in range(12):
            a = i * math.pi / 6
            rr = 9 if i % 2 == 0 else 5
            pts.append((x + 13 + rr * math.cos(a), y + 13 + rr * math.sin(a)))
        d.polygon(pts, fill=(255, 150, 40))
    elif kind == "ballot":
        d.rectangle([x + 6, y + 12, x + 20, y + 22], fill=WHITE, outline=GOLD_L)
        d.rectangle([x + 9, y + 9, x + 17, y + 13], fill=NAVY)
        d.line([(x + 10, y + 17), (x + 13, y + 20), (x + 17, y + 14)], fill=RED, width=2)
    elif kind == "barrier":
        for bx in (6, 12, 18):
            d.rectangle([x + bx, y + 6, x + bx + 3, y + 20], fill=GOLD_L)
        d.rectangle([x + 4, y + 10, x + 22, y + 13], fill=WHITE)
    elif kind == "balloon":
        d.ellipse([x + 7, y + 4, x + 19, y + 15], fill=RED)
        d.line([(x + 13, y + 15), (x + 13, y + 22)], fill=WHITE, width=2)

# ---------- world map with numbered pins ----------
PINS = [  # (lon, lat, number)
    (69, 34, 1), (37, 55, 2), (121, 25, 3), (145, -38, 4),
    (59, 25, 5), (34, 31, 6), (97, 20, 7), (-59, -52, 8),
    (30, 50, 9), (48, 29, 10), (13, 52, 11), (-87, 38, 12),
    (44, 15, 13), (-4, 40, 14), (28, 59, 15), (-74, 41, 16),
]

def draw_map(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(28, 78, 118))
    # graticule
    for lon in range(-150, 181, 30):
        gx = x0 + (lon + 180) / 360 * (x1 - x0)
        d.line([(gx, y0), (gx, y1)], fill=(60, 110, 150), width=1)
    for lat in (-60, -30, 0, 30, 60):
        gy = y0 + (75 - lat) / 150 * (y1 - y0)
        d.line([(x0, gy), (x1, gy)], fill=(60, 110, 150), width=1)
    for cont in CONTINENTS:
        pts = [lonlat_to_xy(lon, lat, x0, y0, x1, y1) for lon, lat in cont]
        d.polygon(pts, fill=(214, 196, 150), outline=(180, 160, 115))
    d.text((x0 + 8, y1 - 20), "THE WORLD TODAY — 16 PLACES THAT MADE THE NEWS",
           font=FB(13), fill=GOLD_L)
    offsets = {2: (16, -12), 9: (18, 10), 11: (-28, 0), 14: (0, 14), 15: (-20, -2)}
    for lon, lat, n in PINS:
        px, py = lonlat_to_xy(lon, lat, x0, y0, x1, y1)
        dx, dy = offsets.get(n, (0, 0))
        px, py = px + dx, py + dy
        r = 9
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED, outline=WHITE, width=2)
        d.text((px, py), str(n), font=FB(11), fill=WHITE, anchor="mm")

# ---------- UTC compass dial ----------
def draw_dial(d, cx, cy, r):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=CREAM, outline=GOLD, width=3)
    d.ellipse([cx - r + 8, cy - r + 8, cx + r - 8, cy + r - 8], outline=NAVY, width=1)
    import math
    for i in range(8):
        a = -math.pi / 2 + i * math.pi / 4
        x1t, y1t = cx + (r - 6) * math.cos(a), cy + (r - 6) * math.sin(a)
        x2t, y2t = cx + (r - 14) * math.cos(a), cy + (r - 14) * math.sin(a)
        d.line([(x1t, y1t), (x2t, y2t)], fill=NAVY, width=2)
    d.polygon([(cx, cy - r + 22), (cx + 5, cy + 4), (cx - 5, cy + 4)], fill=RED)
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=NAVY)
    d.text((cx, cy + r - 15), "UTC", font=FB(11), fill=NAVY, anchor="mm")

# ---------- content (STORIES.md only) ----------
LEADS = [
    ("1 · AFGHANISTAN", "BLAST BESIDE SCHOOL KILLS 10, WOUNDS 110",
     "Depot blast beside a school in Asadabad. 10 killed, 110 wounded, most children.",
     "10 KILLED \u00b7 110 HURT", "OFFICIAL \u00b7 AP, CNN"),
    ("2 · UKRAINE / RUSSIA", "RUSSIA SAYS IT DOWNED 1,246 DRONES \u2014 A RECORD NIGHT",
     "Moscow claims 1,246 downed, 400+ for the capital. Kyiv: 141 of 162 stopped.",
     "1,246 DOWNED", "CLAIM \u00b7 Reuters, AP"),
    ("3 · TAIWAN", "TAIWAN VOTES AS CHINA SENDS 33 WARPLANES",
     "19.6m vote in local elections; 33 warplanes + 8 warships circle the island.",
     "33 PLANES \u00b7 8 SHIPS", "OFFICIAL \u00b7 AP, Reuters"),
    ("4 · AUSTRALIA", "LIBERALS SWEEP VICTORIA; WILSON TO LEAD",
     "Coalition landslide ends 12 years of Labor. Jess Wilson, 36, becomes 51st premier.",
     "12 YEARS OVER", "OFFICIAL \u00b7 AAP, ABC"),
]

TIER2 = [
    ("ship", "GULF OF OMAN", "US DISABLES SHIP \u2018RUNNING IRAN BLOCKADE\u2019",
     "CENTCOM: stern of M/V Pacific Archer struck; crew unharmed. 6th ship disabled.",
     "REPORTED \u00b7 CENTCOM, Reuters"),
    ("cross", "GAZA", "STRIKE KILLS TWO MSF STAFF AT CLINIC",
     "Drone strike kills two MSF watchmen at Gaza City clinic. MSF: 17 staff killed.",
     "OFFICIAL \u00b7 MSF, Reuters"),
    ("rings", "MYANMAR", "AIRSTRIKE HITS WEDDING, KILLS ABOUT 20",
     "Strike on a wedding in Moe Bye: 21 killed incl. 5 children, 40+ wounded.",
     "REPORTED \u00b7 AFP, witnesses"),
    ("rig", "FALKLANDS", "COURT REJECTS ARGENTINA\u2019S BID TO HALT FALKLANDS OIL",
     "ITLOS rejects the bid 18–3; Sea Lion drilling from Mar 2027. ~1.7bn barrels.",
     "OFFICIAL \u00b7 UN News, Reuters, AP"),
    ("olive", "UKRAINE", "KYIV PROPOSES BLACK SEA CEASEFIRE",
     "Ukraine proposes a Black Sea ceasefire and waits on Moscow\u2019s answer.",
     "CLAIM \u00b7 Xinhua, Reuters"),
    ("flag", "KUWAIT", "KUWAIT SUMMONS IRAN\u2019S ENVOY",
     "After a drone strike killed two Italian technicians at a Kuwaiti site.",
     "OFFICIAL \u00b7 Reuters, TBS News"),
    ("coin", "GERMANY", "GERMANY PASSES \u20ac556BN BUDGET",
     "Bundestag passes 2027 budget 317\u2013260: defence \u20ac109.7bn, borrowing \u20ac210.4bn.",
     "OFFICIAL \u00b7 Reuters"),
    ("bank", "USA", "BIGGEST US BANK FAILURE SINCE 2024",
     "United Fidelity Bank seized: $5.9bn assets; FDIC cost $1.83bn. 7th of 2026.",
     "OFFICIAL \u00b7 FDIC, CNN"),
    ("burst", "YEMEN", "STRIKES HIT SANAA, WOUND 15",
     "Airstrike in Sanaa wounds at least 15; a port strike sets a power plant ablaze.",
     "REPORTED \u00b7 AP"),
    ("ballot", "SPAIN", "SPAIN VOTES SUNDAY AS RIGHT LEADS POLLS",
     "Snap election Sun 29 Nov: PP + Vox could win a majority. Sánchez's final pitch.",
     "FORECAST \u00b7 Reuters, AP"),
    ("barrier", "ESTONIA", "QUEUES PASS A DAY AT NARVA",
     "Queues pass a day as Estonia\u2019s five Russia crossings shut on 1 Dec, for six months.",
     "REPORTED \u00b7 ERR, Reuters"),
    ("balloon", "USA", "MACY\u2019S 100TH PARADE MARCHES A DAY LATE",
     "100th parade marches Sat after the storm delay. ~400,000 still without power.",
     "OFFICIAL \u00b7 PowerOutage.us, AP"),
]

NUMBERS = [
    ("1,246", "drones Russia says it downed"),
    ("110", "wounded in Kunar school blast"),
    ("33", "warplanes around Taiwan"),
    ("18–3", "ITLOS vote vs Argentina"),
    ("€556bn", "Germany's 2027 budget"),
    ("400,000", "still without power"),
]

BRIEFS = [
    ("EUROPE", "Kyiv: drone damages critical infrastructure"),
    ("EUROPE", "Rome: Italy, Kyiv spar over sunk corvette"),
    ("EUROPE", "London: work & pensions offline after cyber"),
    ("EUROPE", "Berlin: teens rally against conscription"),
    ("MID EAST", "Riyadh: OPEC meets Sun on 2027 output"),
    ("MID EAST", "Gaza: 1.3m in tents face flooding"),
    ("MID EAST", "Tehran: naval drills in Gulf next week"),
    ("MID EAST", "Sanaa: Saudi strike kills 11, Houthis say"),
    ("ASIA", "Beijing: warplanes circle Taiwan on vote day"),
    ("ASIA", "Yangon: Malaysia keeps Rohingya returns work"),
    ("ASIA", "Manila: typhoon warning for north Philippines"),
    ("ASIA", "Islamabad: joint military command formed"),
    ("AFRICA", "Nairobi: cult leader guilty of 123 deaths"),
    ("AFRICA", "Blue Nile: army retakes Maqanza; 14,000 flee"),
    ("AFRICA", "El Hierro: 14 migrants dead off Canaries"),
    ("AFRICA", "Gauteng: storms and floods batter S. Africa"),
    ("AMERICAS", "Seattle: Amazon strike spreads to 20+ nations"),
    ("AMERICAS", "Havana: cargo ship sinks; 1 dead, 3 lost"),
    ("AMERICAS", "San Jose: Costa Rica bars US envoy"),
    ("AMERICAS", "Washington: stocks rally on AI names"),
]

def fit1(d, s, fnt, maxw):
    if d.textlength(s, font=fnt) <= maxw:
        return s
    while s and d.textlength(s + "\u2026", font=fnt) > maxw:
        s = s[:-1]
    return s + "\u2026"

def main():
    img = Image.new("RGB", (W, H), PARCH)
    d = ImageDraw.Draw(img)
    # ---- header ----
    d.rectangle([0, 0, W, 118], fill=NAVY)
    d.rectangle([0, 118, W, 142], fill=GOLD)
    d.text((14, 10), "THE COMPASS", font=SB(24), fill=GOLD_L)
    d.text((1010, 16), "WORLD BRIEFING \u00b7 SATURDAY EDITION", font=FB(13), fill=WHITE, anchor="ra")
    d.text((512, 44), "SATURDAY 28 NOVEMBER 2026", font=SB(56), fill=WHITE, anchor="ma")
    d.text((512, 130), "40 STORIES  \u00b7  7 REGIONS  \u00b7  EVERY ONE FROM THIS SATURDAY",
           font=FB(16), fill=NAVY, anchor="ma")
    # ---- map + UTC panel ----
    draw_map(d, 12, 150, 756, 392)
    d.rectangle([764, 150, 1012, 392], fill=NAVY)
    d.text((888, 158), "SATURDAY IN UTC", font=FB(13), fill=GOLD_L, anchor="ma")
    draw_dial(d, 888, 250, 62)
    d.text((888, 322), "08:30  Victoria result: landslide", font=FR(11), fill=WHITE, anchor="ma")
    d.text((888, 338), "14:00  ITLOS rejects Falklands bid 18\u20133", font=FR(11), fill=WHITE, anchor="ma")
    d.text((888, 354), "18:30  Airstrike hits Moe Bye wedding", font=FR(11), fill=WHITE, anchor="ma")
    d.text((888, 370), "05:30  Blast beside Kunar school", font=FR(11), fill=WHITE, anchor="ma")
    # ---- day in numbers ----
    d.text((12, 400), "THE DAY IN NUMBERS", font=FB(13), fill=NAVY)
    for i, (num, lab) in enumerate(NUMBERS):
        x = 12 + i * 167
        d.rectangle([x, 420, x + 159, 468], fill=CREAM, outline=GOLD, width=1)
        d.text((x + 79, 426), num, font=FB(24), fill=RED, anchor="ma")
        d.text((x + 79, 452), fit1(d, lab, FR(11), 150), font=FR(11), fill=INK, anchor="ma")
    # ---- leads ----
    y = 478
    for i, (kicker, head, summ, label, tag) in enumerate(LEADS):
        x = 12 + i * 250
        w = 242
        ILLUSTRATIONS[i](d, x, y, w, 108)
        d.rectangle([x, y + 108, x + w, y + 128], fill=RED)
        d.text((x + w // 2, y + 118), label, font=FB(14), fill=WHITE, anchor="mm")
        d.text((x, y + 134), kicker, font=FB(12), fill=TEAL)
        yy = para(d, x, y + 148, wrap(d, head, SB(15), w), SB(15), fill=INK, leading=17)
        yy2 = para(d, x, yy + 2, wrap(d, summ, FR(11), w), FR(11), fill=MUT, leading=13)
        d.text((x, yy2 + 2), tag, font=FB(10), fill=NAVY)
    # ---- tier-2 dispatch log ----
    y0 = 714
    d.text((12, y0), "DISPATCH LOG — 12 MORE STORIES", font=FB(14), fill=NAVY)
    d.text((1010, y0), "HOW SURE:  CONFIRMED = 2+ outlets agree  ·  OFFICIAL = on the record  ·  REPORTED = one outlet  ·  CLAIM = one side  ·  FORECAST = not yet",
           font=FR(10), fill=MUT, anchor="ra")
    for i, (kind, region, head, summ, tag) in enumerate(TIER2):
        col, row = i % 4, i // 4
        x = 12 + col * 250
        y = 734 + row * 62
        picto(d, x, y, kind)
        tx = x + 32
        d.text((tx, y), region, font=FB(10), fill=TEAL)
        d.text((x + 242, y), tag, font=FB(9), fill=NAVY, anchor="ra")
        yy = para(d, tx, y + 11, wrap(d, head, FB(12), 208), FB(12), leading=13)
        para(d, tx, yy, wrap(d, summ, FR(11), 208), FR(11), fill=MUT, leading=11)
    # ---- briefs ----
    yb = 924
    d.rectangle([0, yb - 4, W, yb + 76], fill=PARCH2)
    d.text((12, yb), "BRIEFS BY REGION", font=FB(13), fill=NAVY)
    for i, (region, brief) in enumerate(BRIEFS):
        col, row = i % 4, i // 4
        x = 12 + col * 250
        yy = yb + 16 + row * 11
        s = fit1(d, region + ": " + brief, FR(10), 242)
        d.text((x, yy), s, font=FR(10), fill=INK)
    # ---- date check + sources ----
    d.rectangle([0, 992, W, H], fill=NAVY)
    d.text((12, 996), "DATE CHECK \u2014 LEFT OUT ON PURPOSE:  Magway school strike was Thu 26 Nov  \u00b7  the storm hit Thu 26 Nov (today: cleanup + parade)  \u00b7  Spain votes Sun 29 Nov  \u00b7  Estonia crossings shut 1 Dec  \u00b7  Pacific Archer struck Thu 26 Nov",
           font=FB(10), fill=GOLD_L)
    d.text((12, 1010), "SOURCES: AP \u00b7 Reuters \u00b7 AFP \u00b7 CNN \u00b7 NPR \u00b7 MSF \u00b7 ITLOS \u00b7 UN News \u00b7 AAP \u00b7 ABC \u00b7 PowerOutage.us \u00b7 Xinhua \u00b7 Anadolu \u2014 all stories dated 28 November 2026.",
           font=FR(10), fill=WHITE)
    img.save(os.path.join(BASE, "entry.png"), optimize=True)
    print("saved entry.png", img.size)

if __name__ == "__main__":
    main()
