"""Turns snk's animated contribution graph into a still one.

snk draws a snake that eats your contribution squares. This hides the snake and
its "eaten" progress bar and stops every animation, so the graph just shows
your contributions as they are.

Usage: python tools/static_graph.py <graph.svg> <out.svg>
(snk's files are owned by root in CI, so the result goes to a new file.)
"""
import sys

FREEZE = ".c{animation:none!important}.s,.u{display:none}"


def freeze(svg):
    if "</style>" not in svg or 'class="c' not in svg:
        raise SystemExit("unexpected SVG: snk's output format may have changed")
    return svg.replace("</style>", FREEZE + "</style>", 1)


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    with open(src, encoding="utf-8") as f:
        svg = f.read()
    with open(dst, "w", encoding="utf-8") as f:
        f.write(freeze(svg))
    print("froze", src, "->", dst)
