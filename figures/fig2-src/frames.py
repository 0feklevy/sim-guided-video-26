"""Fig. 2 strobes: drop vs shoot from text alone.  usage: /usr/bin/python3 frames.py  ->  strobe_*.jpg + frames.json
Seven flashes per clip, evenly spaced from release to the moment the dropped (blue) ball first lands."""
import json, os
import numpy as np
from kit import load, track, strobe, save, static_camera
S = os.path.dirname(os.path.abspath(__file__))
PANELS = {   # key: clip, crop (x, y, w, h) at 1280 x 720, all 16:10
    'sim':      ('references/drop-vs-shoot.mp4',              (400, 225, 768, 480)),
    'seedance': ('clips/drop-vs-shoot/text_seedance_r1.mp4',  (380, 130, 900, 562)),
    'omni':     ('clips/drop-vs-shoot/text_omni_r1.mp4',      (380, 190, 800, 500)),
    'kling':    ('clips/drop-vs-shoot/text_kling_r2.mp4',     (240, 135, 912, 570)),
}
N = 7
meta = {}
for key, (clip, crop) in PANELS.items():
    F = load(clip)
    cam = static_camera(F)
    allf = range(len(F))
    red = track(F, 'red', allf, moving=True); blue = track(F, 'blue', allf, moving=True)
    r0, b0 = red[0], blue[0]
    start = min(next(i for i in allf if red[i] is None or abs(red[i][0] - r0[0]) + abs(red[i][1] - r0[1]) > 4),
                next(i for i in allf if blue[i] is None or abs(blue[i][1] - b0[1]) > 4)) - 1
    by = [blue[i][1] if blue[i] else np.nan for i in allf]
    land = next(i for i in range(start + 3, len(F) - 1) if by[i] > b0[1] + 60 and by[i] >= by[i - 1] and by[i] >= by[i + 1])
    fl = [int(round(v)) for v in np.linspace(start, land, N)]
    img = strobe(F, fl, [red, blue])
    save(img, f'{S}/strobe_{key}.jpg', crop)
    x, y, w, h = crop
    meta[key] = dict(clip=clip, crop=crop, camera_shift_px320=int(cam), flashes=fl, times=[round(i / 24, 3) for i in fl],
                     blue=[round(blue[i][1] - y, 1) for i in fl], red=[round(red[i][1] - y, 1) if red[i] else None for i in fl])
    print(key, meta[key])
json.dump(meta, open(f'{S}/frames.json', 'w'), indent=1)
