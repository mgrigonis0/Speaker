"""d66: the lateral pocket alone. Sings "a la lee" (a long l between vowels), V2_LATERAL 0 / 1: finite, the l's spectrum
(its middle third; envelope in 1/3-oct bands 1-6 kHz re its 0.1-1 kHz), its formants (LPC), and the pocket's split.
    [V2_LATERAL=1] python3 d66_ltest.py"""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('SUITE_SET', '3')
import voice, v2, d60_rf3 as RF
from scipy.signal import welch, resample_poly
y, sr, art, M = voice.sing('a la lee', [(50, 0.5), (50, 0.9), (50, 0.9)])
y = np.asarray(y, float); print('finite', bool(np.all(np.isfinite(y))), 'peak', round(float(np.abs(y).max()), 3))
L = [(a, b) for k, ph, a, b, p in art['events'] if ph.lower() in ('l', 'lx') and b > a]
x11 = resample_poly(y, RF.FS, int(sr))
for a, b in L:
    s = y[int((a + (b - a) / 3) * sr):int((b - (b - a) / 3) * sr)]
    f, P = welch(s, sr, nperseg=min(2048, len(s)))
    ref = 10 * np.log10(P[(f >= 100) & (f < 1000)].sum())
    bands = [(1000, 1260), (1260, 1590), (1590, 2000), (2000, 2520), (2520, 3170), (3170, 4000), (4000, 5040), (5040, 6350)]
    F = RF.formants(x11, 0.5 * (a + b))
    print('l %.2f-%.2f  F %s  bands %s' % (a, b, '/'.join('%.0f' % v for v in (F[:4] if F is not None else [])),
          ' '.join('%d:%+.0f' % (lo // 100, 10 * np.log10(P[(f >= lo) & (f < hi)].sum()) - ref) for lo, hi in bands)))
