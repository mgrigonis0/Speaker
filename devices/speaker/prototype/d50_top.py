"""d50: the top of the spectrum. Per s / sh / z / f / t-release and vowel token (middle 60 %): band levels 8-11 / 11-16 /
16-20 kHz re its 2-6 kHz (dB); singers (NUS 44.1 kHz, GTSinger 48 kHz; men sung) vs ours.   python3 d50_top.py nus gt ours:TAG"""
import os, sys, numpy as np, warnings, pandas as pd
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d44_corpus as C
from scipy.signal import welch
PH = ('s', 'sh', 'z', 'f', 'iy', 'aa')
R = []
for src in sys.argv[1:]:
    for u in C.utterances(src):
        if u['sex'] != 'M' or u['mode'] != 'sung': continue
        try:
            x, sr = u['load']()
            if sr < 40000: continue
            x = np.asarray(x, float)
        except Exception: continue
        for a, b, p in u['phones']:
            if p not in PH or b - a < 0.05: continue
            s = x[int((a + 0.2 * (b - a)) * sr):int((b - 0.2 * (b - a)) * sr)]
            if len(s) < 512: continue
            f, P = welch(s, sr, nperseg=512)
            bd = lambda lo, hi: 10 * np.log10(P[(f >= lo) & (f < hi)].sum() + 1e-20)
            r0 = bd(2000, 6000); R.append(dict(src=src, ph=p, b811=bd(8000, 11000) - r0, b1116=bd(11000, 16000) - r0, b1620=bd(16000, 20000) - r0))
d = pd.DataFrame(R)
print(d.groupby(['ph', 'src'])[['b811', 'b1116', 'b1620']].median().round(1).assign(n=d.groupby(['ph', 'src']).size()).to_string())
