"""d50: inside the singers' affricates (jh / ch): the frication onset = the first frame (5 ms) where the 2-6 kHz level
comes within 10 dB of its maximum in the token; closure = token start -> onset, frication = onset -> end; also the
frication's 2-6 kHz level re the next vowel. Ours: the plan's d / t + zh / sh pairs measured the same way over the pair.
    python3 d50_jh.py nus gt ours:TAG"""
import os, sys, numpy as np, warnings, pandas as pd
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d44_corpus as C
from scipy.signal import stft
V = set('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw'.split())
for src in sys.argv[1:]:
    R = []
    for u in C.utterances(src):
        if u['sex'] != 'M' or u['mode'] != 'sung': continue
        ph = list(u['phones'])
        if src.startswith('ours'):      # merge d+zh / t+sh into one affricate token
            m = []
            i = 0
            while i < len(ph):
                if i + 1 < len(ph) and (ph[i][2], ph[i + 1][2]) in (('d', 'zh'), ('t', 'sh')) and abs(ph[i][1] - ph[i + 1][0]) < 1e-6:
                    m.append((ph[i][0], ph[i + 1][1], 'jh' if ph[i][2] == 'd' else 'ch')); i += 2
                else: m.append(ph[i]); i += 1
            ph = m
        idx = [i for i, p in enumerate(ph) if p[2] in ('jh', 'ch') and p[1] - p[0] >= 0.04]
        if not idx: continue
        try:
            x, sr = u['load'](); x = np.asarray(x, float)
            f, t, Z = stft(x, sr, nperseg=int(0.01 * sr), noverlap=int(0.005 * sr)); P = np.abs(Z) ** 2
        except Exception: continue
        b = 10 * np.log10(P[(f >= 2000) & (f < 6000)].sum(0) + 1e-14); al = 10 * np.log10(P[f < 11000].sum(0) + 1e-14)
        for i in idx:
            a, e, p = ph[i]; m = (t >= a) & (t <= e)
            if m.sum() < 4: continue
            bb = b[m]; tt = t[m]; on = tt[np.argmax(bb >= bb.max() - 10)]
            nv = [q for q in ph[i + 1:i + 2] + ph[i - 1:i] if q[2] in V]
            vref = np.median(al[(t >= nv[0][0] + 0.3 * (nv[0][1] - nv[0][0])) & (t <= nv[0][1] - 0.3 * (nv[0][1] - nv[0][0]))]) if nv else np.nan
            R.append(dict(ph=p, dur=e - a, clos=on - a, fric=e - on, lev=float(np.median(bb[tt >= on])) - vref, where='%s %.2f' % (u['id'], a)))
    d = pd.DataFrame(R)
    print('==', src); print(d.groupby('ph')[['dur', 'clos', 'fric', 'lev']].median().round(3).assign(n=d.groupby('ph').size()).to_string())
    if src.startswith('ours'): print(d.round(3).to_string())
