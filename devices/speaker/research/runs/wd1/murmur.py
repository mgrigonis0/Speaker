"""wd2: m against n in our voice: murmur spectrum (dB re its 0-600 Hz) and F2-region movement in the first 80 ms of the vowel. murmur.py SEX  (settings from the environment)"""
import os, sys, numpy as np
sex = sys.argv[1]; os.environ['V2_BODY'] = sex; HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype'); os.chdir(PROTO); sys.path.insert(0, PROTO)
import cfg, voice
from scipy.signal import resample_poly
T0 = 60 if sex == 'female' else 50
for a, b in (('oh my oh my oh my', 'oh nigh oh nigh oh nigh'), ('oh me oh me oh me', 'oh knee oh knee oh knee')):
    for t in (a, b):
        y, sr, *_ = voice.sing(t, [(T0, .5)] * 6); y = np.asarray(y, float); n = int(.03 * sr); h = int(.01 * sr); w = np.hanning(n); X = 10 * np.log10(np.abs(np.fft.rfft(np.stack([y[i:i + n] * w for i in range(0, len(y) - n, h)]), 8192)) ** 2 + 1e-12); f = np.fft.rfftfreq(8192, 1 / sr)
        B = [(0, 600), (600, 900), (900, 1200), (1200, 1500), (1500, 1900), (1900, 2400), (2400, 3000), (3000, 4000)]; E = np.stack([10 * np.log10((10 ** (X[:, (f >= q[0]) & (f < q[1])] / 10)).sum(1)) for q in B], 1)
        hi = E[:, 1:].max(1); D = np.diff(np.convolve(hi, np.ones(3) / 3, 'same')); on = [i for i in range(10, len(D) - 15) if D[i] == D[max(0, i - 25):i + 25].max() and D[i] > 1.5]     # vowel onsets after the murmur
        M = np.median([E[i - 6:i - 2].mean(0) - E[i - 6:i - 2, 0].mean() for i in on], 0); V = [np.median([E[i + d] - E[i + d, 0] for i in on], 0) for d in (1, 3, 5, 8, 12)]
        print('%-24s n%d murmur' % (t[:12], len(on)), ' '.join('%4.0f' % v for v in M), '| after', ' / '.join(' '.join('%3.0f' % x for x in v[1:7]) for v in V))
