"""wd1: can her (or his) vowel postures reach the real singers' third and fourth resonance without leaving the vowel? Fit of the 9 posture numbers to F1-F4.
V2_BODY=female python3 vf34.py OUT.json key:F1,F2,F3,F4 ..      (settings from the environment; F in Hz; 0 = leave free)"""
import os, sys, json, time, numpy as np
from scipy.optimize import minimize
PROTO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'prototype'); sys.path.insert(0, PROTO); out_f = os.path.abspath(sys.argv[1]); os.chdir(PROTO)
import cfg, score as S, v2, g_vowels as GV, g_tongue as GT, sv_fit
T = S.targets(); R, mu, Ci, P = GV.prior(GV.REF); sd = np.sqrt(np.diag(np.linalg.inv(Ci))); LO = np.r_[mu - 5 * sd, GV.LIP_H[0], 0.0]; HI = np.r_[mu + 5 * sd, GV.LIP_H[1], 1.5]
WT = np.array([float(w) for w in os.environ.get('VF_W', '1,1,1,.5').split(',')]); PRIOR = float(os.environ.get('VF_PRIOR', '0.05'))
def formants(x):
    n = int(round(S.frame_areas(x, 40)[1] / 0.4)); A, L = S.frame_areas(x, n); return np.array(sv_fit.formants4(A, L), float)[:4], L
if __name__ == '__main__':
    out = json.load(open(out_f)) if os.path.exists(out_f) else {}
    for a in sys.argv[2:]:
        k, F = a.split(':') if ':' in a else (a, None); x0 = np.array(T[k], float); F0, L0 = formants(x0); print(k, 'now', np.round(F0), 'tract %.1f cm' % L0, 'x', np.round(x0, 2), flush=True)
        if not F: continue
        G = np.array([float(v) for v in F.split(',')]); use = G > 0; G = np.where(use, G, 1.)
        def cost(x, full=False):
            x = np.clip(x, LO, HI); f, _ = formants(x)
            if not np.all(np.isfinite(f)): return 1e3
            e = float((WT * use * (np.log(f / G) / np.log(1.05)) ** 2).sum()); a_, seg = GV.GTR.area_function(T['A'], x[:7], T['R'], x[7], x[8], sing=S.SING, **S.body_kw()); m = float((x[:7] - mu) @ Ci @ (x[:7] - mu)); c = e + PRIOR * m + 10 * max(0., GT.span(x[:7], R) - 1.2 * np.pi) + GV.phys_penalty(a_, seg, x)
            return (c, e, m) if full else c
        t = time.time(); r = min((minimize(cost, np.clip(x0 + d * sd.mean() * np.r_[np.random.default_rng(i).standard_normal(7), 0, 0], LO, HI), method='Nelder-Mead', options=dict(maxiter=int(os.environ.get('VF_IT', '500')), xatol=1e-3, fatol=1e-3, adaptive=True)) for i, d in enumerate([float(v) for v in os.environ.get('VF_STARTS', '0,.7').split(',')])), key=lambda r: r.fun)
        x = np.clip(r.x, LO, HI); f, L = formants(x); print('   fit', np.round(f), 'tract %.1f' % L, 'cost, error, prior: %.2f %.2f %.1f (was prior %.1f)' % (*cost(x, True), cost(x0, True)[2]), 'x', np.round(x, 2), '%.0f s' % (time.time() - t), flush=True)
        out[k] = dict(x=np.round(x, 5).tolist(), F=np.round(f).tolist(), F_was=np.round(F0).tolist(), target=G.tolist(), x_was=np.round(x0, 5).tolist()); json.dump(out, open(out_f, 'w'), indent=1)
