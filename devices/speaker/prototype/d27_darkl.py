"""D27: the dark (velarized) coda l. Men's word-final l (bench refs: feel 456 / 976 / 2583, still 403 / 904 / 2629, cold
440 / 698 / 2535; spoken) has F2 ~900 whatever the vowel; ours kept the vowel's body (feel l F2 1914). English coda l has a
dorsal (velar / uvular) gesture besides the tip (Sproat & Fujimura 1993). Fit: the tongue body (x[0:3]) with the tip laid by
g_cons.target('l') to F1-F3 433 / 900 / 2580. -> g_cons.json 'l_dark' {'body'}.  python3 d27_darkl.py"""
import os, sys, json
import numpy as np
from scipy.optimize import minimize
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import g_cons as GC, g_vowels as GV, g_tract as GTR
A = GTR.anatomy(GV.REF); R, mu, Ci, P = GV.prior(GV.REF)
T = np.array([433.0, 900.0, 2580.0])
G = json.load(open(os.path.join(HERE, '..', 'renders', 'g_vowels.json')))['male']
lo = mu - 5 * np.sqrt(np.diag(np.linalg.inv(Ci))); hi = mu + 5 * np.sqrt(np.diag(np.linalg.inv(Ci)))
def lay(b, ctx):
    x = np.array(ctx, float).copy(); x[0:3] = np.clip(b, lo[0:3], hi[0:3]); return GC.target('l', x)
def cost(b, ctx):
    x = lay(b, ctx); F, a, seg = GV.formants(A, x, R)
    e = np.where(np.isfinite(F[:3]), np.log(F[:3] / T), 1.0)
    return float(np.sum(e ** 2) + GV.phys_penalty(a, seg, x) + (np.log(1.025) ** 2 / 4) * ((x[:7] - mu) @ Ci @ (x[:7] - mu)))
res = []
for ctx in ('i', 'a', 'o'):
    c = np.array(G[ctx]['x']); best = None
    for s in (np.array(G['o']['x'])[0:3], np.array(G['u']['x'])[0:3], c[0:3]):
        o = minimize(cost, s, args=(c,), method='Nelder-Mead', options=dict(maxiter=400, xatol=1e-3, fatol=1e-8))
        if best is None or o.fun < best.fun: best = o
    F, a, seg = GV.formants(A, lay(best.x, c), R); res.append(best.x)
    print('context %s: body %s -> F %s' % (ctx, np.round(best.x, 2), np.round(F[:3])), flush=True)
b = np.mean(res, 0)
for ctx in ('i', 'a', 'o'):
    F, a, seg = GV.formants(A, lay(b, np.array(G[ctx]['x'])), R); print('mean body in %s: F %s' % (ctx, np.round(F[:3])))
C = json.load(open(GC.OUT)); C['l_dark'] = dict(body=np.round(b, 3).tolist(), target=T.tolist()); json.dump(C, open(GC.OUT, 'w'), indent=1)
