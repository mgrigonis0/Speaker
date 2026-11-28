"""d40: the men's vowel postures refitted to the NUS men's sung vowel QUALITY at our body's size (SPEAKER_VFIT40).
Target per vowel key = the singers' F1-F3 (vtargets_men.json) x our size ratio S (the median of our F2 / F3 over theirs,
0.911: a uniform tract-length scaling, Nearey's normalisation; our body stays a larger man) and corrected through the
engine: static target = the posture's static F x (target / our rendered F, measured on the suite lines, d40_vours.py).
Fit: d31_owfit's cost (log formant error weights 1 / 1 / 0.5 / 0.15 with F4 kept, the posture prior, the tongue loop
limit, the physical penalties) plus the lip opening kept near today's (0.02 log^2). Start: today's posture.
    python3 d40_vfit.py TAG [S]   (TAG: the suite render measured by d40_vours.py)  -> renders/g_vowels_d40.json"""
import os, sys, json, numpy as np
from scipy.optimize import minimize
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import g_tract as GTR, g_vowels as GV, g_tongue as GT
OUT = os.environ.get('VFIT_OUT', os.path.join(HERE, '..', 'renders', 'g_vowels_d40.json'))
PREV = os.environ.get('VFIT_PREV', OUT)     # d48: a further pass starts from another file's postures
ONLY = os.environ.get('VFIT_KEYS', '').split()
S_BODY = 0.911          # median of our F2 / F3 over the NUS men's on D40A (vours_D40A.json)
KEYS = {'ah': 'ah', 'aa': 'aa', 'ae': 'ae', 'eh': 'eh', 'ih': 'ih', 'ii': 'iy', 'uu': 'uw', 'uh': 'uh', 'oo': 'ao',
        'ey0n': 'ey@30', 'ey1n': 'ey@85', 'ow0n': 'ow@30', 'ow1n': 'ow@85', 'ay0': 'ay@30', 'ay1': 'ay@85',
        'aw0': 'aw@30', 'aw1': 'aw@85', 'oy0': 'oy@30', 'oy1': 'oy@85'}


def main(tag, S=None):
    os.environ.setdefault('SUITE_SET', '3')
    import score as SC
    T = SC.targets(); M = json.load(open(os.path.join(HERE, '..', 'research', 'runs', 'd40', 'vtargets_men.json')))
    O = json.load(open(os.path.join(HERE, '..', 'research', 'runs', 'd40', 'vours_%s.json' % tag)))['F']
    if S is None:
        # the body's size ratio is measured ONCE, on the renders before any refit (D40A: 0.911, IQR 0.887-0.937); a pass
        # that re-measured it on its own refitted renders chased its own output (pass 2: 0.895, every target lower, F1
        # no nearer, clarity -0.088 nats: renders/g_vowels_d40_pass2.json)
        S = S_BODY
    A = GTR.anatomy(GV.REF); R, mu, Ci, Pp = GV.prior(GV.REF)
    sd = np.sqrt(np.diag(np.linalg.inv(Ci))); lo = np.r_[mu - 5 * sd, GV.LIP_H[0], 0.0]; hi = np.r_[mu + 5 * sd, GV.LIP_H[1], 1.5]
    prev = json.load(open(PREV)) if os.path.exists(PREV) and os.environ.get('VFIT_FRESH') != '1' else {}
    res = (dict(prev) if prev else {}) if PREV == OUT else {}; res.update({'_S': S, '_tag': tag})
    for key, nk in KEYS.items():
        if key not in T or nk not in M or (ONLY and key not in ONLY): continue
        if key in prev and prev[key].get('_tag') == tag and os.environ.get('VFIT_REDO') != '1': continue   # resume
        x0 = np.array(prev[key]['x']) if key in prev else np.array(T[key], float)
        F0, a0, _ = GV.formants(A, x0, R); la = float(a0[-1])
        want = np.array(M[nk]['F'], float) * S
        rend = np.array(O[nk]['F'], float) if nk in O else F0[:3]          # unmeasured in our lines: static = rendered
        t = np.r_[F0[:3] * want / rend, F0[3]]
        w = np.array([1.0, 1.0, 0.5, 0.15])
        def cost(x):
            x = np.clip(x, lo, hi); F, a, seg = GV.formants(A, x, R)
            e = np.where(np.isfinite(F), np.log(F / t), 1.0); m = (x[:7] - mu) @ Ci @ (x[:7] - mu)
            loop = max(0.0, GT.span(x[:7], R) - 1.2 * np.pi)
            return float(np.sum(w * e ** 2) + (np.log(1.025) ** 2 / 4) * m + 10 * loop + GV.phys_penalty(a, seg, x) + 0.02 * np.log(a[-1] / la) ** 2)
        best = None
        for s0 in (x0, np.array(T[key], float)):
            o = minimize(cost, np.clip(s0, lo, hi), method='Nelder-Mead', options=dict(maxiter=900, xatol=1e-3, fatol=1e-9))
            if best is None or o.fun < best.fun: best = o
        x = np.clip(best.x, lo, hi); F, a, seg = GV.formants(A, x, R)
        res[key] = dict(x=x.round(4).tolist(), F=np.round(F).tolist(), static_target=np.round(t).tolist(), want=np.round(want).tolist(),
                        rendered=np.round(rend).tolist(), lipA=round(float(a[-1]), 2), was=np.round(F0).tolist(), _tag=tag)
        json.dump(res, open(OUT, 'w'), indent=1)
        print('%-5s want %-18s rendered %-18s static %s -> %s  lip %.2f -> %.2f' % (key, np.round(want).astype(int).tolist(), np.round(rend).astype(int).tolist(),
              np.round(F0[:3]).astype(int).tolist(), np.round(F[:3]).astype(int).tolist(), la, float(a[-1])), flush=True)
    json.dump(res, open(OUT, 'w'), indent=1)


if __name__ == '__main__':
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else None)
