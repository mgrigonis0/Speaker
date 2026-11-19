"""D27: w refitted with a w's anatomy, not just its formants. d26's fit (formants only) reached the men's F1-F3 with a
blade constriction 0.13 cm^2 ~2 cm behind open lips (0.84 cm^2): an l's shape, heard as "sleet" for "sweet". A w is
labial-velar: lips small, the dorsum up at the velum, the front of the mouth open (Espy-Wilson 1992; Stevens 1998 ch. 9).
Fit: the men's F1-F3 (d26: 333 / 800 / 2264) + lip area 0.2 cm^2 + no cell in the 3.5 cm behind the lips under 0.5 cm^2
(penalties). -> g_cons.json w_lib2 (SPEAKER_GLIDE_LIB=2)."""
import os, sys, json
import numpy as np
from scipy.optimize import minimize
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import g_cons as GC, g_vowels as GV, g_tract as GTR, g_tongue as GT
A = GTR.anatomy(GV.REF); R, mu, Ci, P = GV.prior(GV.REF)
T = np.array([float(os.environ.get('WF1', 333)), 800.0, 2264.0]); LIPA = float(os.environ.get('WLIP', 0.2)); KEY = os.environ.get('WKEY', 'w_lib2')
lo = np.r_[mu - 5 * np.sqrt(np.diag(np.linalg.inv(Ci))), GV.LIP_H[0], 0.0]; hi = np.r_[mu + 5 * np.sqrt(np.diag(np.linalg.inv(Ci))), GV.LIP_H[1], 1.5]
def parts(x):
    F, a, seg = GV.formants(A, x, R); a = np.asarray(a); nl = int(np.sum(np.isclose(a, a[-1], atol=1e-3)))
    front = a[-(nl + 17):-nl]    # ~3.5 cm behind the lips (0.2 cm cells)
    return F, a, seg, front
def cost(x):
    x = np.clip(x, lo, hi); F, a, seg, front = parts(x)
    e = np.where(np.isfinite(F[:3]), np.log(F[:3] / T), 1.0)
    m = (x[:7] - mu) @ Ci @ (x[:7] - mu)
    return float(np.sum(e ** 2) + (np.log(1.025) ** 2 / 4) * m + 0.05 * np.log(a[-1] / LIPA) ** 2
                 + 2.0 * max(0.0, 0.5 - front.min()) ** 2 + GV.phys_penalty(a, seg, x))
G = json.load(open(os.path.join(HERE, '..', 'renders', 'g_vowels.json')))['male']
C = json.load(open(GC.OUT)); best = None
for s in (np.array(G['u']['x']), np.array(C['w_lib']['x']), np.array(G['o']['x'])):
    o = minimize(cost, np.clip(s, lo, hi), method='Nelder-Mead', options=dict(maxiter=700, xatol=1e-3, fatol=1e-8))
    if best is None or o.fun < best.fun: best = o
x = np.clip(best.x, lo, hi); F, a, seg, front = parts(x)
print(KEY, 'F', np.round(F[:3]), 'lip %.2f' % a[-1], 'front min %.2f' % front.min(), 'x', np.round(x, 2))
C = json.load(open(GC.OUT)); C[KEY] = dict(x=np.round(x, 3).tolist(), F=np.round(F).tolist(), lipA=round(float(a[-1]), 3), front_min=round(float(front.min()), 3))
json.dump(C, open(GC.OUT, 'w'), indent=1)
