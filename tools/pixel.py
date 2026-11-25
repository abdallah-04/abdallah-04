"""Generates pixel-art SVGs for the spidey GitHub profile."""
import random, sys, os

OUT = sys.argv[1]
P = 5  # pixel size

FONT = {
'A':["01110","10001","10001","11111","10001","10001","10001"],
'B':["11110","10001","10001","11110","10001","10001","11110"],
'C':["01111","10000","10000","10000","10000","10000","01111"],
'D':["11110","10001","10001","10001","10001","10001","11110"],
'E':["11111","10000","10000","11110","10000","10000","11111"],
'F':["11111","10000","10000","11110","10000","10000","10000"],
'G':["01111","10000","10000","10011","10001","10001","01111"],
'H':["10001","10001","10001","11111","10001","10001","10001"],
'I':["11111","00100","00100","00100","00100","00100","11111"],
'J':["00111","00010","00010","00010","00010","10010","01100"],
'K':["10001","10010","10100","11000","10100","10010","10001"],
'L':["10000","10000","10000","10000","10000","10000","11111"],
'M':["10001","11011","10101","10101","10001","10001","10001"],
'N':["10001","11001","10101","10011","10001","10001","10001"],
'O':["01110","10001","10001","10001","10001","10001","01110"],
'P':["11110","10001","10001","11110","10000","10000","10000"],
'Q':["01110","10001","10001","10001","10101","10010","01101"],
'R':["11110","10001","10001","11110","10100","10010","10001"],
'S':["01111","10000","10000","01110","00001","00001","11110"],
'T':["11111","00100","00100","00100","00100","00100","00100"],
'U':["10001","10001","10001","10001","10001","10001","01110"],
'V':["10001","10001","10001","10001","10001","01010","00100"],
'W':["10001","10001","10001","10101","10101","10101","01010"],
'X':["10001","10001","01010","00100","01010","10001","10001"],
'Y':["10001","10001","01010","00100","00100","00100","00100"],
'Z':["11111","00001","00010","00100","01000","10000","11111"],
'0':["01110","10011","10101","10101","11001","10001","01110"],
'1':["00100","01100","00100","00100","00100","00100","01110"],
'2':["01110","10001","00001","00110","01000","10000","11111"],
'3':["11110","00001","00001","01110","00001","00001","11110"],
'4':["10010","10010","10010","11111","00010","00010","00010"],
'5':["11111","10000","11110","00001","00001","10001","01110"],
'7':["11111","00001","00010","00100","01000","01000","01000"],
'9':["01110","10001","10001","01111","00001","00001","01110"],
' ':["00000"]*7,
',':["00000","00000","00000","00000","00000","00100","01000"],
"'":["00100","00100","01000","00000","00000","00000","00000"],
'!':["00100","00100","00100","00100","00100","00000","00100"],
'.':["00000","00000","00000","00000","00000","00000","00100"],
'-':["00000","00000","00000","01110","00000","00000","00000"],
':':["00000","00100","00000","00000","00000","00100","00000"],
'/':["00001","00010","00010","00100","01000","01000","10000"],
'>':["10000","01000","00100","00010","00100","01000","10000"],
'_':["00000","00000","00000","00000","00000","00000","11111"],
'?':["01110","10001","00001","00110","00100","00000","00100"],
}

def text_px(s, scale):
    return len(s) * 6 * scale - scale

def text(s, x, y, scale, fill, extra=""):
    """Bitmap text as one path. x,y = top-left in px."""
    d = []
    cx = x
    for ch in s.upper():
        g = FONT[ch]
        for r, row in enumerate(g):
            for c, bit in enumerate(row):
                if bit == '1':
                    d.append(f"M{cx+c*scale} {y+r*scale}h{scale}v{scale}h-{scale}z")
        cx += 6 * scale
    return f'<path d="{"".join(d)}" fill="{fill}" {extra}/>'

def ctext(s, cx, y, scale, fill, extra=""):
    return text(s, cx - text_px(s, scale) // 2, y, scale, fill, extra)

def sprite(rows, x, y, palette, p=P):
    """rows: list of strings, chars map to palette colors, '.' = transparent"""
    by = {}
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch == '.':
                continue
            by.setdefault(ch, []).append(f"M{x+c*p} {y+r*p}h{p}v{p}h-{p}z")
    return "".join(f'<path d="{"".join(v)}" fill="{palette[k]}"/>' for k, v in by.items())

# Original mascot: a round little spider with a red body & blue belly stripe.
SPIDER = [
"...k.......k...",
"....k.....k....",
"k....kkkkk....k",
".k..kbbbbbk..k.",
"..kkbwwbwwbkk..",
"....bwpbwpb....",
"k..kbbbbbbbk..k",
".kkkrrrrrrrkkk.",
"...krrruurrk...",
"..kkrrruurrkk..",
".k..krrrrrk..k.",
"k....kkkkk....k",
]
SPIDER_PAL = {'k':'#0b0b14','b':'#1e1e2e','w':'#ffffff','p':'#0b0b14','r':'#e62429','u':'#1e6fff'}
SPIDER_BLINK = [row.replace('w','b').replace('p','b') if i in (4,5) else row for i,row in enumerate(SPIDER)]

STYLE = """<style>
.tw1{animation:tw 2.4s steps(2) infinite}.tw2{animation:tw 3.1s steps(2) infinite .7s}.tw3{animation:tw 1.9s steps(2) infinite 1.2s}
@keyframes tw{0%,100%{opacity:1}50%{opacity:.2}}
.bob{animation:bob 2s steps(4) infinite}
@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(20px)}}
.eyesO{animation:eo 4s steps(1) infinite}.eyesC{animation:ec 4s steps(1) infinite}
@keyframes eo{0%,90%{opacity:1}91%,96%{opacity:0}97%{opacity:1}}
@keyframes ec{0%,90%{opacity:0}91%,96%{opacity:1}97%{opacity:0}}
.gR{animation:gr 3s steps(1) infinite}.gB{animation:gb 3s steps(1) infinite}
@keyframes gr{0%,85%{transform:translate(0,0)}86%{transform:translate(-5px,0)}90%{transform:translate(5px,5px)}94%{transform:translate(0,0)}}
@keyframes gb{0%,85%{transform:translate(0,0)}86%{transform:translate(5px,0)}90%{transform:translate(-5px,-5px)}94%{transform:translate(0,0)}}
.bub{animation:bub 6s steps(1) infinite}
@keyframes bub{0%,20%{opacity:0}21%,85%{opacity:1}86%{opacity:0}}
.cur{animation:cur 1s steps(1) infinite}@keyframes cur{50%{opacity:0}}
</style>"""

def banner():
    W, H = 1200, 340
    random.seed(7)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" shape-rendering="crispEdges">', STYLE]
    # banded pixel sky
    bands = ['#05061a','#080824','#0c0a2c','#120b33','#190b33','#220a2e','#2c0826','#36071c']
    bh = H // len(bands) + 1
    for i, c in enumerate(bands):
        o.append(f'<rect y="{i*bh}" width="{W}" height="{bh}" fill="{c}"/>')
    # stars
    for i in range(45):
        x = random.randrange(0, W//P) * P; y = random.randrange(0, 34) * P
        if 150 < x < 1000 and 55 < y < 215: continue
        cls = random.choice(['tw1','tw2','tw3','',''])
        o.append(f'<rect x="{x}" y="{y}" width="{P}" height="{P}" fill="#ffffff" class="{cls}"/>')
    # pixel moon
    moon = ["...yyyy...","..yyyyyy..",".yyyyyyyy.","yyyyyyoyyy","yyoyyyyyyy","yyyyyyyyyy","yyyyyoyyyy",".yyyyyyyy.","..yyyyyy..","...yyyy..."]
    o.append(sprite(moon, 1095, 30, {'y':'#ffe6b3','o':'#f2c98a'}, 6))
    # pixel web in corner: diagonal stair lines
    web = []
    for (dx, dy) in [(1,0),(3,1),(1,1),(1,3),(0,1)]:
        for t in range(0, 48):
            x = int(t*dx/max(dx,dy)); y = int(t*dy/max(dx,dy))
            if x*P < 260 and y*P < 260:
                web.append(f"M{x*P} {y*P}h{P}v{P}h-{P}z")
    for R in (12, 24, 36, 48):
        for a in range(0, 91, 3):
            import math
            x = int(R*math.cos(math.radians(a))); y = int(R*math.sin(math.radians(a)))
            web.append(f"M{x*P} {y*P}h{P}v{P}h-{P}z")
    o.append(f'<path d="{"".join(web)}" fill="#aab4ff" fill-opacity=".55"/>')
    # skyline
    x = 0
    wins = []
    while x < W:
        bw = random.choice([8,10,12,14,16]) * P
        bh_ = random.choice([10,12,14,16,18,20]) * P
        top = H - bh_
        o.append(f'<rect x="{x}" y="{top}" width="{bw}" height="{bh_}" fill="#07030f"/>')
        if random.random() < .3:
            o.append(f'<rect x="{x+bw//2-P}" y="{top-6*P}" width="{P*2}" height="{6*P}" fill="#07030f"/>')
            o.append(f'<rect x="{x+bw//2-P}" y="{top-7*P}" width="{P*2}" height="{P}" fill="#e62429" class="tw1"/>')
        for wy in range(top + 3*P, H - 2*P, 4*P):
            for wx in range(x + 2*P, x + bw - 2*P, 3*P):
                if random.random() < .22:
                    wins.append((wx, wy, random.choice(['tw1','tw2','tw3','','',''])))
        x += bw
    for wx, wy, c in wins:
        o.append(f'<rect x="{wx}" y="{wy}" width="{P}" height="{P*2}" fill="#ffd36b" class="{c}"/>')
    # title with red/blue glitch layers
    t = "HEY, I'M ABDALLAH"
    o.append(ctext(t, 560, 70, 7, '#1e6fff', 'class="gB"'))
    o.append(ctext(t, 560, 70, 7, '#e62429', 'class="gR"'))
    o.append(ctext(t, 564, 74, 7, '#05061a'))
    o.append(ctext(t, 560, 70, 7, '#ffffff'))
    o.append(ctext("FRONTEND DEV BY DAY - BUG SQUASHER BY NIGHT", 560, 150, 3, '#e8ecff'))
    sub = "> SPIDEY-SENSE: ON"
    o.append(ctext(sub + " ", 560, 185, 3, '#8fa6ff'))
    cx = 560 + text_px(sub + " ", 3)//2 - 3*5
    o.append(f'<rect x="{cx}" y="185" width="15" height="21" fill="#8fa6ff" class="cur"/>')
    # spider on thread
    sx, sy = 1050, 0
    o.append('<g class="bob">')
    o.append(f'<rect x="{sx+28}" y="0" width="{P}" height="{110}" fill="#c9d1ff" fill-opacity=".8"/>')
    o.append(f'<g class="eyesO">{sprite(SPIDER, sx-28, 105, SPIDER_PAL, 8)}</g>')
    o.append(f'<g class="eyesC" opacity="0">{sprite(SPIDER_BLINK, sx-28, 105, SPIDER_PAL, 8)}</g>')
    o.append('</g>')
    # speech bubble
    o.append('<g class="bub">')
    o.append('<rect x="880" y="225" width="130" height="50" fill="#ffffff"/><rect x="875" y="230" width="140" height="40" fill="#ffffff"/>')
    o.append('<rect x="1010" y="225" width="10" height="5" fill="#ffffff"/><rect x="1015" y="220" width="10" height="5" fill="#ffffff"/>')
    o.append(ctext("IT WORKS ON", 945, 235, 2, '#0b0b14'))
    o.append(ctext("MY MACHINE!", 945, 253, 2, '#e62429'))
    o.append('</g>')
    o.append('</svg>')
    return "\n".join(o)

def divider():
    W, H = 1200, 30
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" shape-rendering="crispEdges">', STYLE]
    d = []
    for x in range(0, W, P):
        y = 2 + (x // P) % 4 if (x // (P*4)) % 2 == 0 else 5 - (x // P) % 4
        d.append(f"M{x} {y*P}h{P}v{P}h-{P}z")
    o.append(f'<path d="{"".join(d)}" fill="#e62429"/>')
    mini = ["k.k.k","kuuuk","krrrk","k.k.k"]
    for x in (300, 600, 900):
        o.append(f'<g class="tw{1 + x//300 % 3}">' + sprite(mini, x, 5, {'k':'#c9d1ff','r':'#e62429','u':'#1e6fff'}, 5) + '</g>')
    o.append('</svg>')
    return "\n".join(o)

def header(label):
    W, H = 900, 60
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" shape-rendering="crispEdges">', STYLE]
    o.append(sprite(["k.k.k","kuuuk","krrrk","k.k.k"], 0, 18, {'k':'#c9d1ff','r':'#e62429','u':'#1e6fff'}, 6))
    o.append(text(label, 50, 13, 5, '#e62429'))
    o.append(text(label, 46, 9, 5, '#ffffff'))
    o.append(f'<rect x="{50 + text_px(label,5) + 10}" y="9" width="15" height="35" fill="#1e6fff" class="cur"/>')
    o.append('</svg>')
    return "\n".join(o)

os.makedirs(OUT, exist_ok=True)
open(f"{OUT}/pixel-banner.svg","w").write(banner())
open(f"{OUT}/pixel-divider.svg","w").write(divider())
for slug, label in [("whoami","WHOAMI"),("stack","WEB-SHOOTERS"),("sense","SPIDEY-SENSE"),
                    ("stats","WEB STATS"),("villains","VILLAINS DEFEATED"),("joke","JOKE OF THE DAY"),
                    ("snake","THE SPIDER EATS"),("contact","SEND A WEB SIGNAL")]:
    open(f"{OUT}/h-{slug}.svg","w").write(header(label))
print("done")
