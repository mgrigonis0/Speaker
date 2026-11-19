"""d30: w as the glide of /u/ (Ladefoged & Johnson; Stevens 1998: the w is /u/'s tongue and lips, more constricted).
The fitted w's (w_lib .. w_prot11) reach the men's w F1-F3 with a pinched lower pharynx (0.14-0.19 cm^2) and an oral cavity
wider than /u/'s: a dark-l-like tongue (runs/d30). Here the tongue's prior is centred on our uu's tongue (prior sd x WU_SD),
lip opening and protrusion free (protrusion >= uu's), fitted to the men's w F1-F3 (333 / 800 / 2264).
WU_SD=0.5 python3 d30_wu.py -> g_cons.json w_u<sd*10>"""
import os, sys, json
import numpy as np
from scipy.optimize import minimize
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cfg, score as S, g_cons as GC, g_vowels as GV, g_tract as GTR
T = S.targets(); A = T['A']; R = T['R']; R0, mu, Ci, P = GV.prior(GV.REF)
SD = float(os.environ.get('WU_SD', 0.5)); OPEN = os.environ.get('WU_OPEN', '0') == '1'
LIPMIN = float(os.environ.get('WU_LIPMIN', '0'))
KEY = 'w_u%d%s' % (round(SD * 10), 'o' if OPEN else '') + ('l%d' % round(LIPMIN * 100) if LIPMIN else '')
TGT = np.array([333.0, 800.0, 2264.0]); u = np.asarray(T['uu'], float)
PH_MIN = float(np.asarray(GV.formants(A, u, R)[1])[8:30].min())   # /u/'s narrowest lower-pharynx cell
sd = np.sqrt(np.diag(np.linalg.inv(Ci)))
lo = np.r_[mu - 5 * sd, GV.LIP_H[0], u[8]]; hi = np.r_[mu + 5 * sd, GV.LIP_H[1], 1.5]
def cost(z):
    x = np.clip(z, lo, hi); F, a, seg = GV.formants(A, x, R)
    e = np.where(np.isfinite(F[:3]), np.log(F[:3] / TGT), 1.0)
    d = (x[:7] - u[:7]) / (sd * SD); a = np.asarray(a)
    ph = 0.0 if not OPEN else 20.0 * max(0.0, PH_MIN - a[8:30].min()) ** 2      # the lower pharynx stays as open as /u/'s
    ph += 20.0 * max(0.0, LIPMIN - a[-1]) ** 2                                     # the lips no narrower than LIPMIN
    return float(np.sum(e ** 2) + (np.log(1.025) ** 2 / 4) * np.sum(d ** 2) / 7 * 4 + ph + GV.phys_penalty(a, seg, x))
best = None
for s0 in (u, np.r_[u[:7], u[7] * 0.7, 0.6], np.r_[u[:7], u[7] * 0.5, 1.0]):
    o = minimize(cost, np.clip(s0, lo, hi), method='Nelder-Mead', options=dict(maxiter=1500, xatol=1e-3, fatol=1e-9))
    if best is None or o.fun < best.fun: best = o
x = np.clip(best.x, lo, hi); F, a, seg = GV.formants(A, x, R); a = np.asarray(a)
print(KEY, 'F', np.round(F[:3]).astype(int), 'lip %.2f prot %.2f' % (a[-1], x[8]), 'tongue dist from uu (sd) %.2f' % np.sqrt(np.mean(((x[:7] - u[:7]) / sd) ** 2)), 'cost %.4f' % best.fun)
print('   pharynx min %.2f (uu %.2f)' % (a[8:30].min(), PH_MIN)); print('   areas', ' '.join('%4.2f' % v if v < 1 else '%4.1f' % v for v in a[::4]))
C = json.load(open(GC.OUT)); C[KEY] = dict(x=np.round(x, 3).tolist(), F=np.round(F).tolist(), lipA=round(float(a[-1]), 3), prot=round(float(x[8]), 3), sd=SD)
json.dump(C, open(GC.OUT, 'w'), indent=1)
