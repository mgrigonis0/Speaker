"""d62: the tongue body in consonants (user 22:14: the back of the tongue pressed down = more space, edgy; up = buttery).
Locus equations (Lindblom 1963; Sussman et al. 1991): per consonant C followed by a vowel, F2 at the vowel's onset
(10 ms after the consonant's end) against F2 at the vowel's middle; fit F2on = k F2mid + c.
  k     how much the tongue body follows the vowel during C (1 = it borrows the vowel's body: smeared; lower = C holds
        its own body)
  locus c / (1 - k): the F2 the consonant's own body points to
For l (a sonorant with its own formants) also F2 in the l's middle. Men: GTSinger speech (the same lyrics spoken), sung,
ours. LPC at 11.025 kHz, order 13, 25 ms; F2 = the second resonance > 200 Hz with bandwidth < 500 Hz.
    python3 d62_locus.py [ours:TAG ...]   -> research/runs/d62/locus_*.json"""
import os, sys, json, numpy as np, warnings
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from scipy.signal import resample_poly
import d60_rf3 as RF
OUT = os.path.join(HERE, '..', 'research', 'runs', 'd62'); os.makedirs(OUT, exist_ok=True)
VOW = RF.VOW
CONS = ('t', 'd', 'n', 'l', 's', 'z', 'k', 'g', 'p', 'b', 'm', 'r')


def f2(x, t):
    f = RF.formants(x, t)
    if f is None or len(f) < 2: return np.nan
    return float(f[1]) if f[0] < 1000 else np.nan


def measure(src, mode):
    import d44_corpus as C
    R = {c: [] for c in CONS}; L = []
    for u in C.utterances(src):
        if u['sex'] != 'M' or u['mode'] != mode: continue
        ph = u['phones']; hits = [i for i in range(len(ph) - 1) if ph[i][2] in CONS and ph[i + 1][2] in VOW]
        if not hits: continue
        try: x, sr = u['load'](); x = resample_poly(np.asarray(x, float), RF.FS, int(sr))
        except Exception: continue
        for i in hits:
            a0, b0, c = ph[i]; v0, v1, v = ph[i + 1]
            if v1 - v0 < 0.06: continue
            on = f2(x, v0 + 0.0225); md = np.nanmedian([f2(x, t) for t in (0.5 * (v0 + v1) - 0.01, 0.5 * (v0 + v1), 0.5 * (v0 + v1) + 0.01)])
            if np.isfinite(on) and np.isfinite(md): R[c].append([on, md, VOW_IDX[v]])
            if c == 'l' and b0 - a0 >= 0.04:
                lm = f2(x, 0.5 * (a0 + b0))
                if np.isfinite(lm) and np.isfinite(md): L.append([lm, md])
    return R, L


VOW_IDX = {v: i for i, v in enumerate(sorted(VOW))}


def fit(a):
    a = np.asarray(a, float)
    if len(a) < 8: return None
    k, c = np.polyfit(a[:, 1], a[:, 0], 1); r = np.corrcoef(a[:, 1], a[:, 0])[0, 1]
    return dict(n=len(a), k=float(k), c=float(c), locus=float(c / (1 - k)) if k < 0.98 else float('nan'), r=float(r))


if __name__ == '__main__':
    srcs = [('gt', 'speech'), ('gt', 'sung')] + [(a, 'sung') for a in sys.argv[1:]]
    S = {}
    for src, mode in srcs:
        fn = os.path.join(OUT, 'locus_%s_%s.json' % (src.replace(':', '_'), mode))
        if os.path.exists(fn) and not src.startswith('ours'): R, L = json.load(open(fn))
        else: R, L = measure(src, mode); json.dump([R, L], open(fn, 'w'))
        S['%s %s' % (src, mode)] = (R, L)
    print('%-3s ' % 'C' + '  '.join('%-30s' % k for k in S))
    for c in CONS:
        row = []
        for k, (R, L) in S.items():
            f = fit(R[c]); row.append('n %3d k %.2f locus %5.0f r %.2f' % (f['n'], f['k'], f['locus'], f['r']) if f else '%-30s' % ('n %d' % len(R[c])))
        print('%-3s ' % c + '  '.join('%-30s' % r for r in row))
    print('l middle F2 vs the vowel:')
    for k, (R, L) in S.items():
        f = fit([[a, b, 0] for a, b in L])
        if f: print('   %-18s n %3d  F2_l = %.2f F2_v + %4.0f   median F2_l %4.0f' % (k, f['n'], f['k'], f['c'], np.median(np.array(L)[:, 0])))
