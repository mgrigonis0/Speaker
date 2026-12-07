"""d113: her vowels refitted IN HER ANATOMY (d37_ffit) to the same F1 / F2 with F3 raised by RATIO (her ring sits too low:
the Row bench +10 dB at 2-2.5 kHz and -9 at 3.2 kHz against the 9 real women; her F3 2.68-2.87 kHz for o / a / e).
    python3 -I d113_f3.py RATIO KEYS OUT.json   (base: the current SPEAKER_FEMV84 file)"""
import os, sys, json
import numpy as np
PROTO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'prototype'); sys.path.insert(0, PROTO)
os.environ['V2_BODY'] = 'female'; os.chdir(PROTO)
import cfg, g_vowels as GV
GV.FEM['y'] = float(os.environ.get('V2_FEM_Y', GV.FEM['y']))
import d37_ffit as F37
from scipy.optimize import minimize
ratio = float(sys.argv[1]); keys = sys.argv[2].split(','); out_f = sys.argv[3]
base = json.load(open(os.environ.get('SPEAKER_FEMV84', 'fem_vowels_d110oe.json'))); out = dict(base)
sd = np.sqrt(np.diag(np.linalg.inv(F37.Ci)))
lo = np.r_[F37.mu - 5 * sd, GV.LIP_H[0], 0.0]; hi = np.r_[F37.mu + 5 * sd, GV.LIP_H[1], 1.5]
def fit3(x0, tgt):
    def cost(x):
        x = np.clip(x, lo, hi); F, a, seg = F37.F_of(x)
        if not np.all(np.isfinite(F[:3])): return 50.0
        e = np.log(F[:3] / tgt) * np.array([1.0, 1.0, 0.8])
        m = (x[:7] - F37.mu) @ F37.Ci @ (x[:7] - F37.mu)
        return float(np.sum(e ** 2) + (np.log(1.025) ** 2 / 4) * m + GV.phys_penalty(a, seg, x))
    r = minimize(cost, x0, method='Nelder-Mead', options=dict(maxiter=3000, xatol=1e-4, fatol=1e-8))
    return np.clip(r.x, lo, hi)
for k in keys:
    x0 = np.array(base[k]['x'] if k in base else F37.T_[k], float); F0, *_ = F37.F_of(x0)
    tgt = np.array([F0[0], F0[1], F0[2] * ratio]); x = fit3(x0.copy(), tgt); F, *_ = F37.F_of(x)
    out[k] = dict(base.get(k, {}), x=np.round(x, 4).tolist(), F_d113=np.round(F[:4]).tolist())
    print(k, 'F', np.round(F0[:3]), '-> target', np.round(tgt), '-> got', np.round(F[:3]), flush=True)
json.dump(out, open(out_f, 'w'), indent=1)
