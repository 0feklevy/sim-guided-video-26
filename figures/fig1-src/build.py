"""Fig. 1 builder.  Usage: /usr/bin/python3 strobe.py && /usr/bin/python3 assets.py && /usr/bin/python3 build.py out.svg && ./render.sh out.svg ..
Units: 1700 = 170 mm, so 10 units = 1 mm and 1 pt = 3.528 units.
Design layer: AI-drawn objects in ai/ (laptop, film strip, prism, paper; prompts in ai/prompts.md).
Data layer: every picture of balls is real. The laptop screen and film frames carry the real simulation
(strobe_simw, render_0..2, pasted in by assets.py) and the two results are the real strobes of the clips."""
import base64, json, os, sys
from PIL import Image
S = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
M = json.load(open(os.path.join(S, 'strobe.json')))

def uri(name):
    with open(os.path.join(S, name), 'rb') as f:
        return 'data:image/jpeg;base64,' + base64.b64encode(f.read()).decode()
def size(name): return Image.open(os.path.join(S, name)).size

# Helvetica advance widths (1/1000 em); Helvetica Neue runs ~3 % wider, kept as slack
AFM = dict(zip(' !"#$%&\'()*+,-./0123456789:;<=>?@', [278,278,355,556,556,889,667,191,333,333,389,584,278,333,278,278]+[556]*10+[278,278,584,584,584,556,1015]))
AFM.update(dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', [667,667,722,722,667,611,778,722,278,500,667,556,833,722,778,667,778,722,667,611,722,667,944,667,667,611])))
AFM.update(dict(zip('abcdefghijklmnopqrstuvwxyz', [556,556,500,556,556,278,556,556,222,222,500,222,833,556,556,556,556,333,500,278,556,500,722,500,500,500])))
AFM.update({'\u201c': 333, '\u201d': 333, '\u2019': 222, '\u2026': 1000})
def width(s, size): return sum(AFM.get(c, 556) for c in s) * size / 1000 * 1.03
def wrap(s, w, size):
    out, cur = [], ''
    for word in s.split(' '):
        t = (cur + ' ' + word).strip()
        if width(t, size) <= w or not cur: cur = t
        else: out.append(cur); cur = word
    return out + [cur]

# ---- type and colour: one family, two sizes
FONT = "'Helvetica Neue', Helvetica, Arial, sans-serif"
SM, LG = 24.7, 28.2             # 7 pt and 8 pt
LEAD = 33
INK, GREY = '#1c1c1e', '#686868'  # grey on white 5.6:1
ARROW = '#9a9a9a'
GOOD, BAD = '#3d7a52', '#b04a3f'
RED, BLUE = '#d8453b', '#2f6bd0'

# ---- grid
W = 1700
LBLX = 22                                   # rotated row labels
AX, AW = 50, 250                            # 1 laptop / paper
BX, BW = AX + AW + 30, 300                  # 2 film strip / prompt words
NAMES = ['Kling 4.0', 'Seedance 2.5 Flash', 'Gemini Omni 1.2 Flash']
CW = max(width(n, SM) for n in NAMES) + 40  # 3 the shared model; its longest name clears the joining lines
CX = BX + BW + 30
DX = CX + CW + 30
EW = 30 + max(width('Level at every flash', LG), width('Both balls land together', SM), width('Dropped ball lands first', SM)) + 18
DW = W - DX - 28 - EW; DH = DW * 4 / 5         # 4 the real strobes take what is left
EX = DX + DW + 28                           # verdicts
HEAD = 30
R1 = 62
R2 = R1 + DH + 56
Y1, Y2 = R1 + DH / 2, R2 + DH / 2           # row axes: every arrow and object centres on them
PCY = (Y1 + Y2) / 2
H = round(R2 + DH + 8)

o = []; a = o.append
def esc(s): return ''.join(c if ord(c) < 128 else f'&#{ord(c)};' for c in s.replace('&', '&amp;'))
def text(x, y, s, size=SM, fill=GREY, weight=400, anchor='start', extra=''):
    a(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{extra}>{esc(s)}</text>')
def image(x, y, w, name):
    iw, ih = size(name); h = w * ih / iw
    a(f'<image x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" href="{uri(name)}"/>')
    return h
def head(x1, x2, y):   # arrowhead pointing right, tip at x2
    a(f'<path d="M{x2 - 8:.1f} {y - 5:.1f}L{x2:.1f} {y:.1f}L{x2 - 8:.1f} {y + 5:.1f}" stroke="{ARROW}" stroke-width="1.3" fill="none" stroke-linejoin="round" stroke-linecap="round"/>')
def line(d): a(f'<path d="{d}" stroke="{ARROW}" stroke-width="1.3" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
def arrow(x1, x2, y): line(f'M{x1:.1f} {y:.1f}H{x2 - 1:.1f}'); head(x1, x2, y)
def elbow(x1, y1, xm, y2, x2, r=16):
    """horizontal from (x1,y1) to xm, rounded turn, vertical to y2, rounded turn, horizontal to x2"""
    s = 1 if y2 > y1 else -1
    line(f'M{x1:.1f} {y1:.1f}H{xm - r:.1f}Q{xm:.1f} {y1:.1f} {xm:.1f} {y1 + s * r:.1f}'
         f'V{y2 - s * r:.1f}Q{xm:.1f} {y2:.1f} {xm + r:.1f} {y2:.1f}H{x2:.1f}')

def strobe(x, y, w, h, key):
    m = M[key]
    a(f'<image x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" href="{uri(f"strobe_{key}.jpg")}" preserveAspectRatio="none"/>')
    k = h / m['h']; last = -99
    for by in m['blue']:
        if by - last < 12: continue          # two flashes before release: one line, not a double line
        last = by
        a(f'<path d="M{x + 1:.1f} {y + by * k:.1f}H{x + w - 1:.1f}" stroke="#000" stroke-opacity=".24" stroke-width="1"/>')
    a(f'<rect x="{x + .5:.1f}" y="{y + .5:.1f}" width="{w - 1:.1f}" height="{h - 1:.1f}" fill="none" stroke="#000" stroke-opacity=".12" stroke-width="1"/>')

def title(x, n, s):
    text(x, HEAD, str(n), LG, GREY, 500)
    text(x + 22, HEAD, s, LG, INK, 500)
title(AX, 1, 'Simulate'); title(BX, 2, 'Render'); title(CX, 3, 'Generate'); title(DX, 4, 'Check')
for yc, s in zip([Y1, Y2], ['Simulation-guided', 'Text only']):
    text(LBLX, yc, s, LG, INK, 500, 'middle', f' transform="rotate(-90 {LBLX} {yc:.1f})"')

# ---- row 1: laptop with the real simulation, then the plain clip as a film strip
lw, lh = size('ai/laptop_sim.jpg'); LH = AW * lh / lw
ly = Y1 - LH / 2
image(AX, ly, AW, 'ai/laptop_sim.jpg')
ky = ly + LH + 26
kx = AX + AW / 2 - (width('shot', SM) + width('dropped', SM) + 12 + 12 + 26) / 2   # key centred under the laptop
a(f'<circle cx="{kx + 6:.1f}" cy="{ky - 8}" r="6" fill="{RED}"/>'); text(kx + 18, ky, 'shot')
kx2 = kx + 18 + width('shot', SM) + 20
a(f'<circle cx="{kx2 + 6:.1f}" cy="{ky - 8}" r="6" fill="{BLUE}"/>'); text(kx2 + 18, ky, 'dropped')
fw, fh = size('ai/film_render.jpg'); FH = BW * fh / fw
image(BX, Y1 - FH / 2, BW, 'ai/film_render.jpg')
text(BX + BW / 2, Y1 + FH / 2 + 32, 'Plain clip', SM, GREY, 400, 'middle')
arrow(AX + AW + 4, BX - 6, Y1)

# ---- row 2: the prompt, in words only
pw, ph = size('ai/paper.jpg'); PW = 150; PH = PW * ph / pw
px, py = AX + (AW - PW) / 2, Y2 - PH / 2
image(px, py, PW, 'ai/paper.jpg')
for i, f in enumerate([.70, .70, .70, .70, .70, .42]):   # quiet ruled lines standing for text (decoration, not data)
    yy = py + PH * (.20 + i * .085); xx = px + PW * .16
    a(f'<path d="M{xx:.1f} {yy:.1f}H{xx + PW * f:.1f}" stroke="#c9c6bf" stroke-width="3" stroke-linecap="round"/>')
q = '\u201c\u2026 The launcher fires the red ball out sideways over the edge. At the same moment the clamp lets go of the blue ball. \u2026\u201d'
ql = wrap(q, BW - 4, SM)
qh = LEAD * len(ql) + LEAD + 8
qy = Y2 - qh / 2 + 22
text(BX, qy, 'Outcome not stated', SM, INK, 500)
text(AX + AW / 2, py + PH + 22, 'Prompt in words', SM, GREY, 400, 'middle')
for i, l in enumerate(ql): text(BX, qy + LEAD + 8 + i * LEAD, l, SM, GREY)

# ---- 3: one prism for the shared video models; both rows run into it and out again
prw = 168; prism_w, prism_h = size('ai/prism.jpg'); prh = prw * prism_h / prism_w
pcx = CX + CW / 2
group_h = prh + 20 + LEAD * len(NAMES) + 4
pty = PCY - prh * .46 - 6                       # the prism's mid-height (46 % of its crop) sits on PCY
image(pcx - prw / 2, pty, prw, 'ai/prism.jpg')
inx, outx = pcx - prw / 2 + prw * .255, pcx - prw / 2 + prw * .776   # left and right faces at mid-height
ny = pty + prh + 30
text(pcx, ny, 'Video model', LG, INK, 500, 'middle')
for i, s in enumerate(NAMES): text(pcx, ny + (i + 1) * LEAD + 2, s, SM, GREY, 400, 'middle')
jx_in, jx_out = CX + 6, CX + CW - 6
elbow(BX + BW + 10, Y1, jx_in, PCY, inx - 10)
elbow(BX + BW + 10, Y2, jx_in, PCY, inx - 10)
head(0, inx - 6, PCY)
elbow(outx + 8, PCY, jx_out, Y1, DX - 10); head(0, DX - 8, Y1)
elbow(outx + 8, PCY, jx_out, Y2, DX - 10); head(0, DX - 8, Y2)

# ---- 4: the real results and verdicts
strobe(DX, R1, DW, DH, 'ref'); strobe(DX, R2, DW, DH, 'txt')
def mark(x, y, ok):
    if ok:
        a(f'<path d="M{x:.1f} {y - 9:.1f}L{x + 6.5:.1f} {y - 2:.1f}L{x + 18:.1f} {y - 19:.1f}" stroke="{GOOD}" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    else:
        a(f'<path d="M{x + 2:.1f} {y - 18:.1f}L{x + 16:.1f} {y - 2:.1f}M{x + 16:.1f} {y - 18:.1f}L{x + 2:.1f} {y - 2:.1f}" stroke="{BAD}" stroke-width="3" fill="none" stroke-linecap="round"/>')
def verdict(top, ok, head_, sub, n):
    y = top + 21
    mark(EX, y, ok)
    text(EX + 30, y, head_, LG, INK, 500)
    text(EX + 30, y + LEAD, sub, SM, GREY)
    text(EX + 30, y + 2 * LEAD + 34, n, LG, INK, 500)
    text(EX + 30, y + 3 * LEAD + 34, 'right and clean', SM, GREY)
verdict(R1, True, 'Level at every flash', 'Both balls land together', '39 of 45 clips')
verdict(R2, False, 'Not level', 'Dropped ball lands first', '7 of 45 clips')

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">\n'
       f'<rect width="{W}" height="{H}" fill="#fff"/>\n' + '\n'.join(o) + '\n</svg>\n')
open(OUT, 'w').write(svg)
need = EX + 30 + width('Level at every flash', LG)
print(f'ok H={H} CW={CW:.0f} E right edge={need:.0f} of {W}; quote lines={len(ql)}')
