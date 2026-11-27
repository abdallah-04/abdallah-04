"""Turns the snk contribution snake into a spider: the head becomes a pixel spider,
the body becomes a trail of web silk. The snake's own CSS animations are kept,
so the spider follows exactly the same path.

Usage: python tools/spiderize.py <snake.svg> <dark|light>
"""
import re
import sys

# 8x8 spider seen from above, drawn on a 2px grid so it fills one 16px cell.
SPIDER = [
    "L......L",
    ".L.RR.L.",
    "..LRRL..",
    "LLRRRRLL",
    "..RRRR..",
    "LL.RR.LL",
    "..L..L..",
    ".L....L.",
]


def spider(legs, body="#e62429", p=2):
    cells = "".join(
        f'<rect x="{c * p}" y="{r * p}" width="{p}" height="{p}" fill="{legs if ch == "L" else body}"/>'
        for r, row in enumerate(SPIDER) for c, ch in enumerate(row) if ch != ".")
    return f'<g class="s s0" shape-rendering="crispEdges">{cells}</g>'


def spiderize(svg, mode):
    legs, silk = ("#eef1ff", "#c9cede") if mode == "dark" else ("#05070f", "#8e9bd0")
    svg, n = re.subn(r'<rect class="s s0"[^>]*/>', spider(legs), svg)
    if n != 1:
        raise SystemExit("snake head not found: snk's output format may have changed")
    # body segments -> shrinking dots of silk behind the spider
    for i, r in ((1, 2.2), (2, 1.6), (3, 1.1)):
        svg = re.sub(rf'<rect class="s s{i}"[^>]*/>',
                     f'<circle class="s s{i}" cx="8" cy="8" r="{r}" style="fill:{silk}"/>', svg)
    return svg


if __name__ == "__main__":
    path, mode = sys.argv[1], sys.argv[2]
    with open(path, encoding="utf-8") as f:
        svg = f.read()
    with open(path, "w", encoding="utf-8") as f:
        f.write(spiderize(svg, mode))
    print("spiderized", path)
