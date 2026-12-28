"""Draw the pictures that must be counted right: numbers as blocks (units, rods of ten, sheets of
a hundred, cubes of a thousand), days, weeks and years as boxes, clock times and compass
points. Image models can't count or tell left from right.

    python scripts/pictures/counts.py LIST.tsv WORKDIR

Draws the words of LIST.tsv it knows, under the names generate.py uses (which then skips them).
"""
import math, re, sys
from pathlib import Path

from PIL import Image, ImageDraw

from generate import name, rows

PAPER, INK, FILL, GLOW, PALE = "#FEF9E7", "#4A1F1A", "#F0A46C", "#E5473C", "#FBE3C4"
S = 1536  # drawn at twice the size, then reduced
DIGITS = {c: i for i, c in enumerate("零一二三四五六七八九")} | {"两": 2}
UNITS = {"十": 10, "百": 100, "千": 1000}
DAYS = {"星期一": 1, "星期二": 2, "星期三": 3, "星期四": 4, "星期五": 5, "星期六": 6}
WEEKS = {"上个星期": 0, "这个星期": 1, "下个星期": 2, "上周": 0, "下周": 2}
ROWS = {"星期": range(7), "周": range(7), "工作日": range(5)}
NEAR = {"前天": -2, "昨天": -1, "明天": 1, "后天": 2, "前年": -2, "后年": 2}  # from today or this year
CLOCKS = {"两点": (2, 0), "半个小时": (6, 0.5), "刻": (12, 0.25)}  # hour hand, part of the hour filled
POINTS = {"北": 0, "东北": 45, "东": 90, "东南": 135, "南": 180, "南边": 180, "西南": 225, "西": 270, "西北": 315}


def value(word):
    word = word.split("/")[0].strip()
    if not re.fullmatch("[零一二三四五六七八九两十百千]+", word) or word == "零":
        return None
    total, digit = 0, 0
    for c in word:
        if c in UNITS:
            total += (digit or 1) * UNITS[c]
            digit = 0
        else:
            digit = DIGITS[c]
    return total + digit


def block(kind, u):
    """One block as a list of (x, y, w, h) cells and its width and height, in cells of size u."""
    w, h = {1: (1, 1), 10: (1, 10), 100: (10, 10), 1000: (13, 13)}[kind]
    return w * u, h * u


def draw_block(d, kind, x, y, u):
    line = max(2, int(u / 9))
    if kind == 1000:  # a cube: ten sheets deep
        k, side = 3 * u, 10 * u
        d.polygon([(x, y + k), (x + k, y), (x + k + side, y), (x + side, y + k)], fill=PALE, outline=INK, width=line)
        d.polygon([(x + side, y + k), (x + side + k, y), (x + side + k, y + side), (x + side, y + k + side)], fill="#D98A52", outline=INK, width=line)
        y, kind = y + k, 100
    cols, high = {1: (1, 1), 10: (1, 10), 100: (10, 10)}[kind]
    for i in range(cols):
        for j in range(high):
            d.rectangle([x + i * u, y + j * u, x + (i + 1) * u, y + (j + 1) * u], fill=FILL, outline=INK, width=line)


def number(d, n):
    groups = [(k, n // k % 10) for k in (1000, 100, 10, 1) if n // k % 10]
    if n <= 10:  # small numbers: big round dots
        groups, cols = [], {1: 1, 2: 2, 3: 3, 4: 2}.get(n, 5 if n > 6 else 3)
        lines = -(-n // cols)
        r = min(S * 0.8 / cols, S * 0.8 / lines) * 0.4
        step = r / 0.4
        for i in range(n):
            row = i // cols
            inrow = min(cols, n - row * cols)
            cx = S / 2 + (i % cols - (inrow - 1) / 2) * step
            cy = S / 2 + (row - (lines - 1) / 2) * step
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=FILL, outline=INK, width=14)
        return
    # each kind of block on a shelf of its own, all to one scale
    per = {1000: 5, 100: 5, 10: 10, 1: 10}

    def layout(u):
        gap, y, out = u * 1.2, 0, []
        for k, count in groups:
            w, h = block(k, u)
            for line in range(-(-count // per[k])):
                here = min(per[k], count - line * per[k])
                out.append((k, here, w, h, y, here * w + (here - 1) * gap))
                y += h + gap
        return gap, y - gap, max(o[5] for o in out), out

    u = 90.0
    while True:
        gap, high, wide, out = layout(u)
        if high <= S * 0.86 and wide <= S * 0.86:
            break
        u *= 0.97
    top = (S - high) / 2
    for k, here, w, h, y, across in out:
        for i in range(here):
            draw_block(d, k, (S - across) / 2 + i * (w + gap), top + y, u)


def boxes(d, y, size, lit, x0=None):
    gap = size * 0.18
    x = (S - 7 * size - 6 * gap) / 2
    for i in range(7):
        d.rounded_rectangle([x, y, x + size, y + size], size * 0.16, fill=GLOW if i in lit else PALE, outline=INK, width=12)
        x += size + gap


def near(d, offset, year):
    """Five days (a sun in each) or years (twelve months in each), the present one marked below."""
    w, gap = 230, 40
    h = 300 if year else 230
    for i in range(5):
        x, y = (S - 5 * w - 4 * gap) / 2 + i * (w + gap), S / 2 - h / 2
        lit = i == offset + 2
        d.rounded_rectangle([x, y, x + w, y + h], 34, fill=GLOW if lit else PALE, outline=INK, width=12)
        ink = PAPER if lit else FILL
        if year:
            d.line([x + 6, y + 64, x + w - 6, y + 64], fill=INK, width=12)
            for m in range(12):
                a, b = x + 36 + m % 3 * 58, y + 90 + m // 3 * 48
                d.rectangle([a, b, a + 40, b + 32], fill=ink)
        else:
            cx, cy = x + w / 2, y + h / 2
            for k in range(8):
                c, s = math.cos(k * math.pi / 4), math.sin(k * math.pi / 4)
                d.line([cx + 58 * c, cy + 58 * s, cx + 80 * c, cy + 80 * s], fill=ink, width=14)
            d.ellipse([cx - 42, cy - 42, cx + 42, cy + 42], fill=ink)
    y = S / 2 + h / 2 + 40
    d.polygon([(S / 2, y), (S / 2 - 50, y + 80), (S / 2 + 50, y + 80)], fill=INK)


def clock(d, hour, part):
    c, R = S / 2, S * 0.4
    d.ellipse([c - R, c - R, c + R, c + R], fill="white", outline=INK, width=26)

    def at(turn, r):
        return c + r * math.sin(turn * 2 * math.pi), c - r * math.cos(turn * 2 * math.pi)

    if part:
        d.pieslice([c - R * 0.8, c - R * 0.8, c + R * 0.8, c + R * 0.8], -90, -90 + 360 * part, fill=FILL)
    for i in range(12):
        d.line([at(i / 12, R * 0.84), at(i / 12, R * 0.93)], fill=INK, width=26 if i % 3 == 0 else 14)
    if part:  # one hand, round from the top
        d.line([at(0, 0), at(0, R * 0.8)], fill=INK, width=16)
        d.line([at(0, 0), at(part, R * 0.8)], fill=GLOW, width=30)
    else:
        d.line([at(0, 0), at(hour / 12, R * 0.5)], fill=GLOW, width=44)
        d.line([at(0, 0), at(0, R * 0.76)], fill=INK, width=26)
    d.ellipse([c - 34, c - 34, c + 34, c + 34], fill=INK)


def compass(d, angle):
    """A compass rose, north at the top, the direction meant in red."""
    c, R = S / 2, S * 0.42
    d.ellipse([c - R, c - R, c + R, c + R], fill="white", outline=INK, width=26)

    def at(deg, r):
        return c + r * math.sin(math.radians(deg)), c - r * math.cos(math.radians(deg))

    for deg in sorted(range(0, 360, 45), key=lambda x: (x == angle, x % 90 == 0)):
        lit = deg == angle
        long = R * (0.9 if lit else 0.72 if deg % 90 == 0 else 0.48)
        d.polygon([at(deg, long), at(deg + 45, R * 0.2), at(0, 0), at(deg - 45, R * 0.2)],
                  fill=GLOW if lit else PALE, outline=INK, width=10)
    d.ellipse([c - 40, c - 40, c + 40, c + 40], fill=INK)


def draw(word):
    n = value(word)
    if n is None and not any(word in known for known in (DAYS, WEEKS, ROWS, NEAR, CLOCKS, POINTS, ("中部",))):
        return None
    im = Image.new("RGB", (S, S), PAPER)
    d = ImageDraw.Draw(im)
    if word in DAYS:
        boxes(d, S / 2 - 85, 170, {DAYS[word] - 1})
    elif word in ROWS:
        boxes(d, S / 2 - 85, 170, set(ROWS[word]))
    elif word in NEAR:
        near(d, NEAR[word], word.endswith("年"))
    elif word in CLOCKS:
        clock(d, *CLOCKS[word])
    elif word == "中部":  # one shape, its middle part filled
        d.rounded_rectangle([S * 0.08, S * 0.3, S * 0.92, S * 0.7], 60, fill=PALE, outline=INK, width=16)
        d.rectangle([S * 0.36, S * 0.3, S * 0.64, S * 0.7], fill=GLOW, outline=INK, width=16)
    elif word in POINTS:
        compass(d, POINTS[word])
    elif word in WEEKS:
        for i in range(3):
            boxes(d, S / 2 - 85 + (i - 1) * 300, 170, set(range(7)) if i == WEEKS[word] else set())
        d.polygon([(40, S / 2 - 40), (40, S / 2 + 40), (100, S / 2)], fill=INK)  # this week
    else:
        number(d, n)
    return im.resize((768, 768), Image.LANCZOS)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for hanzi, _, _, pinyin in rows(sys.argv[1]):
        im = draw(hanzi)
        if im:
            im.save(Path(sys.argv[2]) / f"{name(hanzi, pinyin)}.png")
            print(hanzi, end=" ")
