"""d66: the r-coloured vowel of "words" (user 06:27: "words sounds like woods ... R is not pronounced enough").
d37 fitted 'er' to the library men's sung er measured by LPC at the vowel's middle: F3 2013 Hz (IQR 1800-2259). In a
rhotic F2 and F3 lie close (~1350 / ~1700) and LPC merges them, reporting F4 as 'F3': the same LPC gives the singers'
er F3 2051-2354 against their own vowels' ~2450-2650, a dip of only 300-400 Hz, where the published men's /er/ is far
lower (Hillenbrand et al. 1995: F1 474, F2 1379, F3 1710 against /ah/'s 623 / 1200 / 2550; Peterson & Barney 1952: F3
1690). Our 'er' sits at 0.88 x our 'ah' F3; the published ratio is 0.67. Target in our body = Hillenbrand's er / ah
ratios x our 'ah' (528 / 1238 / 2293): F1 402, F2 1423, F3 1536 (F1 kept at the sung 436: singers open the jaw).
Fitted in the male anatomy with g_vowels' posture prior and physical limits, from the d37 posture (least change).
    python3 d66_er.py   -> renders/g_cons.json['er_d66']"""
import os, sys, json
import numpy as np
from scipy.optimize import minimize
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import g_vowels as GV, g_tract as GTR, g_tongue as GT, score as S

A = GTR.anatomy(GV.REF); R, mu, Ci, P = GV.prior(GV.REF); T = S.targets()
HIL_ER, HIL_AH = np.array([474, 1379, 1710.]), np.array([623, 1200, 2550.])
F_ah = GV.formants(A, np.array(T['ah']), R)[0][:3]
TGT = HIL_ER / HIL_AH * F_ah; TGT[0] = 436.0


def fit(x0, tgt):
    sd = np.sqrt(np.diag(np.linalg.inv(Ci)))
    lo = np.r_[mu - 5 * sd, GV.LIP_H[0], 0.0]; hi = np.r_[mu + 5 * sd, GV.LIP_H[1], 1.5]
    def cost(x):
        x = np.clip(x, lo, hi); F, a, seg = GV.formants(A, x, R)
        if not np.all(np.isfinite(F[:3])): return 50.0
        e = np.log(F[:3] / tgt)
        m = (x[:7] - mu) @ Ci @ (x[:7] - mu)
        loop = max(0.0, GT.span(x[:7], R) - 1.2 * np.pi)
        return float(np.sum(e ** 2) + (np.log(1.025) ** 2 / 4) * m + 10 * loop + GV.phys_penalty(a, seg, x))
    best = None
    for k in range(3):
        r = minimize(cost, x0 if best is None else best.x, method='Nelder-Mead', options=dict(maxiter=3000, xatol=1e-4, fatol=1e-8))
        if best is None or r.fun < best.fun: best = r
    return np.clip(best.x, lo, hi), best.fun


if __name__ == '__main__':
    x0 = np.array(T['er'], float); F0 = GV.formants(A, x0, R)[0][:4]
    x, c = fit(x0.copy(), TGT); F, a, seg = GV.formants(A, x, R)
    print('target %s  d37 er %s  -> d66 er %s  (cost %.4f, min area %.3f)' % (np.round(TGT), np.round(F0), np.round(F[:4]), c, np.min(a)))
    print('posture change', np.round(x - x0, 3))
    fn = os.path.join(HERE, '..', 'renders', 'g_cons.json'); C = json.load(open(fn))
    C['er_d66'] = dict(x=np.round(x, 4).tolist(), F=np.round(F[:4]).tolist(), target=np.round(TGT).tolist(),
                       why='Hillenbrand 1995 er / ah ratios x our ah; d37 target was an LPC-merged F3 (runs/d66)')
    json.dump(C, open(fn, 'w'), indent=1)
