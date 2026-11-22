"""d37: the woman's own vowel postures. Our female voices used the men's tongue / lip postures in the anatomy scaled by
Vorperian et al. 2011 (g_vowels.FEM): her front vowels' F2 came out 2-3 st under the library women's sung vowels (d37_vow).
Here each monophthong's posture is fitted IN HER ANATOMY to the library women's sung F1 / F2 medians (pitch <= 330 Hz,
d37_vow.py refs F), with the same posture prior and physical limits as g_vowels.fit (starting from the man's posture,
so the change is the least that reaches her formants). -> renders/g_vowels_fem_d37.json {key: x, F, target, F_male}.
    python3 d37_ffit.py"""
import os, sys, json
import numpy as np
from scipy.optimize import minimize
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import g_vowels as GV, g_tract as GTR, g_tongue as GT, score as S

MAP = dict(ii='iy', ih='ih', eh='eh', ae='ae', aa='aa', ah='ah', aw='ao', uu='uw', uh='uh')
A = GTR.anatomy(GV.REF); R, mu, Ci, P = GV.prior(GV.REF)
O = GTR.outer_wall(A); sc = dict(x=GV.FEM['x'], y=GV.FEM['y'], about=(O[-1, 0], O[-1, 1]))
kw = dict(scale=sc, lip_th=GV.FEM['lip_th'], epi=(GTR.EPI[0] * GV.FEM['y'], GTR.EPI[1]))
W = json.load(open(os.path.join(HERE, '..', 'research', 'runs', 'd37', 'vow_refs_F.json')))
T_ = S.targets()


def F_of(x):
    F, a, seg = GV.formants(A, x, R, **kw)
    return F, a, seg


def fit(x0, tgt):
    sd = np.sqrt(np.diag(np.linalg.inv(Ci)))
    lo = np.r_[mu - 5 * sd, GV.LIP_H[0], 0.0]; hi = np.r_[mu + 5 * sd, GV.LIP_H[1], 1.5]
    def cost(x):
        x = np.clip(x, lo, hi); F, a, seg = F_of(x)
        if not np.all(np.isfinite(F[:2])): return 50.0
        e = np.log(F[:2] / tgt)
        m = (x[:7] - mu) @ Ci @ (x[:7] - mu)
        loop = max(0.0, GT.span(x[:7], R) - 1.2 * np.pi)
        return float(np.sum(e ** 2) + (np.log(1.025) ** 2 / 4) * m + 10 * loop + GV.phys_penalty(a, seg, x))
    r = minimize(cost, x0, method='Nelder-Mead', options=dict(maxiter=1500, xatol=1e-4, fatol=1e-7))
    return np.clip(r.x, lo, hi)


if __name__ == '__main__':
    out = {}
    for k, arpa in MAP.items():
        if k not in T_ or arpa not in W: continue
        x0 = np.array(T_[k], float); tgt = np.array(W[arpa][:2], float)
        F0, *_ = F_of(x0); x = fit(x0.copy(), tgt); F, *_ = F_of(x)
        out[k] = dict(x=np.round(x, 4).tolist(), F=np.round(F[:3]).tolist(), target=tgt.tolist(), F_male=np.round(F0[:3]).tolist())
        print('%-3s (%s) target %4.0f / %4.0f   man\'s posture %4.0f / %4.0f -> hers %4.0f / %4.0f' % (k, arpa, *tgt, *F0[:2], *F[:2]), flush=True)
    json.dump(out, open(os.path.join(HERE, '..', 'renders', 'g_vowels_fem_d37.json'), 'w'), indent=1)
