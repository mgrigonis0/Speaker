"""d110: her ee (ii) had its palatal channel at 0.10 cm^2 (his 0.42); the air's friction there widened her F2-F4 to
~550-600 Hz (d109), smearing her ring. Refitted IN HER ANATOMY (d37_ffit) to the same tube F1 / F2 with the narrowest
section between the epilarynx and the lips kept >= FLOOR cm^2.  python3 -I d110_fee.py FLOOR KEYS -> fem_vowels_d110e.json"""
import os, sys, json
import numpy as np
PROTO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'prototype'); sys.path.insert(0, PROTO)
os.environ['V2_BODY'] = 'female'; os.chdir(PROTO)
import cfg, g_vowels as GV
GV.FEM['y'] = float(os.environ.get('V2_FEM_Y', GV.FEM['y']))
import d37_ffit as F37
floor = float(sys.argv[1]); keys = sys.argv[2].split(',')
NE = int(round(F37.kw['epi'][0] / GV.GTR.STEP))
_pp = GV.phys_penalty
def phys(a, seg, x):
    nl = max(1, int(round((GV.FEM['lip_th'] + x[8]) / GV.GTR.STEP)))
    m = float(np.min(a[NE + 1:-nl]))
    return _pp(a, seg, x) + 100.0 * max(0.0, (floor - m) / floor) ** 2
GV.phys_penalty = phys
base = json.load(open(os.environ.get('D110_BASE', 'fem_vowels_d97.json'))); out = dict(base)
for k in keys:
    x0 = np.array(base[k]['x'] if k in base else F37.T_[k], float)
    F0, a0, s0 = F37.F_of(x0); nl0 = max(1, int(round((GV.FEM['lip_th'] + x0[8]) / GV.GTR.STEP)))
    x = F37.fit(x0.copy(), np.array(F0[:2])); F, a, s = F37.F_of(x); nl = max(1, int(round((GV.FEM['lip_th'] + x[8]) / GV.GTR.STEP)))
    out[k] = dict(base.get(k, {}), x=np.round(x, 4).tolist(), F_d110=np.round(F[:3]).tolist(), narrowest=round(float(np.min(a[NE + 1:-nl])), 3))
    print(k, 'F', np.round(F0[:3]), '->', np.round(F[:3]), 'narrowest %.3f -> %.3f' % (float(np.min(a0[NE + 1:-nl0])), out[k]['narrowest']), flush=True)
json.dump(out, open(os.environ.get('D110_OUT', 'fem_vowels_d110e.json'), 'w'), indent=1)
