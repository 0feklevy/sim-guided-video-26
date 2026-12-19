"""Fig. 1 builder. Usage: python3 build.py out.svg  (stills next to this file)."""
import base64, os, sys
S = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]

def img(name):
    with open(os.path.join(S, name), 'rb') as f:
        return 'data:image/jpeg;base64,' + base64.b64encode(f.read()).decode()

# Helvetica / Arial advance widths (1/1000 em), regular
AFM = dict(zip(' !"#$%&\'()*+,-./0123456789:;<=>?@', [278,278,355,556,556,889,667,191,333,333,389,584,278,333,278,278]+[556]*10+[278,278,584,584,584,556,1015]))
AFM.update(dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', [667,667,722,722,667,611,778,722,278,500,667,556,833,722,778,667,778,722,667,611,722,667,944,667,667,611])))
AFM.update(dict(zip('abcdefghijklmnopqrstuvwxyz', [556,556,500,556,556,278,556,556,222,222,500,222,833,556,556,556,556,333,500,278,556,500,722,500,500,500])))
AFM.update({'\u201c': 333, '\u201d': 333, '\u2019': 222, '\u2026': 1000, '\u2013': 556})

def width(s, size):
    return sum(AFM.get(c, 556) for c in s) * size / 1000

def wrap(s, w, size):
    out, cur = [], ''
    for word in s.split(' '):
        t = (cur + ' ' + word).strip()
        if width(t, size) <= w or not cur:
            cur = t
        else:
            out.append(cur); cur = word
    out.append(cur)
    return out

# ---- type and colour (two text sizes plus the step titles)
BODY, TITLE = 25, 27            # 25 units = 7.1 pt at 170 mm
LEAD = 30
INK, SUB = '#1b1b1b', '#4a4a4a'
RULE, FRAME, ARROW = '#c9c9c9', '#bdbdbd', '#555555'
GOOD, BAD = '#4c7a5f', '#a3554c'          # desaturated, the only accent
RED, BLUE = '#c4372f', '#2f56a6'          # legend dots = ball colours in the clips
FONT = "Helvetica, Arial, sans-serif"

# ---- grid
W = 1700
G, g = 26, 6                    # column gutter, gap inside a filmstrip
IW, IH = 135, 113               # every image: same size, aspect 660:555
STRIP = 3 * IW + 2 * g
cols = {}
x = 0
for k, w in [('row', 140), ('sim', IW), ('ren', STRIP), ('gen', 284), ('out', STRIP), ('chk', None)]:
    w = w if w else W - x
    cols[k] = (x, w); x += w + G

T_Y = 26
M_Y = 44
M_L = M_Y + IH + 32
SEP = M_L + 2 * LEAD + 22
C_Y = SEP + 22
C_L = C_Y + IH + 32
LEG = C_L + LEAD + 22
H = LEG + 12

o = []; a = o.append

def text(x, y, s, size=BODY, weight=400, fill=SUB, anchor='start', italic=False):
    s = s.replace('&', '&amp;')
    st = ' font-style="italic"' if italic else ''
    a(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{st}>{s}</text>')

def para(x, y, s, w, fill=SUB, italic=False, weight=400):
    ls = wrap(s, w, BODY)
    for i, l in enumerate(ls):
        text(x, y + i * LEAD, l, BODY, weight, fill, italic=italic)
    return len(ls)

def label(col, y, s, fill=SUB, italic=False):
    x, w = cols[col]
    return para(x, y, s, w + G - 12, fill, italic)

def title(col, s, num=None):
    x = cols[col][0]
    if num:
        text(x, T_Y, str(num), TITLE, 600, INK)
        text(x + 24, T_Y, s, TITLE, 600, INK)
    else:
        text(x, T_Y, s, TITLE, 600, INK)

def image(x, y, name):
    a(f'<image x="{x}" y="{y}" width="{IW}" height="{IH}" href="{img(name)}" preserveAspectRatio="xMidYMid slice"/>')
    a(f'<rect x="{x+0.4}" y="{y+0.4}" width="{IW-0.8}" height="{IH-0.8}" fill="none" stroke="{FRAME}" stroke-width="0.8"/>')

def strip(col, y, names):
    for i, n in enumerate(names):
        image(cols[col][0] + i * (IW + g), y, n)

def arrow(x1, x2, y):
    x1 += 4; x2 -= 4
    a(f'<line x1="{x1}" y1="{y}" x2="{x2-1}" y2="{y}" stroke="{ARROW}" stroke-width="1.3"/>')
    a(f'<polyline points="{x2-5},{y-4} {x2},{y} {x2-5},{y+4}" fill="none" stroke="{ARROW}" stroke-width="1.3" stroke-linejoin="miter"/>')

def verdict(cy, good, big, small):
    x = cols['chk'][0]
    c = GOOD if good else BAD
    ix, iy = x + 12, cy - 8
    a(f'<circle cx="{ix}" cy="{iy}" r="12" fill="none" stroke="{c}" stroke-width="1.8"/>')
    if good:
        a(f'<polyline points="{ix-5.5},{iy+0.5} {ix-1.5},{iy+4.5} {ix+6},{iy-4.5}" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
    else:
        a(f'<path d="M{ix-4.5},{iy-4.5} L{ix+4.5},{iy+4.5} M{ix+4.5},{iy-4.5} L{ix-4.5},{iy+4.5}" stroke="{c}" stroke-width="2" stroke-linecap="round"/>')
    text(x + 34, cy + 1, big, TITLE, 600, INK)
    text(x, cy + LEAD + 2, small, BODY, 400, SUB)

def box(y, lines_):
    x, w = cols['gen']
    a(f'<rect x="{x+0.5}" y="{y+0.5}" width="{w-1}" height="{IH-1}" fill="none" stroke="#5a5a5a" stroke-width="1"/>')
    n = len(lines_)
    y0 = y + IH / 2 - (n - 1) * LEAD / 2 + 9
    for i, s in enumerate(lines_):
        text(x + w / 2, y0 + i * LEAD, s, BODY, 400, INK, 'middle')

# ---------------- titles
title('sim', 'Simulate', 1)
title('ren', 'Render', 2)
title('gen', 'Generate', 3)
title('out', 'Generated clip')
title('chk', 'Check', 4)

def rowlabel(y, ls):
    for i, l in enumerate(ls):
        text(0, y + 20 + i * LEAD, l, BODY, 600, INK)

# ---------------- main row: simulation-guided
rowlabel(M_Y, ['With', 'simulation'])
image(cols['sim'][0], M_Y, 'strobe.jpg')
label('sim', M_L, 'Exact motion')
strip('ren', M_Y, ['ref_0.jpg', 'ref_2.5.jpg', 'ref_3.0.jpg'])
label('ren', M_L, 'Plain reference clip')
box(M_Y, ['Kling 4.0', 'Seedance 2.5 Flash', 'Gemini Omni 1.2 Flash'])
label('gen', M_L, '\u201cUse the attached video as the exact motion reference.\u201d + scene text', italic=True)
strip('out', M_Y, ['kwr_0.jpg', 'kwr_2.5.jpg', 'kwr_3.0.jpg'])
label('out', M_L, 'Both balls land together')
verdict(M_Y + IH / 2, True, '38 of 45', 'right and clean')
ym = M_Y + IH / 2
for l, r in [('sim', 'ren'), ('ren', 'gen'), ('gen', 'out'), ('out', 'chk')]:
    arrow(cols[l][0] + cols[l][1], cols[r][0], ym)

# ---------------- control row: text only
a(f'<line x1="0" y1="{SEP}" x2="{W}" y2="{SEP}" stroke="{RULE}" stroke-width="0.8"/>')
rowlabel(C_Y, ['Text', 'only'])
px = cols['sim'][0]; pw = cols['ren'][0] + cols['ren'][1] - px
q = '\u201c\u2026 The launcher fires the red ball out sideways over the edge. At the same moment the clamp lets go of the blue ball. \u2026\u201d'
ql = wrap(q, pw, BODY)
qy = C_Y + IH / 2 - (len(ql) - 1) * LEAD / 2 + 9
for i, l in enumerate(ql):
    text(px, qy + i * LEAD, l, BODY, 400, SUB, italic=True)
label('ren', C_L, '') if False else None
box(C_Y, ['Same models'])
label('gen', C_L, 'Scene text only', italic=True)
strip('out', C_Y, ['ktx_0.jpg', 'ktx_1.5.jpg', 'ktx_2.17.jpg'])
label('out', C_L, 'The dropped ball lands first')
verdict(C_Y + IH / 2, False, '2 of 45', 'right and clean')
yc = C_Y + IH / 2
for l, r in [('ren', 'gen'), ('gen', 'out'), ('out', 'chk')]:
    arrow(cols[l][0] + cols[l][1], cols[r][0], yc)

# ---------------- legend
a(f'<line x1="0" y1="{LEG-36}" x2="{W}" y2="{LEG-36}" stroke="{RULE}" stroke-width="0.8"/>') if False else None
lx = 0
text(lx, LEG, 'Drop vs shoot. Known outcome: both balls land together.', BODY, 400, SUB)
lx = width('Drop vs shoot. Known outcome: both balls land together.', BODY) + 40
for c, s_ in [(RED, 'shot ball'), (BLUE, 'dropped ball')]:
    a(f'<circle cx="{lx+7}" cy="{LEG-8}" r="7" fill="{c}"/>')
    text(lx + 22, LEG, s_, BODY, 400, SUB)
    lx += 22 + width(s_, BODY) + 32

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">\n'
       f'<rect width="{W}" height="{H}" fill="#fff"/>\n' + '\n'.join(o) + '\n</svg>\n')
open(OUT, 'w').write(svg)
print('ok H =', H)
