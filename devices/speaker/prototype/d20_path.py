"""D20 (2026-11-18): diphthongs fitted as PATHS, not two separate end points. d19 fitted ow / aw start and end targets one
at a time; the straight line between two independently fitted tongue postures passed other vowels (boat: F1 bump to
555 Hz, F2 1165 at mid-glide; the user: "row" -> "roaeuw", "boat" -> "beAut"). Here both ends are fitted together so
that the posture path through them matches the NUS men's sung path at 25 / 50 / 75 / 90 % of the vowel (d19 diph_men.json;
the 50 % and 75 % points sit on the straight line between the two postures at the build's hand-over shares). F3 / F4 at
low weight toward the cardinal's. Same cost terms as g_vowels.fit (log formant error, posture prior, physical limits).
Keys ow0p ow1p aw0p aw1p in renders/g_vowels_more.json.
    python3 d20_path.py"""
import os, sys, json
import numpy as np
from scipy.optimize import minimize
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import g_tract as GTR, g_vowels as GV, g_tongue as GT
OUT = os.path.join(HERE, '..', 'renders', 'g_vowels_more.json')
SH = (0.0, 0.5, 0.75 * 0 + 0.82, 1.0)       # posture shares at 25 / 50 / 75 / 90 %: the build's hand-over (min-jerk over 20-80 %)
if __name__ == '__main__':
    D = json.load(open(os.path.join(HERE, '..', 'research', 'runs', 'd19', 'diph_men.json')))
    G = json.load(open(os.path.join(HERE, '..', 'renders', 'g_vowels.json')))['male']
    res = json.load(open(OUT)); A = GTR.anatomy(GV.REF); R, mu, Ci, P = GV.prior(GV.REF)
    sd = np.sqrt(np.diag(np.linalg.inv(Ci)))
    lo = np.r_[mu - 5 * sd, GV.LIP_H[0], 0.0]; hi = np.r_[mu + 5 * sd, GV.LIP_H[1], 1.5]
    for name, key, card in (('ow', 'NUS men ow (all)', 'o'), ('aw', 'NUS men aw (all)', 'a')):
        d = D[key]; F34 = G[card]['F'][2:4]
        T = [np.array([d['F1'][q], d['F2'][q]] + F34, float) for q in (1, 2, 3, 4)]
        w = np.array([1.0, 1.0, 0.3, 0.15])
        X0 = np.array(res['ow0m' if name == 'ow' else 'aw0']['x'], float)    # the start (d19's 25 % fit) is kept
        def cost(z):
            x0 = X0; x1 = np.clip(z, lo, hi); c = 0.0
            for s, t in list(zip(SH, T))[1:]:
                x = x0 + s * (x1 - x0); F, a, seg = GV.formants(A, x, R)
                e = np.where(np.isfinite(F), np.log(F / t), 1.0); c += float(np.sum(w * e ** 2)) + GV.phys_penalty(a, seg, x)
            for x in (x1,):
                c += (np.log(1.025) ** 2 / 4) * float((x[:7] - mu) @ Ci @ (x[:7] - mu)) + 10 * max(0.0, GT.span(x[:7], R) - 1.2 * np.pi)
            return c
        k0 = 'ow0' if name == 'ow' else 'aa'
        starts = [np.r_[res[name + '0' if name == 'aw' else 'ow0m']['x'], res['ow1m' if name == 'ow' else 'aw1']['x']],
                  np.r_[res['ow0']['x'] if name == 'ow' else G['a']['x'], res['ow1']['x'] if name == 'ow' else res['uh']['x']]]
        best = None
        for s in (X0, starts[0][9:]):
            o = minimize(cost, np.clip(s, lo, hi), method='Nelder-Mead', options=dict(maxiter=700, xatol=1e-3, fatol=1e-8))
            if best is None or o.fun < best.fun: best = o
        x0 = X0; x1 = np.clip(best.x, lo, hi)
        path = []
        for s, t in zip(SH, T):
            F, a, seg = GV.formants(A, x0 + s * (x1 - x0), R); path.append((int(F[0]), int(F[1])))
        res[name + '0p'] = dict(x=x0.round(3).tolist(), F=list(path[0]), source='NUS men path, joint fit (d20)')
        res[name + '1p'] = dict(x=x1.round(3).tolist(), F=list(path[-1]), source='NUS men path, joint fit (d20)')
        print(name, 'path F1/F2 at 25 50 75 90 %:', path, '| men', [(int(t[0]), int(t[1])) for t in T], flush=True)
        json.dump(res, open(OUT, 'w'), indent=1)
