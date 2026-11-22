"""d37: fit the lateral's tongue body to the library singers' l. The l = the tip at the ridge with the lateral channel
(g_cons.target('l', x): the body x[0:3] free, the tip / blade by the l's own rule) — the body is fitted so the l's
formants are the men's sung medians (d37_l.py: onset F1 394, F2 1372, F3 2580; coda F1 519, F2 1219, F3 2729), with
the person's posture prior on the tongue (as g_vowels) and the tract behind the tip kept open (>= 0.3 cm^2: the l is a
sonorant; the D18 lateral body shut it). Writes renders/g_cons.json: l_body (onset), l_coda (coda).
    python3 d37_lfit.py"""
import os, sys, json
import numpy as np
from scipy.optimize import minimize
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import g_tract as GTR, g_vowels as GV, g_cons as GC

A = GTR.anatomy(GV.REF); R, mu, Ci, P = GV.prior(GV.REF)
G = json.load(open(os.path.join(HERE, '..', 'renders', 'g_vowels.json')))['male']


def shape(body, ctx):
    x = np.array(ctx, float).copy(); x[0:3] = body
    return GC.target('l', x)


def evaluate(body, ctx):
    xl = shape(body, ctx)
    F, a, seg = GV.formants(A, xl, R)
    # the narrowest section behind the tip region (the front 2.5 cm are the tip's channel)
    s = np.r_[0, np.cumsum(seg)]; L = s[-1]; c = 0.5 * (s[:-1] + s[1:])
    back = a[(c < L - 2.5) & (c > 2.0)]
    return F, (back.min() if len(back) else 9.0), xl


def fit(T, w, starts, ctx):
    def cost(b):
        F, amin, xl = evaluate(b, ctx)
        if not np.all(np.isfinite(F[:3])): return 50.0
        e = np.log(F[:3] / T)
        m = (xl[:7] - mu) @ Ci @ (xl[:7] - mu)
        return float(np.sum(w * e ** 2) + (np.log(1.025) ** 2 / 4) * m + 20 * max(0.0, 0.3 - amin) ** 2 * 100)
    best = None
    for s0 in starts:
        r = minimize(cost, np.array(s0, float), method='Nelder-Mead', options=dict(maxiter=400, xatol=1e-3, fatol=1e-6))
        if best is None or r.fun < best.fun: best = r
    F, amin, xl = evaluate(best.x, ctx)
    return best.x, F, amin


if __name__ == '__main__':
    out = os.path.join(HERE, '..', 'renders', 'g_cons.json'); res = json.load(open(out))
    starts = [np.array(G[v]['x'])[0:3] for v in ('a', 'e', 'o', 'u', 'i')] + [np.array(res['l_dark']['body'])]
    ctx = np.array(G['a']['x'])
    for name, T in (('l_body', [394.0, 1372.0, 2580.0]), ('l_coda', [519.0, 1219.0, 2729.0])):
        b, F, amin = fit(np.array(T), np.array([0.5, 1.0, 1.0]), starts, ctx)
        print('%s: body %s  F %s (target %s)  narrowest behind the tip %.2f cm^2' % (name, np.round(b, 3), np.round(F[:3]), T, amin))
        res[name] = dict(body=np.round(b, 4).tolist(), F=np.round(F[:3]).tolist(), target=T, amin=round(float(amin), 3))
    json.dump(res, open(out, 'w'), indent=1)
