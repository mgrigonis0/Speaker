"""d53: the velum's training targets. For every nasal (m n ng) in the sung men's phrases: two level paths in 10 ms frames,
the voice's low band (60-500 Hz) and the mouth's band (1-4 kHz), in dB re the nasal's own middle, aligned on its onset
(-120 .. +60 ms) and on its offset (-60 .. +120 ms). Each join is classed by its neighbour:
  onset:  V (vowel) | vfric (v z dh zh) | vstop_h (same-place b / d before m / n) | vstop (other b d g) | vl (voiceless) | son
  offset: V | vobs (voiced obstruent) | dh | vl | son
-> research/runs/d53/vtarget_<src>.parquet (one row per join and frame) and the class medians.
    python3 d53_vtarget.py nus gt ours:TAG ..."""
import os, sys, numpy as np, warnings
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from scipy.signal import butter, sosfiltfilt
OUT = os.path.join(HERE, '..', 'research', 'runs', 'd53'); os.makedirs(OUT, exist_ok=True)
V = set('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw ax'.split()); NAS = {'m', 'n', 'ng'}
VFRIC = {'v', 'z', 'dh', 'zh'}; VSTOP = {'b', 'd', 'g'}; VL = {'p', 't', 'k', 'f', 's', 'th', 'sh', 'ch', 'hh'}
SON = {'l', 'r', 'w', 'y'}; PLACE = {'m': 'lips', 'b': 'lips', 'n': 'tip', 'd': 'tip', 'ng': 'body', 'g': 'body'}
TON = np.arange(-0.12, 0.0601, 0.01); TOFF = np.arange(-0.06, 0.1201, 0.01)


def on_class(prev, nas):
    if prev in V: return 'V'
    if prev in VFRIC: return 'vfric'
    if prev in VSTOP: return 'vstop_h' if PLACE.get(prev) == PLACE.get(nas) else 'vstop'
    if prev in VL: return 'vl'
    if prev in SON: return 'son'
    return None


def off_class(nxt):
    if nxt in V: return 'V'
    if nxt == 'dh': return 'dh'
    if nxt in VFRIC | VSTOP: return 'vobs'
    if nxt in VL: return 'vl'
    if nxt in SON: return 'son'
    return None


def paths(x, sr):
    h = int(0.005 * sr)
    E = lambda lo, hi: 10 * np.log10(np.convolve(sosfiltfilt(butter(4, [lo, hi], 'band', fs=sr, output='sos'), x) ** 2, np.ones(2 * h) / (2 * h), 'same')[::h] + 1e-20)
    lo, hi = E(60, 500), E(1000, 4000)
    return np.arange(len(lo)) * 0.005, lo, hi


def joins(utts):
    """utts: iterable of dicts with 'phones' and 'load' (d44_corpus' shape) -> DataFrame rows"""
    R = []
    for u in utts:
        ph = u['phones']
        idx = [i for i in range(1, len(ph) - 1) if ph[i][2] in NAS and ph[i][1] - ph[i][0] >= 0.04]
        if not idx: continue
        try: x, sr = u['load']()
        except Exception: continue
        t, lo, hi = paths(np.asarray(x, float), sr)
        for i in idx:
            a, b, p = ph[i]
            ref = (t >= a + 0.3 * (b - a)) & (t <= b - 0.3 * (b - a))
            if ref.sum() < 1: continue
            rl, rh = np.median(lo[ref]), np.median(hi[ref])
            for side, anchor, grid, cl in (('on', a, TON, on_class(ph[i - 1][2], p) if abs(ph[i - 1][1] - a) < 0.03 else None),
                                           ('off', b, TOFF, off_class(ph[i + 1][2]) if abs(ph[i + 1][0] - b) < 0.03 else None)):
                if cl is None: continue
                L = np.interp(anchor + grid, t, lo) - rl; H = np.interp(anchor + grid, t, hi) - rh
                for g, l_, h_ in zip(grid, L, H):
                    R.append(dict(id=u.get('id', ''), nas=p, side=side, cls=cl, t=round(float(g), 3), lo=float(l_), hi=float(h_)))
    import pandas as pd                # (training tables only: not on the render path)
    return pd.DataFrame(R)


def medians(d):
    return d.groupby(['side', 'cls', 't'])[['lo', 'hi']].median()


if __name__ == '__main__':
    import d44_corpus as C
    for src in sys.argv[1:]:
        d = joins(u for u in C.utterances(src) if u['sex'] == 'M' and u['mode'] == 'sung')
        d.to_parquet(os.path.join(OUT, 'vtarget_%s.parquet' % src.replace(':', '-')))
        n = d[d.t == 0].groupby(['side', 'cls']).size()
        print('==', src, dict(n))
        m = medians(d).unstack('t')
        print(m['lo'].round(1).iloc[:, ::3].to_string())
