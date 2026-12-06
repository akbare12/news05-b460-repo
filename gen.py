#!/usr/bin/env python3
"""Render the 5 December 2026 world-news sheet (1024x1024) with Pillow."""
import math
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
FD = "/usr/share/fonts/truetype/dejavu/"
CREAM = (244, 234, 214)
INK = (24, 28, 38)
NAVY = (13, 42, 67)
TEAL = (0, 105, 110)
RED = (190, 45, 42)
AMBER = (238, 164, 32)
PAPER = (255, 252, 244)
GREY = (92, 96, 104)
GREEN = (28, 128, 74)
BLUE = (38, 96, 168)
PURPLE = (104, 62, 140)


def font(size, bold=True):
    return ImageFont.truetype(FD + ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"), size)


def wrap(draw, text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, xy, text, fnt, fill, width, leading=None, max_lines=9):
    x, y = xy
    leading = leading or int(fnt.size * 1.18)
    for line in wrap(draw, text, fnt, width)[:max_lines]:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def chip(draw, x, y, label, colour):
    fnt = font(11)
    w = int(draw.textlength(label, font=fnt)) + 14
    draw.rounded_rectangle([x, y, x + w, y + 19], 9, fill=colour)
    draw.text((x + 7, y + 3), label, font=fnt, fill=(255, 255, 255))
    return x + w + 6


def sun(draw, cx, cy, r, colour=AMBER):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=colour)


def skyline(draw, box, colour, seed=3):
    x0, y0, x1, y1 = box
    heights = [0.42, 0.68, 0.5, 0.82, 0.58, 0.74, 0.46, 0.64]
    bw = (x1 - x0) / len(heights)
    for i, h in enumerate(heights):
        bx = x0 + i * bw
        top = min(y1 - 4, y1 - (y1 - y0) * h)
        draw.rectangle([bx + 2, top, bx + bw - 2, y1], fill=colour)
        for wy in range(int(top) + 8, int(y1) - 8, 15):
            for wx in range(int(bx) + 7, int(bx + bw) - 8, 13):
                if (wx + wy + seed) % 3:
                    draw.rectangle([wx, wy, wx + 5, wy + 7], fill=(255, 224, 130))


def jet(draw, cx, cy, s, colour):
    draw.polygon([(cx - 52 * s, cy + 8 * s), (cx + 18 * s, cy - 4 * s),
                  (cx + 58 * s, cy - 16 * s), (cx + 30 * s, cy + 6 * s),
                  (cx + 8 * s, cy + 26 * s), (cx - 8 * s, cy + 8 * s),
                  (cx - 38 * s, cy + 24 * s)], fill=colour)
    draw.polygon([(cx - 4 * s, cy - 2 * s), (cx + 14 * s, cy - 30 * s),
                  (cx + 24 * s, cy - 2 * s)], fill=colour)


def ship(draw, cx, cy, s, colour):
    draw.polygon([(cx - 62 * s, cy), (cx + 62 * s, cy), (cx + 42 * s, cy + 24 * s),
                  (cx - 42 * s, cy + 24 * s)], fill=colour)
    draw.rectangle([cx - 34 * s, cy - 24 * s, cx + 26 * s, cy], fill=RED)
    draw.rectangle([cx + 30 * s, cy - 38 * s, cx + 48 * s, cy], fill=PAPER)
    for i in range(5):
        draw.rectangle([cx - 30 * s + i * 13 * s, cy - 18 * s,
                        cx - 21 * s + i * 13 * s, cy - 8 * s], fill=AMBER)


def scene(draw, box, motif, sky):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle(box, fill=sky)
    sun(draw, x1 - 34, y0 + 30, 17)
    ground = y1 - max(14, h // 6)
    draw.rectangle([x0, ground, x1, y1], fill=(52, 92, 66))
    cx, cy = (x0 + x1) // 2, (y0 + ground) // 2
    if motif == "ballot":
        skyline(draw, [x0 + 8, y0 + 18, x1 - 8, ground], (44, 78, 96))
        draw.rounded_rectangle([cx - 34, cy - 6, cx + 34, ground - 4], 8, fill=RED)
        draw.rectangle([cx - 38, cy - 16, cx + 38, cy - 4], fill=NAVY)
        for i, c in enumerate([AMBER, PAPER, TEAL, BLUE, GREEN]):
            draw.ellipse([cx - 52 + i * 24, cy - 42 - (i % 2) * 12,
                          cx - 36 + i * 24, cy - 26 - (i % 2) * 12], fill=c)
    elif motif == "drones":
        skyline(draw, [x0 + 6, y0 + 26, x1 - 6, ground], (30, 38, 58))
        for i in range(7):
            dx, dy = x0 + 28 + i * (w - 56) // 6, y0 + 22 + (i % 3) * 17
            draw.line([dx - 11, dy, dx + 11, dy], fill=INK, width=4)
            draw.ellipse([dx - 5, dy - 5, dx + 5, dy + 5], fill=RED)
            draw.line([dx, dy + 5, dx - 8, dy + 24], fill=AMBER, width=3)
    elif motif == "fort":
        draw.rectangle([cx - 78, cy - 8, cx + 78, ground], fill=(214, 196, 164))
        draw.polygon([(cx - 88, cy - 8), (cx, cy - 52), (cx + 88, cy - 8)], fill=NAVY)
        for i in range(5):
            px = cx - 62 + i * 31
            draw.rectangle([px, cy + 4, px + 12, ground - 4], fill=PAPER)
        draw.line([cx + 58, cy - 54, cx + 58, cy - 8], fill=INK, width=4)
        draw.rectangle([cx + 58, cy - 54, cx + 92, cy - 36], fill=RED)
    elif motif == "missile":
        skyline(draw, [x0 + 8, y0 + 30, x1 - 8, ground], (70, 62, 84))
        draw.line([x0 + 24, y0 + 18, cx + 30, cy + 8], fill=RED, width=6)
        draw.polygon([(cx + 30, cy + 8), (cx + 8, cy - 2), (cx + 18, cy + 22)], fill=AMBER)
        draw.arc([cx - 8, cy - 34, cx + 72, cy + 38], 300, 80, fill=TEAL, width=5)
    elif motif == "jet":
        draw.rectangle([x0, ground - 16, x1, y1], fill=(28, 96, 140))
        for i in range(6):
            draw.arc([x0 + 12 + i * w // 6, ground - 4, x0 + 52 + i * w // 6, ground + 16],
                     180, 360, fill=PAPER, width=3)
        jet(draw, cx, cy - 8, min(1.15, w / 230), NAVY)
    elif motif == "dam":
        draw.rectangle([x0, ground - 22, x1, y1], fill=(38, 116, 160))
        draw.polygon([(x0 + 18, ground), (cx - 20, cy - 34), (cx + 54, cy - 34),
                      (x1 - 18, ground)], fill=(150, 156, 162))
        for i in range(4):
            px = cx - 8 + i * 20
            draw.line([px, cy - 28, px - 12, ground + 8], fill=PAPER, width=6)
    elif motif == "tunnel":
        draw.polygon([(x0 + 10, ground), (cx - 54, y0 + 12), (cx + 54, y0 + 12),
                      (x1 - 10, ground)], fill=(96, 104, 96))
        draw.pieslice([cx - 52, cy - 30, cx + 52, ground + 42], 180, 360, fill=INK)
        draw.rectangle([cx - 52, cy + 6, cx + 52, ground], fill=INK)
        for i, c in enumerate([RED, AMBER, (255, 120, 40)]):
            draw.polygon([(cx - 26 + i * 24, ground - 4), (cx - 12 + i * 24, cy + 2),
                          (cx + 2 + i * 24, ground - 4)], fill=c)
    elif motif == "mine":
        draw.polygon([(x0 + 6, ground), (cx - 30, y0 + 16), (cx + 26, cy - 10),
                      (x1 - 6, ground)], fill=(128, 96, 70))
        draw.polygon([(cx - 30, y0 + 16), (cx - 8, cy - 26), (cx + 26, cy - 10)], fill=PAPER)
        draw.rectangle([cx - 24, ground - 34, cx + 30, ground], fill=NAVY)
        draw.line([cx + 3, ground - 34, cx + 3, y0 + 30], fill=INK, width=4)
        draw.line([cx - 34, y0 + 30, cx + 42, y0 + 30], fill=INK, width=4)
    elif motif == "village":
        for i in range(4):
            hx = x0 + 18 + i * (w - 36) // 4
            draw.rectangle([hx, ground - 42, hx + 44, ground], fill=(222, 198, 158))
            draw.polygon([(hx - 4, ground - 42), (hx + 22, ground - 68),
                          (hx + 48, ground - 42)], fill=RED if i % 2 else NAVY)
        draw.ellipse([x1 - 58, y0 + 12, x1 - 18, y0 + 52], fill=(90, 90, 96))
    elif motif == "court":
        draw.rectangle([cx - 82, cy + 2, cx + 82, ground], fill=PAPER)
        draw.polygon([(cx - 92, cy + 2), (cx, cy - 46), (cx + 92, cy + 2)], fill=TEAL)
        for i in range(6):
            px = cx - 68 + i * 27
            draw.rectangle([px, cy + 12, px + 11, ground - 6], fill=(190, 200, 204))
        draw.ellipse([cx - 14, cy - 30, cx + 14, cy - 2], fill=AMBER)
    elif motif == "forum":
        skyline(draw, [x0 + 8, y0 + 34, x1 - 8, ground], (88, 76, 110))
        draw.pieslice([cx - 56, cy - 48, cx + 56, cy + 34], 180, 360, fill=AMBER)
        draw.rectangle([cx - 64, cy - 8, cx + 64, ground], fill=PAPER)
        for i in range(5):
            px = cx - 48 + i * 24
            draw.rectangle([px, cy + 4, px + 10, ground - 4], fill=TEAL)
    elif motif == "road":
        skyline(draw, [x0 + 8, y0 + 24, x1 - 8, ground], (76, 70, 66))
        draw.polygon([(cx - 70, y1), (cx - 22, cy), (cx + 22, cy), (cx + 70, y1)], fill=(52, 54, 60))
        for i in range(3):
            by = cy + 12 + i * 22
            draw.rectangle([cx - 58 + i * 8, by, cx + 58 - i * 8, by + 11],
                           fill=RED if i % 2 else PAPER)
    elif motif == "tanker":
        draw.rectangle([x0, ground - 14, x1, y1], fill=(24, 88, 128))
        ship(draw, cx, ground - 22, min(1.2, w / 210), NAVY)
        draw.line([x0 + 26, y0 + 20, cx - 34, cy], fill=AMBER, width=4)
    else:
        skyline(draw, [x0 + 8, y0 + 24, x1 - 8, ground], NAVY)


HEROES = [
    (2, "KYIV · UKRAINE", "CONFIRMED", GREEN, "drones", (24, 34, 64),
     "123 drones, 25 cruise missiles",
     "Kyiv says every cruise missile and most drones were downed; deaths in Kyiv, Kaniv and Zaporizhzhia."),
    (1, "BANJUL · THE GAMBIA", "CONFIRMED", GREEN, "ballot", (150, 205, 225),
     "Gambia votes with marbles",
     "1,773 polling stations, 1,146,474 registered. Barrow seeks a third term; polls 8am-5pm GMT."),
    (3, "FORT HOOD · TEXAS", "SCHEDULED", PURPLE, "fort", (196, 218, 232),
     "Execution set for 1pm today",
     "Nidal Hasan, who killed 13 people in 2009, was due to face a firing squad on base."),
]

CARDS = [
    (4, "RIYADH", "REPORTED", BLUE, "missile", (238, 205, 170),
     "Houthi threat over Riyadh", "Capital missile intercepted; landmarks threatened."),
    (5, "HORMUZ", "CLAIM", RED, "jet", (170, 214, 235),
     "Iran: F-16 friendly fire", "Claim follows Friday's crash; pilot rescued."),
    (6, "KANIV", "CLAIM", RED, "dam", (176, 216, 232),
     "Dam strike claimed", "Kaniv hit overnight; damage unverified."),
    (7, "FUJIAN", "CONFIRMED", GREEN, "tunnel", (205, 220, 205),
     "Tunnel truck fire kills 26", "Most victims were bus passengers."),
    (8, "REKO DIQ", "REPORTED", BLUE, "mine", (238, 214, 178),
     "Mine siege ends in deaths", "Eight hostages, seven gunmen dead."),
    (9, "PLATEAU", "REPORTED", BLUE, "village", (240, 220, 180),
     "At least 30 killed", "Villages attacked, houses burned: Reuters."),
    (10, "BRASILIA", "REPORTED", BLUE, "court", (190, 226, 205),
     "Court leans on Bolsonaro law", "Five of ten justices back sentence cut."),
    (11, "DOHA", "REPORTED", BLUE, "forum", (232, 204, 190),
     "Doha: only talks can end it", "Iran warns, keeps negotiated door open."),
    (12, "BEIRUT", "REPORTED", BLUE, "road", (226, 210, 196),
     "Hezbollah blocks roads", "Fourth day of protests in Beirut."),
    (13, "FUJAIRAH", "REPORTED", BLUE, "tanker", (176, 220, 238),
     "Shipping fear off Fujairah", "Crews told to show flag and identity."),
]

ALSO = [
    (14, "BTC REPORTED: slides near a three-year low, below $50,000"),
    (15, "SAROV REPORTED: five dead at Russian nuclear centre; IAEA told of explosives test"),
    (16, "WALTZ REPORTED: Trump picks Mike Waltz as White House press secretary"),
    (17, "UKRAINE CONFIRMED: Kyiv says it struck a Russian explosives plant and arsenal"),
    (18, "ARTEX CLAIM: China-linked hackers allegedly used AI tool Artex on US agencies"),
    (19, "FRANCE REPORTED: tourist visas for Russians to be halved in 2027"),
    (20, "LAGARDE REPORTED: WEF board offers Christine Lagarde its chair"),
    (21, "AIRASIA MOVE REPORTED: online travel arm to cut 25-30% of staff"),
    (22, "CUBA REPORTED: Havana condemns leaflet drop from a small plane"),
    (23, "AZORES REPORTED: floods and landslides injure at least 13 on Sao Miguel"),
    (24, "ANTARCTICA REPORTED: L'Astrolabe sails 2,700km from Hobart to Dumont d'Urville"),
    (25, "LUKOIL REPORTED: US-led asset deal could yield $3.5bn, officials say"),
    (26, "UK REPORTED: defence chief backs NATO intercepting missiles over Ukraine"),
    (27, "MARKETS REPORTED: five US exchanges start 23-hour weekday trading Sunday"),
    (28, "CELINE DION REPORTED: two London concerts set for July 2027"),
    (29, "AI PRINCIPLES REPORTED: tech giants back ten principles at Buckingham Palace"),
    (30, "POLAND REPORTED: Lublin air alert raised after strikes on western Ukraine"),
    (31, "YEMEN REPORTED: Houthis count 91 Saudi air and missile attacks in 24 hours"),
]

KPIS = [("31", "STORIES"), ("13", "SCENES"), ("1,773", "GAMBIA POLLS"),
        ("123", "DRONES"), ("25", "CRUISE MISSILES"), ("26", "FUJIAN DEAD"),
        ("<$50k", "BITCOIN")]


def panel(draw, box, item, hero=False):
    num, place, status, colour, motif, sky, headline, deck = item
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, 10, fill=PAPER, outline=(205, 192, 168), width=2)
    scene_h = 96 if hero else 32
    tile = Image.new("RGB", (372, 118), sky)
    scene(ImageDraw.Draw(tile), [0, 0, 372, 118], motif, sky)
    tile = tile.resize((x1 - x0 - 6, scene_h))
    draw._image.paste(tile, (x0 + 3, y0 + 3))
    draw.ellipse([x0 + 8, y0 + 8, x0 + 38, y0 + 38], fill=RED)
    label = str(num)
    fnt = font(16)
    tw = draw.textlength(label, font=fnt)
    draw.text((x0 + 23 - tw / 2, y0 + 13), label, font=fnt, fill=(255, 255, 255))
    y = y0 + scene_h + 6
    x = chip(draw, x0 + 10, y, status, colour)
    draw.text((x + 2, y + 3), place, font=font(11 if hero else 10), fill=GREY)
    y += 24 if hero else 22
    y = text_block(draw, (x0 + 10, y), headline, font(23 if hero else 15),
                   INK, x1 - x0 - 20, leading=26 if hero else 16,
                   max_lines=2)
    text_block(draw, (x0 + 10, y + 2), deck, font(13 if hero else 11, bold=False),
               (52, 56, 64), x1 - x0 - 20, leading=16 if hero else 12,
               max_lines=3 if hero else 2)


def world_map(draw, box):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, 10, fill=(196, 224, 232), outline=(150, 180, 190), width=2)
    draw.text((x0 + 12, y0 + 8), "WHERE IT HAPPENED · PINS 1-13", font=font(13), fill=NAVY)
    # Stylised continents as soft blobs; pins carry the information.
    land = (238, 226, 192)
    shapes = [
        [(52, 84), (120, 58), (196, 72), (188, 128), (138, 146), (82, 132)],
        [(132, 156), (188, 150), (202, 196), (168, 244), (140, 206)],
        [(232, 70), (292, 52), (332, 84), (306, 124), (248, 118)],
        [(240, 132), (318, 126), (338, 178), (292, 232), (254, 196)],
        [(330, 58), (452, 48), (486, 104), (430, 152), (356, 132), (332, 96)],
        [(398, 176), (470, 168), (486, 214), (424, 232)],
    ]
    sx, sy = (x1 - x0) / 500.0, (y1 - y0) / 260.0
    for shape in shapes:
        draw.polygon([(x0 + a * sx, y0 + b * sy) for a, b in shape], fill=land)
    pins = {1: (238, 168), 2: (322, 84), 3: (112, 112), 4: (356, 126),
            5: (382, 118), 6: (330, 96), 7: (448, 122), 8: (398, 116),
            9: (262, 178), 10: (168, 202), 11: (366, 134), 12: (340, 112),
            13: (392, 130)}
    for num, (px, py) in pins.items():
        cx, cy = x0 + px * sx, y0 + py * sy
        draw.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], fill=RED, outline=PAPER, width=2)
        fnt = font(11)
        tw = draw.textlength(str(num), font=fnt)
        draw.text((cx - tw / 2, cy - 7), str(num), font=fnt, fill=(255, 255, 255))
    draw.text((x0 + 12, y1 - 38), "1 Gambia  2 Kyiv  3 Fort Hood  4 Riyadh",
              font=font(11, bold=False), fill=NAVY)
    draw.text((x0 + 12, y1 - 22), "5 Hormuz  6 Kaniv  7 Fujian  8 Reko Diq",
              font=font(11, bold=False), fill=NAVY)


def render(path="entry.png"):
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    # Masthead: dark block left, amber date block right (geometry variant).
    d.rectangle([0, 0, 706, 112], fill=NAVY)
    d.rectangle([706, 0, W, 112], fill=AMBER)
    d.text((22, 10), "THE WORLD IN ONE DAY", font=font(16), fill=AMBER)
    d.text((20, 32), "Saturday 5 December 2026", font=font(40), fill=(255, 255, 255))
    d.text((22, 82), "31 stories · 13 scenes · every claim labelled", font=font(15, bold=False),
           fill=(205, 224, 238))
    d.text((726, 12), "DATE CHECK", font=font(28), fill=NAVY)
    d.text((726, 52), "Saturday claims only", font=font(16), fill=NAVY)
    d.text((726, 80), "Friday items excluded below", font=font(13, bold=False), fill=NAVY)
    # KPI strip: seven measured numbers from the day itself.
    kx = 14
    for i, (value, label) in enumerate(KPIS):
        kw = 138 if i < 6 else 142
        fill = [TEAL, PURPLE, GREEN, RED, NAVY, (150, 84, 20), (90, 60, 140)][i]
        d.rounded_rectangle([kx, 120, kx + kw, 172], 8, fill=fill)
        d.text((kx + 10, 124), value, font=font(25), fill=(255, 255, 255))
        d.text((kx + 10, 154), label, font=font(11), fill=(255, 240, 210))
        kx += kw + 6
    # Heroes in Kyiv / Gambia / Fort Hood order, unequal widths.
    panel(d, [14, 180, 392, 420], HEROES[0], hero=True)
    panel(d, [400, 180, 716, 420], HEROES[1], hero=True)
    panel(d, [724, 180, 1010, 420], HEROES[2], hero=True)
    # Ten illustrated cards, five across, two rows.
    for i, item in enumerate(CARDS):
        col, row = i % 5, i // 5
        x = 14 + col * 200
        y = 428 + row * 128
        panel(d, [x, y, x + 192, y + 120], item)
    # Map left, ALSO list right in two columns of nine.
    world_map(d, [14, 692, 386, 982])
    d.rounded_rectangle([394, 692, 1010, 982], 10, fill=PAPER, outline=(205, 192, 168), width=2)
    d.text((406, 698), "ALSO TODAY · 14-31", font=font(16), fill=RED)
    for i, (num, line) in enumerate(ALSO):
        col, row = i // 9, i % 9
        x = 406 + col * 308
        y = 724 + row * 28
        d.ellipse([x, y, x + 20, y + 20], fill=NAVY)
        fnt = font(11)
        tw = d.textlength(str(num), font=fnt)
        d.text((x + 10 - tw / 2, y + 4), str(num), font=fnt, fill=(255, 255, 255))
        text_block(d, (x + 26, y + 1), line, font(11, bold=False), INK, 272,
                   leading=13, max_lines=2)
    # Footer with the date-check promise and sources.
    d.rectangle([0, 990, W, H], fill=NAVY)
    d.text((16, 998),
           "DATE CHECK: Fri F-16 crash, Dec 4 Papua toll and Dec 4 billionaires report excluded; only Saturday claims counted.",
           font=font(13), fill=(255, 255, 255))
    img.save(path)
    return path


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    print(render(out))
