"""d109 (from d97_fit.py): the man's uu refitted with F3 as well (his uu had a third resonance at ~1570 Hz where
men's /u/ has F3 ~2240 Hz: Cook 1999 table 2240; Nearey 1989 via PMC3972630 2248), so the 2.2-4.5 kHz ring returns.
d97: rounded vowels (uu, oo) lengthen the tract: lips protruded and, with SPEAKER_RNDLAR, the larynx lowered with them.
Refit in BODY's anatomy (d37's prior and limits; lip height >= the vowel's present one, so the opening, and the level, is
not lost: d86-d88), started at 0.8 cm protrusion, to Hillenbrand et al. 1995's F1 / F2 (men u 378/997, o 497/910;
women u 459/1105, o 555/1035), then corrected for the engine (held vowel at MIDI 55 / 58, measured as d84; 3 passes).
    SPEAKER_RNDLAR=1 python3 -I d97_fit.py male|female  -> d97_BODY.json (male: the man's uu / oo for SPEAKER_VOWX;
    female: fem_vowels_d96.json with her uu / oo replaced, for SPEAKER_FEMV84)"""
import json, os, sys, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, '..', '..', '..', 'prototype')
BODY = sys.argv[1]; os.environ['V2_BODY'] = BODY; sys.path.insert(0, PROTO)
cwd = os.getcwd(); os.chdir(PROTO)
import cfg, g_vowels as GV
GV.FEM['y'] = float(os.environ.get('V2_FEM_Y', GV.FEM['y']))
import d37_ffit as F37, g_tract as GTR
os.chdir(cwd)
HB = {'male': {'u': (378, 997), 'o': (497, 910)}, 'female': {'u': (459, 1105), 'o': (555, 1035)}}[BODY]
KEY = {'u': 'uu', 'o': 'oo'}
if BODY == 'male':
    F37.kw = {}           # his own anatomy: no scaling
OUT = os.path.join(HERE, 'd109_%s.json' % BODY)
F3T = {'u': 2240.0, 'o': None}
ONLY = os.environ.get('D109_ONLY', 'u')
KEY = {k: v for k, v in KEY.items() if k in ONLY}
import g_vowels as GV2
from scipy.optimize import minimize
def fit3(x0, tgt, f3):
    sd = np.sqrt(np.diag(np.linalg.inv(F37.Ci)))
    lo = np.r_[F37.mu - 5 * sd, GV2.LIP_H[0], 0.0]; hi = np.r_[F37.mu + 5 * sd, GV2.LIP_H[1], 1.5]
    def cost(x):
        x = np.clip(x, lo, hi); F, a, seg = F37.F_of(x)
        if not np.all(np.isfinite(F[:3])): return 50.0
        e = np.log(F[:2] / tgt); e3 = np.log(F[2] / f3) if f3 else 0.0
        m = (x[:7] - F37.mu) @ F37.Ci @ (x[:7] - F37.mu)
        loop = max(0.0, F37.GT.span(x[:7], F37.R) - 1.2 * np.pi)
        return float(np.sum(e ** 2) + 0.5 * e3 ** 2 + (np.log(1.025) ** 2 / 4) * m + 10 * loop + GV2.phys_penalty(a, seg, x))
    r = minimize(cost, x0, method='Nelder-Mead', options=dict(maxiter=2500, xatol=1e-4, fatol=1e-7))
    return np.clip(r.x, lo, hi)
BASE = json.load(open(os.path.join(PROTO, 'fem_vowels_d96.json'))) if BODY == 'female' else json.load(open(os.path.join(PROTO, 'vowx_d97.json')))   # d109: keep his d97 oo
CODE = r"""
import os, sys, json, numpy as np
sys.path.insert(0, %r); sys.path.insert(0, %r)
import d74_model as M, d78_measure as MS
M.set_vowel_map({'o': 'oo', 'u': 'uu'}); M.set_params({'OPEN_K': 0.0, 'SINGJAW': 0.0})
out = {}
for v in 'ou':
    pts = []
    for m in (55, 58):
        y, sr = M.sing(v, m); r = MS.measure(y, sr, 5000.0 if os.environ['V2_BODY'] == 'male' else 5500.0)
        if r:
            k = max(r, key=lambda q: r[q][-1]); pts.append(r[k][:3])
    out[v] = np.median(pts, 0).tolist() if pts else None
print(json.dumps(out))
""" % (os.path.join(HERE, '..', 'd74'), os.path.join(HERE, '..', 'd78'))


def measured(path):
    e = dict(os.environ, V2_BODY=BODY, **({'SPEAKER_VOWX': path} if BODY == 'male' else {'SPEAKER_FEMV84': path}))
    r = subprocess.run([sys.executable, '-I', '-c', CODE], env=e, capture_output=True, text=True)
    return json.loads(r.stdout.strip().splitlines()[-1])


if __name__ == '__main__':
    lo0 = GV.LIP_H[0]; tgt = {v: np.array(HB[v], float) for v in KEY}; tube = {v: tgt[v].copy() for v in KEY}
    res = dict(BASE); best = {}
    for p in range(int(os.environ.get("D97_PASSES", "3"))):
        for v, key in KEY.items():
            x0 = np.array(F37.T_[key], float); GV.LIP_H = (max(lo0, x0[7]), GV.LIP_H[1]); x0[8] = max(x0[8], 0.8)
            x = fit3(x0, tube[v], F3T.get(v)); GV.LIP_H = (lo0, GV.LIP_H[1]); Fq, a, seg = F37.F_of(x)
            res[key] = dict(x=x.tolist(), F_tube=[float(f) for f in Fq[:4]], target=tgt[v].tolist(), target_tube=tube[v].tolist(),
                            length_cm=float(np.sum(seg)))
        json.dump(res, open(OUT, 'w'), indent=1)
        meas = measured(OUT)
        for v, key in KEY.items():
            if meas.get(v):
                res[key]['measured'] = meas[v]; tube[v] = tube[v] * np.exp(-float(os.environ.get("D97_STEP", "1")) * np.log(np.array(meas[v][:2]) / tgt[v]))
        for v, key in KEY.items():      # d98: keep each vowel's best pass (the held-u measure jumps 350-450 Hz pass to pass)
            if res[key].get('measured'):
                err = float(np.sum(np.log(np.array(res[key]['measured'][:2]) / tgt[v]) ** 2))
                if err < best.get(key, (9e9,))[0]: best[key] = (err, dict(res[key]))
        json.dump(dict(res, **{k_: b_[1] for k_, b_ in best.items()}), open(OUT, 'w'), indent=1)
        print('pass', p, {KEY[v]: [round(f) for f in (res[KEY[v]].get('measured') or [0, 0])[:2]] + ['L %.1f' % res[KEY[v]]['length_cm'], 'prot %.2f' % res[KEY[v]]['x'][8], 'lip %.2f' % res[KEY[v]]['x'][7]] for v in KEY}, 'targets', {KEY[v]: HB[v] for v in KEY}, flush=True)
