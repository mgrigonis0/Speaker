"""d52: the voice across a voiced obstruent -> nasal join (v m, d n, ...): the 60-500 Hz level in 5 ms frames from the
obstruent's middle to the nasal's middle, its lowest point re the nasal's middle, dB; and how long it stays > 10 dB under.
    python3 d52_cn.py nus gt ours:TAG"""
import os, sys, numpy as np, warnings, pandas as pd
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d44_corpus as C
from scipy.signal import butter, sosfiltfilt
OB = set('v z dh d b g'.split()); NA = set('m n'.split())
R = []
for src in sys.argv[1:]:
    for u in C.utterances(src):
        if u['sex'] != 'M' or u['mode'] != 'sung': continue
        ph = u['phones']
        pairs = [(ph[i], ph[i + 1]) for i in range(len(ph) - 1) if ph[i][2] in OB and ph[i + 1][2] in NA and abs(ph[i][1] - ph[i + 1][0]) < 0.01]
        if not pairs: continue
        try: x, sr = u['load']()
        except Exception: continue
        y = sosfiltfilt(butter(4, [60, 500], 'band', fs=sr, output='sos'), np.asarray(x, float))
        h = int(0.005 * sr); e = 10 * np.log10(np.convolve(y ** 2, np.ones(2 * h) / (2 * h), 'same')[::h] + 1e-20); te = np.arange(len(e)) * 0.005
        for (a, b, p), (a2, b2, p2) in pairs:
            m = (te >= 0.5 * (a + b)) & (te <= 0.5 * (a2 + b2)); ref = np.median(e[(te >= a2 + 0.25 * (b2 - a2)) & (te <= b2 - 0.25 * (b2 - a2))])
            if m.sum() < 3 or not np.isfinite(ref): continue
            v = e[m] - ref
            R.append(dict(src=src, pair=p + '-' + p2, dip=float(v.min()), ms10=5.0 * float((v < -10).sum())))
d = pd.DataFrame(R)
g = d.groupby('src'); print(pd.DataFrame(dict(n=g.size(), dip_med=g.dip.median(), dip_q10=g.dip.quantile(0.1), ms10_med=g.ms10.median(), ms10_q90=g.ms10.quantile(0.9))).round(1).to_string())
print(d.groupby(['pair', 'src']).dip.median().unstack().round(1).to_string())
