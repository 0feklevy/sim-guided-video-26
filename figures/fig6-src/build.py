"""Fig. 6 builder: what people predicted, next to what the video models filmed.

Rebuild everything from fresh questionnaire data (one command):
    /usr/bin/python3 "figures/fig6-src/build.py"            # interim, live data
    /usr/bin/python3 "figures/fig6-src/build.py" --final    # after the questionnaire closed (21 Dec 2026, evening)
    /usr/bin/python3 "figures/fig6-src/build.py" --offline  # redraw from the saved data.json, no fetch

It fetches the public RPC pq_public (the anon key is read from the public stats page), saves data.json,
and writes ../fig6-people.svg/.png/.pdf, ../fig6-caption.txt and the "Human predictions" block of
../../index.html (between the fig6 markers). Video counts come from ../../data/scores.json
(right outcome = right + right with a flaw, 9 clips per system and condition)."""
import json, os, re, sys, urllib.request
from datetime import datetime, timezone
from kit import SVG, render, width, W, SM, LG, LEAD, INK, GREY, LINE, BAD

S = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(S); ROOT = os.path.dirname(OUT)
STATS = 'https://science-of-awe.com/physics-quiz/stats/'
RPC = 'https://kodecckoxpregeniyhnw.supabase.co/rest/v1/rpc/pq_public'
FINAL = '--final' in sys.argv

# ---------------------------------------------------------------- data
def fetch():
    page = urllib.request.urlopen(urllib.request.Request(STATS, headers={'User-Agent': 'fig6-build'}), timeout=30).read().decode()
    key = re.search(r"KEY\s*=\s*['\"]([^'\"]+)['\"]", page).group(1)
    req = urllib.request.Request(RPC, data=b'{}', method='POST',
                                 headers={'apikey': key, 'Authorization': f'Bearer {key}', 'Content-Type': 'application/json'})
    d = json.loads(urllib.request.urlopen(req, timeout=30).read())
    d['_fetched'] = datetime.now(timezone.utc).isoformat(timespec='seconds')
    json.dump(d, open(f'{S}/data.json', 'w'), indent=1, sort_keys=True)
    return d

# data.json leaves out respondents who reported being in high school; the public RPC cannot do that, so never fetch over it
if '--offline' not in sys.argv: sys.exit('Use --offline: data.json is filtered (no high-school respondents), pq_public is not.')
D = json.load(open(f'{S}/data.json'))
A = D['answers']
upd = datetime.fromisoformat(D['updated'])
DATE = f'{upd.day} {upd:%b %Y}'                       # 19 Dec 2026
DATE_LONG = f'{upd.day} {upd:%B %Y}'                  # 19 December 2026

clips = json.load(open(f'{ROOT}/data/scores.json'))
def video(system, cond):
    rs = [r for r in clips if r['system'] == system and r['condition'] == cond]
    return sum(r['verdict'] in ('right', 'flawed') for r in rs), len(rs)

# one row per demonstration: name, note, question, scores.json id, answers as (letter, words, kind)
# kind: ok = right, model = the wrong answer the models filmed from text, '' = other wrong answer
ROWS = [('Ball in a cart', 'control', 5, 'cart-mass',
         [('B', 'swings back', 'ok'), ('C', 'straight', ''), ('A', 'forward', '')]),
        ('Newton\u2019s cradle', 'two balls', 2, 'newtons-cradle_two',
         [('C', 'two rise', 'ok'), ('A', 'one ball out', 'model'), ('B', 'none moves', '')]),
        ('Drop vs shoot', '', 3, 'drop-vs-shoot',
         [('C', 'together', 'ok'), ('B', 'dropped ball first', 'model'), ('A', 'shot first', '')]),
        ('Slinky drop', '', 1, 'slinky-drop',
         [('B', 'bottom stays', 'ok'), ('A', 'falls together', 'model'), ('D', 'bottom falls first', ''), ('C', 'bottom rises', '')]),
        ('Loop from too low', '', 4, 'loop-the-loop_low',
         [('A', '3 radii up', 'ok'), ('B', 'level with the top', 'model'), ('C', 'level with centre', '')])]

rows = []
for name, note, q, sid, ans in ROWS:
    n = sum(A.get(f'{q}{l}', 0) for l, _, _ in ans)
    segs = [(l, w, k, A.get(f'{q}{l}', 0)) for l, w, k in ans]
    right = next(c for _, _, k, c in segs if k == 'ok')
    rows.append(dict(name=name, note=note, n=n, segs=segs, people=right / n,
                     text=video(sid, 'text'), ref=video(sid, 'reference')))
N = D['finished']
print('n =', N, '| per question', [r['n'] for r in rows], '| updated', D['updated'])
for r in rows: print(f"  {r['name']:20s} people {r['people']:.0%}  text {r['text']}  ref {r['ref']}")

# ---------------------------------------------------------------- figure
DARK, PALE, SIMC = '#2e2e30', '#d9d9d9', '#2b64a8'   # right answer / other wrong answers / video with simulation
LX, A0, A1, B0, B1 = 0, 262, 990, 1068, 1584
TOP, P = 112, 116
s = SVG()

def head(x, y, letter, title):
    s.a(f'<text x="{x}" y="{y}" font-size="{LG}" fill="{INK}" font-weight="500"><tspan font-weight="700">{letter}</tspan>'
        f'<tspan dx="9">{title}</tspan></text>')

head(A0, 29, 'a', 'What people predicted')
head(B0, 29, 'b', 'Right outcome')
status = f'interim, {DATE}' if not FINAL else f'19 to 22 Dec 2026'
s.text(A0, 29 + LEAD, f'Share choosing each answer. n = {N}, {status}', SM, GREY)

# legend for b: marker + label, in the series colour
SER = [('People', DARK), ('Video, text only', BAD), ('Video with simulation', SIMC)]
lx = B0
for lab, c in SER:
    s.a(f'<circle cx="{lx + 7}" cy="{29 + LEAD - 8.5}" r="6.5" fill="{c}"/>')
    s.text(lx + 19, 29 + LEAD, lab, SM, INK)
    lx += 19 + width(lab, SM) + 22
assert lx - 22 <= W, lx

def bx(v): return B0 + v * (B1 - B0)
yb = TOP + len(rows) * P - 14
for t in (0, .25, .5, .75, 1):                         # light grid for b
    s.a(f'<line x1="{bx(t):.1f}" y1="{TOP - 6}" x2="{bx(t):.1f}" y2="{yb}" stroke="{LINE}" stroke-width="{1.4 if t in (0, 1) else 1}"/>')
for t, lab in ((0, '0'), (.25, '25'), (.5, '50'), (.75, '75'), (1, '100%')):
    s.text(bx(t), yb + 26, lab, SM, GREY, anchor='middle')

for i, r in enumerate(rows):
    y0 = TOP + i * P
    if i: s.a(f'<line x1="0" y1="{y0 - 20}" x2="{A1}" y2="{y0 - 20}" stroke="{LINE}" stroke-width="1"/>')
    s.text(LX, y0 + 30, r['name'], LG, INK, 500)
    if r['note']: s.text(LX, y0 + 30 + LEAD, r['note'], SM, GREY)

    # (a) one 100% bar, right answer first, then the models' error, then the rest
    bh, x, gap = 40, A0, 2.5
    labels = []
    for j, (l, words, kind, c) in enumerate(r['segs']):
        w = (A1 - A0) * c / r['n']
        if w <= 0: continue
        fill = DARK if kind == 'ok' else BAD if kind == 'model' else PALE
        s.a(f'<rect x="{x:.1f}" y="{y0}" width="{max(w - gap, .8):.1f}" height="{bh}" fill="{fill}"/>')
        pct = f'{round(100 * c / r["n"])}%'
        inside = width(pct, SM) + 18 <= w - gap
        if inside:
            s.text(x + 9, y0 + bh / 2 + 8.6, pct, SM, '#fff' if kind else INK, 500 if kind else 400)
        labels.append((x, x + w, kind, words if inside else f'{words} {pct}'))
        x += w
    # words under the bar; right answer and the models' error always, the others where they fit
    yl, end = y0 + bh + 27, -1e9
    for x0, x1, kind, words in labels:
        tw = width(words, SM) + (26 if kind == 'ok' else 0)
        x0 = max(x0, end + 14)                          # after the previous label
        if x0 + tw > A1: x0 = A1 - tw                   # keep inside the bar's width
        if x0 < end + 14 and not kind: continue         # no room: a small grey answer goes unlabelled
        if kind == 'ok':
            s.mark(x0, yl, 'ok'); s.text(x0 + 26, yl, words, SM, INK)
        else:
            s.text(x0, yl, words, SM, BAD if kind == 'model' else GREY)
        end = x0 + tw

    # (b) three thin bars on one 0-100% scale
    for k, (v, lab, c) in enumerate(((r['people'], f"{round(100 * r['people'])}%", DARK),
                                     (r['text'][0] / r['text'][1], f"{r['text'][0]} of {r['text'][1]}", BAD),
                                     (r['ref'][0] / r['ref'][1], f"{r['ref'][0]} of {r['ref'][1]}", SIMC))):
        yc = y0 + 8 + k * 27
        if v > 0: s.a(f'<line x1="{B0}" y1="{yc}" x2="{bx(v):.1f}" y2="{yc}" stroke="{c}" stroke-width="4"/>')
        s.a(f'<circle cx="{bx(v):.1f}" cy="{yc}" r="7" fill="{c}"/>')
        s.text(bx(v) + 14, yc + 8.6, lab, SM, c)

H = round(yb + 40)
s.write(f'{OUT}/fig6-people.svg', H)
render(f'{OUT}/fig6-people.svg', OUT, 'fig6-people', H)
print('H =', H)

# ---------------------------------------------------------------- caption
r = {x['name']: x for x in rows}
when = ('The questionnaire ran from 19 to 22 December 2026.' if FINAL else
        f'It opened on 19 December 2026 and stays open until the evening of 21 December 2026. These are interim results up to {DATE_LONG}.')
cap = (f'Figure 6. What people predicted. {N} people completed an online questionnaire on the same five demonstrations. '
       f'Each question showed the setup as a line drawing and asked what happens next. '
       f'Every answer was chosen before any outcome was shown, and no feedback was given. {when} '
       f'(a) The share of people choosing each answer. Dark is the right answer (\u2713). '
       f'Red is the wrong answer that matches what the video models filmed from text alone. Grey are the other wrong answers. '
       f'The cart has no red answer, because its text-only clips were right. '
       f'(b) The right outcome on one scale. People are the share who chose the right answer. '
       f'Video is the number of the 9 clips of each system that show the right outcome, made from text alone or with the simulation as reference. '
       f'A clip with a flaw but the right outcome counts as right.')
assert ';' not in cap and '\u2014' not in cap
open(f'{OUT}/fig6-caption.txt', 'w').write(cap + '\n')

# ---------------------------------------------------------------- site block
v = upd.strftime('%Y%m%d%H%M')
esc = lambda t: t.replace('&', '&amp;').replace('<', '&lt;')
title, body = cap.split('. ', 2)[0] + '. ' + cap.split('. ', 2)[1] + '.', cap.split('. ', 2)[2]
state = ('final, 19 to 22 December 2026' if FINAL else 'interim until 21 December 2026')
block = f'''<!-- fig6:start (written by figures/fig6-src/build.py) -->
<section class="humans" id="human-predictions" aria-labelledby="humans-h">
<h2 id="humans-h">Human predictions</h2>
<div class="prose"><p>We asked people to predict the same five demonstrations, each before any outcome was shown. Where the models fail from text alone, people often choose the same wrong outcome: the dropped ball landing first, and a loop started level with its top.</p>
<p class="qlinks"><a href="https://science-of-awe.com/physics-quiz/">The questionnaire</a> and its <a href="https://science-of-awe.com/physics-quiz/stats/">live results</a>, {state}.</p></div>
<figure class="fig6" id="figure-6"><div class="plate" tabindex="0" role="region" aria-label="Figure 6"><a href="figures/fig6-people.png?v={v}"><img src="figures/fig6-people.png?v={v}" width="2400" height="{round(H * 2400 / W)}" alt="Five rows, one per demonstration. Panel a shows how {N} people split between the answers. Panel b compares the share of people with the right answer to the number of 9 video clips with the right outcome, from text alone and with the simulation." loading="lazy" decoding="async"></a></div>
<figcaption><b>{esc(title)}</b> {esc(body)} <span class="tools"><a href="figures/fig6-people.pdf">PDF</a><a href="figures/fig6-people.svg">SVG</a><a href="figures/fig6-src/data.json">Data</a></span></figcaption></figure>
</section>
<!-- fig6:end -->'''
html = open(f'{ROOT}/index.html').read()
if '<!-- fig6:start' in html:
    html = re.sub(r'<!-- fig6:start.*?<!-- fig6:end -->', lambda m: block, html, flags=re.S)
else:
    html = html.replace('<section class="systems"', block + '\n\n<section class="systems"', 1)
open(f'{ROOT}/index.html', 'w').write(html)
print('caption + index.html written')
