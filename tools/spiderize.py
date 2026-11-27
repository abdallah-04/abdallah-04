"""Turns the snk contribution graph into a spider walk.

snk's snake eats your contribution squares. This keeps every square as it is,
hides the snake, and adds a pixel spider that only walks through empty days
(and the empty margin around the grid), with a short trail of web silk.

Usage: python tools/spiderize.py <snake.svg> <dark|light>
"""
import random
import re
import sys
from collections import deque

CELL = 16  # snk's grid step: a 12px square plus a 4px gap
STEP_SECONDS = .22

# 8x8 spider seen from above, drawn on a 2px grid so it fills one cell.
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


def read_grid(svg):
    """{(col, row): is_empty} for every square snk drew."""
    grid = {}
    for cls, x, y in re.findall(r'<rect class="c( c\w+)?" x="(\d+)" y="(\d+)"', svg):
        grid[(int(x) // CELL, int(y) // CELL)] = not cls
    if not grid:
        raise SystemExit("no squares found: snk's output format may have changed")
    return grid


def walk(grid, steps=320, seed=42):
    """A looping route of neighbouring cells that never lands on a contribution."""
    cols = max(c for c, _ in grid) + 1
    rows = max(r for _, r in grid) + 1
    # anywhere in or around the grid that isn't a contribution square: empty days,
    # the missing days at the end of the last week, and a free ring around the edge
    free = {(c, r) for c in range(-1, cols + 1) for r in range(-1, rows + 1) if grid.get((c, r), True)}

    def path(a, b):
        prev, queue = {a: None}, deque([a])
        while queue:
            cur = queue.popleft()
            if cur == b:
                out = []
                while cur is not None:
                    out.append(cur)
                    cur = prev[cur]
                return out[::-1]
            c, r = cur
            for nxt in ((c + 1, r), (c - 1, r), (c, r + 1), (c, r - 1)):
                if nxt in free and nxt not in prev:
                    prev[nxt] = cur
                    queue.append(nxt)
        return None

    rnd = random.Random(seed)
    start = (-1, rows)  # bottom-left corner, outside the grid
    route = [start]
    inside = sorted(cell for cell in free if cell in grid)  # empty days to visit
    while len(route) < steps and inside:
        leg = path(route[-1], rnd.choice(inside))
        if leg:
            route += leg[1:]
    route += path(route[-1], start)[1:]  # come home so the loop is seamless
    return route


def keyframes(name, route):
    n = len(route) - 1
    frames = "".join(
        f"{i * 100 / n:.3f}%{{transform:translate({c * CELL}px,{r * CELL}px)}}" for i, (c, r) in enumerate(route))
    return f"@keyframes {name}{{{frames}}}"


def spiderize(svg, mode):
    legs, silk = ("#eef1ff", "#c9cede") if mode == "dark" else ("#05070f", "#8e9bd0")
    route = walk(read_grid(svg))
    dur = len(route) * STEP_SECONDS

    cells = "".join(
        f'<rect x="{c * 2}" y="{r * 2}" width="2" height="2" fill="{legs if ch == "L" else "#e62429"}"/>'
        for r, row in enumerate(SPIDER) for c, ch in enumerate(row) if ch != ".")
    trail = "".join(
        f'<circle class="silk" cx="8" cy="8" r="{rad}" fill="{silk}" style="animation-delay:{d}s"/>'
        for rad, d in ((2.2, STEP_SECONDS), (1.6, STEP_SECONDS * 2), (1.1, STEP_SECONDS * 3)))
    spider = f'{trail}<g class="spider" shape-rendering="crispEdges">{cells}</g>'

    style = (
        # keep every contribution square, hide the snake and its "eaten" progress bar
        ".c{animation:none!important}.s,.u{display:none}"
        f".spider,.silk{{animation:walk {dur:.1f}s linear infinite}}"
        + keyframes("walk", route)
    )
    svg = svg.replace("</style>", style + "</style>", 1)
    return svg.replace("</svg>", spider + "</svg>")


if __name__ == "__main__":
    path, mode = sys.argv[1], sys.argv[2]
    with open(path, encoding="utf-8") as f:
        svg = f.read()
    with open(path, "w", encoding="utf-8") as f:
        f.write(spiderize(svg, mode))
    print("spiderized", path)
