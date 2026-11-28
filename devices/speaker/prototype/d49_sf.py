"""d49: the s -> f join (s / z / th / sh then f / v), singers vs ours: band envelopes (10 ms Hann, 2.5 ms hop) 2-6 /
6-11 / 11-16 kHz at -60 .. +60 ms around the boundary, re the first fricative's middle 2-6 kHz level; medians.
Also each fricative's own middle: level re the next vowel, 2-6 kHz share, centroid (1-16 kHz).
    python3 d49_sf.py gt nus ours:TAG ...   (men, sung)"""
import os, sys, numpy as np, warnings
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d44_corpus as C
from scipy.signal import stft
F1S = {'s', 'z', 'th', 'sh'}; F2S = {'f', 'v'}
TS = np.arange(-0.06, 0.0601, 0.01)
for src in sys.argv[1:]:
    R = []; W = []
    for u in C.utterances(src):
        if u['sex'] != 'M' or u['mode'] != 'sung': continue
        ph = u['phones']; hits = [i for i in range(1, len(ph)) if ph[i][2] in F2S and ph[i - 1][2] in F1S and abs(ph[i - 1][1] - ph[i][0]) < 0.01]
        if not hits: continue
        try:
            x, sr = u['load']()
            if sr < 32000: continue
            f, t, Z = stft(np.asarray(x, float), sr, nperseg=int(0.01 * sr), noverlap=int(0.0075 * sr)); P = np.abs(Z) ** 2
        except Exception: continue
        b = lambda lo, hi: 10 * np.log10(P[(f >= lo) & (f < hi)].sum(0) + 1e-14)
        B = [b(2000, 6000), b(6000, 11000), b(11000, 16000)]
        for i in hits:
            a0, b0, p0 = ph[i - 1]; a1, b1, p1 = ph[i]
            ref = np.interp(0.5 * (a0 + b0), t, B[0])
            R.append([[np.interp(a1 + s, t, Bk) - ref for s in TS] for Bk in B])
            W.append((u['id'], round(a1, 2), p0 + '>' + p1, round(b0 - a0, 3), round(b1 - a1, 3)))
    R = np.array(R)
    print('==', src, 'joins', len(R), 'durations (first, f) median', np.median([w[3] for w in W]) if W else None, np.median([w[4] for w in W]) if W else None)
    if len(R):
        for k, nm in enumerate(('2-6k', '6-11k', '11-16k')):
            print('  %-6s ' % nm + ' '.join('%6.1f' % v for v in np.median(R[:, k], 0)))
        print('  t ms   ' + ' '.join('%6.0f' % (1000 * s) for s in TS))
    if src.startswith('ours'): print('  ', W)
