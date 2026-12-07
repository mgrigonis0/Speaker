"""d107: ours vs real on the same phrase, vowel by vowel (same phoneme index, middle half of each vowel's span),
resonance envelope from the partials (as d105). python3 -I d107_pairs.py"""
import json, sys, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'd105'))
from d105_analyse import F12, VOW, envelope
D = '/home/claude/data/d107/'; BANDS = [(150, 400), (400, 700), (700, 1000), (1000, 1600), (1600, 2200), (2200, 3200), (3200, 4500), (4500, 8000)]
def envs(b):
    d = json.load(open(D + b + '.json')); X = np.load(D + b + '_feat.npz'); p = d['phrases'][0]
    H = X['H0'].astype(float); f0 = X['f0']; out = []
    for i, q in enumerate(p['ph']):
        if q[0] not in VOW: continue
        s, e = q[2] - p['t0'], q[3] - p['t0']; a, c = s + 0.25 * (e - s), e - 0.25 * (e - s)
        x, y = int(a / 0.01), max(int(c / 0.01), int(a / 0.01) + 2)
        out.append((i, q[0], e - s, envelope(H[x:y], f0[2 * x:2 * y:2])))
    return out
res = {}
for n in ('m1M', 'w4F'):
    R, O = envs(n + '_real'), envs(n + '_ours'); print(n, '   bands:', ['%d-%d' % b for b in BANDS])
    allD = []
    for (i, v, dr, er), (j, w, do, eo) in zip(R, O):
        d = eo - er; row = [float(np.nanmedian(d[(F12 >= a) & (F12 < b)])) for a, b in BANDS]
        if dr > 0.15: allD.append(row)
        print('  %-3s %.2fs' % (v, dr), np.round(row, 0))
    print('  median over vowels >= 0.15 s:', np.round(np.nanmedian(allD, 0), 0)); res[n] = allD
