"""d50: hiss at the fricatives' edges. For s / sh / z / f / th / zh with a vowel on that side: the 4-11 kHz level in
[-40, -10] ms before the label's start (`pre`, inside the vowel before) and [+10, +40] ms after its end (`post`), re
the fricative's own middle 4-11 kHz level (dB; how far the hiss runs into the vowels); singers (NUS / GTSinger men,
sung) vs ours.    python3 d50_edges.py nus gt ours:TAG"""
import os, sys, numpy as np, warnings, pandas as pd
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d44_corpus as C
from scipy.signal import stft
V = set('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw'.split()); FR = ('s', 'sh', 'z', 'f', 'th', 'zh')
R = []
for src in sys.argv[1:]:
    for u in C.utterances(src):
        if u['sex'] != 'M' or u['mode'] != 'sung': continue
        ph = u['phones']
        if not any(p in FR for _, _, p in ph): continue
        try:
            x, sr = u['load']()
            if sr < 32000: continue
            f, t, Z = stft(np.asarray(x, float), sr, nperseg=int(0.01 * sr), noverlap=int(0.0075 * sr)); P = np.abs(Z) ** 2
        except Exception: continue
        hf = 10 * np.log10(P[(f >= 4000) & (f < 11000)].sum(0) + 1e-14)
        for i, (a, b, p) in enumerate(ph):
            if p not in FR or b - a < 0.04: continue
            mid = np.median(hf[(t >= a + 0.3 * (b - a)) & (t <= b - 0.3 * (b - a))])
            r = dict(src=src, ph=p, where='%s %.2f' % (u['id'], a))
            if i and ph[i - 1][2] in V and ph[i - 1][1] - ph[i - 1][0] >= 0.08:
                r['pre'] = float(np.median(hf[(t >= a - 0.04) & (t <= a - 0.01)]) - mid)
            if i + 1 < len(ph) and ph[i + 1][2] in V and ph[i + 1][1] - ph[i + 1][0] >= 0.08:
                r['post'] = float(np.median(hf[(t >= b + 0.01) & (t <= b + 0.04)]) - mid)
            R.append(r)
d = pd.DataFrame(R)
print(d.groupby(['ph', 'src'])[['pre', 'post']].median().round(1).assign(n=d.groupby(['ph', 'src']).size()).to_string())
