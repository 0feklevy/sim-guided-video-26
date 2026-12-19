"""Fig. 5 strobes: the loop with the simulation attached as reference.  usage: /usr/bin/python3 frames.py
The red ball every 3 frames (1/8 s), from the bottom of the loop on the way in, past the highest point,
until it is back at the bottom; laid over the last of those frames. The camera is static in all four clips."""
import json, os
import numpy as np
from kit import load, track, strobe, save, static_camera
S = os.path.dirname(os.path.abspath(__file__))
CROP = (423, 140, 470, 470)          # the loop, the same window in all four clips (1280 x 720)
CLIPS = {'sim': 'references/loop-the-loop_low.mp4', 'kling': 'clips/loop-the-loop_low/reference_kling_r1.mp4',
         'seedance': 'clips/loop-the-loop_low/reference_seedance_r1.mp4', 'omni': 'clips/loop-the-loop_low/reference_omni_r2.mp4'}
x0, y0, w, h = CROP
meta = {}
for key, clip in CLIPS.items():
    F = load(clip); cam = static_camera(F)
    tr = track(F, 'red', range(len(F)), region=(x0, y0, x0 + w, y0 + h), moving=True)
    ins = [i for i in range(len(F)) if tr[i] and tr[i][0] > x0 + 60]
    apex = min(ins, key=lambda i: tr[i][1])
    before = [i for i in ins if i < apex]
    start = max(before, key=lambda i: tr[i][1])
    end = next((i for i in ins if i > apex + 4 and tr[i][1] >= tr[start][1] - 10), ins[-1])
    fl = list(range(start, end + 1, 3))
    if fl[-1] != end: fl.append(end)
    save(strobe(F, fl, [tr]), f'{S}/strobe_{key}.jpg', CROP)
    meta[key] = dict(clip=clip, camera_shift_px320=int(cam), start=start, apex=apex, end=end, n=len(fl),
                     path=[(round(tr[i][0] - x0), round(tr[i][1] - y0)) for i in fl])
    print(key, {k: v for k, v in meta[key].items() if k != 'path'})
json.dump(meta, open(f'{S}/frames.json', 'w'), indent=1)
