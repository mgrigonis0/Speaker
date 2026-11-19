"""d29: w refitted with its rounding made by protrusion, not narrowing. Same fit as d27_wfit (the men's w F1-F3 333 / 800 /
2264, the front of the mouth >= 0.5 cm^2, the tongue prior), but the lip protrusion fixed at WPROT cm and no lip-area
target (the lips' area comes out of the fit). Why: in a tube model of our s front, narrowing the lips raises the s's
front-cavity peak and only protrusion lowers it (Toda et al. 2002 measure the same for sibilants); the men's s falls
~1 kHz into a w (d28), ours ~0.5. -> g_cons.json w_prot<cm*10> . WPROT=0.8 python3 d29_wprot.py"""
import os, sys, json
import numpy as np
from scipy.optimize import minimize
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import g_cons as GC, g_vowels as GV, g_tract as GTR
A = GTR.anatomy(GV.REF); R, mu, Ci, P = GV.prior(GV.REF)
T = np.array([333.0, 800.0, 2264.0]); PROT = float(os.environ.get('WPROT', 0.8)); KEY = 'w_prot%d' % round(PROT * 10)
sd = np.sqrt(np.diag(np.linalg.inv(Ci)))
lo = np.r_[mu - 5 * sd, GV.LIP_H[0]]; hi = np.r_[mu + 5 * sd, GV.LIP_H[1]]
full = lambda z: np.r_[np.clip(z, lo, hi), PROT]
def parts(x):
    F, a, seg = GV.formants(A, x, R); a = np.asarray(a); nl = int(np.sum(np.isclose(a, a[-1], atol=1e-3)))
    return F, a, seg, a[-(nl + 17):-nl]
def cost(z):
    x = full(z); F, a, seg, front = parts(x)
    e = np.where(np.isfinite(F[:3]), np.log(F[:3] / T), 1.0)
    m = (x[:7] - mu) @ Ci @ (x[:7] - mu)
    return float(np.sum(e ** 2) + (np.log(1.025) ** 2 / 4) * m + 2.0 * max(0.0, 0.5 - front.min()) ** 2 + GV.phys_penalty(a, seg, x))
G = json.load(open(os.path.join(HERE, '..', 'renders', 'g_vowels.json')))['male']
C = json.load(open(GC.OUT)); best = None
for s in (np.array(G['u']['x']), np.array(C['w_lib3']['x']), np.array(G['o']['x'])):
    o = minimize(cost, np.clip(s[:8], lo, hi), method='Nelder-Mead', options=dict(maxiter=900, xatol=1e-3, fatol=1e-8))
    if best is None or o.fun < best.fun: best = o
x = full(best.x); F, a, seg, front = parts(x)
print(KEY, 'F', np.round(F[:3]), 'lip %.2f' % a[-1], 'front min %.2f' % front.min(), 'cost %.4f' % best.fun, 'x', np.round(x, 2), flush=True)
C = json.load(open(GC.OUT)); C[KEY] = dict(x=np.round(x, 3).tolist(), F=np.round(F).tolist(), lipA=round(float(a[-1]), 3), front_min=round(float(front.min()), 3), prot=PROT)
json.dump(C, open(GC.OUT, 'w'), indent=1)
