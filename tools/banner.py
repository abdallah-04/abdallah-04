"""Generates the pixel-art banner and divider for the GitHub profile.

Usage: python tools/banner.py assets
"""
import os
import random
import sys

W, H = 900, 260
P = 4  # size of one "pixel"

SKY = ["#070b18", "#0a0f20", "#0c1226", "#0e152c", "#111833", "#141b39"]
RED, BLUE, INK = "#e62429", "#1e4fd8", "#05070f"
TEXT, SUB = "#eef1ff", "#8e9bd0"

FONT = {
    'A': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    'B': ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    'D': ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    'F': ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    'H': ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    'L': ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    'N': ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    'O': ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    'P': ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    'R': ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    'S': ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    'T': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    'U': ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    'V': ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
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


def banner():
    rnd = random.Random(42)
    out = []

    band = H // len(SKY) + 1
    for i, col in enumerate(SKY):
        out.append(rect(0, i * band, W, band, col))

    # stars
    for _ in range(46):
        x, y = rnd.randrange(0, W // P) * P, rnd.randrange(0, 170 // P) * P
        if x > 720 and y < 110:  # keep the moon area clear
            continue
        if 150 < x < 750 and 70 < y < 180:  # keep the text clear
            continue
        size = P if rnd.random() < .8 else P * 2
        color = rnd.choice(["#ffffff", "#cfd8ff", "#9fb0ff"])
        cls = f' class="tw{rnd.randint(1, 3)}"' if rnd.random() < .3 else ""
        out.append(rect(x, y, size, size, color, cls + ' opacity=".85"'))

    # crescent moon
    mx, my, r = 790, 62, 8
    for gy in range(-r, r + 1):
        for gx in range(-r, r + 1):
            inside = gx * gx + gy * gy <= r * r
            bite = (gx - 4) ** 2 + (gy + 2) ** 2 <= (r - 1) ** 2
            if inside and not bite:
                out.append(rect(mx + gx * P, my + gy * P, P, P, "#f3edd0"))

    # skyline
    x = 0
    while x < W:
        bw = rnd.randrange(10, 24) * P
        bh = rnd.randrange(6, 18) * P
        top = H - bh
        out.append(rect(x, top, bw, bh, "#04060d"))
        for wy in range(top + 2 * P, H - P, 3 * P):
            for wx in range(x + 2 * P, x + bw - 2 * P, 3 * P):
                if rnd.random() < .12:
                    out.append(rect(wx, wy, P, P, "#f5c84b", ' opacity=".7"'))
        x += bw

    # Spider-Man hanging from a web line, swaying gently
    sx, drop = 64, 96
    hang = list(reversed(SPIDEY))
    web_x = sx + 6 * P + P // 2 - 1
    out.append('<g class="sway">')
    out.append(rect(web_x, 0, 2, drop, "#d9def5", ' opacity=".8"'))
    out += sprite(hang, sx, drop, SPIDEY_COLORS)
    out.append("</g>")

    # name + role
    out += ctext("ABDALLAH", 82, 7, TEXT, shadow=RED)
    out += ctext("FRONTEND DEVELOPER / 42 STUDENT", 150, 3, SUB)

    style = (
        "<style>"
        ".tw1{animation:tw 3s steps(2) infinite}"
        ".tw2{animation:tw 4.2s steps(2) infinite 1s}"
        ".tw3{animation:tw 5s steps(2) infinite 2s}"
        "@keyframes tw{50%{opacity:.25}}"
        f".sway{{transform-box:view-box;transform-origin:{web_x + 1}px 0;"
        "animation:sway 5s ease-in-out infinite}"
        "@keyframes sway{0%,100%{transform:rotate(2.5deg)}50%{transform:rotate(-2.5deg)}}"
        "</style>"
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'shape-rendering="crispEdges">{style}'
        f'<clipPath id="c"><rect width="{W}" height="{H}" rx="14"/></clipPath>'
        f'<g clip-path="url(#c)">{"".join(out)}</g></svg>\n'
    )


def divider():
    h = 20
    out = [rect(0, h // 2 - 1, W, 2, "#2a3358")]
    tiny = ["K.K.K", ".KRK.", "KRRRK", ".KRK.", "K.K.K"]
    out += sprite(tiny, W // 2 - 5 * 2, h // 2 - 5, {"K": "#8e9bd0", "R": RED}, p=2)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" '
        f'shape-rendering="crispEdges">{"".join(out)}</svg>\n'
    )


if __name__ == "__main__":
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "assets"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "banner.svg"), "w") as f:
        f.write(banner())
    with open(os.path.join(out_dir, "divider.svg"), "w") as f:
        f.write(divider())
    print("wrote banner.svg and divider.svg to", out_dir)
