"""d108: ours against the 20 real singers on the same song (Row bench), point by point, ranked by how far outside the
real singers' middle half ours falls. Real: VocalSet straight takes (d105 events), per singer median. Ours: per render
(one per real singer's key and tempo) median, then the median over renders.
    python3 -I d108_compare.py  -> ranked.txt, ranked.json"""
import os, sys, json, pickle
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'd105'))
from d105_analyse import F12, HOP, CLS, VOW
R_ = [e for e in pickle.load(open('/home/claude/data/d105/events.pkl', 'rb')) if e['take'].startswith('vs_') and e['take'].endswith('_straight')]
O_ = pickle.load(open('/home/claude/data/d108%s/events.pkl' % os.environ.get('D108_TAG', ''), 'rb'))
SEX = lambda e: 'man' if ('male' in e['singer'] and 'female' not in e['singer']) else 'woman'
B6 = 150 * 2 ** (np.arange(0, 17) / 3)          # 1/3-octave centres 150 Hz - 6 kHz (ranking grain; figures stay 1/12)
B6 = B6[B6 <= 8000]


def bandval(x, c):
    m = (F12 >= c / 2 ** (1 / 6)) & (F12 < c * 2 ** (1 / 6)); v = x[m]
    return float(np.nanmedian(v)) if np.isfinite(v).any() else np.nan


def per(evs, f, k=2):
    d = {}
    for e in evs:
        try: x = f(e)
        except Exception: x = None
        if x is not None and np.all(np.isfinite(np.atleast_1d(x))): d.setdefault(e['singer'], []).append(x)
    return {s: float(np.median(v)) for s, v in d.items() if len(v) >= k}


ROWS = []
def measure(name, unit, f, sel, floor):
    for sx in ('man', 'woman'):
        r = per([e for e in R_ if SEX(e) == sx and sel(e)], f); o = per([e for e in O_ if SEX(e) == sx and sel(e)], f, 1)
        if len(r) < 4 or len(o) < 2: continue
        a = np.array(list(r.values())); q1, q3 = np.percentile(a, [25, 75]); ov = float(np.median(list(o.values())))
        off = (ov - q3) if ov > q3 else ((ov - q1) if ov < q1 else 0.0)
        ROWS.append(dict(voice=sx, name=name, unit=unit, ours=round(ov, 1), real_med=round(float(np.median(a)), 1), q1=round(float(q1), 1),
                         q3=round(float(q3), 1), lo=round(float(a.min()), 1), hi=round(float(a.max()), 1), off=round(off, 1),
                         score=round(abs(off) / max(q3 - q1, floor), 2), n_real=len(a), n_ours=len(o),
                         outside_range=bool(ov < a.min() or ov > a.max())))


V = lambda e: 'vowel' in e
# 1. held-vowel envelopes by 1/3 octave (dB re the strongest partial)
for v in sorted({e['vowel'] for e in R_ if V(e) and 'env' in e}):
    for c in B6:
        measure('%s envelope %.0f Hz' % (v, c), 'dB', lambda e, c=c: bandval(e['env'].astype(float)[2], c), lambda e, v=v: V(e) and e['vowel'] == v and 'env' in e, 3)
# 2. noise between partials, by octave, note middle
OCT = 125 * 2 ** np.arange(7)
for j, c in enumerate(OCT):
    measure('noise between partials %.0f Hz' % c, 'dB', lambda e, j=j: float(e['noise'].astype(float)[2][j]), lambda e: V(e) and 'noise' in e, 3)
# 3. change over the held note, 0.7-5 kHz, and the last fifth's level
measure('held note: 0.7-5 kHz end - start', 'dB', lambda e: float(np.nanmedian((e['held'].astype(float)[4] - e['held'].astype(float)[0])[(F12 >= 700) & (F12 < 5000)])), lambda e: V(e) and 'held' in e, 2)
measure('held note: level of the last fifth', 'dB', lambda e: e['held_lv'][4], lambda e: V(e) and 'held' in e, 1)
# 4. vowel entry / exit, by class, per 1/3 octave (ms to within 3 dB / first 3 dB fall)
def arr(M, start, j, thr, sign, base):
    r = (M[start:, j] >= thr) if sign > 0 else (M[start:, j] < thr)
    for i in range(len(r) - 4):
        if r[i:i + 4].all(): return (i + start - base) * HOP * 1000
    return None
for cls in ('stop-', 'stop+', 'fric-', 'fric+', 'nasal', 'liquid', 'glide', 'affr'):
    for c in B6[::2]:
        js = np.where((F12 >= c / 2 ** (1 / 6)) & (F12 < c * 2 ** (1 / 6)))[0]
        measure('entry after %s: %.0f Hz arrives' % (cls, c), 'ms', lambda e, js=js: np.median([x for x in (arr(e['entry'].astype(float), 26, j, -3, 1, 30) for j in js) if x is not None]),
                lambda e, cls=cls: V(e) and 'entry' in e and CLS.get(e['prev'], '-') == cls and e['dur'] > 0.2, 10)
        measure('exit into %s: %.0f Hz falls 3 dB' % (cls, c), 'ms', lambda e, js=js: np.median([x for x in (arr(e['exit'].astype(float), 20, j, -3, -1, 40) for j in js) if x is not None]),
                lambda e, cls=cls: V(e) and 'exit' in e and CLS.get(e['next'], '-') == cls and e['dur'] > 0.2, 10)
# 5. consonants: length, and their middle's level by 1/3 octave re the vowels around
for cn in sorted({c for e in R_ if 'cons' in e for c in e['cons'] if len(e['cons']) == 1}):
    sel = lambda e, cn=cn: 'cons' in e and e['cons'] == [cn]
    measure('consonant %s: length' % cn, 'ms', lambda e: e['dur'] * 1000, sel, 10)
    for c in B6[::2]:
        measure('consonant %s: middle %.0f Hz' % (cn, c), 'dB', lambda e, c=c: bandval(e['span'].astype(float)[4:6].mean(0), c), sel, 3)
# 6. pitch
measure('pitch change 10-90 %', 's', lambda e: e['pitch'].get('dur'), lambda e: 'cons' in e and e.get('pitch') is not None, 0.03)
measure('pitch change halfway, share of the consonant', '', lambda e: e['pitch']['mid_re_exit'] / max(e['pitch']['cons_dur'], 1e-3), lambda e: 'cons' in e and e.get('pitch') is not None, 0.1)
measure('note settles on pitch', 's', lambda e: e.get('settle_s'), lambda e: V(e) and e.get('settle_s') is not None, 0.02)
measure('vibrato depth', 'cents', lambda e: e.get('vib_pp'), lambda e: V(e) and e.get('vib_pp') is not None and e['dur'] > 0.5, 10)
ROWS.sort(key=lambda r: -r['score'])
TAG = os.environ.get('D108_TAG', ''); json.dump(ROWS, open(os.path.join(HERE, 'ranked%s.json' % TAG), 'w'), indent=0)
with open(os.path.join(HERE, 'ranked%s.txt' % TAG), 'w') as f:
    f.write('score = distance outside the real middle half / its width (floor per unit); ! = outside every real singer\n')
    for r in ROWS:
        if r['score'] <= 0: continue
        f.write('%5.2f %s %-5s %-46s ours %7.1f  real %7.1f [%6.1f..%6.1f] range %6.1f..%6.1f %s  (n %d/%d)\n' % (
            r['score'], '!' if r['outside_range'] else ' ', r['voice'], r['name'], r['ours'], r['real_med'], r['q1'], r['q3'], r['lo'], r['hi'], r['unit'], r['n_real'], r['n_ours']))
n = len(ROWS); k = sum(r['score'] > 0 for r in ROWS); k2 = sum(r['outside_range'] for r in ROWS)
print('measures %d; outside the middle half %d; outside every real singer %d' % (n, k, k2))
