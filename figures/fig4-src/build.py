"""Fig. 4 builder.  usage: /usr/bin/python3 frames.py && /usr/bin/python3 build.py  ->  ../fig4-cart.svg/.png/.pdf"""
import os
from kit import SVG, render, W, LEAD
S = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(S)
AX, G0, G, VG = 56, 36, 16, 14
PW = (W - AX - G0 - 2 * G) / 4; PH = PW * 3 / 4
COLS = [('sim', None, 'Simulation', 'The true motion. The ball swings back, then forward.'),
        ('kling', 'ok', 'Kling 4.0', 'Round 2. Right swing, clean.'),
        ('seedance', 'flaw', 'Seedance 2.5 Flash', 'Round 3. Right swing, but two balls hang on one string.'),
        ('omni', 'ok', 'Gemini Omni 1.2 Flash', 'Round 2. Right swing, though the rod stays fixed in the room.')]
ROWS = ['At rest', 'Speeding up', 'Braking']
LAB = 21 + 2 * LEAD + 18
s = SVG()
for c, (key, kind, head, sub) in enumerate(COLS):
    x = AX + c * (PW + G) + (G0 - G if c else 0)
    s.label(x, 8, PW, kind, head, sub, lines=2)
    for r in range(3):
        s.photo(x, 8 + LAB + r * (PH + VG), PW, PH, f'{S}/cart_{key}_{r}.jpg')
for r, name in enumerate(ROWS):
    s.vlabel(22, 8 + LAB + r * (PH + VG) + PH / 2, name)
H = round(8 + LAB + 3 * PH + 2 * VG + 2)
s.write(f'{OUT}/fig4-cart.svg', H)
render(f'{OUT}/fig4-cart.svg', OUT, 'fig4-cart', H)
print('H =', H)
