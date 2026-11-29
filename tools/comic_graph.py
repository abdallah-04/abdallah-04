"""Redraws the snk contribution graph as a comic panel: cream halftone paper, an ink
border and red squares (darker = busier day), with month labels.

Runs in the GitHub workflow after snk, so it only needs fontTools (no local images):
    python tools/comic_graph.py dist/spider-web.svg public/spider-web-comic.svg
"""
import os
import re
import sys
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lettering import Lettering  # noqa: E402

# the comic palette (same as tools/comic.py)
PAPER, INK, RED = "#f3e6c4", "#141414", "#d6322f"
LEVELS = ["#e6d6ae", "#f08a72", "#e0503d", RED, "#7a1210"]  # empty, then levels 1-4
BODY = Lettering(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "ComicNeue-Bold.ttf"), "c")


def read_cells(snk_svg):
    """[(week, weekday, level)] from snk's markup: empty days are class "c"; a day with
    contributions also has a class cN whose CSS fill is var(--cK), K being its level."""
    level_of = {cls: int(k) for cls, k in re.findall(r"\.(c[0-9a-z]+)\{fill:var\(--c([0-9])\)", snk_svg)}
    cells = [(int(x) // 16, int(y) // 16, level_of.get(extra.strip(), 0) if extra else 0)
             for extra, x, y in re.findall(r'<rect class="c( c[0-9a-z]+)?" x="(\d+)" y="(\d+)"', snk_svg)]
    if not cells:
        raise SystemExit("no contribution cells found: snk's output format may have changed")
    return cells


def panel(cells, today=None):
    today = today or date.today()
    cols = max(c for c, _, _ in cells) + 1
    step, cell, pad, label_h = 15, 11, 18, 22
    gw, gh = cols * step - (step - cell), 7 * step - (step - cell)
    w, h = gw + pad * 2 + 7, gh + pad * 2 + label_h + 7  # +7 for the hard shadow
    iw, ih = w - 7, h - 7
    out = [f'<rect x="7" y="7" width="{iw}" height="{ih}" fill="{INK}"/>',
           f'<rect x="2.5" y="2.5" width="{iw - 5}" height="{ih - 5}" fill="{PAPER}"/>',
           f'<rect x="2.5" y="2.5" width="{iw - 5}" height="{ih - 5}" fill="url(#dots)"/>']
    for c, r, lvl in cells:
        out.append(f'<rect x="{pad + c * step}" y="{pad + r * step}" width="{cell}" height="{cell}" rx="2" '
                   f'fill="{LEVELS[lvl]}" stroke="{INK}" stroke-opacity="{.25 if lvl == 0 else .6}" stroke-width="1"/>')
    # month labels under the first week of each month (the last column is the current week)
    seen = set()
    for c in range(cols):
        d = today - timedelta(weeks=cols - 1 - c, days=today.isoweekday() % 7)
        if d.day <= 7 and d.month not in seen and 1 < c < cols - 2:
            seen.add(d.month)
            out.append(BODY.letters(d.strftime("%b"), pad + c * step, pad + gh + 17, 13, INK))
    out.append(f'<rect x="2.5" y="2.5" width="{iw - 5}" height="{ih - 5}" fill="none" stroke="{INK}" stroke-width="5"/>')
    dots = ('<pattern id="dots" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<circle cx="3" cy="3" r="1.1" fill="{INK}" fill-opacity=".14"/></pattern>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<defs>{BODY.flush_defs()}{dots}</defs>{"".join(out)}</svg>\n')


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    with open(src, encoding="utf-8") as f:
        cells = read_cells(f.read())
    with open(dst, "w", encoding="utf-8") as f:
        f.write(panel(cells))
    print(f"comic graph: {len(cells)} days, {sum(1 for *_, lvl in cells if lvl)} with contributions -> {dst}")
