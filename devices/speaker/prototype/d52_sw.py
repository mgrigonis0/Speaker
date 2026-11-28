"""d52: an s / z before w (and before f / n) vs before a vowel: centroid and 6-11 kHz re 2-6 kHz in the s's first / middle /
last third.   python3 d52_sw.py gt nus ours:TAG"""
import os, sys, numpy as np, warnings, pandas as pd
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d44_corpus as C
from scipy.signal import welch
V = set('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw ax'.split())
R = []
for src in sys.argv[1:]:
    for u in C.utterances(src):
        if u['sex'] != 'M' or u['mode'] != 'sung': continue
        ph = u['phones']
        idx = [i for i in range(len(ph) - 1) if ph[i][2] == 's' and ph[i][1] - ph[i][0] >= 0.06]
        if not idx: continue
        try: x, sr = u['load']()
        except Exception: continue
        x = np.asarray(x, float)
        for i in idx:
            nx = ph[i + 1][2]; ctx = nx if nx in ('w', 'f', 'n', 'm', 't', 'p', 'k') else ('V' if nx in V else None)
            if ctx is None: continue
            a, b = ph[i][:2]; d = (b - a) / 3
            row = dict(src=src, ctx=ctx)
            for j, nm in enumerate(('1', '2', '3')):
                y = x[int((a + j * d) * sr):int((a + (j + 1) * d) * sr)]
                if len(y) < 256: break
                f, P = welch(y * np.hanning(len(y)), sr, nperseg=min(512, len(y)))
                m = (f >= 1000) & (f < 16000); bb = lambda lo, hi: P[(f >= lo) & (f < hi)].sum() + 1e-30
                row['cen' + nm] = float((f[m] * P[m]).sum() / P[m].sum()); row['hi' + nm] = 10 * np.log10(bb(6000, 11000) / bb(2000, 6000))
            else: R.append(row)
d = pd.DataFrame(R)
g = d.groupby(['src', 'ctx'])
print(g.median().round(1).assign(n=g.size()).to_string())
