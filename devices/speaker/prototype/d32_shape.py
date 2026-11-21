"""d32: back rounded shapes fitted to formants AND to a measured MRI shape. Our uu (and every w built on it) reached its
formants with the tongue pinching the front, 3 cm behind the lips (0.19 cm^2), and wide open at the velum (2.7 at 8 cm);
Story et al.'s MRI /u/ (vt_model) has a large front cavity (2.3-5.4 cm^2 at 2-4 cm) and a velar constriction (0.14 at
8 cm). Cost = d27's (formant error, posture prior, physical limits, lip target) + WS x mean (log area - log Story's)^2
over 1-16 cm from the lips (distance scaled by the tract lengths' ratio).
KEY=uu_s TGT=306,1261,2263,3122 LIP=0.5 REFV=uu WS=0.5 python3 d32_shape.py   -> renders/g_shape_d32.json"""
import os, sys, json
import numpy as np
from scipy.optimize import minimize
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import g_tract as GTR, g_vowels as GV, g_tongue as GT, vt_model as VM
OUT = os.environ.get('OUT', os.path.join(HERE, '..', 'renders', 'g_shape_d32.json'))
KEY = os.environ.get('KEY', 'uu_s'); TGT = np.array([float(v) for v in os.environ.get('TGT', '306,1261,2263,3122').split(',')])
LIPA = float(os.environ.get('LIP', 0.5)); REFV = os.environ.get('REFV', 'uu'); WS = float(os.environ.get('WS', 0.5))
PMIN = float(os.environ.get('PMIN', '0'))                     # least protrusion (cm), for a w
A = GTR.anatomy(GV.REF); R, mu, Ci, Pp = GV.prior(GV.REF)
sd = np.sqrt(np.diag(np.linalg.inv(Ci))); lo = np.r_[mu - 5 * sd, GV.LIP_H[0], PMIN]; hi = np.r_[mu + 5 * sd, GV.LIP_H[1], 1.5]
CM = np.arange(1.0, 16.5, 0.5)


def profile(a, seg):
    a = np.asarray(a); seg = np.asarray(seg, float)
    if seg.size != a.size: seg = np.full(a.size, float(np.sum(seg)) / a.size if seg.size > 1 else float(seg))
    d = np.cumsum(seg[::-1])[::-1] - seg / 2; L = float(seg.sum())
    return np.interp(CM, d[::-1], a[::-1]), L


SA = np.asarray(VM.vowel(REFV), float); sdx = float(np.mean(VM.VOWEL_DX.get(REFV, VM.DX)))
SP, SL = profile(SA[::-1][::-1], np.full(SA.size, sdx))


SFROM = float(os.environ.get('SFROM', '0'))       # d33: the shape term only from SFROM cm behind the lips
STO = float(os.environ.get('STO', '99'))            # d33: ... up to STO cm
FRONTMIN = float(os.environ.get('FRONTMIN', '0'))  # d33: the first 4 cm no narrower than this (no l-like pinch)


def shape_err(a, seg):
    p, L = profile(a, seg); ref = np.interp(CM * SL / L, CM, SP); m = (CM >= SFROM) & (CM <= STO)
    return float(np.mean((np.log(np.maximum(p[m], 0.05)) - np.log(np.maximum(ref[m], 0.05))) ** 2))


def front_pen(a, seg):
    if FRONTMIN <= 0: return 0.0
    p, L = profile(a, seg); return 20.0 * max(0.0, FRONTMIN - p[(CM >= 1.5) & (CM <= 4.0)].min()) ** 2


BACKMIN = float(os.environ.get('BACKMIN', '0'))   # d34: the dorsal constriction (narrowest point 3-16 cm from the lips) at least this far back


def back_pen(a, seg):
    if BACKMIN <= 0: return 0.0
    p, L = profile(a, seg); m = CM >= 3.0; pos = CM[m][int(np.argmin(p[m]))]
    return 2.0 * max(0.0, BACKMIN - pos) ** 2


def cost(x):
    x = np.clip(x, lo, hi); F, a, seg = GV.formants(A, x, R)
    w = np.array([1.0, 1.0, float(os.environ.get('W3', 0.5)), 0.15]); e = np.where(np.isfinite(F[:4]), np.log(F[:4] / TGT[:4]), 1.0)
    m = (x[:7] - mu) @ Ci @ (x[:7] - mu); loop = max(0.0, GT.span(x[:7], R) - 1.2 * np.pi)
    return float(np.sum(w * e ** 2) + (np.log(1.025) ** 2 / 4) * m + 10 * loop + GV.phys_penalty(a, seg, x)
                 + 0.02 * np.log(a[-1] / LIPA) ** 2 + WS * shape_err(a, seg) + front_pen(a, seg) + back_pen(a, seg))


if __name__ == '__main__':
    G = json.load(open(os.path.join(HERE, '..', 'renders', 'g_vowels.json')))['male']
    L2 = json.load(open(os.path.join(HERE, '..', 'renders', 'g_vowels_low2.json')))
    starts = [np.array(L2['uu']['x']), np.array(G['u']['x']), np.r_[mu, 0.6, 0.3]]
    if 'START' in os.environ:
        D = json.load(open(OUT)) if os.path.exists(OUT) else {}; s0 = np.array(D[os.environ['START']]['x'])
        if 'START_PROT' in os.environ: s0[8] = float(os.environ['START_PROT'])
        starts.insert(0, s0)
    best = None
    for s in starts:
        for it in range(2):
            o = minimize(cost, np.clip(s if best is None or it == 0 else best.x, lo, hi), method='Nelder-Mead', options=dict(maxiter=1500, xatol=1e-4, fatol=1e-9))
            if best is None or o.fun < best.fun: best = o
    x = np.clip(best.x, lo, hi); F, a, seg = GV.formants(A, x, R); p, L = profile(a, seg)
    print('%s F %s (target %s) lip %.2f prot %.2f shape err %.3f (start uu %.3f)' % (KEY, np.round(F[:3]).astype(int), TGT[:3].astype(int), a[-1], x[8], shape_err(a, seg),
          shape_err(*GV.formants(A, np.array(L2['uu']['x']), R)[1:])))
    print('  ours  ', ' '.join('%5.2f' % v for v in p[::2])); print('  Story ', ' '.join('%5.2f' % v for v in np.interp(CM * SL / L, CM, SP)[::2]))
    D = json.load(open(OUT)) if os.path.exists(OUT) else {}
    D[KEY] = dict(x=np.round(x, 4).tolist(), F=np.round(F).tolist(), target=TGT.tolist(), lipA=round(float(a[-1]), 3), ref=REFV, ws=WS)
    json.dump(D, open(OUT, 'w'), indent=1)
