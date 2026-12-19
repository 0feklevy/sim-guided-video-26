"""Fig. 5 builder.  usage: /usr/bin/python3 frames.py && /usr/bin/python3 build.py  ->  ../fig5-loop.svg/.png/.pdf"""
import os
from kit import SVG, render, W, LEAD
S = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(S)
G0, G = 36, 16
PW = (W - G0 - 2 * G) / 4; PH = PW
COLS = [('sim', None, 'Simulation', 'The reference. The ball leaves the rail and falls inside the loop.'),
        ('kling', 'ok', 'Kling 4.0', 'Round 1. Follows the reference.'),
        ('seedance', 'bad', 'Seedance 2.5 Flash', 'Round 1. Stays on the rail over the top and completes the loop.'),
        ('omni', 'bad', 'Gemini Omni 1.2 Flash', 'Round 2. Completes the loop on the rail.')]
LAB = 21 + 2 * LEAD + 18
s = SVG()
for c, (key, kind, head, sub) in enumerate(COLS):
    x = c * (PW + G) + (G0 - G if c else 0)
    s.label(x, 8, PW, kind, head, sub, lines=2)
    s.photo(x, 8 + LAB, PW, PH, f'{S}/strobe_{key}.jpg')
H = round(8 + LAB + PH + 2)
s.write(f'{OUT}/fig5-loop.svg', H)
render(f'{OUT}/fig5-loop.svg', OUT, 'fig5-loop', H)
print('H =', H)
