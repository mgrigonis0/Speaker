"""d52: the voice through n (d) dh (+ vowel): 60-500 Hz lowest level from the n's middle to the vowel's middle re the n's
middle, dB; and the d / dh durations.   python3 d52_ndh.py gt nus ours:TAG"""
import os, sys, numpy as np, warnings, pandas as pd
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d44_corpus as C
from scipy.signal import butter, sosfiltfilt
R = []
VV = set('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw ax'.split())
for src in sys.argv[1:]:
    for u in C.utterances(src):
        if u['sex'] != 'M' or u['mode'] != 'sung': continue
        ph = u['phones']; P = [p for _, _, p in ph]
        idx = [(i, 'n d dh') for i in range(len(P) - 3) if P[i:i + 3] == ['n', 'd', 'dh']] + [(i, 'n dh') for i in range(len(P) - 2) if P[i:i + 2] == ['n', 'dh']] + [(i, 'V dh') for i in range(len(P) - 2) if P[i] in VV and P[i + 1] == 'dh' and P[i + 2] in VV] + [(i, 'V d') for i in range(len(P) - 2) if P[i] in VV and P[i + 1] == 'd' and P[i + 2] in VV]
        if not idx: continue
        try: x, sr = u['load']()
        except Exception: continue
        y = sosfiltfilt(butter(4, [60, 500], 'band', fs=sr, output='sos'), np.asarray(x, float))
        h = int(0.005 * sr); e = 10 * np.log10(np.convolve(y ** 2, np.ones(2 * h) / (2 * h), 'same')[::h] + 1e-20); te = np.arange(len(e)) * 0.005
        for i, kind in idx:
            j = i + len(kind.split())
            if j >= len(ph): continue
            a, b = ph[i][:2]; va, vb = ph[j][:2]
            m = (te >= 0.5 * (a + b)) & (te <= 0.5 * (va + vb)); ref = np.median(e[(te >= a + 0.25 * (b - a)) & (te <= b - 0.25 * (b - a))])
            if m.sum() < 3: continue
            R.append(dict(src=src, kind=kind, dip=float((e[m] - ref).min()), obs_ms=1000 * (va - b)))
d = pd.DataFrame(R); print(d.groupby(['src', 'kind']).agg(n=('dip', 'size'), dip=('dip', 'median'), q10=('dip', lambda v: v.quantile(0.1)), obs_ms=('obs_ms', 'median')).round(1).to_string())
