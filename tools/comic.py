"""Comic-book version of the profile art: cream paper, halftone dots, action lines,
ink outlines and comic lettering. Writes into assets/comic/.

The lettering uses the Bangers font (tools/fonts, SIL Open Font License), turned into
vector shapes so the SVGs need no font to display. That step needs fontTools:
    pip install fonttools
    python tools/comic.py assets/comic

The text itself (intro, projects) is shared with the pixel version in banner.py.
"""
import math
import os
import random
import sys

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from banner import INTRO, PROJECTS  # noqa: E402

PAPER, INK, RED, BLUE, YELLOW = "#f3e6c4", "#141414", "#d6322f", "#2b5aa8", "#ffd23f"
SHADE, EYE = "#8e1a18", "#f8f1dc"

FONT = TTFont(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "Bangers-Regular.ttf"))
GLYPHS, CMAP = FONT.getGlyphSet(), FONT.getBestCmap()
UPM = FONT["head"].unitsPerEm
SWAP = {"·": "-", "’": "'"}
USED = {}  # glyph name -> path data, for the SVG being built (flushed by svg())


# ---------------------------------------------------------------- lettering

def _glyph(ch):
    ch = SWAP.get(ch, ch)
    return CMAP.get(ord(ch)) or CMAP.get(ord(" "))


def measure(s, size):
    return sum(GLYPHS[_glyph(ch)].width for ch in s) * size / UPM


def letters(s, x, y, size, fill, stroke=None, stroke_w=0, anchor="start", extra=""):
    """Text as one vector path. (x, y) is the baseline start (or middle/end, per anchor)."""
    w = measure(s, size)
    x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
    k = size / UPM
    parts, cx = [], 0
    for ch in s:
        name = _glyph(ch)
        if name not in USED:
            pen = SVGPathPen(GLYPHS)
            GLYPHS[name].draw(pen)
            USED[name] = pen.getCommands()
        if USED[name]:
            parts.append(f'<use href="#g-{name}" x="{cx}"/>')
        cx += GLYPHS[name].width
    stroke_attr = (f' stroke="{stroke}" stroke-width="{stroke_w / k:.1f}" stroke-linejoin="round" '
                   f'paint-order="stroke"') if stroke else ""
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({k:.5f} {-k:.5f})" fill="{fill}"{stroke_attr}{extra}>'
            + "".join(parts) + "</g>")


def wrap(s, size, width):
    lines, cur = [], ""
    for word in s.split():
        test = f"{cur} {word}".strip()
        if cur and measure(test, size) > width:
            lines.append(cur)
            cur = word
        else:
            cur = test
    return lines + [cur]


# ---------------------------------------------------------------- shared bits

def halftone_defs(step=7, r=1.3, opacity=.22, edge_only=False):
    """A dot pattern, and (optionally) a mask that keeps the dots mostly near the edges."""
    defs = (f'<pattern id="dots" width="{step}" height="{step}" patternUnits="userSpaceOnUse" '
            f'patternTransform="rotate(45)"><circle cx="{step / 2}" cy="{step / 2}" r="{r}" '
            f'fill="{INK}" fill-opacity="{opacity}"/></pattern>')
    if edge_only:
        defs += ('<radialGradient id="edgeg" cx="50%" cy="50%" r="75%">'
                 '<stop offset="35%" stop-color="#000"/><stop offset="100%" stop-color="#fff"/></radialGradient>'
                 '<mask id="edge"><rect width="100%" height="100%" fill="url(#edgeg)"/></mask>')
    return defs


def action_lines(fx, fy, n, r0, r1, seed, width=(4, 12), opacity=.85):
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        a = (i + rnd.random() * .6) / n * 2 * math.pi
        inner = r0 + rnd.random() * 40
        half = rnd.uniform(*width) / 2 / r1
        p = [(fx + inner * math.cos(a), fy + inner * math.sin(a)),
             (fx + r1 * math.cos(a - half), fy + r1 * math.sin(a - half)),
             (fx + r1 * math.cos(a + half), fy + r1 * math.sin(a + half))]
        out.append('<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in p)
                   + f'" fill="{INK}" fill-opacity="{opacity}"/>')
    return out


def bolt(points, w=5):
    pts = " ".join(f"{x},{y}" for x, y in points)
    return (f'<polyline points="{pts}" fill="none" stroke="{INK}" stroke-width="{w + 5}" '
            f'stroke-linejoin="miter" stroke-linecap="round"/>'
            f'<polyline points="{pts}" fill="none" stroke="{YELLOW}" stroke-width="{w}" '
            f'stroke-linejoin="miter" stroke-linecap="round"/>')


def mini_spider(cx, cy, s=1.0, fill=RED):
    legs = []
    for side in (-1, 1):
        for dy, (kx, ky) in zip((-4, -1.5, 1.5, 4), ((9, -9), (11, -3), (11, 3), (9, 9))):
            x0, y0 = cx + side * 3 * s, cy + dy * s
            legs.append(f"M{x0:.1f} {y0:.1f}L{cx + side * kx * s:.1f} {cy + (dy + ky) * s:.1f}")
    return (f'<path d="{"".join(legs)}" stroke="{INK}" stroke-width="{1.8 * s:.1f}" fill="none" stroke-linecap="round"/>'
            f'<ellipse cx="{cx}" cy="{cy - 3 * s:.1f}" rx="{3 * s:.1f}" ry="{3 * s:.1f}" fill="{fill}" stroke="{INK}" stroke-width="{1.2 * s:.1f}"/>'
            f'<ellipse cx="{cx}" cy="{cy + 3.5 * s:.1f}" rx="{4 * s:.1f}" ry="{5 * s:.1f}" fill="{fill}" stroke="{INK}" stroke-width="{1.2 * s:.1f}"/>')


def svg(w, h, body, defs=""):
    glyphs = "".join(f'<path id="g-{name}" d="{d}"/>' for name, d in USED.items() if d)
    USED.clear()
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<defs>{glyphs}{defs}</defs>{"".join(body)}</svg>\n')


# ---------------------------------------------------------------- Spider-Man mask

def mask_head(cx, top, bottom):
    """An original comic-style Spider-Man mask: ink outline, web lines, big cream eyes."""
    h = bottom - top
    s = h / 186  # drawn for a 186px tall head, scaled to fit
    def P(x, y):
        return f"{cx + x * s:.1f} {top + y * s:.1f}"
    head = (f"M{P(0, 0)} C{P(55, 0)} {P(70, 55)} {P(62, 100)} C{P(54, 145)} {P(25, 182)} {P(0, 186)} "
            f"C{P(-25, 182)} {P(-54, 145)} {P(-62, 100)} C{P(-70, 55)} {P(-55, 0)} {P(0, 0)}Z")
    neck = f"M{P(-34, 160)} L{P(-46, 260)} L{P(46, 260)} L{P(34, 160)}Z"
    ox, oy = cx, top + 90 * s  # web centre, between the eyes
    out = [f'<clipPath id="head"><path d="{head}"/></clipPath>',
           f'<path d="{neck}" fill="{RED}" stroke="{INK}" stroke-width="{6 * s:.1f}"/>',
           f'<path d="{head}" fill="{RED}"/>',
           # halftone shading on the right side of the face
           f'<g clip-path="url(#head)"><rect x="{cx + 18 * s:.1f}" y="{top}" width="{80 * s:.1f}" height="{h}" '
           f'fill="url(#shade)"/></g>']
    # web: radial strands plus sagging cross strands, clipped to the head
    angles = [i * math.pi / 8 for i in range(16)]
    web = [f"M{ox:.1f} {oy:.1f}L{ox + 220 * math.cos(a):.1f} {oy + 220 * math.sin(a):.1f}" for a in angles]
    for r in (28, 56, 86, 118):
        for a0, a1 in zip(angles, angles[1:] + angles[:1]):
            if a1 < a0:
                a1 += 2 * math.pi
            mid = (a0 + a1) / 2
            web.append(f"M{ox + r * s * math.cos(a0):.1f} {oy + r * s * math.sin(a0):.1f}"
                       f"Q{ox + r * s * .82 * math.cos(mid):.1f} {oy + r * s * .82 * math.sin(mid):.1f} "
                       f"{ox + r * s * math.cos(a1):.1f} {oy + r * s * math.sin(a1):.1f}")
    out.append(f'<g clip-path="url(#head)"><path d="{"".join(web)}" stroke="{INK}" stroke-width="{2 * s:.1f}" '
               f'fill="none" stroke-opacity=".85"/></g>')
    out.append(f'<path d="{head}" fill="none" stroke="{INK}" stroke-width="{7 * s:.1f}"/>')
    # eyes: thick black rim, cream lens; right eye mirrors the left
    eye = (f"M{P(-6, 82)} C{P(-14, 58)} {P(-44, 50)} {P(-52, 62)} C{P(-58, 86)} {P(-42, 116)} {P(-14, 116)} "
           f"C{P(-4, 108)} {P(-2, 92)} {P(-6, 82)}Z")
    for flip in ("", f' transform="translate({2 * cx} 0) scale(-1 1)"'):
        out.append(f'<g{flip}><path d="{eye}" fill="{INK}" stroke="{INK}" stroke-width="{11 * s:.1f}" '
                   f'stroke-linejoin="round"/><path d="{eye}" fill="{EYE}"/></g>')
    return out


# ---------------------------------------------------------------- pieces

def banner(name="ABDALLAH AL-MUFLEH"):
    W, H = 900, 260
    hx, htop = 175, 34
    defs = halftone_defs(step=7, r=1.7, opacity=.32, edge_only=True) + (
        f'<pattern id="shade" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        f'<circle cx="3" cy="3" r="1.6" fill="{SHADE}" fill-opacity=".6"/></pattern>'
        f'<clipPath id="panel"><rect width="{W}" height="{H}"/></clipPath>')
    out = ['<g clip-path="url(#panel)">', f'<rect width="{W}" height="{H}" fill="{PAPER}"/>',
           f'<rect width="{W}" height="{H}" fill="url(#dots)" mask="url(#edge)"/>']
    out += action_lines(hx, htop + 95, 56, 120, 1000, seed=3, opacity=.7)
    out += mask_head(hx, htop, htop + 186)
    out.append(bolt([(232, 44), (252, 30), (248, 46), (270, 34)]))
    out.append(bolt([(246, 86), (272, 80), (262, 94), (290, 90)]))
    out.append(bolt([(222, 20), (232, 4), (236, 18), (248, 2)], w=4))
    out.append(bolt([(118, 44), (98, 30), (102, 46), (80, 34)]))
    # title: ink shadow, then yellow letters with a thick ink outline
    size, tx, ty = 66, 600, 150
    out.append(letters(name, tx + 6, ty + 6, size, INK, anchor="middle"))
    out.append(letters(name, tx, ty, size, YELLOW, stroke=INK, stroke_w=7, anchor="middle"))
    out.append("</g>")
    out.append(f'<rect x="3" y="3" width="{W - 6}" height="{H - 6}" fill="none" stroke="{INK}" stroke-width="6"/>')
    return svg(W, H, out, defs)


def caption(lines, x, y, size, rot, fill=YELLOW, pad=14, lh=1.25):
    w = max(measure(ln, size) for ln in lines) + pad * 2
    h = len(lines) * size * lh + pad * 1.4
    cx, cy = x + w / 2, y + h / 2
    out = [f'<g transform="rotate({rot} {cx:.1f} {cy:.1f})">',
           f'<rect x="{x + 5}" y="{y + 5}" width="{w:.1f}" height="{h:.1f}" fill="{INK}"/>',
           f'<rect x="{x}" y="{y}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" stroke="{INK}" stroke-width="3"/>']
    for i, ln in enumerate(lines):
        out.append(letters(ln, x + pad, y + pad * .7 + size * (i + .85) * lh, size, INK))
    out.append("</g>")
    return out, w, h


def intro(blocks):
    W, size = 820, 21
    out, y = [], 10
    for (bx, rot), block in zip([(20, -1.5), (290, 1), (80, -1)], blocks):
        lines = wrap(block.upper(), size, 470)
        parts, w, h = caption(lines, bx, y, size, rot)
        out += parts
        y += h + 16
    return svg(W, int(y + 4), out)


def header(label):
    size = 28
    w = int(measure(label, size) + 74)
    out = ['<g transform="rotate(-1.5 100 22)">',
           f'<rect x="7" y="9" width="{w - 12}" height="38" fill="{INK}"/>',
           f'<rect x="3" y="5" width="{w - 12}" height="38" fill="{YELLOW}" stroke="{INK}" stroke-width="3"/>',
           mini_spider(26, 24, 1.15),
           letters(label, 48, 36, size, INK), "</g>"]
    return svg(w, 54, out)


def card(title, desc, tags):
    W, H = 440, 160
    defs = halftone_defs(step=6, r=1.1, opacity=.14)
    out = [f'<rect x="3" y="3" width="{W - 6}" height="{H - 6}" fill="{PAPER}"/>',
           f'<rect x="3" y="3" width="{W - 6}" height="{H - 6}" fill="url(#dots)"/>',
           f'<rect x="3" y="3" width="{W - 6}" height="44" fill="{RED}"/>',
           f'<rect x="3" y="45" width="{W - 6}" height="4" fill="{INK}"/>']
    out.append(letters(title, 18, 37, 30, YELLOW, stroke=INK, stroke_w=5))
    defs += f'<clipPath id="bar"><rect x="3" y="3" width="{W - 6}" height="42"/></clipPath>'
    out.append('<g clip-path="url(#bar)">')
    out += action_lines(W - 40, 25, 14, 4, 60, seed=len(title), width=(2, 5), opacity=.35)
    out.append("</g>")
    for i, ln in enumerate(wrap(desc.upper(), 16, W - 40)[:3]):
        out.append(letters(ln, 20, 76 + i * 20, 16, INK))
    tags = tags.replace("·", " / ")
    tw = measure(tags, 13) + 24
    out += [f'<rect x="16" y="{H - 38}" width="{tw:.1f}" height="24" rx="12" fill="#fff" stroke="{INK}" stroke-width="2.5"/>',
            letters(tags, 28, H - 21, 13, BLUE)]
    out.append(f'<rect x="3" y="3" width="{W - 6}" height="{H - 6}" fill="none" stroke="{INK}" stroke-width="5"/>')
    return svg(W, H, out, defs)


def divider():
    # yellow zigzag inside an ink outline, so it shows on GitHub's light and dark pages
    W, H, mid = 900, 40, 450
    zig = lambda x0, x1: " ".join(f"{x},{20 + (6 if i % 2 else -6)}" for i, x in enumerate(range(x0, x1, 18)))
    out = []
    for x0, x1 in ((4, mid - 36), (mid + 40, W - 4)):
        for color, width in ((INK, 7), (YELLOW, 3)):
            out.append(f'<polyline points="{zig(x0, x1)}" fill="none" stroke="{color}" stroke-width="{width}" '
                       f'stroke-linejoin="round" stroke-linecap="round"/>')
    out += [f'<circle cx="{mid}" cy="20" r="17" fill="{YELLOW}" stroke="{INK}" stroke-width="3"/>',
            mini_spider(mid, 20, 1.1)]
    return svg(W, H, out)


HEADERS = ["ABOUT", "PROJECTS", "STACK", "CONTRIBUTIONS", "CONTACT"]

if __name__ == "__main__":
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "assets/comic"
    os.makedirs(out_dir, exist_ok=True)
    files = {"banner.svg": banner(), "intro.svg": intro(INTRO), "divider.svg": divider()}
    files.update({f"h-{h.lower()}.svg": header(h) for h in HEADERS})
    files.update({f"project-{slug}.svg": card(*p) for slug, p in PROJECTS.items()})
    for name, content in files.items():
        with open(os.path.join(out_dir, name), "w", encoding="utf-8") as f:
            f.write(content)
    print(f"wrote {len(files)} files to {out_dir}")
