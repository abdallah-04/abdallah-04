"""Generates the profile's pixel art: banner, intro caption boxes, section headers,
divider and project cards.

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
CARD = "#120b33"  # headers and cards, matches a band of NIGHT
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
    '-': ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    '.': ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    'X': ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    '{': ["00110", "00100", "00100", "01000", "00100", "00100", "00110"],
    '}': ["01100", "00100", "00100", "00010", "00100", "00100", "01100"],
    '[': ["01110", "01000", "01000", "01000", "01000", "01000", "01110"],
    ']': ["01110", "00010", "00010", "00010", "00010", "00010", "01110"],
    '"': ["01010", "01010", "00000", "00000", "00000", "00000", "00000"],
    ',': ["00000", "00000", "00000", "00000", "01100", "00100", "01000"],
    ':': ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
    ';': ["00000", "01100", "01100", "00000", "01100", "00100", "01000"],
    '=': ["00000", "00000", "11111", "00000", "11111", "00000", "00000"],
    '@': ["01110", "10001", "10111", "10101", "10111", "10000", "01110"],
    '&': ["01100", "10010", "10100", "01000", "10101", "10010", "01101"],
    '/': ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    ' ': ["00000"] * 7,
}

# Spider-Man hanging upside-down on his web (G = web thread through the body).
SPIDEY = [
    '.......KGK.......',
    '......KRGRK......',
    '....KKKRGRKKK....',
    '...KRRRGGGRRRK...',
    '..KRRRRGGGRRRRK..',
    '.KBBBRKKGKKRBBBK.',
    'KBBBBKRRKRRKBBBBK',
    'KBBBKRRRKRRRKBBBK',
    '.KBKRRBKRKBRRKBK.',
    '..KRRBKBRBKBRRK..',
    '.KRRRKBRRRBKRRRK.',
    '.KRRRRKKKKKRRRRK.',
    '..KRKKRRRRRKKRK..',
    '...KRRRRRRRRRK...',
    '..KRRRRRRRRRRRK..',
    '.KRKKKKRRRKKKKRK.',
    '.KKWWWWKRKWWWWKK.',
    '.KWWWWWWKWWWWWWK.',
    '.KWWWWWWKWWWWWWK.',
    '.KWWWWWWKWWWWWWK.',
    '.KWWWWWKRKWWWWWK.',
    '.KKWWWKRRRKWWWKK.',
    '.KRKKKRRRRRKKKRK.',
    '..KRRRRRRRRRRRK..',
    '...KRRRRRRRRRK...',
    '....KKRRRRRKK....',
    '......KKKKK......',
]
THREAD = "#c9cede"
SPIDEY_COLORS = {"K": INK, "R": RED, "B": BLUE, "W": "#e8e8ee", "G": THREAD}

# Spider emblem from the suit (R = red, D = dark-red outline), scaled to fit where it is used.
LOGO = [
    '........D..........................................................D........',
    '........DD........................................................DD........',
    '........DRDD....................................................DDRD........',
    '........DRRDD..................................................DDRRD........',
    '........DRRDD..................................................DRRRD........',
    '........DRRRD..................................................DRRRD........',
    '........DRRRD..................................................DRRRD........',
    '........DRRRD..................................................DRRRD........',
    '........DRRDD.....D......................................D.....DRRRD........',
    '........DRRRD.....RDD..................................DDR.....DRRRD........',
    '........DRRRD.....DRDD................................DDRD.....DRRRD........',
    '........DRRRD.....DRRD................................DRRD.....DRRRD........',
    '........DRRRD.....DRRD................................DRRD.....DRRRD........',
    '........DRRRD.....DRRD................................DRRD.....DRRRD........',
    '........DRRRD.....DRRD................................DRRD.....DRRDD........',
    '........DRRRD.....DRRD................................DRRD.....DRRDD........',
    '........DRRRD.....DRRD................................DRRD.....DRRDD........',
    '........DRRRD.....DRRD................................DRRD.....DRRDD........',
    '........DRRRD.....DRRD................................DRRD.....DRRRD........',
    '........DRRRD.....DRRD................................DRRD.....DRRRD........',
    '........DRRRD.....DRRD................................DRRD.....DRRRD........',
    '........DRRRD.....DRRD................................DRRD.....DRRRD........',
    '........DRRRD.....DRRD................................DRRD.....DRRRD........',
    '........DRRRD.....DRRRD..............................DRRRD.....DRRRD........',
    '........DRRRD.....DRRRRDD..........DDDDDD..........DDRRRRD.....DRRRD........',
    '........DRRRRD....DRRRRRRD.......DDRRRRRRDD.......DRRRRRRD....DRRRRD........',
    '........DDRRRRDD...DDRRRRRD.....DRRRRRRRRRRD.....DRRRRRDD...DDRRRRRD........',
    '........DDDRRRRRD....DRRRRD....DRRRRRRRRRRRRD....DRRRDD....DRRRRRDDD........',
    '..........DDRRRRRDD...DRRRD...DRRRRRRRRRRRRRRD...DRRRD...DDRRRRRDD..........',
    '............DDRRRRRD..DRRRD..DRRRRRRRRRRRRRRRDD..DRRDD..DRRRRRDD............',
    '.............DDRRRRD..DRRRD..DRRRRRRRRRRRRRRRRD..DRRDD..DRRRRDD.............',
    '...............DDRRD..DRRRD.DRRRRRRRRRRRRRRRRRRD.DRRDD..DRRDD...............',
    '................DRRD..DRRRD.DRRRRRRRRRRRRRRRRRDD.DRRDD..DRRD................',
    '..............DDRRRD..DRRRD.DRRRRRRRRRRRRRRRRRDD.DRRDD..DRRRDD..............',
    '............DDRRRRRD..DRRRD.DRRRRRRRRRRRRRRRRRDD.DRRDD..DRRRRRDD............',
    '...........DRRRRRDDD..DRRRD.DRRRRRRRRRRRRRRRRRDD.DRRDD..DDDRRRRRD...........',
    '.........DDRRRRRDD...DDRRRD..DRRRRRRRRRRRRRRRDD..DRRRDD...DDDRRRRDD.........',
    '.......DDRRRRRDD....DRRRRRD..DRRRRRRRRRRRRRRRDD..DRRRRRD....DDRRRRRDD.......',
    '.....DDRRRRRDD....DDRRRRDDD...DRRRRRRRRRRRRRDD...DDDDRRRDD....DDRRRRRDD.....',
    '...DDRRRRRDDD....DRRRRRDD.....DRRRRRRRRRRRRRDD.....DDDRRRRD....DDDRRRRRDD...',
    '..DRRRRRRDD....DDRRRRDD.....DDRRRRRRRRRRRRRRRRDD.....DDRRRRDD....DDRRRRRRD..',
    'DDRRRRRDD....DDRRRRRDD.....DRRRRRRRRRRRRRRRRRRRRD.....DDDRRRRDD....DDRRRRRDD',
    'DRRRRDD....DDRRRRDDD.....DDRRRRRRRRRRRRRRRRRRRRRRDD.....DDDRRRRDD....DDRRRRD',
    'DRRRDD....DRRRRRRD.....DDRRRRRRRRRRRRRRRRRRRRRRRRRRDD.....DRRRRRRD....DDRRRD',
    'DRRRD.....DRRRDDD.....DRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRD.....DDDRRRD.....DRRRD',
    'DRRRD.....DRRDD.....DDRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRDD.....DDRRD.....DRRRD',
    'DRRRD.....DRRD......DRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRD......DRRD.....DRRRD',
    'DRRRD.....DRRD......DRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRDD......DRRD.....DRRRD',
    'DRRRD.....DRRD......DRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRDD......DRRD.....DRRRD',
    'DRRRD.....DRRD......DRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRD......DRRD.....DRRRD',
    'DRRRD.....DRRD......DRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRDD......DRRD.....DRRRD',
    'DRRRD.....DRRD......DRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRDD......DRRD.....DRRRD',
    'DRRRD.....DRRD......DRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRD......DRRD.....DRRRD',
    'DRRRD.....DRRD......DRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRD......DRRD.....DRRRD',
    'DRRRD.....DRRD......DRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRDD......DRRD.....DRRRD',
    'DRRRD.....DRRD......DRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRDD......DRRD.....DRRRD',
    'DRRRD.....DRRD......DRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRDD......DRRD.....DRRRD',
    'DRRDD.....DRRD......DRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRD......DRRD.....DRRRD',
    'DRRRD.....DRRD......DRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRD......DRRD.....DRRRD',
    'DRRDD.....DRRD......DRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRD......DRRD.....DRRRD',
    'DRRRD.....DRRD......DRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRD......DRRD.....DRRRD',
    'DRRRD.....DRRD......DRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRD......DRRD.....DRRRD',
    'DRRRD.....DRRD......DRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRD......DRRD.....DRRRD',
    'DRRRD.....DRRD......DRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRD......DRRD.....DRRRD',
    'DRRRD.....DRRD......DRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRDD......DRRD.....DRRRD',
    'DRRRD.....DRRD......DRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRDD......DRRD.....DRRRD',
    'DRRDD.....DRRD......DDRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRDD......DRRD.....DDRRD',
    'DRRDD.....DRRD........DDDRRRRRRRRRRRRRRRRRRRRRRRRRRDDD........DRRD.....DDRRD',
    'DRRRD.....DRRD.........DDDDRRRRRRRRRRRRRRRRRRRRRRDRDD.........DRRD.....DDRRD',
    'DRRRD.....DRRD...........DDDDRRRRRRRRRRRRRRRRRRRDDD...........DRRD.....DDRRD',
    'DRRRD.....DRRD.............DDDDRRRRRRRRRRRRRRDDDD.............DDRD.....DDRRD',
    'DRRRD.....DDD................DDDDRRRRRRRRRRDRDD................DDD.....DDRRD',
    'DRRDD.....DD...................DDDRRRRRRRRDDD...................DD.....DDRRD',
    'DRRDD.....D......................DRRRRRRRRD......................D.....DDRRD',
    'DRRDD.............................DDDRRDDD.............................DDRRD',
    'DRRDD..............................DDDDDD..............................DDRRD',
    'DRRDD................................DD................................DDRRD',
    'DRRDD..................................................................DDRRD',
    'DRDD....................................................................DDRD',
    'DDD......................................................................DDD',
    'DD........................................................................DD',
    'D..........................................................................D',
]
LOGO_COLORS = {"R": RED, "D": "#b3141a"}


PROJECTS = {
    "rafeeq": ("RAFEEQ",
               "Educational platform connecting parents, teachers and schools for children with learning difficulties.",
               "React Native · TypeScript · Strapi"),
    "shellwereplit": ("SHELLWEREPLIT",
                      "A bash-like Unix shell in C: parsing, quotes, pipes, redirections, heredocs, builtins and signals.",
                      "C · POSIX · Unix · 42 team project"),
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


def banner(name="ABDALLAH AL-MUFLEH", scale=4, name_y=104):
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
    sx, drop = 56, 68
    web_x = sx + 8 * P
    out.append('<g class="sway">')
    out.append(rect(web_x, 0, P, drop, THREAD))
    out += sprite(SPIDEY, sx, drop, SPIDEY_COLORS)
    # spider-sense: short lines around the head that flash now and then
    out.append('<g class="sense">')
    for cx, cy in [(-2, 16), (-3, 15), (-2, 20), (-3, 20), (-2, 24), (-3, 25),
                   (18, 16), (19, 15), (18, 20), (19, 20), (18, 24), (19, 25)]:
        out.append(rect(sx + cx * P, drop + cy * P, P, P, "#ffffff"))
    out.append("</g>")
    out.append("</g>")

    # name + role
    # name with a Spider-Verse glitch: red/blue copies that jump apart every few seconds
    out.append('<g class="gB">')
    out += ctext(name, name_y, scale, BLUE)
    out.append('</g><g class="gR">')
    out += ctext(name, name_y, scale, RED)
    out.append("</g>")
    out += ctext(name, name_y, scale, TEXT, shadow=INK)

    style = (
        "<style>"
        ".tw1{animation:tw 2.4s steps(2) infinite}"
        ".tw2{animation:tw 3.1s steps(2) infinite .7s}"
        ".tw3{animation:tw 1.9s steps(2) infinite 1.2s}"
        "@keyframes tw{50%{opacity:.2}}"
        ".gR{animation:gr 4s steps(1) infinite}.gB{animation:gb 4s steps(1) infinite}"
        "@keyframes gr{0%,88%{transform:translate(4px,0)}89%{transform:translate(-8px,0)}"
        "92%{transform:translate(8px,5px)}95%,100%{transform:translate(4px,0)}}"
        "@keyframes gb{0%,88%{transform:translate(-4px,0)}89%{transform:translate(8px,0)}"
        "92%{transform:translate(-8px,-5px)}95%,100%{transform:translate(-4px,0)}}"
        f".sway{{transform-box:view-box;transform-origin:{web_x + P // 2}px 0;"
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


def emblem(x, y, height):
    """The spider emblem scaled to `height`, one rect per same-color run, smoothed when scaled."""
    k = height / len(LOGO)
    runs = []
    for r, row in enumerate(LOGO):
        c = 0
        while c < len(row):
            ch, start = row[c], c
            while c < len(row) and row[c] == ch:
                c += 1
            if ch in LOGO_COLORS:
                # a little overlap hides hairline seams once the group is scaled down
                runs.append(rect(start, r, c - start + .3, 1.3, LOGO_COLORS[ch]))
    return [f'<g transform="translate({x} {y}) scale({k:.4f})" shape-rendering="geometricPrecision">'] + runs + ["</g>"]


def emblem_width(height):
    return round(len(LOGO[0]) * height / len(LOGO))


def divider():
    # drawn at 2x, shown at W x 36
    w, h = W * 2, 72
    lh = 60
    lw = emblem_width(lh)
    gap = lw // 2 + 24
    out = [rect(0, h // 2 - 2, w // 2 - gap, 4, "#2a3358"),
           rect(w // 2 + gap, h // 2 - 2, w // 2 - gap, 4, "#2a3358")]
    out += emblem((w - lw) // 2, (h - lh) // 2, lh)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w // 2}" height="{h // 2}" '
        f'shape-rendering="crispEdges">{"".join(out)}</svg>\n'
    )


HEADERS = ["ABOUT", "PROJECTS", "STACK", "CONTRIBUTIONS", "CONTACT"]


def header(label):
    # drawn at 2x, shown 34px tall
    h, pad, scale = 68, 20, 6
    lh = 52
    lw = emblem_width(lh)
    tx = pad + lw + 20
    w = tx + text_width(label, scale) + scale + pad
    ty = (h - 7 * scale) // 2
    out = text(label, tx + scale, ty + scale, scale, RED)
    out += text(label, tx, ty, scale, TEXT)
    out += emblem(pad, (h - lh) // 2, lh)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w // 2}" height="{h // 2}" '
        f'shape-rendering="crispEdges"><rect width="{w}" height="{h}" rx="12" fill="{CARD}"/>'
        f'{"".join(out)}</svg>\n'
    )


def card(title, desc, tags):
    w, h = 440, 120
    rnd = random.Random(title)
    font = 'font-family="ui-monospace,SFMono-Regular,Consolas,monospace"'
    px = [rect(0, 0, w, h, CARD), rect(0, 0, 4, h, RED)]
    for _ in range(14):
        x, y = rnd.randrange(260, w - 8), rnd.randrange(6, 40)
        px.append(rect(x - x % 2, y - y % 2, 2, 2, "#ffffff", ' opacity=".7"'))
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


def intro_captions(blocks):
    """Spider-Verse style narration boxes: yellow, outlined, a little tilted."""
    w, fs, cw, lh = 820, 16, 10.2, 22
    font = "font-family=\"'Comic Sans MS','Comic Neue',ui-monospace,monospace\" font-weight=\"700\""
    layout = [(20, -1.5), (300, 1), (90, -1)]
    out, y = [], 14
    for (bx, rot), block in zip(layout, blocks):
        lines = textwrap.wrap(block.upper(), 40)
        bw = int(max(len(ln) for ln in lines) * cw) + 36
        bh = len(lines) * lh + 22
        cx, cy = bx + bw / 2, y + bh / 2
        out.append(f'<g transform="rotate({rot} {cx} {cy})">')
        out.append(f'<rect x="{bx + 6}" y="{y + 6}" width="{bw}" height="{bh}" fill="{INK}"/>')
        out.append(f'<rect x="{bx}" y="{y}" width="{bw}" height="{bh}" fill="#ffe14d" stroke="{INK}" stroke-width="3"/>')
        for i, ln in enumerate(lines):
            out.append(f'<text x="{bx + 18}" y="{y + 28 + i * lh}" font-size="{fs}" fill="{INK}" {font}>{ln}</text>')
        out.append("</g>")
        y += bh + 14
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {y}" width="{w}" height="{y}">'
            f'{"".join(out)}</svg>\n')


QUOTE = "WITH GREAT POWER COMES GREAT RESPONSIBILITY."


def typewriter_css(n, per_char=.07, hold=3.0, gap=.6, cursor_x=None):
    """CSS that reveals elements .k0..k{n-1} one by one, holds, then clears and loops.
    cursor_x[i] is where the cursor sits once i characters are shown."""
    total = n * per_char + hold + gap
    pct = lambda t: f"{t / total * 100:.3f}%"
    end = n * per_char + hold
    css = [f".k{{opacity:0;animation:none {total:.2f}s linear infinite}}"]
    for i in range(n):
        t = (i + 1) * per_char
        css.append(f".k{i}{{animation-name:k{i}}}@keyframes k{i}{{0%,{pct(t - .001)}{{opacity:0}}"
                   f"{pct(t)},{pct(end)}{{opacity:1}}{pct(end + .001)},100%{{opacity:0}}}}")
    if cursor_x:
        frames = "".join(f"{pct(i * per_char)}{{transform:translateX({x}px)}}" for i, x in enumerate(cursor_x))
        css.append(f".cur{{animation:cur {total:.2f}s step-end infinite}}@keyframes cur{{{frames}"
                   f"{pct(end)}{{transform:translateX({cursor_x[-1]}px)}}100%{{transform:translateX({cursor_x[0]}px)}}}}"
                   ".blink{animation:blink .9s steps(1) infinite}@keyframes blink{50%{opacity:0}}")
    return "<style>" + "".join(css) + "</style>"


def quote(s=QUOTE, scale=2):
    """The closing quote, typed out letter by letter with a red block cursor."""
    pad, cw = 16, 6 * scale
    w = pad * 2 + len(s) * cw + cw
    h = pad * 2 + 7 * scale
    out = [f'<rect width="{w}" height="{h}" rx="8" fill="{CARD}"/>']
    for i, ch in enumerate(s):
        if ch != " ":
            out.append(f'<g class="k k{i}">' + "".join(text(ch, pad + i * cw, pad, scale, SUB)) + "</g>")
    cursor_x = [i * cw for i in range(len(s) + 1)]
    out.append(f'<g class="cur"><rect class="blink" x="{pad}" y="{pad}" width="{cw - scale}" height="{7 * scale}" fill="{RED}"/></g>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'shape-rendering="crispEdges">{typewriter_css(len(s), cursor_x=cursor_x)}{"".join(out)}</svg>\n')


ABOUT = [
    ("role", "Software Engineer"),
    ("school", ["42 Amman", "B.Sc. Computer Science @ Al-Balqa Applied University"]),
    ("work", "Full Stack Developer @ Crown Prince Foundation"),
    ("focus", ["React Native", "Next.js", "NestJS", "TypeScript", "C & Linux system programming"]),
    ("backend", ["Node.js", "NestJS", "Strapi", "Firebase", "PostgreSQL"]),
]


def code_lines(fields, max_cols=70):
    """The About fields as JS source, split into lines of (text, color) tokens.
    A list that would run past max_cols continues under its opening bracket."""
    key_w = max(len(k) for k, _ in fields) + 1
    punct, key, string, keyword = TEXT, RED, "#a9c1ff", "#5b7fff"
    lines = [[("CONST", keyword), (" ABDALLAH = {", punct)]]
    for k, v in fields:
        line = [("  " + f"{k}:".upper().ljust(key_w + 1), key)]
        col = 2 + key_w + 1
        if isinstance(v, str):
            line += [(f'"{v.upper()}"', string), (",", punct)]
            lines.append(line)
            continue
        line.append(("[", punct))
        indent = col + 1
        col += 1
        for i, item in enumerate(v):
            tail = "]," if i == len(v) - 1 else ","
            piece = f'"{item.upper()}"'
            if i and col + 1 + len(piece) + len(tail) > max_cols:
                lines.append(line)
                line, col = [(" " * indent, punct)], indent
            elif i:
                line.append((" ", punct))
                col += 1
            line += [(piece, string), (tail, punct)]
            col += len(piece) + len(tail)
        lines.append(line)
    lines.append([("};", punct)])
    return lines


def terminal(fields, scale=2):
    """A retro pixel terminal window showing the About code, with a blinking cursor."""
    cw, lh, pad, bar = 6 * scale, 11 * scale, 20, 30
    lines = code_lines(fields)
    w = 900
    h = bar + pad * 2 + len(lines) * lh - (lh - 7 * scale)
    out = [f'<clipPath id="win"><rect width="{w}" height="{h}" rx="10"/></clipPath><g clip-path="url(#win)">',
           rect(0, 0, w, h, CARD), rect(0, 0, w, bar, NIGHT[0])]
    for i, color in enumerate((RED, "#ffd36b", "#5b7fff")):
        out.append(rect(14 + i * 18, 11, 8, 8, color))
    out += text("ABDALLAH.JS", (w - text_width("ABDALLAH.JS", 2)) // 2, 8, 2, SUB)
    y = bar + pad
    for line in lines:
        x = pad
        for chunk, color in line:
            out += text(chunk, x, y, scale, color)
            x += len(chunk) * cw
        y += lh
    # blinking block cursor right after the closing "};"
    out.append(f'<rect class="blink" x="{x + scale}" y="{y - lh}" width="{cw - scale}" height="{7 * scale}" fill="{RED}"/>')
    out.append("</g>")
    style = "<style>.blink{animation:blink .9s steps(1) infinite}@keyframes blink{50%{opacity:0}}</style>"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'shape-rendering="crispEdges">{style}{"".join(out)}</svg>\n')


INTRO = [
    "Alright, let's do this one last time.",
    "My name is Abdallah Al-Mufleh. I'm a software engineer and a 42 Amman student.",
    "I build mobile and web apps with React Native, Next.js and NestJS, and I like solving hard problems.",
]


if __name__ == "__main__":
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "assets"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "banner.svg"), "w") as f:
        f.write(banner())
    with open(os.path.join(out_dir, "divider.svg"), "w") as f:
        f.write(divider())
    with open(os.path.join(out_dir, "intro-captions.svg"), "w") as f:
        f.write(intro_captions(INTRO))
    with open(os.path.join(out_dir, "quote.svg"), "w") as f:
        f.write(quote())
    with open(os.path.join(out_dir, "about.svg"), "w") as f:
        f.write(terminal(ABOUT))
    for slug, project in PROJECTS.items():
        with open(os.path.join(out_dir, f"project-{slug}.svg"), "w", encoding="utf-8") as f:
            f.write(card(*project))
    for label in HEADERS:
        with open(os.path.join(out_dir, f"h-{label.lower()}.svg"), "w") as f:
            f.write(header(label))
    print("wrote banner, intro, divider, headers and project cards to", out_dir)
