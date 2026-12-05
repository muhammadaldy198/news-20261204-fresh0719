#!/usr/bin/env python3
"""One-page broadsheet: Friday 4 December 2026. Renders entry.png (1024x1024).
Stories that happened / were first reported on 4 Dec fill the page; anything
whose event predates 4 Dec is quarantined in the DATE CHECK strip with its
real date, so the page never claims an older event happened on the 4th."""
import os, textwrap
# Layout grid: masthead, lead, payroll band, two story rows, briefs, date-check strip.
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (247, 243, 234); INK = (24, 24, 28); RED = (168, 30, 32)
NAVY = (24, 42, 74); TEAL = (16, 96, 92); AMBER = (176, 106, 12)
GREY = (92, 90, 84); RULE = (60, 58, 52); SKY = (196, 216, 228)
SAND = (232, 220, 196); DARK = (30, 32, 40)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"

def F(path, size): return ImageFont.truetype(path, size)

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

def wrap(text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= width: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def text(x, y, s, font, fill=INK, width=None, lh=None, align="left", max_lines=99):
    lh = lh or int(font.size * 1.14)
    lines = wrap(s, font, width) if width else [s]
    if len(lines) > max_lines:
        print("OVERFLOW", s[:50], len(lines), ">", max_lines)
        lines = lines[:max_lines]
    for i, ln in enumerate(lines):
        xx = x
        if align == "center": xx = x + (width - d.textlength(ln, font=font)) / 2
        if align == "right": xx = x + width - d.textlength(ln, font=font)
        d.text((xx, y + i * lh), ln, font=font, fill=fill)
    return y + len(lines) * lh

def rule(x, y, w, fill=RULE, h=2): d.rectangle([x, y, x + w, y + h], fill=fill)
def vrule(x, y, h): d.rectangle([x, y, x + 1, y + h], fill=(190, 184, 168))

def kicker(x, y, s, color=RED):
    text(x, y, s, F(SANS_B, 11), color)
    return y + 15

def caption(x, y, w, s):
    text(x, y, s, F(SANS, 9.5), GREY, w, lh=11, max_lines=1)

# ---------- scenes (flat geometric, duotone) ----------
def scene_chart(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=DARK)
    for i in range(1, 4):
        gy = y + h * i // 4
        d.line([x + 8, gy, x + w - 8, gy], fill=(70, 76, 92), width=1)
    pts = [(0.03, .22), (.18, .30), (.32, .26), (.46, .42), (.58, .38),
           (.70, .58), (.82, .66), (.97, .84)]
    xy = [(x + w * a, y + h * b) for a, b in pts]
    d.line(xy, fill=(240, 120, 90), width=5, joint="curve")
    for px, py in xy: d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(247, 243, 234))
    d.line([x + 8, y + h * .62, x + w - 8, y + h * .62], fill=(240, 200, 90), width=2)
    text(x + 56, y + h * .62 - 20, "$50,000 LINE", F(SANS_B, 12), (240, 200, 90))
    text(x + w - 128, y + 10, "BTC  Fri 4 Dec", F(SANS_B, 13), (247, 243, 234))
    d.ellipse([x + 14, y + 12, x + 46, y + 44], outline=(240, 170, 60), width=3)
    text(x + 22, y + 17, "B", F(SERIF_B, 20), (240, 170, 60))

def scene_mountains(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    d.ellipse([x + w - 52, y + 10, x + w - 22, y + 40], fill=(240, 190, 80))
    d.polygon([(x, y + h), (x + w * .34, y + h * .30), (x + w * .58, y + h)], fill=(70, 104, 92))
    d.polygon([(x + w * .38, y + h), (x + w * .70, y + h * .42), (x + w, y + h)], fill=(44, 76, 70))
    d.polygon([(x + w * .27, y + h * .44), (x + w * .34, y + h * .30), (x + w * .41, y + h * .44)], fill=(247, 243, 234))
    for i in range(5):
        hx = x + 16 + i * (w - 40) // 5
        d.rectangle([hx, y + h - 18, hx + 16, y + h - 6], fill=(120, 74, 48))
        d.polygon([(hx - 2, y + h - 18), (hx + 8, y + h - 27), (hx + 18, y + h - 18)], fill=(84, 48, 32))

def scene_bars(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 232, 218))
    base = y + h - 16
    d.line([x + 10, base, x + w - 10, base], fill=INK, width=2)
    vals = [("Oct +144k", .78, TEAL), ("exp. +86k", .48, (150, 150, 140)), ("Nov -6k", .10, RED)]
    bw = (w - 40) // 3
    for i, (lab, v, c) in enumerate(vals):
        bx = x + 16 + i * bw
        bh = int((h - 34) * v)
        if v > .15: d.rectangle([bx, base - bh, bx + bw - 14, base], fill=c)
        else: d.rectangle([bx, base, bx + bw - 14, base + 8], fill=c)
        text(bx - 4, y + 4, lab, F(SANS_B, 10), INK)

def scene_chip(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=NAVY)
    cx, cy, s = x + w // 2, y + h // 2, min(w, h) // 3
    for i in range(-2, 3):
        d.line([cx + i * 14, cy - s - 16, cx + i * 14, cy - s], fill=(150, 190, 220), width=3)
        d.line([cx + i * 14, cy + s, cx + i * 14, cy + s + 16], fill=(150, 190, 220), width=3)
        d.line([cx - s - 16, cy + i * 14, cx - s, cy + i * 14], fill=(150, 190, 220), width=3)
        d.line([cx + s, cy + i * 14, cx + s + 16, cy + i * 14], fill=(150, 190, 220), width=3)
    d.rounded_rectangle([cx - s, cy - s, cx + s, cy + s], 8, fill=(32, 66, 110), outline=(200, 224, 240), width=3)
    text(cx - 26, cy - 13, "AI", F(SERIF_B, 26), (247, 243, 234))
    d.line([x + 14, y + 14, x + w * .4, y + h - 16], fill=(240, 120, 90), width=4)
    d.polygon([(x + w * .4, y + h - 16), (x + w * .4 - 16, y + h - 18), (x + w * .4 - 4, y + h - 30)], fill=(240, 120, 90))

def scene_train(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(222, 228, 234))
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(96, 104, 96))
    ty = y + h - 62
    d.rounded_rectangle([x + 18, ty, x + w - 18, ty + 34], 8, fill=(52, 74, 96))
    d.rectangle([x + 18, ty + 24, x + w - 18, ty + 30], fill=RED)
    for i in range(6):
        wx = x + 30 + i * (w - 70) // 6
        d.rectangle([wx, ty + 8, wx + 22, ty + 20], fill=(240, 220, 160))
    for i in range(4):
        wx = x + 44 + i * (w - 90) // 3
        d.ellipse([wx - 8, ty + 30, wx + 8, ty + 46], fill=INK)
    d.line([x + 8, ty + 48, x + w - 8, ty + 48], fill=INK, width=3)
    d.polygon([(x + w - 60, y + 8), (x + w - 60, y + 34), (x + w - 22, y + 21)], fill=RED)

def scene_scales(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SAND)
    cx = x + w // 2
    d.line([cx, y + 14, cx, y + h - 18], fill=INK, width=4)
    d.line([x + 26, y + 26, x + w - 26, y + 26], fill=INK, width=4)
    d.ellipse([cx - 7, y + 8, cx + 7, y + 22], fill=AMBER)
    for sx, drop in [(x + 26, 16), (x + w - 26, 26)]:
        d.line([sx, y + 26, sx - 20, y + 26 + drop], fill=INK, width=2)
        d.line([sx, y + 26, sx + 20, y + 26 + drop], fill=INK, width=2)
        d.chord([sx - 24, y + 12 + drop, sx + 24, y + 30 + drop], 0, 180, fill=AMBER)
    d.rectangle([cx - 30, y + h - 18, cx + 30, y + h - 10], fill=INK)

def scene_court(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 222, 210))
    d.polygon([(x + 16, y + 16), (x + w // 2, y + 2), (x + w - 16, y + 16)], fill=NAVY)
    for i in range(4):
        cx = x + 22 + i * (w - 44) // 3
        d.rectangle([cx - 6, y + 20, cx + 6, y + h - 10], fill=(247, 243, 234), outline=GREY)
    d.rectangle([x + 10, y + h - 9, x + w - 10, y + h - 3], fill=NAVY)

def scene_plane(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    for cx, cy in [(x + 40, y + 22), (x + w - 60, y + 16)]:
        d.ellipse([cx - 26, cy - 10, cx + 26, cy + 12], fill=(247, 243, 234))
    px, py = x + w * .30, y + h * .42
    d.polygon([(px, py), (px + 74, py - 8), (px + 88, py), (px + 74, py + 8), (px, py + 6)], fill=(247, 243, 234), outline=NAVY)
    d.polygon([(px + 34, py), (px + 52, py - 22), (px + 62, py)], fill=NAVY)
    d.polygon([(px + 4, py), (px - 12, py - 16), (px + 12, py - 2)], fill=RED)
    for i in range(7):
        lx = px + 6 + i * 15; ly = py + 11 + (i % 3) * 5
        d.rectangle([lx, ly, lx + 8, ly + 11], fill=(247, 243, 234), outline=GREY)
    d.rectangle([x, y + h - 16, x + w, y + h], fill=(70, 104, 92))

def scene_factory(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(216, 226, 232))
    d.rectangle([x + 14, y + h - 22, x + w - 14, y + h - 5], fill=(70, 92, 110))
    for i in range(5):
        wx = x + 24 + i * (w - 56) // 5
        d.rectangle([wx, y + h - 18, wx + 18, y + h - 9], fill=(240, 220, 160))
    d.rectangle([x + w - 52, y + 10, x + w - 34, y + h - 26], fill=(90, 104, 116))
    for i in range(3):
        d.ellipse([x + w - 56 + i * 4, y + 2 + i * 2, x + w - 30 + i * 4, y + 16 + i * 2], fill=(247, 243, 234))
    text(x + 16, y + 1, "$100bn", F(SERIF_B, 17), NAVY)

def scene_cricket(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(74, 128, 84))
    d.rectangle([x + w * .42, y + 8, x + w * .58, y + h - 8], fill=(226, 204, 160))
    for sx in (x + w * .46, x + w * .50, x + w * .54):
        d.line([sx, y + 14, sx, y + 34], fill=(240, 220, 160), width=3)
    d.ellipse([x + w * .68, y + h * .52, x + w * .68 + 26, y + h * .52 + 26], fill=(190, 40, 40))
    d.arc([x + w * .68 + 3, y + h * .52 + 3, x + w * .68 + 23, y + h * .52 + 23], 60, 300, fill=(247, 243, 234), width=2)
    d.line([x + w * .24, y + h - 14, x + w * .40, y + h * .38], fill=(196, 150, 92), width=9)

def scene_satellite(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=DARK)
    for sx, sy in [(14, 12), (w - 20, 18), (w // 2, 8), (24, h - 16), (w - 34, h - 12)]:
        d.ellipse([x + sx, y + sy, x + sx + 3, y + sy + 3], fill=(247, 243, 234))
    cx, cy = x + w // 2, y + h // 2
    d.rectangle([cx - 12, cy - 10, cx + 12, cy + 10], fill=(200, 210, 220))
    d.rectangle([cx - 46, cy - 7, cx - 16, cy + 7], fill=(70, 120, 180))
    d.rectangle([cx + 16, cy - 7, cx + 46, cy + 7], fill=(70, 120, 180))
    d.line([cx + 10, cy + 10, x + w - 16, y + h - 8], fill=(240, 120, 90), width=3)

def scene_globe(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 238, 220))
    cx, cy, r = x + w // 2, y + h // 2, min(w, h) // 2 - 6
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(90, 150, 190))
    d.arc([cx - r, cy - r // 2, cx + r, cy + r // 2], 0, 180, fill=(240, 120, 60), width=5)
    d.arc([cx - r // 2, cy - r, cx + r // 2, cy + r], 90, 270, fill=(247, 243, 234), width=2)
    text(cx - 30, cy - 10, "+3.6C", F(SANS_B, 15), (247, 243, 234))

def scene_flame(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 232, 220))
    d.rectangle([x + 12, y + h - 24, x + w - 12, y + h - 10], fill=(90, 96, 104))
    cx = x + w // 2
    d.polygon([(cx, y + 6), (cx + 18, y + h - 24), (cx - 18, y + h - 24)], fill=(220, 90, 40))
    d.polygon([(cx, y + 22), (cx + 10, y + h - 24), (cx - 10, y + h - 24)], fill=(245, 180, 70))

# ---------- masthead ----------
M = 28; CW = W - 2 * M
rule(M, 16, CW, INK, 4); rule(M, 24, CW, INK, 1)
text(M, 30, "THE ONE-DAY RECORD", F(SERIF_B, 46), INK, CW, align="center", lh=50)
text(M, 82, "FRIDAY  ·  4 DECEMBER 2026", F(SERIF_B, 35), RED, CW, align="center", lh=40)
text(M, 122, "Everything below happened or was first reported on this day  ·  33 stories  ·  13 scenes  ·  older events quarantined at the foot",
     F(SANS_B, 12.5), GREY, CW, align="center", lh=15)
rule(M, 142, CW, INK, 2)
d.rectangle([M, 146, M + CW, 170], fill=DARK)
text(M, 151, "BTC BELOW $50K   ·   US PAYROLLS -6,000   ·   PAPUA TOLL 62   ·   KIM HOME FROM CHINA   ·   DUTERTE TESTIFIES",
     F(SANS_B, 13.5), (247, 243, 234), CW, align="center", lh=16)

# ---------- lead row ----------
y = 178
LX, LW = M, 548
RX, RW = M + 568, CW - 568
yy = kicker(LX, y, "01 · MARKETS — FRIDAY 4 DEC")
yy = text(LX, yy, "Bitcoin crashes below $50,000", F(SERIF_B, 36), INK, LW, lh=39, max_lines=1)
yy = text(LX, yy, "first time since August 2024", F(SERIF_B, 36), RED, LW, lh=41, max_lines=1)
yy = text(LX, yy + 2, "Quantum-encryption fears, an AI selloff and a shock jobs report drove BTC "
          "under the line Friday ET; liquidations neared $1bn, Fear & Greed read 4.",
          F(SERIF, 16), INK, LW, lh=19, max_lines=2)
scene_chart(LX, yy + 5, LW, 62)
caption(LX, yy + 71, LW, "SCENE 1 — The $50,000 line breaks on Friday; the NSA encryption warning itself was 2 Dec.")
vrule(RX - 10, y, 300)
yy = kicker(RX, y, "02 · INDONESIA — TOLL GIVEN FRIDAY")
yy = text(RX, yy, "Papua unrest: 62 dead, 11,000 displaced", F(SERIF_B, 26), INK, RW, lh=29, max_lines=2)
yy = text(RX, yy + 2, "Police gave the toll Friday: 39 dead in Wamena, 69 injured, after the "
          "1 Dec anniversary and a false rumour of 18 students killed in Kendari.",
          F(SERIF, 14.5), INK, RW, lh=18, max_lines=3)
scene_mountains(RX, yy + 5, RW, 66)
caption(RX, yy + 75, RW, "SCENE 2 — Highland towns such as Wamena bore the worst toll.")

# payroll scene strip under lead-left caption area is merged above; add bars at lead bottom-left
# (coordinates fixed to grid)
# ---------- row 2 : three columns ----------
y2 = 466
rule(M, y2 - 8, CW, RULE, 1)
cols3 = [(M, 312), (M + 328, 312), (M + 656, 312)]
stories2 = [
    ("04 · AI STOCKS — SELLOFF FRIDAY", "OpenAI revenue miss rattles Nasdaq",
     "Revenue stalled near $50bn, ~20% below target; Nasdaq futures fell over 2%.", scene_chip, "SCENE 4 — Chip stocks led the fall."),
    ("05 · NORTH KOREA — HOME FRIDAY DAWN", "Kim returns from first China state visit",
     "Home by train at dawn Friday after meeting Xi; no word on denuclearisation.",
     scene_train, "SCENE 5 — The armoured train home."),
    ("06 · PHILIPPINES — TESTIFIED FRIDAY", "Sara Duterte takes the stand",
     "Testified over 817m pesos in alleged unexplained wealth; defence rested.",
     scene_scales, "SCENE 6 — Day 49 of the trial."),
]
for (x, w), (k, head, deck, scene, cap) in zip(cols3, stories2):
    yy = kicker(x, y2, k)
    yy = text(x, yy, head, F(SERIF_B, 23), INK, w, lh=26, max_lines=2)
    scene(x, yy + 4, w, 54)
    caption(x, yy + 62, w, cap)
    text(x, yy + 76, deck, F(SERIF, 13), INK, w, lh=15.5, max_lines=2)
vrule(M + 320, y2, 168); vrule(M + 648, y2, 168)

# payroll band across the page (scene 3)
rule(M, 398, CW, RULE, 1)
kicker(M, 404, "03 · US ECONOMY — RELEASED FRIDAY")
text(M, 419, "Payrolls -6,000; jobless rate 4.0%", F(SERIF_B, 22), INK, 360, lh=25, max_lines=1)
scene_bars(M + 372, 404, 250, 40)
caption(M + 372, 446, 250, "SCENE 3 — November vs forecast.")
text(M + 640, 406, "November hiring stalled vs +86,000 expected; Sept–Oct revised down 78,000. "
     "Jobless claims hit a 57-year low — a muddled picture before the Fed vote.",
     F(SERIF, 13.5), INK, 328, lh=16.5, max_lines=3)

# ---------- row 3 : four columns ----------
y3 = 644
rule(M, y3 - 8, CW, RULE, 1)
cols4 = [(M + i * 246, 230) for i in range(4)]
stories3 = [
    ("07 · HONG KONG — FRIDAY", "Abby Choi killers jailed for life",
     "Alex Kwong, his father and brother convicted; judge: “slaughter”.", scene_court, "SCENE 7 — High Court verdict."),
    ("08 · CUBA — FRIDAY MORNING", "Leaflet plane over Havana",
     "“Independence” leaflets scattered; Cuba briefly closed its skies.", scene_plane, "SCENE 8 — Leaflets over the capital."),
    ("09 · CHIPS — FRIDAY", "TSMC adds $100bn in the US",
     "Announced at Phoenix, atop $265bn already planned.", scene_factory, "SCENE 9 — Phoenix fab site."),
    ("10–11 · CRICKET — FRIDAY", "South Africa rout Bangladesh",
     "Won by 123 runs (357/8 v 234). Andhra in first SMAT final.", scene_cricket, "SCENE 10 — 123-run margin."),
]
for (x, w), (k, head, deck, scene, cap) in zip(cols4, stories3):
    yy = kicker(x, y3, k)
    yy = text(x, yy, head, F(SERIF_B, 19), INK, w, lh=22, max_lines=2)
    scene(x, yy + 3, w, 44)
    caption(x, yy + 51, w, cap)
    text(x, yy + 65, deck, F(SERIF, 12.5), INK, w, lh=15, max_lines=2)
for i in range(1, 4): vrule(M + i * 246 - 8, y3, 148)

# ---------- briefs row ----------
y4 = 802
rule(M, y4 - 6, CW, RULE, 1)
briefs = [
    ("12", "Lagarde to chair WEF", "Outgoing ECB chief elected."),
    ("13", "Madagascar warrant", "Ex-president Rajoelina sought."),
    ("14", "Lebanon “day of rage”", "Hezbollah sit-ins nationwide."),
    ("15", "Somalia cholera peak", "WHO: yearly high."),
    ("16", "Trump: no Putin at G20", "Lavrov leads Russia instead."),
    ("17", "Israel strikes in Syria", "Six armed suspects struck."),
    ("18", "EU duties on China", "Tyres and thermal paper hit."),
    ("19", "Brazil surplus +33%", "November data out Friday."),
    ("20", "Yoon term cut to 23 yrs", "Appeals court ruled Friday."),
    ("21", "NRG data breach", "Names, addresses, birth dates."),
    ("22", "India IPO only 66% bid", "Swara Baby $86m offer closes."),
    ("23", "Villepin case dropped", "Sculpture probe ends."),
]
for i, (num, head, deck) in enumerate(briefs):
    col, row = i % 6, i // 6
    x = M + col * 164; yy = y4 + row * 36
    text(x, yy, num, F(SANS_B, 11), RED)
    text(x + 22, yy - 1, head, F(SERIF_B, 13), INK, 138, lh=15, max_lines=2)
    text(x + 22, yy + 18, deck, F(SANS, 9.5), GREY, 138, lh=11, max_lines=1)

# ---------- DATE CHECK strip ----------
yd = 924
d.rectangle([M, yd, M + CW, 1006], fill=(43, 36, 26))
text(M + 12, yd + 6, "DATE CHECK — NOT 4 DEC EVENTS: reported / resurfaced Friday, happened earlier. Do not date them 4 Dec.",
     F(SANS_B, 12.5), (245, 200, 110), CW - 24, lh=15, max_lines=1)
checks = [
    "24 Zelenskyy begged for Patriot interceptors — Thu 3 Dec address",
    "25 Sarov nuclear-centre blast killed 5 — Thu 3 Dec evening, told Fri",
    "26 Russian strikes killed 25, German embassy hit — Wed 2 Dec",
    "27 Syria: “not a dollar” of Assad debt to Russia/Iran — said Wed 2 Dec",
    "28 Joshua Wong appealed 10-year sentence — filed Thu 3 Dec",
    "29 Hasina delayed return to Bangladesh — announced Thu 3 Dec",
    "30 WMO: strongest El Niño since 1950 — update Thu 3 Dec",
    "31 NATO split on shooting Russian missiles — ministers met Wed 2 Dec",
    "32 China satellite fired at a missile — test late Oct, Reuters Fri",
    "33 Huang's nuclear Q-clearance ended — CNN Thu 3 Dec evening",
]
for i, s in enumerate(checks):
    col, row = i % 2, i // 2
    text(M + 12 + col * 486, yd + 25 + row * 11.5, "• " + s, F(SANS, 10.5), (247, 243, 234), 476, lh=12, max_lines=1)
# mini scenes 11-13 inside date-check right edge? place above strip corners instead:
scene_satellite(M + CW - 118, yd - 40, 118, 34)
caption(M + CW - 118, yd - 4 + 0, 118, "")
scene_globe(M, yd - 40, 86, 34)
scene_flame(M + 92, yd - 40, 86, 34)
text(M + 186, yd - 32, "SCENES 11–13 — El Niño globe · Sarov flame · Shiyan-33 satellite (all DATE CHECK items).",
     F(SANS, 10), GREY, 560, lh=12, max_lines=1)

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
img.save(out, optimize=True)
try:
    os.makedirs("/output", exist_ok=True)
    img.save("/output/entry.png", optimize=True)
except OSError:
    pass
print(out, os.path.getsize(out))
