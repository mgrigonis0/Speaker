"""lr6: how long each consonant stretch of the start line stays 12 dB or more under the louder of its two vowels (10 ms
frames, the longest run between the vowels). Real women (VocalSet Row, 9) vs ours.
    python3 -I weak.py OURS.npy ..."""
import sys, glob, pickle, numpy as np
from scipy.signal import resample_poly
def runs(y, fs, v1, v2):
    n = int(0.01 * fs); s, e_ = int(v1[0] * fs), int(v2[1] * fs)
    e = 10 * np.log10(np.array([np.mean(y[i:i + n] ** 2) for i in range(s, e_ - n, n)]) + 1e-20)
    ref = max(e[:int((v1[1] - v1[0]) / 0.01)].max(), e[-int((v2[1] - v2[0]) / 0.01):].max()); q = e < ref - 12
    best = cur = 0
    for b in q: cur = cur + 1 if b else 0; best = max(best, cur)
    return 10 * best
PAIRS = [('OW', 4, 'EH', 5, 'boat_gen'), ('EH', 5, 'IY', 5, 'gen(t)ly'), ('IY', 5, 'AW', 6, 'ly_down'),
         ('AH', 7, 'IY', 8, 'the_stream')]
R = []
for f in sorted(glob.glob('/home/claude/data/lr/female[0-9].pkl')):
    d = pickle.load(open(f, 'rb')); ph = d['ph']
    g = lambda p, w: next((q[2], q[3]) for q in ph if q[0] == p and q[1] == w)
    R.append([runs(d['y'], 24000, g(a, b), g(c, e)) for a, b, c, e, _ in PAIRS])
R = np.array(R)
print('%-12s' % '', ' '.join('%12s' % p[4] for p in PAIRS))
print('%-12s' % 'real (med)', ' '.join('%9.0f ms' % v for v in np.median(R, 0)))
print('%-12s' % 'real (max)', ' '.join('%9.0f ms' % v for v in R.max(0)))
VOW = {'OW', 'EH', 'IY', 'AW', 'AH', 'UW', 'AO', 'AA', 'AE', 'IH', 'ER', 'EY', 'AY', 'UH'}
for fn in sys.argv[1:]:
    y = np.load(fn); M = pickle.load(open(fn + '.M.pkl', 'rb'))
    # our vowels: the spans between consonant events, in order
    ev = sorted([(e[2], e[3]) for e in M['ev']]); gaps = []
    for (a0, b0), (a1, b1) in zip(ev, ev[1:]):
        if a1 - b0 > 0.06: gaps.append((b0, a1))
    gaps.append((ev[-1][1], ev[-1][1] + 0.5))
    # the vowel after: boat=4th..; pick by time order: row row row your boat gen ly down the stream -> indices
    V = gaps; idx = {'boat_gen': (4, 5), 'gen(t)ly': (5, 6), 'ly_down': (6, 7), 'the_stream': (8, 9)}
    print('%-12s' % fn.split('/')[-1][:12], ' '.join('%9.0f ms' % runs(y, 44100, V[idx[p[4]][0]], V[idx[p[4]][1]]) for p in PAIRS))
