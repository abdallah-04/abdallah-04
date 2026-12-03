"""Comic-book version of the profile art: cream paper, halftone dots, action lines,
ink outlines and comic lettering. Writes into assets/comic/.

The lettering uses the Bangers font (tools/fonts, SIL Open Font License), turned into
vector shapes so the SVGs need no font to display. That step needs fontTools:
    pip install fonttools
    python tools/comic.py assets/comic

The text itself (intro, projects) is shared with the pixel version in banner.py.
The Spider-Man picture and the spider emblem are read from the local source images in
assets/ (kept out of git) and embedded, shrunk, inside the SVGs.
"""
import base64
import io
import math
import os
import random
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from banner import INTRO, PROJECTS, QUOTE, SPIDEY, typewriter_css  # noqa: E402
from lettering import Lettering  # noqa: E402

PAPER, INK, RED, BLUE, YELLOW = "#f3e6c4", "#141414", "#d6322f", "#2b5aa8", "#ffd23f"
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
HERO_IMG = os.path.join(ASSETS, "comic spider man example.jpg")
EMBLEM_IMG = os.path.join(ASSETS, "commic icon.jfif")

LETTERING = Lettering(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "Bangers-Regular.ttf"))
measure, letters, wrap = LETTERING.measure, LETTERING.letters, LETTERING.wrap
# easier-to-read comic font (Comic Neue, SIL Open Font License) for small body text on cards
BODY = Lettering(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "ComicNeue-Bold.ttf"), "c")


# ---------------------------------------------------------------- images

def _data_uri(img, fmt, **kw):
    buf = io.BytesIO()
    img.save(buf, fmt, **kw)
    return f"data:image/{fmt.lower()};base64,{base64.b64encode(buf.getvalue()).decode()}"


def hero(px):
    """The comic Spider-Man picture, square, as a small JPEG."""
    im = Image.open(HERO_IMG).convert("RGB")
    side = min(im.size)
    im = im.crop(((im.width - side) // 2, 0, (im.width + side) // 2, side))
    return _data_uri(im.resize((px, px), Image.LANCZOS), "JPEG", quality=82, optimize=True)


def emblem(height_px):
    """The red spider emblem with its checkerboard background removed: (data uri, width/height)."""
    im = Image.open(EMBLEM_IMG).convert("RGB")
    im = im.resize((im.width * height_px * 2 // im.height, height_px * 2), Image.LANCZOS)
    rgb = np.asarray(im).astype(int)
    # alpha from how red a pixel is: the grey/white checkerboard -> 0, the emblem -> 255
    redness = rgb[..., 0] - rgb[..., 1:].max(axis=2)
    alpha = Image.fromarray(np.clip((redness - 40) * 4, 0, 255).astype("uint8"))
    im = im.convert("RGBA")
    im.putalpha(alpha)
    im = im.crop(alpha.getbbox())
    ratio = im.width / im.height
    im = im.resize((round(height_px * ratio), height_px), Image.LANCZOS)
    return _data_uri(im, "PNG", optimize=True), ratio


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


def svg(w, h, body, defs=""):
    glyphs = LETTERING.flush_defs() + BODY.flush_defs()
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<defs>{glyphs}{defs}</defs>{"".join(body)}</svg>\n')


# ---------------------------------------------------------------- pieces

def banner(name="ABDALLAH AL-MUFLEH"):
    W, H = 900, 260
    px, py, side = 38, 24, 212  # the Spider-Man panel
    cx, cy = px + side / 2, py + side / 2
    defs = halftone_defs(step=7, r=1.7, opacity=.32, edge_only=True) + (
        f'<clipPath id="panel"><rect width="{W}" height="{H}"/></clipPath>')
    out = ['<g clip-path="url(#panel)">', f'<rect width="{W}" height="{H}" fill="{PAPER}"/>',
           f'<rect width="{W}" height="{H}" fill="url(#dots)" mask="url(#edge)"/>']
    out += action_lines(cx, cy, 56, 120, 1000, seed=3, opacity=.7)
    # the comic Spider-Man as a tilted panel with an ink frame and a hard shadow
    # (the outer group takes the "jolt" animation; the inner one keeps the tilt)
    out += ['<g class="jolt">', f'<g transform="rotate(-3 {cx} {cy})">',
            f'<rect x="{px + 7}" y="{py + 7}" width="{side}" height="{side}" fill="{INK}"/>',
            f'<image x="{px}" y="{py}" width="{side}" height="{side}" href="{hero(side * 2)}"/>',
            f'<rect x="{px}" y="{py}" width="{side}" height="{side}" fill="none" stroke="{INK}" stroke-width="6"/>',
            "</g></g>"]
    # spider-sense: the bolts flash and shake one after another every few seconds
    bolts = [[(262, 40), (284, 26), (280, 42), (304, 30)],
             [(270, 84), (298, 78), (288, 92), (318, 88)],
             [(236, 24), (250, 12), (252, 24), (268, 14)]]
    for i, pts in enumerate(bolts):
        out.append(f'<g class="ss" style="animation-delay:{i * .09:.2f}s">{bolt(pts, w=5 if i < 2 else 4)}</g>')
    # title: ink shadow, then yellow letters with a thick ink outline
    size, tx, ty = 64, 600, 152
    out.append(letters(name, tx + 6, ty + 6, size, INK, anchor="middle"))
    out.append(letters(name, tx, ty, size, YELLOW, stroke=INK, stroke_w=7, anchor="middle"))
    out.append("</g>")
    out.append(f'<rect x="3" y="3" width="{W - 6}" height="{H - 6}" fill="none" stroke="{INK}" stroke-width="6"/>')
    defs += (
        "<style>"
        # the bolts pop in at 30% and stay up until ~90% of each 4s cycle
        ".ss{transform-box:fill-box;transform-origin:center;opacity:0;animation:tingle 4s linear infinite}"
        "@keyframes tingle{0%,30%{opacity:0;transform:scale(.6)}"
        "34%{opacity:1;transform:scale(1.18) rotate(-6deg)}38%{transform:scale(.95) rotate(4deg)}"
        "42%{transform:scale(1.1) rotate(-3deg)}46%,88%{opacity:1;transform:scale(1)}"
        "94%,100%{opacity:0;transform:scale(.8)}}"
        ".jolt{animation:jolt 4s linear infinite}"
        "@keyframes jolt{0%,32%,42%,100%{transform:translate(0,0)}"
        "34%{transform:translate(-3px,2px)}36%{transform:translate(3px,-2px)}38%{transform:translate(-2px,1px)}"
        "40%{transform:translate(1px,0)}}"
        "</style>")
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
           f'<image x="12" y="9" width="{30 * EMBLEM_RATIO:.1f}" height="30" href="{EMBLEM_30}"/>',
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
    for i, ln in enumerate(BODY.wrap(desc, 15, W - 40)[:3]):
        out.append(BODY.letters(ln, 20, 74 + i * 20, 15, INK))
    tags = tags.replace("·", " / ")
    tw = BODY.measure(tags, 13) + 24
    out += [f'<rect x="16" y="{H - 38}" width="{tw:.1f}" height="24" rx="12" fill="#fff" stroke="{INK}" stroke-width="2.5"/>',
            BODY.letters(tags, 28, H - 21, 13, BLUE)]
    out.append(f'<rect x="3" y="3" width="{W - 6}" height="{H - 6}" fill="none" stroke="{INK}" stroke-width="5"/>')
    return svg(W, H, out, defs)


ABOUT = [
    ("ROLE", "Software Engineer"),
    ("SCHOOL", "42 Amman / B.Sc. Computer Science @ Al-Balqa Applied University"),
    ("WORK", "Full Stack Developer @ Crown Prince Foundation"),
    ("FOCUS", "React Native / Next.js / NestJS / TypeScript / C & Linux system programming"),
    ("BACKEND", "Node.js / NestJS / Strapi / Firebase / PostgreSQL"),
]


def about_card(fields, name="ABDALLAH AL-MUFLEH"):
    """A comic 'secret file': red title bar, then one labelled row per field."""
    W, bar, size, lh = 820, 50, 18, 24
    lx, lw, vx = 22, 104, 148  # label tag x / width, value x
    rows = [(label, BODY.wrap(value, size, W - vx - 30)) for label, value in fields]
    H = bar + 18 + sum(len(lines) * lh + 18 for _, lines in rows) + 6
    inner_w, inner_h = W - 14, H - 14  # leave room for the hard shadow
    defs = halftone_defs(step=6, r=1.1, opacity=.14)
    defs += f'<clipPath id="bar"><rect x="3" y="3" width="{inner_w - 6}" height="{bar - 2}"/></clipPath>'
    out = [f'<rect x="10" y="10" width="{inner_w}" height="{inner_h}" fill="{INK}"/>',
           f'<rect x="3" y="3" width="{inner_w - 6}" height="{inner_h - 6}" fill="{PAPER}"/>',
           f'<rect x="3" y="3" width="{inner_w - 6}" height="{inner_h - 6}" fill="url(#dots)"/>',
           f'<rect x="3" y="3" width="{inner_w - 6}" height="{bar}" fill="{RED}"/>',
           f'<rect x="3" y="{bar + 1}" width="{inner_w - 6}" height="4" fill="{INK}"/>',
           '<g clip-path="url(#bar)">']
    out += action_lines(inner_w - 60, 28, 16, 4, 90, seed=11, width=(2, 6), opacity=.35)
    out.append("</g>")
    out.append(letters(f"SECRET FILE: {name}", 20, 40, 30, YELLOW, stroke=INK, stroke_w=5))
    # a "TOP SECRET" stamp on the title bar
    sx, sy = inner_w - 150, 12
    out += [f'<g transform="rotate(-7 {sx + 60} {sy + 15})" opacity=".9">',
            f'<rect x="{sx}" y="{sy}" width="122" height="30" fill="none" stroke="{PAPER}" stroke-width="3"/>',
            letters("TOP SECRET", sx + 61, sy + 23, 20, PAPER, anchor="middle"), "</g>"]
    y = bar + 18
    for i, (label, lines) in enumerate(rows):
        rh = len(lines) * lh
        if i:
            out.append(f'<rect x="18" y="{y - 10}" width="{inner_w - 42}" height="2" fill="{INK}" fill-opacity=".35"/>')
        out += [f'<rect x="{lx}" y="{y - 1}" width="{lw}" height="26" fill="{YELLOW}" stroke="{INK}" stroke-width="2.5"/>',
                letters(label, lx + lw / 2, y + 19, 17, INK, anchor="middle")]
        for j, ln in enumerate(lines):
            out.append(BODY.letters(ln, vx, y + 18 + j * lh, size, INK))
        y += rh + 18
    out.append(f'<rect x="3" y="3" width="{inner_w - 6}" height="{inner_h - 6}" fill="none" stroke="{INK}" stroke-width="5"/>')
    return svg(W, H, out, defs)


def quote(s=QUOTE, size=22):
    """The closing quote in a yellow caption box, typed out letter by letter with an ink cursor."""
    pad = 16
    xs = [pad + measure(s[:i], size) for i in range(len(s) + 1)]
    w, h = int(xs[-1] + pad + 12), int(size + pad * 1.6)
    base = pad * .8 + size * .85
    out = [f'<rect x="5" y="5" width="{w - 6}" height="{h - 6}" fill="{INK}"/>',
           f'<rect x="1.5" y="1.5" width="{w - 7}" height="{h - 7}" fill="{YELLOW}" stroke="{INK}" stroke-width="3"/>']
    for i, ch in enumerate(s):
        if ch != " ":
            out.append(f'<g class="k k{i}">{letters(ch, xs[i], base, size, INK)}</g>')
    out.append(f'<g class="cur"><rect class="blink" x="0" y="{base - size * .8:.1f}" width="4" '
               f'height="{size * .9:.1f}" fill="{RED}"/></g>')
    return svg(w, h, out, defs=typewriter_css(len(s), cursor_x=[round(x + 2, 1) for x in xs]))


def universe_label():
    """'ALSO IN OTHER UNIVERSES:' caption for the footer that links to the other versions."""
    parts, w, h = caption(["ALSO IN OTHER UNIVERSES:"], 4, 6, 20, -1.5)
    return svg(int(w + 14), int(h + 16), parts)


def universe_tag(kind):
    """A small black tag for another version of the profile: 'pixel' or 'detective'."""
    label = "PIXEL" if kind == "pixel" else "DETECTIVE"
    size = 22
    w = int(measure(label, size) + 74)
    out = [f'<rect x="7" y="9" width="{w - 12}" height="40" fill="{INK}"/>',
           f'<rect x="3" y="5" width="{w - 12}" height="40" fill="{INK}" stroke="{YELLOW}" stroke-width="3"/>']
    if kind == "pixel":  # a tiny copy of the pixel-version Spider-Man
        colors = {"R": RED, "B": BLUE, "W": "#fff", "G": "#ccc"}
        p = 1.2
        out += [f'<rect x="{12 + c * p:.1f}" y="{9 + r * p:.1f}" width="{p}" height="{p}" fill="{colors[ch]}"/>'
                for r, row in enumerate(SPIDEY) for c, ch in enumerate(row) if ch in colors]
    else:  # a magnifying glass for the detective version
        out += ['<circle cx="24" cy="21" r="8" fill="none" stroke="#fff" stroke-width="3"/>',
                '<path d="M30 27L37 34" stroke="#fff" stroke-width="4" stroke-linecap="round"/>']
    out.append(letters(label, 48, 34, size, YELLOW))
    return svg(w, 54, out)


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
            f'<image x="{mid - 11 * EMBLEM_RATIO:.1f}" y="9" width="{22 * EMBLEM_RATIO:.1f}" height="22" href="{EMBLEM_30}"/>']
    return svg(W, H, out)


EMBLEM_30, EMBLEM_RATIO = emblem(90)  # drawn at 30px or less, stored at 3x for sharp screens
HEADERS = ["ABOUT", "PROJECTS", "STACK", "CONTRIBUTIONS", "CONTACT"]

if __name__ == "__main__":
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "assets/comic"
    os.makedirs(out_dir, exist_ok=True)
    files = {"banner.svg": banner(), "intro.svg": intro(INTRO), "about.svg": about_card(ABOUT),
             "divider.svg": divider(), "quote.svg": quote(), "universes.svg": universe_label(),
             "universe-pixel.svg": universe_tag("pixel"), "universe-detective.svg": universe_tag("detective")}
    files.update({f"h-{h.lower()}.svg": header(h) for h in HEADERS})
    files.update({f"project-{slug}.svg": card(*p) for slug, p in PROJECTS.items()})
    for name, content in files.items():
        with open(os.path.join(out_dir, name), "w", encoding="utf-8") as f:
            f.write(content)
    print(f"wrote {len(files)} files to {out_dir}")
