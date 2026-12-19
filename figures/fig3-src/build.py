"""Fig. 3 builder.  usage: /usr/bin/python3 frames.py && /usr/bin/python3 build.py  ->  ../fig3-setup.svg/.png/.pdf
Marks are drawn in frame fractions (0..1) over each still; they were placed by eye on the 0.3 s frame."""
import os
from kit import SVG, render, wrap, width, W, SM, LG, LEAD, INK, GREY, BAD
S = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(S)
G, VG = 24, 40
PW = (W - 2 * G) / 3; PH = PW * 9 / 16
LAB = 21 + LEAD + 18
CELLS = [  # what is wrong, system and model, mark
    ('Bottom coil already on the floor', 'Slinky, Kling 4.0, round 1', ('ring', .443, .884, .095, .075)),
    ('Spring threaded on a rod', 'Slinky, Seedance 2.5 Flash, round 1', ('ring', .502, .89, .04, .085)),
    ('Seven balls, none lifted', 'Cradle, Kling 4.0, round 2', ('count', [.230, .319, .409, .503, .594, .686, .773], .795)),
    ('One ball lifted, not two', 'Cradle, Gemini Omni 1.2 Flash, round 1', ('ring', .19, .553, .062, .11)),
    ('Ball starts below the loop top', 'Loop, Seedance 2.5 Flash, round 2', ('level', .03, .47, .272)),
    ('Blue ball hangs below the red one', 'Drop vs shoot, Kling 4.0, round 3', ('gap', .41, .48, .259, .459)),
]
s = SVG()
for n, (note, model, mk) in enumerate(CELLS):
    x = (n % 3) * (PW + G); top = 8 + (n // 3) * (LAB + PH + VG)
    s.label(x, top, PW, None, note, model, lines=1)
    iy = top + LAB
    s.photo(x, iy, PW, PH, f'{S}/still_{n}.jpg')
    X = lambda f: x + f * PW; Y = lambda f: iy + f * PH
    st = f'stroke="{BAD}" stroke-width="2.6" fill="none"'
    if mk[0] == 'ring':
        _, cx, cy, rx, ry = mk
        s.a(f'<ellipse cx="{X(cx):.1f}" cy="{Y(cy):.1f}" rx="{rx * PW:.1f}" ry="{ry * PH:.1f}" {st}/>')
    elif mk[0] == 'count':
        for i, cx in enumerate(mk[1]):
            s.a(f'<text x="{X(cx):.1f}" y="{Y(mk[2]):.1f}" font-size="{SM}" font-weight="500" fill="{BAD}" text-anchor="middle" stroke="#fff" stroke-width="4" stroke-opacity=".85" paint-order="stroke">{i + 1}</text>')
    elif mk[0] == 'level':
        _, x0, x1, ly = mk
        s.a(f'<path d="M{X(x0):.1f} {Y(ly):.1f}H{X(x1):.1f}" {st} stroke-dasharray="8 6"/>')
    elif mk[0] == 'gap':             # the two ball centres carried out to a bracket
        _, x0, x1, y0, y1 = mk
        s.a(f'<path d="M{X(x0):.1f} {Y(y0):.1f}H{X(x1):.1f}M{X(x0):.1f} {Y(y1):.1f}H{X(x1):.1f}" {st} stroke-dasharray="6 5"/>')
        s.a(f'<path d="M{X(x1):.1f} {Y(y0):.1f}V{Y(y1):.1f}" {st}/>')
H = round(8 + 2 * (LAB + PH) + VG + 2)
s.write(f'{OUT}/fig3-setup.svg', H)
render(f'{OUT}/fig3-setup.svg', OUT, 'fig3-setup', H)
print('H =', H)
