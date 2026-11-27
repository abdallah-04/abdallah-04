"""Detective Conan version of the profile art: black & white only, manga screentone,
a scope crosshair and typewriter "case file" lettering. Writes into assets/conan/.

Lettering, turned into vector shapes: Special Elite for the name in the banner (Apache
License 2.0) and the lighter Courier Prime for everything else (SIL Open Font License),
both in tools/fonts.
Needs fontTools and Pillow:
    pip install fonttools pillow
    python tools/conan.py assets/conan

The Conan picture is read from the local assets/conan.jpg (kept out of git) and
embedded, shrunk and in greyscale, inside the banner. Shared text comes from banner.py.
"""
import base64
import io
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from banner import PROJECTS, typewriter_css  # noqa: E402
from lettering import Lettering  # noqa: E402

BLACK, WHITE, G1, G2, G3 = "#0a0a0a", "#f5f5f5", "#2a2a2a", "#8a8a8a", "#cfcfcf"
HERE = os.path.dirname(os.path.abspath(__file__))
CONAN_IMG = os.path.join(HERE, "..", "assets", "conan.jpg")
FONTS = os.path.join(HERE, "fonts")
INKED = Lettering(os.path.join(FONTS, "SpecialElite-Regular.ttf"), "e")   # rough typewriter, for the name
TYPE = Lettering(os.path.join(FONTS, "CourierPrime-Regular.ttf"), "r")
BOLD = Lettering(os.path.join(FONTS, "CourierPrime-Bold.ttf"), "b")
letters, measure, wrap = TYPE.letters, TYPE.measure, TYPE.wrap

QUOTE = "THERE IS ONLY ONE TRUTH!"
# adapted from the opening monologue of each Detective Conan episode
CONAN_INTRO = [
    "I'm Abdallah Al-Mufleh, software engineer and student at 42 Amman.",
    "I build mobile and web apps with React Native, Next.js and NestJS.",
    "My tools may change, but my mind stays the same: every bug has a cause, and there is only one truth.",
]
HEADERS = ["PROJECTS", "STACK", "CONTRIBUTIONS", "CONTACT"]


def svg(w, h, body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<defs>{INKED.flush_defs()}{TYPE.flush_defs()}{BOLD.flush_defs()}{defs}</defs>{"".join(body)}</svg>\n')


def screentone(color=G2, opacity=.18, step=6, r=1):
    return (f'<pattern id="tone" width="{step}" height="{step}" patternUnits="userSpaceOnUse" '
            f'patternTransform="rotate(45)"><circle cx="{step / 2}" cy="{step / 2}" r="{r}" '
            f'fill="{color}" fill-opacity="{opacity}"/></pattern>')


def conan_image(px):
    """The Conan picture as a small greyscale JPEG, cropped square around the spotlight."""
    im = Image.open(CONAN_IMG).convert("L")
    side = min(im.size)
    im = im.crop(((im.width - side) // 2, (im.height - side) // 2, (im.width + side) // 2, (im.height + side) // 2))
    buf = io.BytesIO()
    im.resize((px, px), Image.LANCZOS).save(buf, "JPEG", quality=82, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def crosshair(r=34, arm=72, color=WHITE):
    """A sniper-scope reticle centred on (0, 0): ring, long cross lines and tick marks."""
    lines = []
    for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        lines.append(f"M{sx * 10} {sy * 10}L{sx * arm} {sy * arm}")
        for t in range(18, arm, 9):  # tick marks across each arm
            x, y = sx * t, sy * t
            lines.append(f"M{x - sy * 4} {y - sx * 4}L{x + sy * 4} {y + sx * 4}")
    return (f'<circle r="{r}" fill="none" stroke="{color}" stroke-width="2.5"/>'
            f'<path d="{"".join(lines)}" stroke="{color}" stroke-width="2.2" fill="none" stroke-linecap="square"/>'
            f'<circle r="2.5" fill="{color}"/>')


# ---------------------------------------------------------------- pieces

def banner(name="ABDALLAH AL-MUFLEH"):
    W, H = 900, 260
    side = 250
    size, nx, ny = 44, 595, 146  # name size and centre/baseline
    nw = INKED.measure(name, size)
    x0, x1, top, bottom = nx - nw / 2 - 18, nx + nw / 2 + 18, ny - size * .8 - 14, ny + 18
    defs = screentone() + f'<clipPath id="frame"><rect width="{W}" height="{H}" rx="12"/></clipPath>'
    out = ['<g clip-path="url(#frame)">', f'<rect width="{W}" height="{H}" fill="{BLACK}"/>',
           f'<rect width="{W}" height="{H}" fill="url(#tone)"/>',
           f'<clipPath id="spot"><circle cx="{14 + side / 2}" cy="{H / 2}" r="{side * .475:.1f}"/></clipPath>',
           f'<image x="14" y="{(H - side) / 2}" width="{side}" height="{side}" href="{conan_image(side * 2)}" clip-path="url(#spot)"/>',
           INKED.letters(name, nx, ny, size, WHITE, anchor="middle"),
           f'<rect x="{nx - nw / 2:.1f}" y="{ny + 10}" width="{nw:.1f}" height="2" fill="{G2}"/>']
    # "locked" corner brackets around the name
    b = 16
    corners = [(x0, top, 1, 1), (x1, top, -1, 1), (x0, bottom, 1, -1), (x1, bottom, -1, -1)]
    lock = "".join(f"M{x + dx * b:.1f} {y:.1f}H{x:.1f}V{y + dy * b:.1f}" for x, y, dx, dy in corners)
    out.append(f'<path class="lock" d="{lock}" stroke="{WHITE}" stroke-width="3" fill="none"/>')
    # the scope: slides in, overshoots, settles on the name, holds, fades
    cy = (top + bottom) / 2
    out.append(f'<g class="scope">{crosshair()}</g>')
    out.append("</g>")
    out.append(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12" fill="none" stroke="{G1}" stroke-width="2"/>')
    defs += (
        "<style>"
        ".scope{animation:scope 5s ease-in-out infinite}"
        f"@keyframes scope{{0%{{transform:translate({W + 80}px,70px);opacity:0}}"
        f"8%{{transform:translate({W - 60}px,90px);opacity:1}}"
        f"28%{{transform:translate({nx - 150}px,{cy - 30:.0f}px)}}"
        f"38%{{transform:translate({nx + 70}px,{cy + 22:.0f}px)}}"
        f"46%{{transform:translate({nx - 18}px,{cy - 6:.0f}px)}}"
        f"52%,86%{{transform:translate({nx}px,{cy:.0f}px);opacity:1}}"
        f"94%,100%{{transform:translate({nx}px,{cy:.0f}px);opacity:0}}}}"
        ".lock{opacity:0;animation:lock 5s steps(1) infinite}"
        "@keyframes lock{0%,51%{opacity:0}52%,55%{opacity:1}56%,58%{opacity:0}59%,89%{opacity:1}90%,100%{opacity:0}}"
        "</style>")
    return svg(W, H, out, defs)


def intro(blocks):
    """The intro lines as tilted white case-note cards, with a paper clip on the first."""
    W, size, lh, pad = 820, 19, 26, 16
    out, y = [], 28  # room above the first card for the paper clip
    for i, ((bx, rot), block) in enumerate(zip([(20, -1.5), (300, 1), (90, -1)], blocks)):
        lines = wrap(block, size, 450)
        w = max(measure(ln, size) for ln in lines) + pad * 2
        h = len(lines) * lh + pad * 1.4
        cx, cy = bx + w / 2, y + h / 2
        out += [f'<g transform="rotate({rot} {cx:.1f} {cy:.1f})">',
                f'<rect x="{bx + 6}" y="{y + 6}" width="{w:.1f}" height="{h:.1f}" fill="{BLACK}"/>',
                f'<rect x="{bx}" y="{y}" width="{w:.1f}" height="{h:.1f}" fill="{WHITE}" stroke="{BLACK}" stroke-width="3"/>']
        out += [letters(ln, bx + pad, y + pad * .7 + size * .9 + j * lh, size, BLACK) for j, ln in enumerate(lines)]
        if i == 0:  # paper clip
            px = bx + 30  # clipped over the top edge, above the first line of text
            out.append(f'<path d="M{px} {y + 4}V{y - 18}a5 5 0 0 1 10 0V{y + 6}a5 5 0 0 1-10 0V{y - 12}" '
                       f'fill="none" stroke="{G2}" stroke-width="3" stroke-linecap="round"/>')
        out.append("</g>")
        y += h + 18
    return svg(W, int(y + 6), out)


def header(label):
    size = 22
    w = int(BOLD.measure(label, size) + 64)
    out = [f'<rect x="1.5" y="1.5" width="{w - 3}" height="41" rx="3" fill="{BLACK}" stroke="{WHITE}" stroke-width="2"/>',
           f'<circle cx="21" cy="19" r="7" fill="none" stroke="{WHITE}" stroke-width="2.5"/>',
           f'<path d="M26 24L32 30" stroke="{WHITE}" stroke-width="3.5" stroke-linecap="round"/>',
           BOLD.letters(label, 44, 29, size, WHITE)]
    return svg(w, 44, out)


def about_tab(name="abdallah.js", w=900, h=30):
    out = [f'<rect x=".5" y=".5" width="{w - 1}" height="{h + 8}" rx="6" fill="{BLACK}" stroke="{G1}"/>']
    out += [f'<circle cx="{18 + i * 16}" cy="15" r="4.5" fill="{c}"/>' for i, c in enumerate((WHITE, G3, G2))]
    out.append(letters(name, w / 2, 20, 16, WHITE, anchor="middle"))
    return svg(w, h, out)


def case_card(number, title, desc, tags):
    W, H, bar = 440, 170, 42
    defs = screentone(color=G2, opacity=.22, step=5, r=.8)
    out = [f'<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" fill="{WHITE}"/>',
           f'<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" fill="url(#tone)"/>',
           f'<rect x="1.5" y="1.5" width="{W - 3}" height="{bar}" fill="{BLACK}"/>',
           BOLD.letters(f"CASE {number:02d} · {title}", 16, 29, 19, WHITE)]
    for i, ln in enumerate(wrap(desc, 15, W - 36)[:3]):
        out.append(letters(ln, 16, bar + 30 + i * 21, 15, BLACK))
    out.append(letters(tags.replace("·", "/"), 16, H - 16, 13, G2))
    # "SOLVED" stamp
    sx, sy = W - 112, H - 56
    out += [f'<g transform="rotate(-12 {sx + 46} {sy + 16})" opacity=".75">',
            f'<rect x="{sx}" y="{sy}" width="92" height="32" fill="none" stroke="{G2}" stroke-width="3"/>',
            BOLD.letters("SOLVED", sx + 46, sy + 23, 19, G2, anchor="middle"), "</g>"]
    out.append(f'<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" fill="none" stroke="{BLACK}" stroke-width="3"/>')
    return svg(W, H, out, defs)


def divider():
    W, H, mid = 900, 40, 450
    out = [f'<rect x="0" y="{H / 2 - 1}" width="{mid - 34}" height="2" fill="{G2}"/>',
           f'<rect x="{mid + 34}" y="{H / 2 - 1}" width="{W - mid - 34}" height="2" fill="{G2}"/>',
           f'<g transform="translate({mid} {H / 2}) scale(.36)">{crosshair(color=G2)}</g>']
    return svg(W, H, out)


def quote(s=QUOTE, size=22):
    """The catchphrase on a black card, typed out letter by letter with a white cursor."""
    pad = 18
    xs = [pad + measure(s[:i], size) for i in range(len(s) + 1)]
    w, h = int(xs[-1] + pad + 14), int(size + pad * 1.7)
    base = pad * .85 + size * .85
    out = [f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="3" fill="{BLACK}" stroke="{WHITE}" stroke-width="2"/>']
    for i, ch in enumerate(s):
        if ch != " ":
            out.append(f'<g class="k k{i}">{letters(ch, xs[i], base, size, WHITE)}</g>')
    out.append(f'<g class="cur"><rect class="blink" x="0" y="{base - size * .75:.1f}" width="{size * .5:.1f}" '
               f'height="{size * .85:.1f}" fill="{WHITE}"/></g>')
    return svg(w, h, out, defs=typewriter_css(len(s), cursor_x=[round(x + 2, 1) for x in xs]))


if __name__ == "__main__":
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "assets/conan"
    os.makedirs(out_dir, exist_ok=True)
    files = {"banner.svg": banner(), "intro.svg": intro(CONAN_INTRO), "about-tab.svg": about_tab(),
             "divider.svg": divider(), "quote.svg": quote()}
    files.update({f"h-{h.lower()}.svg": header(h) for h in HEADERS})
    files.update({f"project-{slug}.svg": case_card(i + 1, *p) for i, (slug, p) in enumerate(PROJECTS.items())})
    for name, content in files.items():
        with open(os.path.join(out_dir, name), "w", encoding="utf-8") as f:
            f.write(content)
    print(f"wrote {len(files)} files to {out_dir}")
