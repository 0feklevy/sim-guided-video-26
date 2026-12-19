"""Fig. 2 builder.  usage: /usr/bin/python3 frames.py && /usr/bin/python3 build.py   ->  ../fig2-drop.svg/.png/.pdf"""
import json, os
from kit import SVG, render, W, SM, LG, LEAD, INK, GREY, RED, BLUE
S = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(S)
M = json.load(open(f'{S}/frames.json'))
G, VG = 34, 46                       # column gap, row gap
PW = (W - G) / 2; PH = PW * 10 / 16
LAB = 70                             # label block above each image
s = SVG()
cells = [('sim', None, 'Simulation', 'The true motion. Level at every flash, both land together.'),
         ('seedance', 'bad', 'Seedance 2.5 Flash', 'Round 1. The shot ball flies level out of the frame and never falls.'),
         ('omni', 'bad', 'Gemini Omni 1.2 Flash', 'Round 1. The dropped ball runs ahead and lands first.'),
         ('kling', 'flaw', 'Kling 4.0', 'Round 2. Level, but the shot ball has almost no sideways speed.')]
for n, (key, kind, head, sub) in enumerate(cells):
    x = (n % 2) * (PW + G); top = 8 + (n // 2) * (LAB + PH + VG)
    s.label(x, top, PW, kind, head, sub, lines=1)
    y = top + LAB
    s.photo(x, y, PW, PH, f'{S}/strobe_{key}.jpg')
    m = M[key]; k = PW / m['crop'][2]; last = -99
    for by in m['blue']:                  # faint line at the dropped ball's height at each flash
        if by - last < 10: continue
        last = by
        s.a(f'<path d="M{x + 1:.1f} {y + by * k:.1f}H{x + PW - 1:.1f}" stroke="#000" stroke-opacity=".22" stroke-width="1"/>')
# key, right-aligned on the first label line
kx, ky = PW, 29
s.text(kx, ky, 'dropped', SM, GREY, 400, 'end'); w2 = 96
s.a(f'<circle cx="{kx - w2 - 9}" cy="{ky - 8}" r="6" fill="{BLUE}"/>')
s.text(kx - w2 - 26, ky, 'shot', SM, GREY, 400, 'end')
s.a(f'<circle cx="{kx - w2 - 26 - 58}" cy="{ky - 8}" r="6" fill="{RED}"/>')
H = round(8 + 2 * (LAB + PH) + VG + 2)
s.write(f'{OUT}/fig2-drop.svg', H)
render(f'{OUT}/fig2-drop.svg', OUT, 'fig2-drop', H)
print('H =', H)
