"""Cut the AI-drawn objects out of ai/sheet_b1.png and put the REAL images into them.
usage: /usr/bin/python3 assets.py   (after strobe.py)   ->  ai/laptop_sim.jpg, ai/film_render.jpg, ai/prism.jpg, ai/paper.jpg
The AI image supplies only the objects (design). The laptop screen gets strobe_simw.jpg and the film
frames get render_0..2.jpg, pasted into the flat grey areas the model left empty."""
import os
import numpy as np
from PIL import Image, ImageDraw
S = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(S, 'ai')
sheet = Image.open(os.path.join(A, 'sheet_b1.png')).convert('RGB')
arr = np.asarray(sheet).astype(np.float32)

# sheet background is a hair below white: lift it to exactly #fff so crops sit on the page seamlessly
bg = np.median(arr[:300, :300].reshape(-1, 3), axis=0)
arr = np.clip(arr * (255.0 / bg), 0, 255)
lo = arr.min(2, keepdims=True)          # near-white haze and paper noise -> clean white (objects untouched below 238)
t = np.clip((lo - 238) / 10.0, 0, 1); t = t * t * (3 - 2 * t)
arr = arr + (255 - arr) * t
sheet = Image.fromarray(arr.round().astype(np.uint8))

# object boxes (x0, y0, x1, y1) on the sheet, found by the white gaps between them; small margin added
M = 60                                  # margin, so the soft floor shadow is not cut off
OBJ = {'laptop': (117, 803, 959, 1425), 'film': (1113, 944, 2101, 1215),
       'prism': (2270, 789, 2940, 1419), 'paper': (3164, 721, 3696, 1428)}

def grey_box(cx, cy):
    """Box of the flat pale-grey fill (226) the model left empty, walked out from a point inside it
    along its centre row and column (the fill is a clean rectangle)."""
    flat = lambda p: p.min() > 212 and p.max() < 238 and p.max() - p.min() < 8
    def walk(x, y, dx, dy):
        while flat(arr[y + dy, x + dx]): x += dx; y += dy
        return x, y
    x0 = walk(cx, cy, -1, 0)[0]; x1 = walk(cx, cy, 1, 0)[0]
    y0 = walk(cx, cy, 0, -1)[1]; y1 = walk(cx, cy, 0, 1)[1]
    return x0, y0, x1 + 1, y1 + 1

def paste(dst, src_name, box, radius=0, grow=1):
    x0, y0, x1, y1 = box
    x0 -= grow; y0 -= grow; x1 += grow; y1 += grow
    w, h = x1 - x0, y1 - y0
    src = Image.open(os.path.join(S, src_name)).convert('RGB')
    sw, sh = src.size                     # cover-fit, centred; aspect ratios match within 3 %
    k = max(w / sw, h / sh)
    src = src.resize((round(sw * k), round(sh * k)), Image.LANCZOS)
    cx, cy = (src.width - w) // 2, (src.height - h) // 2
    src = src.crop((cx, cy, cx + w, cy + h))
    mask = Image.new('L', (w * 4, h * 4), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w * 4 - 1, h * 4 - 1), radius * 4, fill=255)
    dst.paste(src, (x0, y0), mask.resize((w, h), Image.LANCZOS))

out = sheet.copy()
# laptop screen
lx0, ly0, lx1, ly1 = OBJ['laptop']
scr = grey_box(538, 1040)
paste(out, 'strobe_simw.jpg', scr, radius=0)
# three film frames, left to right in time
fx0, fy0, fx1, fy1 = OBJ['film']
frames = [grey_box(x, 1087) for x in (1283, 1607, 1932)]
for i, b in enumerate(frames):
    paste(out, f'render_{i}.jpg', b, radius=10)

info = {'screen': scr, 'frames': frames}
for k, (x0, y0, x1, y1) in OBJ.items():
    c = np.asarray(out.crop((x0 - M, y0 - M, x1 + M, y1 + M))).astype(np.float32)
    h, w = c.shape[:2]                  # fade the crop edge to white so no faint box shows on the page
    yy, xx = np.mgrid[0:h, 0:w]
    f = np.clip(np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)) / 45.0, 0, 1)[..., None]
    c = Image.fromarray((c * f + 255 * (1 - f)).round().astype(np.uint8))
    name = {'laptop': 'laptop_sim', 'film': 'film_render'}.get(k, k)
    c.save(os.path.join(A, name + '.jpg'), quality=94)
    info[k] = c.size
print(info)
