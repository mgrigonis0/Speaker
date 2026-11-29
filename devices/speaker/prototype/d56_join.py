"""d56: consonant joins C1 -> C2 (men, sung), singers vs ours: band envelopes (10 ms Hann, 2.5 ms hop) 0.1-1 / 2-6 / 6-11
kHz at -60 .. +60 ms around the boundary, re the C1's middle 2-6 kHz level; and C1's middle 2-6 kHz re the next vowel's
middle 0.1-1 kHz (how loud the first is). Medians. Singers cached in research/runs/d56/join_<pair>.json.
    python3 d56_join.py PAIR [ours:TAG ...]      PAIR: s>f (s z th sh -> f v), s>w (s -> w), s>t (s -> t), t>s (t d -> s z)
    as a module: dist(pair, tag) -> rms dB of ours vs the singers over the curve and the level"""
import os, sys, json, numpy as np, warnings
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from scipy.signal import stft
OUT = os.path.join(HERE, '..', 'research', 'runs', 'd56'); os.makedirs(OUT, exist_ok=True)
PAIRS = {'s>f': ({'s', 'z', 'th', 'sh'}, {'f', 'v'}), 's>w': ({'s'}, {'w'}), 's>t': ({'s'}, {'t'}), 't>s': ({'t', 'd'}, {'s', 'z'})}
TS = np.arange(-0.06, 0.0601, 0.01)
VOW = {'aa', 'ae', 'ah', 'ao', 'aw', 'ay', 'eh', 'er', 'ey', 'ih', 'iy', 'ow', 'oy', 'uh', 'uw'}


def measure(src, pair):
    import d44_corpus as C
    F1, F2 = PAIRS[pair]; R = []; L = []; W = []
    for u in C.utterances(src):
        if u['sex'] != 'M' or u['mode'] != 'sung': continue
        ph = u['phones']
        hits = [i for i in range(1, len(ph)) if ph[i][2] in F2 and ph[i - 1][2] in F1 and abs(ph[i - 1][1] - ph[i][0]) < 0.01]
        if not hits: continue
        try:
            x, sr = u['load']()
            if sr < 32000: continue
            f, t, Z = stft(np.asarray(x, float), sr, nperseg=int(0.01 * sr), noverlap=int(0.0075 * sr)); P = np.abs(Z) ** 2
        except Exception: continue
        b = lambda lo, hi: 10 * np.log10(P[(f >= lo) & (f < hi)].sum(0) + 1e-14)
        B = [b(100, 1000), b(2000, 6000), b(6000, 11000)]
        for i in hits:
            a0, b0, p0 = ph[i - 1]; a1, b1, p1 = ph[i]
            ref = np.interp(0.5 * (a0 + b0), t, B[1])
            R.append([[np.interp(a1 + s, t, Bk) - ref for s in TS] for Bk in B])
            nv = [q for q in ph[i + 1:i + 3] if q[2] in VOW]
            if nv: L.append(ref - np.interp(0.5 * (nv[0][0] + nv[0][1]), t, B[0]))
            W.append((u['id'], round(a1, 2)))
    return np.array(R), np.array(L), W


def summ(R, L):
    return dict(n=len(R), curve=np.median(R, 0).tolist() if len(R) else None, level=float(np.median(L)) if len(L) else None)


def singers(pair):
    fn = os.path.join(OUT, 'join_%s.json' % pair.replace('>', '_'))
    if os.path.exists(fn): return json.load(open(fn))
    Rs, Ls = [], []
    for src in ('gt', 'nus'):
        R, L, W = measure(src, pair)
        if len(R): Rs.append(R); Ls.append(L)
    S = summ(np.vstack(Rs), np.concatenate(Ls)); json.dump(S, open(fn, 'w')); return S


def dist(pair, tag):
    S = singers(pair); R, L, W = measure('ours:' + tag, pair)
    if not len(R): return None
    O = summ(R, L); c = np.array(O['curve']) - np.array(S['curve'])
    return dict(rms=float(np.sqrt(np.mean(c[1:] ** 2))), level=O['level'] - S['level'], ours=O, n=len(R))


def show(name, S):
    print('== %s  n %d  first re vowel %.1f dB' % (name, S['n'], S['level'] if S['level'] is not None else np.nan))
    for k, nm in enumerate(('0.1-1k', '2-6k', '6-11k')):
        print('  %-7s' % nm + ' '.join('%6.1f' % v for v in S['curve'][k]))
    print('  t ms   ' + ' '.join('%6.0f' % (1000 * s) for s in TS))


if __name__ == '__main__':
    pair = sys.argv[1]; show('singers ' + pair, singers(pair))
    for src in sys.argv[2:]:
        d = dist(pair, src.split(':', 1)[1])
        if d: show(src, d['ours']); print('  rms vs singers (2-6k, 6-11k) %.1f dB, level %+.1f dB' % (d['rms'], d['level']))
