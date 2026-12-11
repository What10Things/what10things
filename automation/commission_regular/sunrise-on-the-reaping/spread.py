"""Original native widescreen pop-up book. Diagram coordinates are in 1920x1080 space."""

import math
import random
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
INK = "#203b3a"
TEAL = "#196864"
RUST = "#a64026"
GOLD = "#d6aa58"
PAPER = "#f5ebd2"
MUTED = "#58675c"
DARK = "#183533"
LIGHT = "#fff8e8"
TITLES = [
    "The second strip",
    "Twenty-four years earlier",
    "A rule for an anniversary",
    "Names into allies",
    "Who gets the close-up?",
    "Who tells the story?",
    "Two different calendars",
    "The names in the credits",
    "A door left open",
    "Who decides?",
]
SUB = [
    "District register",
    "Games timeline",
    "Quarter Quell",
    "The alliance",
    "Framing experiment",
    "Reading Collins",
    "Publication & story order",
    "Character / performer",
    "Storytelling analogy",
    "Return to the register",
]
SOURCES = [
    "Lionsgate · Scholastic",
    "Lionsgate · Scholastic",
    "Scholastic · Catching Fire",
    "Lionsgate · official synopsis",
    "Original framing demonstration",
    "Scholastic · 6 June 2024",
    "Scholastic · Lionsgate",
    "Lionsgate · official credits",
    "Original narrative analogy",
    "Lionsgate · Scholastic",
]


@lru_cache(None)
def font(size, style="sans"):
    name = {
        "serif": "DejaVuSerif",
        "bold": "DejaVuSans-Bold",
        "sans": "DejaVuSans",
        "mono": "DejaVuSansMono",
    }[style]
    return ImageFont.truetype(name + ".ttf", size)


def tx(d, x, y, s, size=36, col=INK, style="sans", anchor="lm"):
    d.text((x, y), s, font=font(size, style), fill=col, anchor=anchor)


def rect(d, box, fill, outline=None, w=2):
    d.rectangle(tuple(map(round, box)), fill, outline, w)


def card(d, x, y, w, h, fill=PAPER):
    rect(d, (x + 7, y + 9, x + w + 7, y + h + 9), "#c2b79d")
    rect(d, (x, y, x + w, y + h), fill, "#ad9d7b")


def frame():
    im = Image.new("RGB", (W, H), DARK)
    d = ImageDraw.Draw(im)
    for i in range(26):
        y = i * 43
        d.line([(0, y), (W, y - 70)], "#20413e", 2)
    for j in (17, 11, 5, 0):
        p = "#d1bf97" if j else PAPER
        d.polygon(
            [
                (68, 83 + j),
                (806, 58 + j),
                (958, 85 + j),
                (1112, 58 + j),
                (1850, 83 + j),
                (1840, 850 + j),
                (1120, 837 + j),
                (958, 865 + j),
                (796, 837 + j),
                (78, 850 + j),
            ],
            p,
            "#b8aa8d",
        )
    for j in range(16):
        d.line(
            [(955 - j, 86), (955 - j, 858)],
            fill=(205 + j * 2, 194 + j * 2, 171 + j * 2),
            width=1,
        )
        d.line(
            [(960 + j, 86), (960 + j, 858)],
            fill=(192 + j * 3, 180 + j * 3, 156 + j * 3),
            width=1,
        )
    rng = random.Random(43)
    for _ in range(2000):
        x, y = rng.randint(90, 1830), rng.randint(95, 825)
        d.point((x, y), "#e0d3b8")
    return im


BASE = frame()
LEDGER_ID = (
    "commissioned-b0f49a9e6180d98c44dad8f562afbf81e70ef9535e04445443478d3c3bc12e70"
)
BANK = (
    Path(__file__).resolve().parents[2]
    / "popup_books"
    / "production"
    / "assets"
    / "bank"
    / "commissioned"
)


@lru_cache(None)
def ledger():
    raw = Image.open(BANK / LEDGER_ID / "art.png").convert("RGBA")
    assert raw.size == (1200, 900)
    return raw.resize((680, 510), Image.Resampling.LANCZOS)


def plate_ledger(im):
    asset = ledger()
    im.paste(asset, (150, 280), asset)


def token(d, x, y, w, color, show=True):
    if not show:
        d.rounded_rectangle(
            (x, y, x + w, y + w * 0.65), radius=4, outline="#b8aa8b", width=2
        )
        return
    d.rounded_rectangle(
        (x + 2, y + 3, x + w + 2, y + w * 0.65 + 3), radius=3, fill="#c0b49a"
    )
    d.rounded_rectangle((x, y, x + w, y + w * 0.65), radius=3, fill=color)
    d.ellipse((x + w * 0.18, y + w * 0.19, x + w * 0.28, y + w * 0.29), fill=LIGHT)
    d.line(
        [(x + w * 0.38, y + w * 0.31), (x + w * 0.82, y + w * 0.31)],
        LIGHT,
        max(1, int(w * 0.05)),
    )


def register(d, x, y, two=1, focus=False, all_rows=True):
    # Two banks of twelve rows; a row always denotes one district.
    for row in range(12):
        yy = y + row * 33
        selected = not focus or row == 11
        col = TEAL if selected else "#9db4a8"
        tx(d, x, yy + 11, f"{row+1:02d}", 20, MUTED, "mono")
        for j in range(4):
            xx = x + 67 + j * 95 + (20 if j >= 2 else 0)
            if j < 2 or two > 0:
                token(
                    d,
                    xx,
                    yy,
                    34,
                    col if j < 2 else RUST,
                    show=(j < 2 or two >= (row + 1) / 12),
                )
    tx(d, x + 58, y - 32, "USUAL RULE", 19, TEAL, "bold")
    if two > 0:
        tx(d, x + 279, y - 32, "SECOND STRIP", 19, RUST, "bold")


def large_row(d, x, y, n=4):
    tx(d, x, y, "DISTRICT 12", 25, MUTED, "mono")
    for j in range(4):
        token(d, x + j * 138, y + 40, 104, TEAL if j < 2 else RUST, j < n)


def figure(d, x, y, s, c):
    d.polygon(
        [
            (x - 50 * s, y + 110 * s),
            (x - 31 * s, y + 29 * s),
            (x - 15 * s, y + 18 * s),
            (x + 18 * s, y + 18 * s),
            (x + 32 * s, y + 27 * s),
            (x + 52 * s, y + 110 * s),
        ],
        c,
    )
    d.ellipse((x - 24 * s, y - 35 * s, x + 24 * s, y + 13 * s), c)
    d.line(
        (x + 24 * s, y + 41 * s, x + 52 * s, y + 60 * s, x + 71 * s, y + 47 * s),
        fill=c,
        width=max(2, round(s * 15)),
    )


def studio(d, x, y, zoom, label):
    card(d, x, y, 720, 348, "#e4d9bd")
    tx(d, x + 26, y + 32, label, 23, MUTED, "mono")
    clip = Image.new("RGB", (662, 244), "#c9d7c8")
    p = ImageDraw.Draw(clip)
    sc = 1 + 1.25 * float(zoom)
    for j, c in enumerate([RUST, TEAL, "#60517a"]):
        xx = 332 + (j - 1) * 220 * sc
        figure(p, xx, 92, sc, c)
    p.line((22, 92 + 45 * sc, 642, 92 + 45 * sc), "#356b94", round(13 * sc))
    for j in range(3):
        xx = 332 + (j - 1) * 220 * sc + 65 * sc
        yy = 92 + 45 * sc
        p.ellipse((xx - 8 * sc, yy - 8 * sc, xx + 8 * sc, yy + 8 * sc), "#c38e60")
    d._image.paste(clip, (x + 29, y + 64))
    rect(d, (x + 29, y + 64, x + 692, y + 307), None, INK, 3)


def door(d, x, y, opened):
    rect(d, (x + 40, y - 5, x + 334, y + 366), "#8e7052")
    rect(d, (x + 56, y + 11, x + 318, y + 348), "#76a4ad")
    edge = x + 310 - 234 * float(opened)
    d.polygon(
        [
            (x + 58, y + 15),
            (edge, y + 29 if opened else y + 15),
            (edge, y + 344),
            (x + 58, y + 344),
        ],
        "#a55837",
        "#6c442f",
    )
    if not opened:
        for yy in (y + 37, y + 201):
            rect(d, (x + 89, yy, x + 272, yy + 111), None, "#7d432e", 5)
        rect(d, (x + 253, y + 143, x + 345, y + 177), GOLD, INK, 2)
        d.ellipse((x + 280, y + 150, x + 294, y + 164), INK)
        d.polygon([(x + 287, y + 158), (x + 281, y + 170), (x + 293, y + 170)], INK)
    d.line((x + 14, y + 365, x + 370, y + 365), INK, 7)


def plate(ch, idx, line, t=1):
    im = BASE.copy()
    d = ImageDraw.Draw(im)
    low = line.lower()
    tx(d, 126, 120, "WHAT10THINGS  /  PANEM FIELD NOTES", 24, TEAL, "bold")
    tx(d, 1022, 120, f"{ch:02d}  /  {SUB[ch-1].upper()}", 24, RUST, "mono")
    tx(d, 124, 208, TITLES[ch - 1], 54, INK, "serif")
    d.line((125, 260, 884, 260), GOLD, 3)
    d.line((1017, 260, 1771, 260), GOLD, 3)
    if ch in (1, 3, 10):
        if ch == 1:
            reveal = 0 if idx < 2 else (t if idx == 2 else 1)
            if "usual rule" in low:
                reveal = t if line.startswith("Two places are filled") else 0
        else:
            reveal = 1
        focus = (
            (ch == 3 and idx in (3, 4))
            or (ch == 10 and idx < 3)
            or "single line" in low
            or "filled under" in low
        )
        if (ch == 10 and idx >= 3) or (ch == 1 and idx in (4, 5)):
            plate_ledger(im)
        else:
            register(d, 160, 352, reveal, focus)
        if ch == 1 and idx == 11:
            for j in range(4):
                tx(
                    d,
                    244 + j * 95 + (20 if j >= 2 else 0),
                    765,
                    "12",
                    26,
                    TEAL if j < 2 else RUST,
                    "bold",
                    "mm",
                )
        if ch == 3:
            tx(d, 1020, 336, "Quarter Quells", 51, INK, "serif")
            for j, v in enumerate(("25", "50", "75")):
                x = 1040 + j * 212
                card(d, x, 412, 178, 95, RUST if j == 1 else "#e0d4b5")
                tx(d, x + 89, 459, v, 51, LIGHT if j == 1 else INK, "serif", "mm")
            large_row(
                d, 1040, 599, (2 + round(2 * t)) if idx == 4 else (4 if idx >= 5 else 2)
            )
        elif ch == 10 and idx >= 5:
            head = "Whose view of the reaping?" if idx == 8 else "Who holds control?"
            tx(d, 1020, 330, head, 47, INK, "serif")
            for j, name in enumerate(("RULES", "ARENA", "NARRATIVE")):
                card(d, 1040, 404 + j * 100, 565, 74, (TEAL, "#395952", RUST)[j])
                tx(d, 1074, 441 + j * 100, name, 34, LIGHT, "bold")
            if idx in (6, 7):
                d.line((1035, 441, 853, 441, 813, 477), GOLD, 8)
                tx(d, 1050, 742, "One rule changes every row", 33, TEAL, "serif")
            if idx == 8:
                for j in range(3):
                    d.line((1613, 441 + j * 100, 1695, 542), GOLD, 5)
                d.ellipse((1675, 521, 1717, 563), RUST)
                tx(d, 1696, 542, "?", 27, LIGHT, "bold", "mm")
        else:
            large_row(d, 1040, 370, 4 if reveal >= 1 else 2)
            total = 24 + 2 * math.floor(12 * reveal)
            tx(d, 1030, 615, str(total), 137, TEAL if total == 24 else RUST, "serif")
            tx(d, 1290, 600, "tributes", 49, INK, "serif")
            tx(
                d,
                1290,
                666,
                (
                    ("12 × 2" if total == 24 else "12 × 4")
                    if total in (24, 48)
                    else "Unfolding…"
                ),
                37,
                MUTED,
                "mono",
            )
    elif ch == 2:
        for xx, game, name, sub, col in [
            (145, "50", "Haymitch", "teenage tribute", TEAL),
            (1034, "74", "Katniss", "enters the Games", RUST),
        ]:
            card(d, xx, 330, 700, 355)
            tx(d, xx + 38, 432, game, 106, col, "serif")
            tx(d, xx + 240, 420, name, 54, INK, "serif")
            tx(d, xx + 240, 504, sub, 32, MUTED)
        d.line((253, 613, 1661, 613), INK, 5)
        d.polygon([(251, 613), (278, 597), (278, 629)], INK)
        marker = 1660 - 1407 * (t if idx == 3 else 1 if idx > 3 else 0)
        d.ellipse((marker - 15, 598, marker + 15, 628), GOLD, INK, 3)
        tx(d, 960, 717, "24 YEARS BETWEEN GAMES", 35, INK, "bold", "mm")
        if idx >= 4:
            tx(d, 179, 546, "Age 16   ·   Joseph Zada", 29, TEAL, "bold")
        if idx in (6, 7):
            tx(d, 1052, 550, "24 years between events", 31, RUST, "bold")
            d.line((179, 570, 287, 570), GOLD, 5)
    elif ch == 4:
        for x, n, f, col in [
            (145, "Haymitch", "Abernathy", TEAL),
            (1035, "Maysilee", "Donner", RUST),
        ]:
            card(d, x, 356, 718, 313, col)
            tx(d, x + 42, 445, n, 69, LIGHT, "serif")
            tx(d, x + 42, 555, f, 71, LIGHT, "serif")
        if idx >= 4:
            end = 860 + 175 * (t if "join" in low else 1)
            d.line((861, 520, end, 520), GOLD, 15)
        if idx >= 3:
            tx(d, 1050, 725, "Played by Mckenna Grace", 32, MUTED)
        if idx >= 5:
            tx(d, 180, 725, "An alliance", 33, TEAL, "bold")
        if idx >= 7:
            card(d, 730, 702, 264, 61, "#d9d1b8")
            tx(d, 862, 732, "Other allies", 27, INK, "serif", "mm")
            d.line((949, 530, 862, 701), GOLD, 5)
    elif ch == 5:
        studio(d, 130, 355, False, "WIDE VIEW")
        zoom = t if idx == 3 else (1 - t if idx == 5 else (1 if idx >= 4 else 0))
        studio(d, 1020, 355, zoom, "CLOSE-UP" if zoom else "WIDE VIEW")
        if idx == 4:
            tx(d, 1380, 742, "Only one hand in view", 31, TEAL, "bold", "mm")
        if idx == 5:
            tx(d, 1380, 742, "Three hands in the wide frame", 31, TEAL, "bold", "mm")
        if idx == 7:
            tx(d, 960, 752, "Original paper demonstration", 32, TEAL, "bold", "mm")
        if idx == 8:
            tx(d, 476, 744, "The whole event", 32, TEAL, "bold", "mm")
            tx(d, 1373, 744, "A selected detail", 32, RUST, "bold", "mm")
        if "headline" in low or idx > 6:
            tx(d, 476, 311, "Together", 43, TEAL, "serif", "mm")
            tx(d, 1373, 311, "Alone?", 43, RUST, "serif", "mm")
    elif ch == 6:
        tx(d, 154, 350, "Suzanne Collins", 55, INK, "serif")
        tx(d, 156, 435, "cites David Hume", 42, TEAL, "serif")
        if idx < 3:
            tx(d, 154, 578, "Why do the many", 43, INK, "serif")
            tx(d, 154, 641, "follow the few?", 48, RUST, "serif")
        elif idx == 3:
            tx(d, 154, 578, "Propaganda", 48, RUST, "serif")
            tx(d, 154, 646, "Who chooses the story?", 43, INK, "serif")
        else:
            tx(d, 154, 578, "One decision", 47, TEAL, "serif")
            tx(d, 154, 646, "Twelve district rows", 44, INK, "serif")
        card(d, 1120, 300, 548, 75, TEAL)
        tx(d, 1394, 337, "ONE RULE", 34, LIGHT, "bold", "mm")
        d.line((1387, 379, 1387, 409), GOLD, 6)
        for j in range(12):
            y = 418 + j * 29
            rect(d, (1122, y, 1668, y + 26), "#e6d9bb" if j % 2 == 0 else "#eee4cb")
            tx(d, 1140, y + 13, f"District {j+1:02d}", 18, INK, "mono")
            for k in range(4):
                token(d, 1431 + 46 * k, y + 3, 27, TEAL if k < 2 else RUST)
        if idx >= 4:
            pts = [(1705, 732), (1705, 423)] if idx == 4 else [(1705, 423), (1705, 732)]
            d.line(pts, GOLD, 8)
            px, py = pts[-1]
            hh = 20 if idx == 4 else -20
            d.polygon([(px, py), (px - 10, py + hh), (px + 10, py + hh)], GOLD)
    elif ch == 7:
        tx(d, 146, 325, "On the shelf", 43, INK, "serif")
        tx(d, 1025, 325, "Inside the story", 43, INK, "serif")
        items = [
            ("2008", "The Hunger Games"),
            ("2009", "Catching Fire"),
            ("2010", "Mockingjay"),
            ("2020", "The Ballad of Songbirds and Snakes"),
            ("2025", "Sunrise on the Reaping"),
        ]
        for j, (v, n) in enumerate(items):
            if (j >= 3 and idx < 4) or (j >= 1 and idx < 3):
                continue
            y = 383 + j * 65
            card(
                d,
                150,
                y,
                698,
                51,
                ("#e1d5bc", "#e7dabc", "#d8d2ba", "#e7dabc", "#c3d5ca")[j],
            )
            tx(d, 168, y + 26, v, 25, INK, "mono")
            tx(d, 270, y + 26, n, 26, INK)
        tx(d, 1070, 455, "50", 95, TEAL, "serif")
        tx(d, 1510, 455, "74", 95, RUST, "serif")
        d.line((1100, 554, 1620, 554), INK, 5)
        d.polygon([(1626, 554), (1597, 541), (1597, 567)], INK)
        tx(d, 1060, 620, "Haymitch", 32, INK)
        tx(d, 1505, 620, "Katniss", 32, INK)
        if idx >= 7:
            marker = 1100 + 520 * (t if idx == 7 else 1)
            d.ellipse((marker - 13, 541, marker + 13, 567), GOLD, INK, 2)
        if idx == 8:
            d.line((835, 668, 835, 390), RUST, 4)
            d.polygon([(835, 388), (821, 409), (848, 409)], RUST)
        if idx >= 4:
            tx(d, 150, 740, "5th book  ·  18 March 2025", 30, TEAL, "bold")
        if idx in (5, 6):
            tx(d, 1030, 705, "6th film  ·  20 November 2026", 30, RUST, "bold")
            tx(d, 1030, 760, "Directed by Francis Lawrence", 30, INK)
    elif ch == 8:
        tx(d, 154, 328, "Performer", 43, INK, "serif")
        tx(d, 1032, 328, "Character", 43, INK, "serif")
        for j, (actor, role) in enumerate(
            [
                ("Ralph Fiennes", "President Snow"),
                ("Elle Fanning", "Effie Trinket"),
                ("Jesse Plemons", "Plutarch Heavensbee"),
            ]
        ):
            y = 418 + j * 110
            active = actor.lower() in low or ("snow" in low and j == 0)
            for x, s in [(150, actor), (1030, role)]:
                card(d, x, y, 705, 76, TEAL if active else "#e8ddc2")
                tx(d, x + 34, y + 37, s, 39, LIGHT if active else INK, "serif")
            if active:
                d.line((858, y + 38, 1028, y + 38), GOLD, 8)
    elif ch == 9:
        for x, op, s in [(140, False, "Later"), (1027, True, "Earlier")]:
            tx(d, x + 30, 330, s, 43, RUST if op else TEAL, "serif")
            if not op or idx >= 3:
                door(d, x + 110, 395, (t if idx == 3 else 1) if op else 0)
            else:
                tx(d, x + 90, 548, "What came before?", 41, MUTED, "serif")
        if idx == 2:
            d.ellipse((495, 519, 580, 604), outline=GOLD, width=6)
        if idx == 4:
            tx(d, 806, 474, "Who?", 45, INK, "serif", "mm")
            tx(d, 806, 551, "Why?", 45, INK, "serif", "mm")
        if idx == 5:
            d.line((702, 577, 1102, 577), GOLD, 7)
            tx(d, 906, 512, "The gap", 36, INK, "serif", "mm")
        if idx == 6:
            tx(d, 171, 777, "The mentor", 31, TEAL, "bold")
            tx(d, 1058, 777, "The teenage tribute", 31, RUST, "bold")
    tx(d, 130, 806, SOURCES[ch - 1], 21, MUTED)
    tx(d, 1770, 804, "SUNRISE ON THE REAPING", 20, MUTED, "mono", "rm")
    return im


def thumbnail():
    im = BASE.copy()
    d = ImageDraw.Draw(im)
    tx(d, 135, 185, "WHAT10THINGS", 30, TEAL, "bold")
    tx(d, 128, 389, "WHY 48?", 137, INK, "bold")
    tx(d, 136, 600, "24", 117, TEAL, "serif")
    d.line((352, 599, 537, 599), GOLD, 14)
    d.polygon([(560, 599), (516, 571), (516, 627)], GOLD)
    tx(d, 598, 600, "48", 117, RUST, "serif")
    asset = ledger().resize((737, 553), Image.Resampling.LANCZOS)
    im.paste(asset, (1027, 206), asset)
    return im.resize((1280, 720), Image.Resampling.LANCZOS)
