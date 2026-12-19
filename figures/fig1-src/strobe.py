"""Make the strobe images for Fig. 1 from the clips (needs ffmpeg and a Python with numpy + Pillow).
usage: /usr/bin/python3 strobe.py      writes strobe_*.jpg, render_*.jpg and strobe.json next to this file.
Each strobe is the landing frame with the balls of the earlier flashes pasted in (soft discs around
each ball), so wall shadows and noise do not pile up. The camera is static in all three clips
(mean grey-level change of the left strip < 1.1 over 5 s)."""
import json, os, subprocess, tempfile
import numpy as np
from PIL import Image
S = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(S))
FPS = 24
CLIPS = {
    # name: (clip, flash times in s, crop x0, y0, w, h)   all crops are 5:4 except simw (16:10)
    'sim': ('references/drop-vs-shoot.mp4',               [1.5, 1.75, 2.0, 2.25, 2.5, 2.75, 3.0],  455, 225, 600, 480),
    'ref': ('clips/drop-vs-shoot/reference_kling_r3.mp4', [1.5, 1.75, 2.0, 2.25, 2.5, 2.75, 3.0],  455, 225, 600, 480),
    'simw': ('references/drop-vs-shoot.mp4',              [1.5, 1.75, 2.0, 2.25, 2.5, 2.75, 3.0],  371, 225, 768, 480),   # 16:10, for the laptop screen
    'txt': ('clips/drop-vs-shoot/text_kling_r3.mp4',      [1.0, 1.25, 1.5, 1.75, 2.0, 2.25],       320, 122, 700, 560),
}
RENDER = [1.5, 2.0, 2.25]          # plain reference clip, the stack in step 2 (front = last)
RCROP = (500, 215, 512, 320)       # 16:10, tight on the two balls

def frames(clip):
    d = tempfile.mkdtemp()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(ROOT, clip), f'{d}/%03d.png'], check=True)
    fs = sorted(os.listdir(d))
    return [np.asarray(Image.open(f'{d}/{f}').convert('RGB')).astype(np.float32) for f in fs]

def find(a):
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    out = {}
    for k, m in (('red', (R > 140) & (R - G > 80) & (R - B > 70)), ('blue', (B > 110) & (B - R > 60) & (B - G > 25))):
        ys, xs = np.nonzero(m)
        out[k] = (xs.mean(), ys.mean(), len(xs)) if len(xs) > 20 else None
    return out

meta = {}
for name, (clip, times, x0, y0, w, h) in CLIPS.items():
    fr = frames(clip)
    idx = [round(t * FPS) for t in times]
    found = [find(fr[i]) for i in idx]
    rad = {}
    for k in ('red', 'blue'):
        areas = sorted(f[k][2] for f in found if f[k])
        big = [a for a in areas if a > 0.6 * areas[-1]]
        rad[k] = np.sqrt(np.median(big) / np.pi) * 1.18 + 2
    plate = fr[idx[-1]].copy()
    H, W = plate.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    for i, f in zip(idx[:-1], found[:-1]):
        for k in ('red', 'blue'):
            if not f[k]: continue
            cx, cy, _ = f[k]
            al = np.clip((rad[k] - np.hypot(xx - cx, yy - cy)) / 3.0, 0, 1)[..., None]
            plate = plate * (1 - al) + fr[i] * al
    Image.fromarray(plate[y0:y0 + h, x0:x0 + w].round().astype(np.uint8)).save(f'{S}/strobe_{name}.jpg', quality=93)
    meta[name] = dict(w=w, h=h, times=times,
                      blue=[round(f['blue'][1] - y0, 1) for f in found],
                      red=[round(f['red'][1] - y0, 1) if f['red'] else None for f in found],
                      r_blue=round(float(rad['blue']), 1))
    if name == 'sim':
        rx, ry, rw, rh = RCROP
        for j, t in enumerate(RENDER):
            Image.fromarray(fr[round(t * FPS)][ry:ry + rh, rx:rx + rw].astype(np.uint8)).save(f'{S}/render_{j}.jpg', quality=92)
json.dump(meta, open(f'{S}/strobe.json', 'w'), indent=1)
print(json.dumps(meta))
