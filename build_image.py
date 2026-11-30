#!/usr/bin/env python3
"""Draw entry.png (1024x1024): the world news of Sunday 29 November 2026.

A newspaper front-page infographic, rendered deterministically with
Pillow. The layout, the story text and the illustration files are all
fixed, so the program needs no network, no clock and no randomness:
running it twice writes the same bytes. All lettering is drawn in code;
the three biggest stories carry flat illustrations that were generated
separately and live under assets/. Every text block is wrapped and
capped to the box it was budgeted, so no headline can spill over its
neighbour.
"""
import os

from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
W = H = 1024

PAPER = (250, 246, 236)
CARD = (255, 253, 247)
INK = (22, 32, 44)
GREY = (84, 94, 106)
NAVY = (24, 52, 82)
NAVY2 = (16, 38, 62)
RED = (176, 32, 50)
GOLD = (196, 138, 30)
LINE = (206, 198, 178)
TAN = (232, 222, 198)
CREAM = (238, 231, 214)

SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

_fonts = {}


def font(path, size):
    key = (path, size)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(path, size)
    return _fonts[key]


def wrap_lines(draw, text, fnt, max_width, max_lines=None):
    """Word-wrap `text` to `max_width`; cap at `max_lines` with an ellipsis."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    if max_lines is not None and len(lines) > max_lines:
        lines = lines[:max_lines]
        tail = lines[-1]
        while tail and draw.textlength(tail + "…", font=fnt) > max_width:
            tail = tail[:-1]
        lines[-1] = tail.rstrip() + "…"
    return lines


def shrink_to_fit(draw, text, path, start_size, max_width, floor=7):
    """Largest font size at or below `start_size` that fits `max_width`."""
    size = start_size
    while size > floor and draw.textlength(text, font=font(path, size)) > max_width:
        size -= 1
    return font(path, size)


TAG_FILL = {"OFFICIAL": (30, 110, 76), "REPORTED": (37, 99, 172), "CLAIM": RED}


def tag_size(draw, text):
    return int(draw.textlength(text, font=font(SANS_B, 10))) + 12


def draw_tag(draw, x, y, text):
    """Small rounded reliability tag; returns the width it took."""
    width = tag_size(draw, text)
    draw.rounded_rectangle([x, y, x + width, y + 15], radius=4,
                           fill=TAG_FILL[text])
    draw.text((x + 6, y + 2), text, font=font(SANS_B, 10), fill=(255, 255, 255))
    return width


def draw_badge(draw, x, y, number, size=21):
    draw.rounded_rectangle([x, y, x + size, y + size], radius=5, fill=NAVY)
    label = str(number)
    fnt = font(SANS_B, 12)
    tw = draw.textlength(label, font=fnt)
    draw.text((x + (size - tw) / 2, y + 3), label, font=fnt, fill=(255, 255, 255))


def cover_paste(canvas, path, box):
    """Paste an illustration filling `box` (centre crop); flat fallback."""
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    if os.path.exists(path):
        pic = Image.open(path).convert("RGB")
        sw, sh = pic.size
        scale = max(bw / sw, bh / sh)
        pic = pic.resize((int(sw * scale + 0.5), int(sh * scale + 0.5)))
        cx = (pic.size[0] - bw) // 2
        cy = (pic.size[1] - bh) // 2
        canvas.paste(pic.crop((cx, cy, cx + bw, cy + bh)), (x0, y0))
    else:
        d = ImageDraw.Draw(canvas)
        d.rectangle(box, fill=(58, 84, 118))
        d.polygon([(x0, y1), (x0 + bw * 0.35, y0 + bh * 0.35),
                   (x0 + bw * 0.6, y1)], fill=(38, 62, 94))
        d.ellipse([x0 + bw * 0.72, y0 + bh * 0.14,
                   x0 + bw * 0.86, y0 + bh * 0.36], fill=(238, 214, 150))


# ------------------------------------------------------------------ stories
# Numbers below are the freeze values (2026-11-30 21:30 JST). Spain:
# Interior Ministry, 99.97% counted, via Anadolu Agency. OPEC+: Reuters.
# Brent: Reuters, Fri 27 Nov settle. Each card's tag says how solid it is.
LEAD = {
    "num": "01", "kick": "LEAD · MADRID — SPAIN", "tag": "OFFICIAL",
    "head": "Spain turns right: PP wins, right bloc takes majority",
    "body": "With 99.97% counted the PP takes 132 seats, the PSOE 116 and Vox 52. "
            "PP plus Vox hold 184 of 350 seats, eight over the majority line. "
            "Sánchez concedes and calls Feijóo to congratulate him.",
    "chips": [("132", "PP seats"), ("184", "PP+Vox · 176 needed"), ("79.5%", "turnout")],
    "img": "illus_spain.png",
}

TOP2 = [
    {"num": "02", "kick": "KYIV — UKRAINE", "tag": "REPORTED",
     "head": "Zelenskyy presses allies on air-defence delays",
     "body": "Kyiv demands dates for overdue interceptor missiles as Russia "
             "prepares new strikes.",
     "img": "illus_kyiv_airdefence.png"},
    {"num": "03", "kick": "HORMUZ STRAIT", "tag": "CLAIM",
     "head": "IRGC says three tankers hit mines",
     "body": "The IRGC says three tankers struck mines on Sunday — two in the early "
             "hours, a third in the afternoon.",
     "img": "illus_hormuz.png"},
]

# (number, place, tag, headline, body) — bodies are kept in the research
# notes; cards are headline-led by design.
CARDS = [
    ("04", "RIYADH", "REPORTED", "Pakistan to send troops to Saudi Arabia",
     "Islamabad announces the deployment on Sunday under the Mecca defence pact; the coalition strikes Ras Isa port as Houthis hit Jeddah and gas sites."),
    ("05", "VIENNA", "REPORTED", "OPEC+ fails to agree 2027 targets",
     "Iraq blocks the capacity review, so current output targets are held into Q1 2027 and the 2027 decision is deferred to June 2027."),
    ("06", "GAZA", "REPORTED", "Strike kills 1 as Netanyahu talks unity",
     "An Israeli strike kills one in Jabaliya and wounds others early Sunday; Netanyahu and Eisenkot meet on a unity government, with no deal announced."),
    ("07", "LONDON", "OFFICIAL", "DWP pledges extra helpline staff",
     "Sunday statement: a deliberate attack hit pensions and benefits systems. Portals stay offline, extra helpline staff start Monday, payments unaffected."),
    ("08", "BERN", "OFFICIAL", "Swiss back easing arms export rules",
     "Voters approve the change 54.3% to 45.7%: exports to 36 partner countries, even in wartime. A noisy-fireworks ban passes; a VAT rise is rejected."),
    ("09", "SHARIATPUR", "REPORTED", "Two killed as Hasina lockdown begins",
     "Awami League supporters clash with BNP workers in Shariatpur as a 48-hour lockdown starts. Two men, aged 30 and 40, are killed."),
    ("10", "DELHI", "REPORTED", "Opposition fails to win allies on seat plan",
     "Stalin declines to join the opposition move and Pawar gives no commitment, a day before the special session. Lok Sabha would grow to 850 seats."),
    ("11", "TIRANA", "REPORTED", "Albania clashes enter a second day",
     "Police use tear gas and water cannon again on Sunday. Twenty are arrested and 12 more hurt; an MP is hit by a rubber bullet and the officer is dismissed."),
    ("12", "TEHRAN", "REPORTED", "Rial passes 3m to the dollar",
     "Iran's currency crosses 3,000,000 rials to the dollar for the first time as the US blockade tightens and the Hormuz crisis deepens."),
    ("13", "SANAA", "REPORTED", "Houthis offer Saudi ceasefire",
     "A senior Houthi official says the group has proposed a ceasefire with Saudi Arabia, conveyed through the mediator Oman."),
]

# One-line dispatches. All verified against dated Sunday 29 Nov 2026
# sources (see NEWS_RESEARCH.md freeze section); see VERIFY.md.
BRIEFS = [
    ("14", "AMMAN", "Jordan church toll rises to 10; sentences upheld"),
    ("15", "HERAKLION", "2,027 migrants reach Crete, a 2026 daily record"),
    ("16", "KOHLU", "Gunmen abduct and kill 11 coal miners"),
    ("17", "TAIYUAN", "China launches four satellites on Long March-6C"),
    ("18", "SEOUL", "Spy agency denies offering China Taiwan intel"),
    ("19", "BENI", "Clinic attacked after Ebola workers' visit"),
    ("20", "SEOUL", "Sunday reports reveal Samsung's robot demo"),
    ("21", "RAMGARH", "SUV crash kills 13, including four children"),
    ("22", "BOLOGNA", "Italy beat Spain 2-1 for a fourth straight Davis Cup"),
    ("23", "MANILA", "Coast Guard discloses Saturday challenge to Chinese ship"),
    ("24", "JERUSALEM", "Israel approves a pilot foreign force for Gaza"),
    ("25", "TEHRAN", "Pezeshkian says Iran faces an economic war"),
    ("26", "MELBOURNE", "ABC projects Liberal win in Labor-held Clarinda"),
    ("27", "SHENZHEN", "UBTech launches the Walker S3 factory humanoid"),
    ("28", "KHARKIV", "Strikes kill 2 in Vinnytsia region, injure at least 11 in Kharkiv"),
    ("29", "MOSCOW", "Kremlin says Europe rejects direct Ukraine talks with Moscow"),
    ("30", "LONDON", "France beat South Africa 40-34 to win rugby's Nations title"),
    ("31", "COMRAT", "Stoianoglo wins Gagauzia's leadership run-off"),
    ("32", "NEW DELHI", "Modi hears how a young man overcame addiction"),
    ("33", "RIYADH", "Coalition says it downed three Houthi missiles"),
    ("34", "TEHRAN", "Speaker says Khamenei ordered intelligence overhaul"),
    ("35", "VATICAN", "Pope opens Advent; warns a chatbot is no friend"),
    ("36", "SALVADOR", "Neymar marks 500 goals by his own count"),
    ("37", "KHARTOUM", "Drone strikes kill 14 civilians in West Kordofan"),
    ("38", "QUITO", "Ecuador votes for mayors and provincial prefects"),
]

TIMELINE = [
    ("OVERNIGHT", "Russia fires 140 drones at Ukraine"),
    ("SUNDAY", "OPEC+ meets; no deal on 2027 targets"),
    ("AFTERNOON", "Swiss vote to ease arms exports"),
    ("20:00 UTC", "Spain's polls close; PP ahead"),
    ("EVENING", "Sánchez concedes defeat in Madrid"),
]

EARLIER = [
    ("27 NOV", "Uganda opens mRNA Ebola vaccine trial"),
    ("27 NOV", "El Niño floods swamp Peru and Ecuador"),
    ("28 NOV", "Albania protests erupt on Independence Day"),
]

# Coarse dot world map: 46 x 12 grid, '#' = land.
MAP = [
    "......####..........................######....",
    "..##########..#####.............################",
    ".############..#######........##################",
    "..########.....######..........################.",
    "...#####........####............##############..",
    "....###..........##..............##########.....",
    ".....#............#......#.........########.....",
    "...................##....##..........######......",
    "....................#.....#...........####.......",
    "....................##.................##........",
    ".....................#................................",
    "......................#...............................",
]
# (story, x fraction, y fraction) — true-ish locations; the drawer below
# relaxes them apart so no two pins touch (deterministic, no randomness).
PINS = [
    ("1", 0.485, 0.27), ("2", 0.555, 0.17), ("3", 0.615, 0.42),
    ("4", 0.615, 0.44), ("5", 0.53, 0.30), ("6", 0.585, 0.36),
    ("7", 0.47, 0.22), ("8", 0.505, 0.30), ("9", 0.725, 0.47),
    ("10", 0.715, 0.42), ("11", 0.515, 0.30), ("12", 0.62, 0.45),
    ("13", 0.60, 0.60),
]


def relax_pins(pins, width, height, min_dist=18.0, rounds=500):
    """Spread pin positions to `min_dist` apart, springing back to anchors."""
    import math
    pts = [[fx * width, fy * height] for _, fx, fy in pins]
    anchors = [p[:] for p in pts]
    for _ in range(rounds):
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                dx = pts[j][0] - pts[i][0]
                dy = pts[j][1] - pts[i][1]
                dist = math.hypot(dx, dy) or 0.01
                if dist < min_dist:
                    push = (min_dist - dist) / 2.0
                    ux, uy = dx / dist, dy / dist
                    pts[i][0] -= ux * push
                    pts[i][1] -= uy * push
                    pts[j][0] += ux * push
                    pts[j][1] += uy * push
        for k in range(len(pts)):
            pts[k][0] += (anchors[k][0] - pts[k][0]) * 0.04
            pts[k][1] += (anchors[k][1] - pts[k][1]) * 0.04
            pts[k][0] = max(6.0, min(width - 6.0, pts[k][0]))
            pts[k][1] = max(6.0, min(height - 6.0, pts[k][1]))
    return pts

REGION_BAND = ("LATIN AMERICA 2 · EUROPE 10 · RUSSIA–UKRAINE 3 · AFRICA 2 · "
               "MIDDLE EAST 10 · SOUTH ASIA 5 · EAST ASIA 4 · SE ASIA 1 · "
               "OCEANIA 1")


def draw_page():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---------- masthead ----------
    d.rectangle([0, 0, W, 56], fill=NAVY2)
    d.text((28, 10), "THE WORLD IN ONE DAY", font=font(SERIF_B, 33),
           fill=(255, 255, 255))
    right = "38 STORIES · 9 REGIONS · ONE IMAGE"
    d.text((W - 28 - d.textlength(right, font=font(SANS_B, 17)), 20), right,
           font=font(SANS_B, 17), fill=(255, 205, 120))

    # ---------- date strip ----------
    d.rectangle([0, 56, W, 100], fill=RED)
    d.text((28, 63), "SUNDAY  29  NOVEMBER  2026", font=font(SERIF_B, 30),
           fill=(255, 255, 255))
    right = "ALL TIMES UTC UNLESS STATED"
    d.text((W - 28 - d.textlength(right, font=font(SANS_B, 14)), 72), right,
           font=font(SANS_B, 14), fill=(255, 216, 200))

    # ---------- region band ----------
    d.rectangle([0, 100, W, 124], fill=TAN)
    d.text((28, 105), REGION_BAND,
           font=shrink_to_fit(d, REGION_BAND, SANS_B, 13, W - 56), fill=INK)

    # ---------- lead ----------
    LY, LH = 132, 200
    d.rounded_rectangle([28, LY, W - 28, LY + LH], radius=12, fill=CARD,
                        outline=INK, width=3)
    cover_paste(img, os.path.join(BASE, "assets", LEAD["img"]),
                (576, LY + 10, W - 38, LY + LH - 10))
    d = ImageDraw.Draw(img)
    draw_badge(d, 48, LY + 14, LEAD["num"])
    d.text((76, LY + 15), LEAD["kick"], font=font(SANS_B, 15), fill=RED)
    draw_tag(d, 76 + int(d.textlength(LEAD["kick"], font=font(SANS_B, 15))) + 12,
             LY + 14, LEAD["tag"])
    for i, line in enumerate(wrap_lines(d, LEAD["head"], font(SANS_B, 27),
                                        500, max_lines=3)):
        d.text((48, LY + 42 + i * 30), line, font=font(SANS_B, 27), fill=INK)
    for i, line in enumerate(wrap_lines(d, LEAD["body"], font(SANS, 14),
                                        500, max_lines=3)):
        d.text((48, LY + 106 + i * 17), line, font=font(SANS, 14), fill=GREY)
    cx = 48
    for big, small in LEAD["chips"]:
        bw = (int(d.textlength(big, font=font(SANS_B, 21)))
              + int(d.textlength("  " + small, font=font(SANS, 13))) + 24)
        d.rounded_rectangle([cx, LY + 166, cx + bw, LY + 194], radius=7,
                            fill=CREAM)
        d.text((cx + 11, LY + 170), big, font=font(SANS_B, 21), fill=RED)
        d.text((cx + 15 + d.textlength(big, font=font(SANS_B, 21)), LY + 175),
               small, font=font(SANS, 13), fill=INK)
        cx += bw + 12

    # ---------- top-2 illustrated cards ----------
    TY, TH = 340, 150
    for i, s in enumerate(TOP2):
        x = 28 + i * 488
        d.rounded_rectangle([x, TY, x + 480, TY + TH], radius=12, fill=CARD,
                            outline=LINE, width=2)
        cover_paste(img, os.path.join(BASE, "assets", s["img"]),
                    (x + 270, TY + 10, x + 470, TY + TH - 10))
        d = ImageDraw.Draw(img)
        draw_badge(d, x + 14, TY + 10, s["num"], size=19)
        d.text((x + 40, TY + 11), s["kick"], font=font(SANS_B, 13), fill=NAVY)
        draw_tag(d, x + 42 + int(d.textlength(s["kick"], font=font(SANS_B, 13))) + 8,
                 TY + 10, s["tag"])
        for j, line in enumerate(wrap_lines(d, s["head"], font(SANS_B, 19),
                                            242, max_lines=3)):
            d.text((x + 14, TY + 36 + j * 22), line, font=font(SANS_B, 19),
                   fill=INK)
        for j, line in enumerate(wrap_lines(d, s["body"], font(SANS, 11),
                                            242, max_lines=3)):
            d.text((x + 14, TY + 98 + j * 14), line, font=font(SANS, 11),
                   fill=GREY)

    # ---------- mid cards: 5 x 2 ----------
    MY, MH, MW, GAP = 498, 74, 190, 7
    for i, (num, place, tg, head, body) in enumerate(CARDS):
        x = 28 + (i % 5) * (MW + GAP)
        y = MY + (i // 5) * (MH + GAP)
        d.rounded_rectangle([x, y, x + MW, y + MH], radius=9, fill=CARD,
                            outline=LINE, width=2)
        d.rectangle([x, y, x + MW, y + 6], fill=TAG_FILL[tg])
        draw_badge(d, x + 9, y + 12, num, size=17)
        d.text((x + 31, y + 12), place, font=font(SANS_B, 11), fill=NAVY)
        draw_tag(d, x + MW - 8 - tag_size(d, tg), y + 11, tg)
        for j, line in enumerate(wrap_lines(d, head, font(SANS_B, 13),
                                            MW - 18, max_lines=2)):
            d.text((x + 9, y + 32 + j * 15), line, font=font(SANS_B, 13),
                   fill=INK)

    # ---------- briefs ----------
    BY = 660
    d.text((28, BY), "ALSO ON SUNDAY — 25 MORE DISPATCHES",
           font=font(SANS_B, 16), fill=NAVY)
    right = "STORIES 14–38"
    d.text((W - 28 - d.textlength(right, font=font(SANS_B, 13)), BY + 2),
           right, font=font(SANS_B, 13), fill=RED)
    d.line([28, BY + 22, W - 28, BY + 22], fill=INK, width=2)
    col_w, row_h = 472, 13
    for i, (num, place, line) in enumerate(BRIEFS):
        col = 0 if i < 13 else 1
        row = i if i < 13 else i - 13
        x = 28 + col * (col_w + 24)
        y = BY + 30 + row * row_h
        d.text((x, y), num, font=font(SANS_B, 11), fill=RED)
        px = x + 24
        d.text((px, y), place + " — ", font=font(SANS_B, 11), fill=INK)
        px += int(d.textlength(place + " — ", font=font(SANS_B, 11)))
        rest = wrap_lines(d, line, font(SANS, 11),
                          28 + col * (col_w + 24) + col_w - px, max_lines=1)
        if rest:
            d.text((px, y), rest[0], font=font(SANS, 11), fill=(40, 50, 62))

    # ---------- bottom apparatus ----------
    AY = 868
    d.line([28, AY - 6, W - 28, AY - 6], fill=INK, width=2)
    # story locator
    d.text((28, AY), "STORY LOCATOR", font=font(SANS_B, 14), fill=NAVY)
    d.text((176, AY + 2), "TOP REPORTS 01–13", font=font(SANS_B, 10), fill=RED)
    mx, my, mw = 28, AY + 22, 300
    cell = mw / 46
    for ri, rowstr in enumerate(MAP):
        for ci, ch in enumerate(rowstr):
            if ch == "#":
                cxp, cyp = mx + ci * cell, my + ri * cell
                d.ellipse([cxp, cyp, cxp + 3.4, cyp + 3.4], fill=(178, 164, 128))
    mh = len(MAP) * cell
    pin_xy = relax_pins(PINS, mw, mh)
    for (num, _, _), (px, py) in zip(PINS, pin_xy):
        px, py = mx + px, my + py
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED,
                  outline=(255, 255, 255), width=1)
        fnt = font(SANS_B, 7)
        d.text((px - d.textlength(num, font=fnt) / 2, py - 4), num, font=fnt,
               fill=(255, 255, 255))
    # timeline
    tx = 352
    d.text((tx, AY), "THE DAY IN UTC", font=font(SANS_B, 14), fill=NAVY)
    for i, (when, what) in enumerate(TIMELINE):
        y = AY + 22 + i * 18
        d.text((tx, y), when, font=font(SANS_B, 10), fill=RED)
        wx = tx + int(d.textlength(when, font=font(SANS_B, 10))) + 8
        lines = wrap_lines(d, what, font(SANS, 10), 656 - wx, max_lines=1)
        if lines:
            d.text((wx, y), lines[0], font=font(SANS, 10), fill=INK)
    d.text((tx, AY + 22 + 5 * 18 - 4), "MARKETS, FRI 27 NOV CLOSE",
           font=font(SANS_B, 10), fill=RED)
    d.text((tx + int(d.textlength("MARKETS, FRI 27 NOV CLOSE",
                                  font=font(SANS_B, 10))) + 6,
            AY + 22 + 5 * 18 - 4), "— BRENT $95.44 −1.2%",
           font=font(SANS, 10), fill=INK)
    d.text((tx, AY + 22 + 5 * 18 + 11),
           "S&P +1.6% · NASDAQ +2.3% · DOW +1.2% · NIKKEI +2.1%",
           font=font(SANS, 10), fill=INK)
    # date check
    dx = 664
    d.rounded_rectangle([dx, AY - 2, W - 28, 1002], radius=9, fill=CARD,
                        outline=RED, width=2)
    d.text((dx + 12, AY + 6), "DATE CHECK", font=font(SANS_B, 14), fill=RED)
    d.text((dx + 118, AY + 8), "EARLIER EVENTS", font=font(SANS_B, 10), fill=GREY)
    lines = wrap_lines(d, "All 38 reports happened, or were first reported, on "
                          "Sunday 29 November 2026, local time. Earlier events below "
                          "are NOT counted above.", font(SANS, 11), 308, max_lines=3)
    for i, line in enumerate(lines):
        d.text((dx + 12, AY + 28 + i * 14), line, font=font(SANS, 11), fill=INK)
    for i, (when, what) in enumerate(EARLIER):
        y = AY + 76 + i * 19
        d.text((dx + 12, y), when, font=font(SANS_B, 11), fill=RED)
        wx = dx + 12 + int(d.textlength(when, font=font(SANS_B, 11))) + 7
        ls = wrap_lines(d, what, font(SANS, 11), W - 40 - wx, max_lines=1)
        if ls:
            d.text((wx, y), ls[0], font=font(SANS, 11), fill=INK)

    # ---------- footer ----------
    d.rectangle([0, 1004, W, H], fill=NAVY2)
    foot = ("SOURCES: REUTERS · AP · AFP · AL JAZEERA · ANADOLU · HINDU · XINHUA · "
            "DWP   |   OFFICIAL = authority · REPORTED = attributed · "
            "CLAIM = one side's claim")
    d.text((28, 1008), foot,
           font=shrink_to_fit(d, foot, SANS_B, 10, W - 56, floor=7),
           fill=(214, 224, 236))

    out = os.path.join(BASE, "entry.png")
    img.save(out, optimize=True)
    print("saved", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    draw_page()
