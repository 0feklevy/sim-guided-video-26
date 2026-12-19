"""Fig. 3 stills: the frame at 0.3 s of six text-only clips.  usage: /usr/bin/python3 frames.py"""
import os
from kit import still, save
S = os.path.dirname(os.path.abspath(__file__))
CLIPS = ['slinky-drop/text_kling_r1', 'slinky-drop/text_seedance_r1', 'newtons-cradle_two/text_kling_r2',
         'newtons-cradle_two/text_omni_r1', 'loop-the-loop_low/text_seedance_r2', 'drop-vs-shoot/text_kling_r3']
for i, c in enumerate(CLIPS):
    save(still(f'clips/{c}.mp4', 0.3), f'{S}/still_{i}.jpg')
print('ok')
