"""d60: is our r an r? Its signature is F3 falling to ~1.5-1.9 kHz (men; Espy-Wilson et al. 2000) from the vowels'
~2.4-2.6. Per r (prevocalic: r then a vowel), the lowest F3 within the r's label +- 30 ms (LPC, 25 ms Hann, 5 ms hop,
order 2 + fs/1000 at 11.025 kHz), re the next vowel's middle F3; and how long F3 stays within 150 Hz of that minimum.
Men sung, singers vs ours.   python3 d60_rf3.py [ours:TAG ...]"""
import os, sys, json, numpy as np, warnings
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from scipy.signal import resample_poly, lfilter
from scipy.linalg import solve_toeplitz
OUT = os.path.join(HERE, '..', 'research', 'runs', 'd60'); os.makedirs(OUT, exist_ok=True)
VOW = {'aa', 'ae', 'ah', 'ao', 'aw', 'ay', 'eh', 'er', 'ey', 'ih', 'iy', 'ow', 'oy', 'uh', 'uw'}
FS = 11025


def formants(x, t):
    w = int(0.025 * FS); a = int(t * FS) - w // 2
    if a < 0 or a + w > len(x): return None
    s = lfilter([1, -0.97], 1, x[a:a + w]) * np.hanning(w)
    p = 2 + FS // 1000; r = np.correlate(s, s, 'full')[w - 1:w + p]
    if r[0] < 1e-12: return None
    r[0] *= 1.0001; c = solve_toeplitz(r[:p], -r[1:p + 1])
    rt = np.roots(np.r_[1, c]); rt = rt[np.imag(rt) > 0]
    f = np.angle(rt) * FS / (2 * np.pi); bw = -np.log(np.abs(rt)) * FS / np.pi
    f = np.sort(f[(f > 200) & (bw < 500)])
    return f if len(f) >= 3 else None


def f3(x, t):
    f = formants(x, t)
    if f is None: return np.nan
    c = f[(f > 1200) & (f < 3400)]
    return float(c[1]) if len(c) >= 2 and c[0] < 1300 else float(c[0]) if len(c) else np.nan   # skip an F2 sitting above 1.2 kHz


def measure(src):
    import d44_corpus as C
    R = []
    for u in C.utterances(src):
        if u['sex'] != 'M' or u['mode'] != 'sung': continue
        ph = u['phones']
        hits = [i for i in range(len(ph) - 1) if ph[i][2] == 'r' and ph[i + 1][2] in VOW]
        if not hits: continue
        try:
            x, sr = u['load'](); x = resample_poly(np.asarray(x, float), FS, int(sr))
        except Exception: continue
        for i in hits:
            a0, b0, _ = ph[i]; v0, v1, _ = ph[i + 1]
            ts = np.arange(a0 - 0.03, b0 + 0.03, 0.005)
            tr = np.array([f3(x, t) for t in ts])
            vf = np.nanmedian([f3(x, t) for t in np.arange(0.5 * (v0 + v1) - 0.015, 0.5 * (v0 + v1) + 0.016, 0.005)])
            if np.all(np.isnan(tr)) or np.isnan(vf): continue
            k = int(np.nanargmin(tr)); lo = tr[k]
            near = np.where(np.abs(tr - lo) < 150)[0]
            R.append([lo, lo - vf, 5.0 * len(near), (b0 - a0) * 1000])
    return np.array(R)


if __name__ == '__main__':
    for s in ['gt', 'nus'] + sys.argv[1:]:
        fn = os.path.join(OUT, 'rf3_%s.json' % s.replace(':', '_'))
        if os.path.exists(fn) and not s.startswith('ours'): R = np.array(json.load(open(fn)))
        else: R = measure(s); json.dump(R.tolist(), open(fn, 'w'))
        q = lambda j: '%.0f [%.0f %.0f]' % tuple(np.nanpercentile(R[:, j], (50, 25, 75)))
        print('%-10s n %4d  F3 min %s Hz  re vowel %s  held %s ms  label %s ms' % (s, len(R), q(0), q(1), q(2), q(3)))
