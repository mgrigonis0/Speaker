"""d48: is there a tone in the f, singers vs ours? For every f token (>= 40 ms) and every s / sh / th / z -> f join:
the spectrum (10 ms frames, 2 ms hop, 300 Hz smoothing) over 4-18 kHz; per frame the peak's prominence (peak minus the
frame's 4-18 kHz median, dB) and frequency; per token the max prominence, its frequency and the peak frequency's sweep
(kHz over the frames where the prominence > 8 dB). Also the f's spectral shape (4-6 / 6-11 / 11-16 kHz re its 2-6 kHz).
    python3 d48_fspec.py nus gt ours:TAG ...  (men, sung + speech)"""
import os, sys, numpy as np, warnings, pandas as pd
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d44_corpus as C
from scipy.signal import stft
FR = {'s', 'sh', 'th', 'z', 'zh'}


def prof(x, sr, a, b):
    seg = x[max(0, int((a - 0.005) * sr)):int((b + 0.005) * sr)]
    if len(seg) < int(0.03 * sr): return None
    f, t, Z = stft(seg, sr, nperseg=int(0.01 * sr), noverlap=int(0.008 * sr)); P = np.abs(Z) ** 2
    w = max(1, int(300 / (f[1] - f[0]))); k = np.ones(w) / w
    Ps = np.array([np.convolve(P[:, i], k, 'same') for i in range(P.shape[1])]).T
    m = (f >= 4000) & (f <= min(18000, sr / 2 - 500)); fd = 10 * np.log10(Ps[m] + 1e-14); fm = f[m]
    pr = fd.max(0) - np.median(fd, 0); pf = fm[fd.argmax(0)]
    lev = 10 * np.log10(Ps.sum(0) + 1e-14); keep = lev > lev.max() - 20          # frames with the hiss up
    if keep.sum() < 3: return None
    pr = pr[keep]; pf = pf[keep]; i = int(np.argmax(pr)); hi = pr > 8
    sweep = float((pf[hi][-1] - pf[hi][0]) / 1000) if hi.sum() >= 3 else 0.0
    band = lambda lo, hi_: 10 * np.log10(Ps[(f >= lo) & (f < hi_)].sum() + 1e-14)
    b26 = band(2000, 6000)
    return dict(prom=float(pr[i]), pf=float(pf[i]) / 1000, prom_med=float(np.median(pr)), sweep=sweep, n_hi=int(hi.sum()),
                r46=band(4000, 6000) - b26, r611=band(6000, 11000) - b26, r1116=band(11000, 16000) - b26)


if __name__ == '__main__':
    rows = []
    for src in sys.argv[1:]:
        for u in C.utterances(src):
            if u['sex'] != 'M': continue
            try:
                x, sr = u['load']()
                if sr < 32000: continue
                ph = u['phones']
                for i, (a, b, p) in enumerate(ph):
                    if p != 'f' or b - a < 0.04: continue
                    r = prof(x, sr, a, b)
                    if r: rows.append(dict(r, src=src.split(':')[0] if not src.startswith('ours') else src, mode=u['mode'][:5], kind='f', where='%s %.2f' % (u['id'], a)))
                    if i and ph[i - 1][2] in FR and ph[i - 1][1] >= a - 0.01:
                        r = prof(x, sr, a - 0.03, a + 0.03)
                        if r: rows.append(dict(r, src=src.split(':')[0] if not src.startswith('ours') else src, mode=u['mode'][:5], kind=ph[i - 1][2] + '>f', where='%s %.2f' % (u['id'], a)))
            except Exception as e: print('skip', u.get('id'), e)
    d = pd.DataFrame(rows); d.to_parquet(os.path.join(HERE, '..', 'research', 'runs', 'd48', 'fspec_%s.parquet' % '_'.join(s.replace(':', '-') for s in sys.argv[1:])[:60]))
    d['join'] = d.kind != 'f'
    print(d.groupby(['src', 'join']).agg(n=('prom', 'size'), prom=('prom', 'median'), prom_p90=('prom', lambda v: v.quantile(.9)), pf=('pf', 'median'),
                                         sweep_abs=('sweep', lambda v: np.median(np.abs(v))), r46=('r46', 'median'), r611=('r611', 'median'), r1116=('r1116', 'median')).round(2).to_string())
    for s_ in d.src.unique():
        if s_.startswith('ours'):
            print(d[d.src == s_].sort_values('prom', ascending=False)[['where', 'kind', 'prom', 'pf', 'sweep', 'r611', 'r1116']].head(12).round(2).to_string())
