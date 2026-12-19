"""Fig. 1 builder.  Usage: /usr/bin/python3 strobe.py && python3 build.py out.svg && ./render.sh out.svg ..
Units: 1700 = 170 mm, so 10 units = 1 mm and 1 pt = 3.528 units."""
import base64, json, os, sys
S = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
M = json.load(open(os.path.join(S, 'strobe.json')))

def img(name):
    with open(os.path.join(S, name), 'rb') as f:
        return 'data:image/jpeg;base64,' + base64.b64encode(f.read()).decode()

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
LINE, ARROW = '#d2d2d2', '#a0a0a0'
GOOD, BAD = '#3d7a52', '#b04a3f'
RED, BLUE = '#d8453b', '#2f6bd0'

# ---- grid
W = 1700
LBLX = 22                        # rotated row labels
AX, AW = 44, 300; AH = AW * 4 / 5
BGAP = 9; BFH = (AH - 2 * BGAP) / 3; BW = BFH * 16 / 10; BX = AX + AW + 44
CX = BX + BW + 44; CW = 280
DX = CX + CW + 44; DW = 460; DH = DW * 4 / 5
EX = DX + DW + 34
HEAD = 30                        # step titles baseline
R1 = 62                          # row 1 image top (big image)
R2 = R1 + DH + 64
TOP = [R1, R2]
AXIS = [R1 + AH / 2, R2 + AH / 2]     # arrows run at the centre of the small images; all images hang from the row top
H = round(R2 + DH + 8)

o = []; a = o.append
def esc(s): return s.replace('&', '&amp;')
def text(x, y, s, size=SM, fill=GREY, weight=400, anchor='start', extra=''):
    a(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{extra}>{esc(s)}</text>')

def arrow(x1, x2, y):
    a(f'<path d="M{x1:.1f} {y:.1f}H{x2 - 1:.1f}" stroke="{ARROW}" stroke-width="1.3" fill="none"/>')
    a(f'<path d="M{x2 - 8:.1f} {y - 5:.1f}L{x2:.1f} {y:.1f}L{x2 - 8:.1f} {y + 5:.1f}" stroke="{ARROW}" stroke-width="1.3" fill="none" stroke-linejoin="round" stroke-linecap="round"/>')

def photo(x, y, w, h, name):
    a(f'<image x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" href="{img(name)}" preserveAspectRatio="none"/>')
    a(f'<rect x="{x + .5:.1f}" y="{y + .5:.1f}" width="{w - 1:.1f}" height="{h - 1:.1f}" fill="none" stroke="#000" stroke-opacity=".12" stroke-width="1"/>')

def strobe(x, y, w, h, key):
    m = M[key]; photo(x, y, w, h, f'strobe_{key}.jpg')
    k = h / m['h']
    last = -99
    for by in m['blue']:
        if by - last < 12: continue          # two flashes before release: one line, not a double line
        last = by
        a(f'<path d="M{x + 1:.1f} {y + by * k:.1f}H{x + w - 1:.1f}" stroke="#000" stroke-opacity=".24" stroke-width="1"/>')

def title(x, n, s):
    text(x, HEAD, str(n), LG, GREY, 500)
    text(x + 22, HEAD, s, LG, INK, 500)

title(AX, 1, 'Simulate'); title(BX, 2, 'Render'); title(CX, 3, 'Generate'); title(DX, 4, 'Check')

# row labels, rotated, centred on each row
for yc, s in zip([R1 + DH / 2, R2 + DH / 2], ['Simulation-guided', 'Text only']):
    text(LBLX, yc, s, LG, INK, 500, 'middle', f' transform="rotate(-90 {LBLX} {yc:.1f})"')

# ---- row 1
y0 = R1
strobe(AX, y0, AW, AH, 'sim')
ky = y0 + AH + 30                  # inline key
a(f'<circle cx="{AX + 6}" cy="{ky - 8}" r="6" fill="{RED}"/>'); text(AX + 18, ky, 'shot')
a(f'<circle cx="{AX + 84}" cy="{ky - 8}" r="6" fill="{BLUE}"/>'); text(AX + 96, ky, 'dropped')
for j in range(3):                 # the plain clip as a short film strip, top to bottom in time
    photo(BX, y0 + j * (BFH + BGAP), BW, BFH, f'render_{j}.jpg')
text(BX, ky, 'Plain clip')
arrow(AX + AW + 10, BX - 10, AXIS[0])
arrow(BX + BW + 10, CX - 10, AXIS[0])

# ---- row 2
q = '\u201c\u2026 The launcher fires the red ball out sideways over the edge. At the same moment the clamp lets go of the blue ball. \u2026\u201d'
ql = ['\u201c\u2026 The launcher fires the red', 'ball out sideways over the edge.', 'At the same moment the clamp', 'lets go of the blue ball. \u2026\u201d']
qy = R2 + 20 + LEAD + 6               # hangs from the row top, like everything else
text(AX, qy - LEAD - 6, 'Prompt, outcome not stated', SM, INK, 500)
for i, l in enumerate(ql): text(AX, qy + i * LEAD, l, SM, GREY)
arrow(BX + BW + 10, CX - 10, AXIS[1])

# ---- the shared video model
ct, cb = R1, R2 + DH              # the shared stage spans the full height of both rows
a(f'<rect x="{CX + .6:.1f}" y="{ct:.1f}" width="{CW - 1.2:.1f}" height="{cb - ct:.1f}" rx="8" fill="#f4f4f1"/>')
names = ['Kling 4.0', 'Seedance 2.5 Flash', 'Gemini Omni 1.2 Flash']
cy = (ct + cb) / 2 - (len(names)) * LEAD / 2 + 8
text(CX + CW / 2, cy, 'Video model', LG, INK, 500, 'middle')
for i, s in enumerate(names): text(CX + CW / 2, cy + (i + 1) * LEAD + 4, s, SM, GREY, 400, 'middle')
for yc in AXIS: arrow(CX + CW + 10, DX - 10, yc)

# ---- results and verdicts
strobe(DX, R1, DW, DH, 'ref'); strobe(DX, R2, DW, DH, 'txt')
def mark(x, y, ok):                # thin drawn tick or cross, cap height of 8 pt text
    if ok:
        a(f'<path d="M{x:.1f} {y - 9:.1f}L{x + 6.5:.1f} {y - 2:.1f}L{x + 18:.1f} {y - 19:.1f}" stroke="{GOOD}" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    else:
        a(f'<path d="M{x + 2:.1f} {y - 18:.1f}L{x + 16:.1f} {y - 2:.1f}M{x + 16:.1f} {y - 18:.1f}L{x + 2:.1f} {y - 2:.1f}" stroke="{BAD}" stroke-width="3" fill="none" stroke-linecap="round"/>')
def verdict(top, ok, head, sub, n):
    y = top + 21                     # cap height of 8 pt text sits on the image top
    mark(EX, y, ok)
    text(EX + 30, y, head, LG, INK, 500)
    text(EX + 30, y + LEAD, sub, SM, GREY)
    text(EX + 30, y + 2 * LEAD + 34, n, LG, INK, 500)
    text(EX + 30, y + 3 * LEAD + 34, 'right and clean', SM, GREY)
verdict(R1, True, 'Level at every flash', 'Both balls land together', '38 of 45 clips')
verdict(R2, False, 'Not level', 'Dropped ball lands first', '2 of 45 clips')

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">\n'
       f'<rect width="{W}" height="{H}" fill="#fff"/>\n' + '\n'.join(o) + '\n</svg>\n')
open(OUT, 'w').write(svg)
print('ok H =', H, 'E width =', W - EX)
