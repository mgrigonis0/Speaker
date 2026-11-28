"""d52: each s / z / sh token: duration, level (1-20 kHz re the phrase's vowels, 100-8000 Hz), centroid, bands 2-6 /
6-11 / 11-16 kHz re its own 2-6 kHz, by context (before: vowel / stop / other; after: vowel / nasal / glide / stop).
    python3 d52_s.py nus gt ours:TAG [lines]"""
import os, sys, numpy as np, warnings, pandas as pd
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d44_corpus as C
from scipy.signal import welch
V = set('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw'.split())
cls = lambda p: 'V' if p in V else ('N' if p in ('m', 'n', 'ng') else ('G' if p in ('w', 'l', 'r', 'y') else ('S' if p in ('p', 't', 'k', 'b', 'd', 'g') else ('F' if p in ('f', 'v', 'th', 'dh', 's', 'z', 'sh', 'zh', 'hh') else '#'))))
R = []
srcs = [a for a in sys.argv[1:] if ':' in a or a in ('nus', 'gt')]; only = [a for a in sys.argv[1:] if a not in srcs]
def bandp(f, P, lo, hi): return P[(f >= lo) & (f < hi)].sum() + 1e-30
for src in srcs:
    for u in C.utterances(src):
        if u['sex'] != 'M' or u['mode'] != 'sung': continue
        k = u['id'].split('/')[-1]
        if only and src.startswith('ours') and k not in only: continue
        ph = u['phones']
        if not any(p in ('s', 'z') for _, _, p in ph): continue
        try: x, sr = u['load']()
        except Exception: continue
        x = np.asarray(x, float)
        def spec(a, b):
            y = x[int(a * sr):int(b * sr)]
            if len(y) < 512: return None
            return welch(y * np.hanning(len(y)), sr, nperseg=min(1024, len(y)))
        vv = [spec(a + 0.25 * (b - a), b - 0.25 * (b - a)) for a, b, p in ph if p in V and b - a > 0.12]
        vv = [s for s in vv if s is not None]
        if not vv: continue
        vref = 10 * np.log10(np.mean([bandp(f, P, 100, 8000) for f, P in vv]))
        for i, (a, b, p) in enumerate(ph):
            if p not in ('s', 'z', 'sh'): continue
            s = spec(a + 0.2 * (b - a), b - 0.2 * (b - a))
            if s is None: continue
            f, P = s; m = (f >= 1000) & (f < 16000)
            b26 = bandp(f, P, 2000, 6000)
            from scipy.signal import butter, sosfiltfilt
            yy = x[int((a + 0.2 * (b - a)) * sr):int((b - 0.2 * (b - a)) * sr)]
            if len(yy) > int(0.03 * sr):
                env = np.abs(sosfiltfilt(butter(4, [4000, 11000], 'band', fs=sr, output='sos'), yy)); env = sosfiltfilt(butter(2, 500, 'low', fs=sr, output='sos'), env)
                fe, Pe = welch(env - env.mean(), sr, nperseg=min(len(env), int(0.03 * sr)))
                mod = 10 * np.log10(Pe[(fe >= 60) & (fe < 400)].sum() / (env.mean() ** 2 + 1e-30) + 1e-30)
                fpk = float(fe[(fe >= 60) & (fe < 400)][np.argmax(Pe[(fe >= 60) & (fe < 400)])])
            else: mod = np.nan; fpk = np.nan
            R.append(dict(src=src, mod=mod, fpk=fpk, line=k, ph=p, ctx=cls(ph[i - 1][2] if i else '#') + '_' + cls(ph[i + 1][2] if i + 1 < len(ph) else '#'),
                          t=round(a, 2), dur=1000 * (b - a), lev=10 * np.log10(bandp(f, P, 1000, 20000)) - vref,
                          cen=float((f[m] * P[m]).sum() / P[m].sum()), b6_11=10 * np.log10(bandp(f, P, 6000, 11000) / b26),
                          b11_16=10 * np.log10(bandp(f, P, 11000, 16000) / b26)))
d = pd.DataFrame(R)
cols = ['dur', 'lev', 'cen', 'b6_11', 'b11_16', 'mod', 'fpk']
o = d[d.src.str.startswith('ours')]
print(o[['line', 'ph', 'ctx', 't'] + cols].round(1).to_string(index=False))
s = d[~d.src.str.startswith('ours') & (d.ph == 's')]
print(s.groupby(['src', 'ctx'])[cols].median().round(1).assign(n=s.groupby(['src', 'ctx']).size()).query('n >= 8').to_string())
