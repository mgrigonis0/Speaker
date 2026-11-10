"""y1 extra checks: (1) known damage on the man's own file must be seen; (2) do named tokens score above unnamed (AUC)"""
import os, sys, json, numpy as np
sys.path.insert(0, os.getcwd())
import yardsticks as Y, human_bench as HB, bench
from scipy.signal import butter, sosfiltfilt
TL = json.load(open('../research/runs/y1/tol.json'))
# (1) damage on 8 fast phrases of the man: a 1 ms click at every consonant onset; the 3-8 kHz of stop releases removed
#     (burst gone); a 3 kHz low-pass (muffled). Flag rate on touched tokens vs the clean man (should be ~0 when clean).
res = {}
for f, i in bench.FAST:
    J, seg = Y.load('hb_%s_p%02d_r41' % (f, i))
    sr, x = HB.read_wav(os.path.join(HB.REN, 'hb_%s_p%02d_man.wav' % (f, i)))
    T0, b0 = Y.tokens(Y.Sig(x, sr, seg))
    rng = np.random.default_rng(0)
    xc = x.copy()
    for a, b, p in seg:
        if p not in HB.VOWELS:
            k = int(a * sr); xc[k:k + 44] += 0.5 * rng.standard_normal(44)
    xs = x.copy(); hp = sosfiltfilt(butter(4, 2500, 'high', fs=sr, output='sos'), x)
    for a, b, p in seg:
        if Y.FAM.get(p) == 'stop':
            k0, k1 = int((a + 0.4 * (b - a)) * sr), int((b + 0.02) * sr); xs[k0:k1] -= hp[k0:k1]
    xm = sosfiltfilt(butter(6, 3000, fs=sr, output='sos'), x)
    for name, y, fam in (('click', xc, 'cut'), ('no burst', xs, 'stop'), ('lowpass 3k', xm, 'balance'), ('lowpass 3k', xm, 'fric')):
        T1, b1 = Y.tokens(Y.Sig(y, sr, seg))
        if fam == 'balance':
            v = [any(abs(u - w) > t for u, w, t in zip(b1, b0, TL['balance']))]
        else:
            v = [Y.flagged(TL, fam, seg[k][2], {q: T1[(ff, k)][q] - T0[(ff, k)][q] for q in T0[(ff, k)]}) for (ff, k) in T0 if ff == fam]
        res.setdefault((name, fam), []).extend(v)
for (n, fam), v in res.items(): print('damage %-11s -> %-7s flagged %3.0f%% of %d' % (n, fam, 100 * np.mean(v), len(v)))
# (2) AUC: named tokens vs unnamed tokens of the same family in the same heard renders, on the token score
R = json.load(open('../research/runs/y1/check.json'))
named = {}
for e in R['events']:
    for t in e.get('tokens', []): named.setdefault((e['fn'], e['family'] if e['family'] != 'glide' else Y.FAM.get(t['ph'])), set()).add(t['i'])
for fam in ('stop', 'fric', 'glide', 'cut', 'pitch'):
    pos, neg = [], []
    for fn in sorted({e['fn'] for e in R['events']}):
        seg, D, bal = Y.diffs(fn)
        for (ff, k), dd in D.items():
            if ff != fam: continue
            (pos if k in named.get((fn, fam), ()) else neg).append(Y.score(TL, fam, seg[k][2], dd))
    if pos and neg:
        auc = np.mean([(p > q) + 0.5 * (p == q) for p in pos for q in neg])
        print('AUC %-6s named %2d vs unnamed %3d: %.2f   (median score %.1f vs %.1f; men p75 %.1f)' % (fam, len(pos), len(neg), auc, np.median(pos), np.median(neg), TL['thr'][fam]))
