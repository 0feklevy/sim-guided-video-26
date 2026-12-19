"""Shared kit for Figs. 2-5 (same file in every figN-src). The visual language of Fig. 1:
Helvetica Neue at two sizes (7 pt and 8 pt), grey secondary text, hairlines, thin drawn marks.
Units: 1700 = 170 mm, so 10 units = 1 mm and 1 pt = 3.528 units.
Frame tools need ffmpeg and a Python with numpy + Pillow (/usr/bin/python3)."""
import base64, os, subprocess, tempfile
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
FPS = 24

# ---------------------------------------------------------------- frames
def load(clip, w=1280, h=720):
    """All frames of a clip as uint8 (n, h, w, 3), scaled to 1280 x 720."""
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(ROOT, clip), '-vf', f'scale={w}:{h}:flags=lanczos',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)

def still(clip, t, w=1280, h=720):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', os.path.join(ROOT, clip), '-vf', f'scale={w}:{h}:flags=lanczos',
                          '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(h, w, 3)

def static_camera(F, step=6):
    """Largest whole-frame shift (px at 320 wide) against the first frame, by phase correlation."""
    g = F[::step, ::4, ::4].mean(-1).astype(np.float32)
    A = np.fft.fft2(g[0] - g[0].mean()); worst = 0
    for b in g[1:]:
        R = A * np.conj(np.fft.fft2(b - b.mean())); R /= np.abs(R) + 1e-9
        c = np.fft.ifft2(R).real; y, x = np.unravel_index(c.argmax(), c.shape)
        y = y - c.shape[0] if y > c.shape[0] // 2 else y; x = x - c.shape[1] if x > c.shape[1] // 2 else x
        worst = max(worst, abs(x), abs(y))
    return worst

COLOURS = {
    'red':  lambda R, G, B: (R > 120) & (R - G > 60) & (R - B > 45),
    'blue': lambda R, G, B: (B > 100) & (B - R > 55) & (B - G > 20),
}

def track(F, colour, idx, region=None, moving=True):
    """Ball centre and radius in frames idx. Colour mask, optionally only what differs from the
    median background (drops static tape and blocks of the same colour); then two mean-shift passes."""
    bg = np.median(F[::4], axis=0) if moving else None
    out = {}
    for i in idx:
        a = F[i].astype(np.int16); R, G, B = a[..., 0], a[..., 1], a[..., 2]
        m = COLOURS[colour](R, G, B)
        if moving: m &= np.abs(a - bg).max(-1) > 40
        if region:
            x0, y0, x1, y1 = region; r = np.zeros_like(m); r[y0:y1, x0:x1] = True; m &= r
        ys, xs = np.nonzero(m)
        if len(xs) < 25: out[i] = None; continue
        cx, cy = np.median(xs), np.median(ys)
        for rr in (60, 40):
            k = np.hypot(xs - cx, ys - cy) < rr
            if k.sum() < 15: break
            cx, cy = xs[k].mean(), ys[k].mean()
        k = np.hypot(xs - cx, ys - cy) < 40
        out[i] = (float(cx), float(cy), float(np.sqrt(k.sum() / np.pi)))
    return out

def strobe(F, flashes, balls, pad=1.18):
    """The last flash frame with the balls of the earlier flashes pasted in as soft discs
    (so wall shadows and noise do not pile up), as in Fig. 1."""
    plate = F[flashes[-1]].astype(np.float32)
    H, W = plate.shape[:2]
    for i in flashes[:-1]:
        for b in balls:
            p = b.get(i)
            if not p: continue
            cx, cy, r = p
            rad = r * pad + 2
            x0, x1, y0, y1 = int(max(cx - rad - 4, 0)), int(min(cx + rad + 4, W)), int(max(cy - rad - 4, 0)), int(min(cy + rad + 4, H))
            yy, xx = np.mgrid[y0:y1, x0:x1]
            al = np.clip((rad - np.hypot(xx - cx, yy - cy)) / 3.0, 0, 1)[..., None]
            plate[y0:y1, x0:x1] = plate[y0:y1, x0:x1] * (1 - al) + F[i][y0:y1, x0:x1] * al
    return plate

def save(a, path, crop=None, q=93):
    if crop:
        x, y, w, h = crop; a = a[y:y + h, x:x + w]
    Image.fromarray(np.asarray(a).round().astype(np.uint8) if np.asarray(a).dtype != np.uint8 else np.asarray(a)).save(path, quality=q)

# ---------------------------------------------------------------- type and colour
FONT = "'Helvetica Neue', Helvetica, Arial, sans-serif"
SM, LG = 24.7, 28.2               # 7 pt and 8 pt
LEAD = 33
INK, GREY = '#1c1c1e', '#686868'  # grey on white 5.6:1
LINE = '#d2d2d2'
GOOD, BAD, FLAW = '#3d7a52', '#b04a3f', '#946213'
RED, BLUE = '#d8453b', '#2f6bd0'
W = 1700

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

class SVG:
    def __init__(self): self.o = []
    def a(self, s): self.o.append(s)
    def text(self, x, y, s, size=SM, fill=GREY, weight=400, anchor='start', extra=''):
        s = s.replace('&', '&amp;').replace('<', '&lt;')
        self.a(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{extra}>{s}</text>')
    def vlabel(self, x, yc, s):       # row label set vertically on the left, as in Fig. 1
        self.text(x, yc, s, LG, INK, 500, 'middle', f' transform="rotate(-90 {x} {yc:.1f})"')
    def photo(self, x, y, w, h, path):
        with open(path, 'rb') as f: d = base64.b64encode(f.read()).decode()
        self.a(f'<image x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" href="data:image/jpeg;base64,{d}" preserveAspectRatio="none"/>')
        self.a(f'<rect x="{x + .5:.1f}" y="{y + .5:.1f}" width="{w - 1:.1f}" height="{h - 1:.1f}" fill="none" stroke="#000" stroke-opacity=".12" stroke-width="1"/>')
    def mark(self, x, y, kind):       # thin drawn tick, tilde or cross, cap height of 8 pt text; y = baseline
        if kind == 'ok':
            self.a(f'<path d="M{x:.1f} {y - 9:.1f}L{x + 6.5:.1f} {y - 2:.1f}L{x + 18:.1f} {y - 19:.1f}" stroke="{GOOD}" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
        elif kind == 'bad':
            self.a(f'<path d="M{x + 2:.1f} {y - 18:.1f}L{x + 16:.1f} {y - 2:.1f}M{x + 16:.1f} {y - 18:.1f}L{x + 2:.1f} {y - 2:.1f}" stroke="{BAD}" stroke-width="3" fill="none" stroke-linecap="round"/>')
        elif kind == 'flaw':
            self.a(f'<path d="M{x + 1:.1f} {y - 8:.1f}C{x + 4:.1f} {y - 14:.1f} {x + 7:.1f} {y - 14:.1f} {x + 9:.1f} {y - 10:.1f}S{x + 14:.1f} {y - 6:.1f} {x + 17:.1f} {y - 12:.1f}" stroke="{FLAW}" stroke-width="3" fill="none" stroke-linecap="round"/>')
    def label(self, x, top, w, kind, head, sub, lines=2):
        """Panel label: optional mark, head in 8 pt, then the note in 7 pt grey. Returns the bottom."""
        y = top + 21
        hx = x
        if kind: self.mark(x, y, kind); hx = x + 28
        self.text(hx, y, head, LG, INK, 500)
        ls = wrap(sub, w, SM) if sub else []          # the note keeps to the column edge; only the head moves for the mark
        assert len(ls) <= lines, (sub, ls)
        for i, l in enumerate(ls): self.text(x, y + (i + 1) * LEAD, l, SM, GREY)
        return y + lines * LEAD
    def write(self, path, H):
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">\n'
               f'<rect width="{W}" height="{H}" fill="#fff"/>\n' + '\n'.join(self.o) + '\n</svg>\n')
        open(path, 'w').write(svg)

CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
def render(svg_path, out_dir, name, H):
    """PNG 2400 px wide and a vector PDF 170 mm wide, through headless Chrome (as Fig. 1)."""
    svg = open(svg_path).read(); d = tempfile.mkdtemp()
    open(f'{d}/png.html', 'w').write(f'<!doctype html><html><head><style>html,body{{margin:0;padding:0;background:#fff}}svg{{display:block}}</style></head><body>{svg}</body></html>')
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1.4117647',
                    f'--window-size=1700,{H}', f'--screenshot={out_dir}/{name}.png', f'file://{d}/png.html'], capture_output=True)
    hmm = H / 10
    open(f'{d}/pdf.html', 'w').write(f'<!doctype html><html><head><style>@page{{size:170mm {hmm}mm;margin:0}}html,body{{margin:0;padding:0}}svg{{display:block;width:170mm;height:{hmm}mm}}</style></head><body>{svg}</body></html>')
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--no-pdf-header-footer', f'--print-to-pdf={out_dir}/{name}.pdf', f'file://{d}/pdf.html'], capture_output=True)
