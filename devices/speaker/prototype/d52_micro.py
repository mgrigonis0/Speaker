"""d52: pitch disturbance at voiced consonants on a held pitch. For every voiced consonant (m n ng v z dh d b g l w r y)
between two vowels sung on the same pitch (vowel middles within 40 c): the pitch (Praat cc, 5 ms) from 30 ms before the
consonant to 30 ms after it, re the two vowels' mean: range (max - min), the dip (min) and the peak (max), cents.
    python3 d52_micro.py nus gt ours:TAG"""
import os, sys, numpy as np, warnings, pandas as pd
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d44_corpus as C, parselmouth
V = set('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw'.split()); VC = set('m n ng v z dh d b g l w r y'.split())
R = []
for src in sys.argv[1:]:
    for u in C.utterances(src):
        if u['sex'] != 'M' or u['mode'] != 'sung': continue
        ph = u['phones']
        try:
            x, sr = u['load'](); p = parselmouth.Sound(np.asarray(x, float) / (np.abs(x).max() + 1e-9), sr).to_pitch_cc(time_step=0.005, pitch_floor=60, pitch_ceiling=600)
        except Exception: continue
        ts = np.array(p.xs()); f = p.selected_array['frequency']; c = np.where(f > 0, 1200 * np.log2(np.maximum(f, 1) / 55), np.nan)
        med = lambda a, b: np.nanmedian(c[(ts >= a + 0.3 * (b - a)) & (ts <= b - 0.3 * (b - a))])
        for i in range(1, len(ph) - 1):
            (a0, b0, p0), (a, b, p1), (a2, b2, p2) = ph[i - 1], ph[i], ph[i + 1]
            if p1 not in VC or p0 not in V or p2 not in V or b0 - a0 < 0.1 or b2 - a2 < 0.1 or b - a > 0.25: continue
            m0, m2 = med(a0, b0), med(a2, b2)
            if not (np.isfinite(m0) and np.isfinite(m2)) or abs(m0 - m2) > 40: continue
            w = (ts >= a - 0.03) & (ts <= b + 0.03) & np.isfinite(c)
            if w.sum() < 4: continue
            v = c[w] - 0.5 * (m0 + m2)
            R.append(dict(src=src, ph=p1, rng=float(v.max() - v.min()), dip=float(v.min()), peak=float(v.max())))
d = pd.DataFrame(R)
print(d.groupby('src')[['rng', 'dip', 'peak']].median().round(0).assign(n=d.groupby('src').size(), p90_rng=d.groupby('src').rng.quantile(0.9).round(0)).to_string())
print(d.groupby(['ph', 'src']).rng.median().unstack().round(0).to_string())
