"""Fig. 4 stills: the cart from text alone. Three moments per clip, each crop centred on the box
(4:3, box centre placed by eye on the frame).  usage: /usr/bin/python3 frames.py"""
import os
from kit import still, save
S = os.path.dirname(os.path.abspath(__file__))
CLIPS = {  # key: clip, window top and bottom (frame fraction), [(time s, box centre x fraction)] for rest, speeding up, braking
    'sim':      ('references/cart-mass.mp4',              .22, .83, [(0.2, .205), (1.4, .235), (3.2, .685)]),
    'kling':    ('clips/cart-mass/text_kling_r2.mp4',     .16, .86, [(0.2, .335), (1.1, .42), (2.3, .64)]),
    'seedance': ('clips/cart-mass/text_seedance_r3.mp4',  .08, .90, [(0.2, .255), (2.9, .68), (3.8, .80)]),
    'omni':     ('clips/cart-mass/text_omni_r2.mp4',      .05, .92, [(0.2, .48), (1.8, .60), (2.3, .68)]),
}
for key, (clip, t0, t1, moments) in CLIPS.items():
    h = round((t1 - t0) * 720); w = round(h * 4 / 3); y = round(t0 * 720)
    for j, (t, cx) in enumerate(moments):
        x = min(max(round(cx * 1280 - w / 2), 0), 1280 - w)
        save(still(clip, t), f'{S}/cart_{key}_{j}.jpg', (x, y, w, h))
print('ok')
