"""d70: a held s between vowels ("a sa sa", the s's 120 ms), its middle halves' spectrum re 4-8 kHz, its peak and -6 dB
width: the probe for the s's front of mouth (user 19:46 "the Ss are hissy"; d69: narrow peak, weak 8-10 kHz).
    [env] TAG=x python3 d70_shold.py"""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('SUITE_SET', '3')
import voice
from scipy.signal import welch
from scipy.ndimage import uniform_filter1d
y, sr, art, M = voice.sing('a sa sa', [(48, 0.5), (48, 0.6), (48, 0.6)]); y = np.asarray(y, float)
P = None
for k, ph, a, b, p in art['events']:
    if ph == 's' and b - a > 0.05:
        s = y[int((a + .25 * (b - a)) * sr):int((b - .25 * (b - a)) * sr)]
        f, Q = welch(s, sr, nperseg=1024); Q = Q / Q[(f >= 4000) & (f < 8000)].sum(); P = Q if P is None else P + Q
L = lambda lo, hi: 10 * np.log10(P[(f >= lo) & (f < hi)].sum() / P[(f >= 4000) & (f < 8000)].sum() + 1e-20)
dB = uniform_filter1d(10 * np.log10(P + 1e-30), 3); m = (f >= 2000) & (f <= 14000); i = int(np.argmax(np.where(m, dB, -1e9)))
lo = i
while lo > 0 and dB[lo - 1] >= dB[i] - 6: lo -= 1
hi = i
while hi < len(dB) - 1 and dB[hi + 1] >= dB[i] - 6: hi += 1
print('%-14s peak %5.0f width %5.0f | ' % (os.environ.get('TAG', '?'), f[i], f[hi] - f[lo]) + ' '.join('%d-%dk %+5.1f' % (a // 1000, b // 1000, L(a, b)) for a, b in ((2000, 4000), (8000, 10000), (10000, 12000), (12000, 16000), (16000, 20000))))
