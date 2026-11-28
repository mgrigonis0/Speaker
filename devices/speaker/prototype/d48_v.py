"""d48: the labiodentals f / v next to the singers: level re the next (else previous) vowel's middle, band shape re
2-6 kHz, voicing (share of 10 ms frames with Praat cc pitch) and the low band (< 400 Hz) re the vowel.
    python3 d48_v.py nus gt ours:TAG ...   (men, sung)"""
import os, sys, numpy as np, warnings, pandas as pd
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d44_corpus as C, parselmouth
from scipy.signal import welch
V = set('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw'.split())
rows = []
for src in sys.argv[1:]:
    for u in C.utterances(src):
        if u['sex'] != 'M' or u['mode'] != 'sung': continue
        try:
            x, sr = u['load'](); ph = u['phones']
            if sr < 32000: continue
            pt = parselmouth.Sound(x, sr).to_pitch_cc(time_step=0.01, pitch_floor=60, pitch_ceiling=900)
            ts = np.array(pt.xs()); f0 = pt.selected_array['frequency']
            for i, (a, b, p) in enumerate(ph):
                if p not in ('f', 'v') or b - a < 0.04: continue
                nb = [q for q in ph[i + 1:i + 2] + ph[i - 1:i] if q[2] in V and q[1] - q[0] > 0.08]
                if not nb: continue
                va, vb, _ = nb[0]; d = b - a
                seg = x[int((a + 0.2 * d) * sr):int((b - 0.2 * d) * sr)]; vs = x[int((va + 0.3 * (vb - va)) * sr):int((vb - 0.3 * (vb - va)) * sr)]
                if len(seg) < 256 or len(vs) < 256: continue
                f, P = welch(seg, sr, nperseg=512); _, Pv = welch(vs, sr, nperseg=512)
                bd = lambda Q, lo, hi: 10 * np.log10(Q[(f >= lo) & (f < hi)].sum() + 1e-20)
                tot = bd(Pv, 0, 16000); b26 = bd(P, 2000, 6000)
                m = (ts >= a) & (ts <= b)
                rows.append(dict(src=src, ph=p, level=bd(P, 0, 16000) - tot, low=bd(P, 60, 400) - bd(Pv, 60, 400), hi26=b26 - tot,
                                 r611=bd(P, 6000, 11000) - b26, r1116=bd(P, 11000, 16000) - b26, voiced=float(np.mean(f0[m] > 0)) if m.sum() else np.nan,
                                 where='%s %.2f' % (u['id'], a)))
        except Exception as e: print('skip', e)
d = pd.DataFrame(rows)
print(d.groupby(['ph', 'src'])[['level', 'low', 'hi26', 'r611', 'r1116', 'voiced']].median().round(2).assign(n=d.groupby(['ph', 'src']).size()).to_string())
