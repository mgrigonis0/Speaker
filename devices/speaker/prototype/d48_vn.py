"""d48: how the vowel turns into a nasal (and back), singers vs ours. Per vowel -> m / n / ng boundary (labelled; vowel
>= 0.1 s, nasal >= 0.05 s): band envelopes (10 ms Hann, 2.5 ms hop) 0-400 Hz and 1-4 kHz, re the vowel's middle;
  drop     1-4 kHz level 30 ms into the nasal re the vowel's middle (dB)
  t90      time for the 1-4 kHz level to fall from 10 % to 90 % of that drop (ms; the closure's abruptness)
  pre20    1-4 kHz level 20 ms before the boundary (the approach: how much is already gone)
  low      0-400 Hz level 30 ms into the nasal re the vowel's middle (the murmur's hum)
Also nasal -> vowel (the release) with the same measures mirrored.
    python3 d48_vn.py nus gt ours:TAG ...    (men, sung)"""
import os, sys, numpy as np, warnings, pandas as pd
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d44_corpus as C
from scipy.signal import stft
V = set('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw'.split()); NAS = ('m', 'n', 'ng')


def envs(x, sr):
    f, t, Z = stft(x, sr, nperseg=int(0.01 * sr), noverlap=int(0.0075 * sr)); P = np.abs(Z) ** 2
    b = lambda lo, hi: 10 * np.log10(P[(f >= lo) & (f < hi)].sum(0) + 1e-14)
    return t, b(50, 400), b(1000, 4000)


def one(t, lo, hi, vmid, tb, sign):
    """sign +1: vowel then nasal at tb; -1: nasal then vowel at tb"""
    ref = np.interp(vmid, t, hi); refl = np.interp(vmid, t, lo)
    h = lambda dt: np.interp(tb + sign * dt, t, hi) - ref
    drop = h(0.03); pre = h(-0.02)
    if drop > -3: return None
    ts = np.arange(-0.06, 0.0301, 0.0025); hh = np.array([h(s) for s in ts])
    a = np.argmax(hh <= 0.1 * drop); b = np.argmax(hh <= 0.9 * drop)
    return dict(drop=drop, pre20=pre, t90=1000 * (ts[b] - ts[a]), low=float(np.interp(tb + sign * 0.03, t, lo) - refl))


if __name__ == '__main__':
    rows = []
    for src in sys.argv[1:]:
        for u in C.utterances(src):
            if u['sex'] != 'M' or u['mode'] != 'sung': continue
            ph = u['phones']
            if not any(p in NAS for _, _, p in ph): continue
            try:
                x, sr = u['load'](); t, lo, hi = envs(np.asarray(x, float), sr)
            except Exception: continue
            for i in range(len(ph) - 1):
                (a0, b0, p0), (a1, b1, p1) = ph[i], ph[i + 1]
                if p0 in V and p1 in NAS and b0 - a0 >= 0.1 and b1 - a1 >= 0.05 and abs(b0 - a1) < 0.01:
                    r = one(t, lo, hi, 0.5 * (a0 + b0), a1, +1)
                    if r: rows.append(dict(r, src=src, dir='VN', v=p0, n=p1, where='%s %.2f' % (u['id'], a1)))
                if p0 in NAS and p1 in V and b0 - a0 >= 0.05 and b1 - a1 >= 0.1 and abs(b0 - a1) < 0.01:
                    r = one(t, lo, hi, 0.5 * (a1 + b1), a1, -1)
                    if r: rows.append(dict(r, src=src, dir='NV', v=p1, n=p0, where='%s %.2f' % (u['id'], a1)))
    d = pd.DataFrame(rows); d.to_parquet(os.path.join(HERE, '..', 'research', 'runs', 'd48', 'vn_%s.parquet' % '_'.join(s.replace(':', '-') for s in sys.argv[1:])[:60]))
    print(d.groupby(['dir', 'n', 'src'])[['drop', 'pre20', 't90', 'low']].median().round(1).assign(count=d.groupby(['dir', 'n', 'src']).size()).to_string())
    o = d[d.src.str.startswith('ours')]
    print(o[o.where.str.contains('m5')].round(1).to_string())
