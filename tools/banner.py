"""Generates the pixel-art banner, divider and project cards for the GitHub profile.

Usage: python tools/banner.py assets
"""
import os
import math
import random
import sys
import textwrap

W, H = 900, 260
P = 4  # size of one "pixel"

NIGHT = ["#05061a", "#080824", "#0c0a2c", "#120b33", "#190b33", "#220a2e", "#2c0826", "#36071c"]
SKY = ["#070b18", "#0a0f20", "#0c1226", "#0e152c", "#111833", "#141b39"]
RED, BLUE, INK = "#e62429", "#1e4fd8", "#05070f"
TEXT, SUB = "#eef1ff", "#8e9bd0"

FONT = {
    'A': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    'B': ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    'C': ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    'D': ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    'F': ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    'G': ["01111", "10000", "10000", "10011", "10001", "10001", "01111"],
    'H': ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    'I': ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    'J': ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    'K': ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    'L': ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    'M': ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    'N': ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    'O': ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    'P': ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    'Q': ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    'R': ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    'S': ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    'T': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    'U': ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    'V': ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    'W': ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    'Y': ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    '4': ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    '2': ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    '/': ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    ' ': ["00000"] * 7,
}

# Spider-Man, drawn upright; flipped so he hangs from his web.
SPIDEY = [
    "....KKKKK....",
    "..KKRRRRRKK..",
    ".KRRRRRRRRRK.",
    ".KRKKRRRKKRK.",
    ".KKWWKRKWWKK.",
    ".KWWWKRKWWWK.",
    ".KRWWKRKWWRK.",
    "..KRRRRRRRK..",
    "...KKRRRKK...",
    "..KKRRRRRKK..",
    ".KRRBRRRBRRK.",
    "KRRKBBRBBKRRK",
    "KRKKBBRBBKKRK",
    "KRK.KBRBK.KRK",
    "KKK.KRRRK.KKK",
    "....KRRRK....",
    "....KBBBK....",
    "...KBBKBBK...",
    "...KBK.KBK...",
    "...KRK.KRK...",
    "...KKK.KKK...",
]
SPIDEY_COLORS = {"K": INK, "R": RED, "B": BLUE, "W": "#ffffff"}

# Spider emblem from the suit, used on the divider.
LOGO = [
    "R.........R",
    ".R...R...R.",
    "..R.RRR.R..",
    "RR.RRRRR.RR",
    "...RRRRR...",
    "RR.RRRRR.RR",
    "..R.RRR.R..",
    ".R..RRR..R.",
    "R....R....R",
]

PROJECTS = {
    "rafeeq": ("RAFEEQ",
               "Educational platform connecting parents, teachers and schools for children with learning difficulties.",
               "React Native · TypeScript · Strapi"),
    "sudoku": ("SUDOKU SOLVER",
               "Reads a sudoku from a photo with OpenCV + Tesseract OCR and solves it with backtracking.",
               "Python · OpenCV · OCR"),
}


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"{extra}/>'


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def text(s, x, y, scale, fill):
    out = []
    for i, ch in enumerate(s):
        for r, row in enumerate(FONT[ch]):
            for c, bit in enumerate(row):
                if bit == "1":
                    out.append(rect(x + (i * 6 + c) * scale, y + r * scale, scale, scale, fill))
    return out


def ctext(s, y, scale, fill, shadow=None):
    x = (W - text_width(s, scale)) // 2
    out = text(s, x + scale, y + scale, scale, shadow) if shadow else []
    return out + text(s, x, y, scale, fill)


def sprite(rows, x, y, colors, p=P):
    return [rect(x + c * p, y + r * p, p, p, colors[ch])
            for r, row in enumerate(rows) for c, ch in enumerate(row) if ch in colors]


def line(x0, y0, x1, y1, p, fill, extra=""):
    """Pixel line on a p-sized grid (Bresenham)."""
    x0, y0, x1, y1 = x0 // p, y0 // p, x1 // p, y1 // p
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err, out = dx + dy, []
    while True:
        out.append(rect(x0 * p, y0 * p, p, p, fill, extra))
        if x0 == x1 and y0 == y1:
            return out
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def corner_web():
    angles = [math.radians(a) for a in (10, 30, 50, 70, 88)]
    out = []
    for a in angles:
        out += line(0, 0, int(150 * math.cos(a)), int(130 * math.sin(a)), 2, "#d9def5", ' opacity=".35"')
    for r in (40, 80, 120):
        pts = [(int(r * math.cos(a)), int(r * .87 * math.sin(a))) for a in angles]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            out += line(x0, y0, x1, y1, 2, "#d9def5", ' opacity=".25"')
    return out


def banner():
    rnd = random.Random(42)
    out = []

    band = H // len(NIGHT) + 1
    for i, col in enumerate(NIGHT):
        out.append(rect(0, i * band, W, band, col))

    # stars
    for _ in range(46):
        x, y = rnd.randrange(0, W // P) * P, rnd.randrange(0, 170 // P) * P
        if x > 720 and y < 110:  # keep the moon area clear
            continue
        if x < 160 and y < 140:  # keep the web clear
            continue
        if 150 < x < 750 and 70 < y < 180:  # keep the text clear
            continue
        size = P if rnd.random() < .8 else P * 2
        cls = f' class="tw{rnd.randint(1, 3)}"' if rnd.random() < .4 else ""
        out.append(rect(x, y, size, size, "#ffffff", cls))

    # crescent moon
    mx, my, r = 790, 62, 8
    for gy in range(-r, r + 1):
        for gx in range(-r, r + 1):
            inside = gx * gx + gy * gy <= r * r
            bite = (gx - 4) ** 2 + (gy + 2) ** 2 <= (r - 1) ** 2
            if inside and not bite:
                out.append(rect(mx + gx * P, my + gy * P, P, P, "#f3edd0"))

    # skyline: buildings, antennas with blinking red tips, glowing windows
    x, windows = 0, []
    while x < W:
        bw = rnd.choice([8, 10, 12, 14, 16]) * P
        bh = rnd.choice([8, 10, 11, 13, 15, 17]) * P
        top = H - bh
        out.append(rect(x, top, bw, bh, "#07030f"))
        if rnd.random() < .3:
            out.append(rect(x + bw // 2 - P, top - 4 * P, 2 * P, 4 * P, "#07030f"))
            out.append(rect(x + bw // 2 - P, top - 5 * P, 2 * P, P, RED, ' class="tw1"'))
        for wy in range(top + 3 * P, H - 2 * P, 4 * P):
            for wx in range(x + 2 * P, x + bw - 2 * P, 3 * P):
                if rnd.random() < .22:
                    cls = rnd.choice(["tw1", "tw2", "tw3", "", "", ""])
                    windows.append(rect(wx, wy, P, 2 * P, "#ffd36b", f' class="{cls}"' if cls else ""))
        x += bw
    out += windows

    out += corner_web()

    # Spider-Man hanging from a web line, swaying gently
    sx, drop = 64, 96
    hang = list(reversed(SPIDEY))
    web_x = sx + 6 * P + P // 2 - 1
    out.append('<g class="sway">')
    out.append(rect(web_x, 0, 2, drop, "#d9def5", ' opacity=".8"'))
    out += sprite(hang, sx, drop, SPIDEY_COLORS)
    # spider-sense: short lines around the head that flash now and then
    out.append('<g class="sense">')
    for cx, cy in [(-2, 12), (-3, 11), (-2, 16), (-3, 16), (-2, 20), (-3, 21),
                   (14, 12), (15, 11), (14, 16), (15, 16), (14, 20), (15, 21)]:
        out.append(rect(sx + cx * P, drop + cy * P, P, P, "#ffffff"))
    out.append("</g>")
    out.append("</g>")

    # name + role
    out += ctext("ABDALLAH", 82, 7, TEXT, shadow=RED)
    out += ctext("SOFTWARE ENGINEER / 42 AMMAN", 150, 3, SUB)

    style = (
        "<style>"
        ".tw1{animation:tw 2.4s steps(2) infinite}"
        ".tw2{animation:tw 3.1s steps(2) infinite .7s}"
        ".tw3{animation:tw 1.9s steps(2) infinite 1.2s}"
        "@keyframes tw{50%{opacity:.2}}"
        f".sway{{transform-box:view-box;transform-origin:{web_x + 1}px 0;"
        "animation:sway 5s ease-in-out infinite}"
        "@keyframes sway{0%,100%{transform:rotate(2.5deg)}50%{transform:rotate(-2.5deg)}}"
        ".sense{opacity:0;animation:sense 6s steps(1) infinite}"
        "@keyframes sense{0%,80%{opacity:0}82%,96%{opacity:1}}"
        "</style>"
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'shape-rendering="crispEdges">{style}'
        f'<clipPath id="c"><rect width="{W}" height="{H}" rx="14"/></clipPath>'
        f'<g clip-path="url(#c)">{"".join(out)}</g></svg>\n'
    )


def divider():
    h, p = 24, 2
    lw, lh = len(LOGO[0]) * p, len(LOGO) * p
    gap = lw // 2 + 10
    out = [rect(0, h // 2 - 1, W // 2 - gap, 2, "#2a3358"),
           rect(W // 2 + gap, h // 2 - 1, W // 2 - gap, 2, "#2a3358")]
    out += sprite(LOGO, (W - lw) // 2, (h - lh) // 2, {"R": RED}, p=p)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" '
        f'shape-rendering="crispEdges">{"".join(out)}</svg>\n'
    )


HEADERS = ["ABOUT", "CURRENTLY", "PROJECTS", "STACK", "STATS", "CONTRIBUTIONS", "CONTACT"]


def header(label):
    h, pad, p, scale = 34, 10, 2, 3
    lw, lh = len(LOGO[0]) * p, len(LOGO) * p
    tx = pad + lw + 10
    w = tx + text_width(label, scale) + scale + pad
    ty = (h - 7 * scale) // 2
    out = sprite(LOGO, pad, (h - lh) // 2, {"R": RED}, p=p)
    out += text(label, tx + scale, ty + scale, scale, RED)
    out += text(label, tx, ty, scale, TEXT)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'shape-rendering="crispEdges"><rect width="{w}" height="{h}" rx="6" fill="{SKY[1]}"/>'
        f'{"".join(out)}</svg>\n'
    )


def card(title, desc, tags):
    w, h = 440, 120
    rnd = random.Random(title)
    font = 'font-family="ui-monospace,SFMono-Regular,Consolas,monospace"'
    px = [rect(0, 0, w, h, SKY[1]), rect(0, 0, 4, h, RED)]
    for _ in range(14):
        x, y = rnd.randrange(260, w - 8), rnd.randrange(6, 40)
        px.append(rect(x - x % 2, y - y % 2, 2, 2, "#cfd8ff", ' opacity=".6"'))
    px += text(title, 23, 21, 3, RED)
    px += text(title, 20, 18, 3, TEXT)
    words = [f'<text x="20" y="{64 + i * 17}" fill="#c9d1d9" font-size="12.5" {font}>{ln}</text>'
             for i, ln in enumerate(textwrap.wrap(desc, 52))]
    words.append(f'<text x="20" y="{h - 14}" fill="{SUB}" font-size="11" {font}>{tags}</text>')
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
        f'<clipPath id="c"><rect width="{w}" height="{h}" rx="10"/></clipPath>'
        f'<g clip-path="url(#c)"><g shape-rendering="crispEdges">{"".join(px)}</g>{"".join(words)}</g></svg>\n'
    )


if __name__ == "__main__":
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "assets"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "banner.svg"), "w") as f:
        f.write(banner())
    with open(os.path.join(out_dir, "divider.svg"), "w") as f:
        f.write(divider())
    for slug, project in PROJECTS.items():
        with open(os.path.join(out_dir, f"project-{slug}.svg"), "w", encoding="utf-8") as f:
            f.write(card(*project))
    for label in HEADERS:
        with open(os.path.join(out_dir, f"h-{label.lower()}.svg"), "w") as f:
            f.write(header(label))
    print("wrote banner, divider, headers and project cards to", out_dir)
