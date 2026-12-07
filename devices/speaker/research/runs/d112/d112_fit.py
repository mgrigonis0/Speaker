"""d112: the man's vowels refitted with a singer's posture as a rule: the lower pharynx (the first LEN cm above the
epilarynx) at least RATIO x the epilarynx's area (Sundberg 1974: the singer's ring forms when the epilarynx exit is
under about 1/6 of the pharynx above it). Each vowel keeps its own F1 / F2 (tube, weights 1 / 1); F3 / F4 are left
free (weight 0.02) so they can gather. The physical limits (g_vowels.phys_penalty) still hold.
    V2_BODY=male python3 -I d112_fit.py KEYS OUT.json [RATIO=6] [LEN=2.5]"""
import os, sys, json
import numpy as np
PROTO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'prototype'); sys.path.insert(0, PROTO); os.chdir(PROTO)
import cfg, g_vowels as GV, g_cons as GC, score as S
keys = sys.argv[1].split(','); out_f = sys.argv[2]
RATIO = float(sys.argv[3]) if len(sys.argv) > 3 else 6.0; LEN = float(sys.argv[4]) if len(sys.argv) > 4 else 2.5
EPI_A = GV.GTR.EPI[1]; NE = int(round(GV.GTR.EPI[0] / GV.GTR.STEP)); NH = max(1, int(round(LEN / GV.GTR.STEP)))
FLOOR = RATIO * EPI_A
_pp = GV.phys_penalty
def phys(a, seg, x):
    m = float(np.min(a[NE + 1:NE + 1 + NH]))
    return _pp(a, seg, x) + 100.0 * max(0.0, (FLOOR - m) / FLOOR) ** 2
GV.phys_penalty = phys
T = S.targets(); A = GV.GTR.anatomy(GV.REF); R = json.load(open(os.path.join(PROTO, '..', 'renders', 'g_vowels.json')))['R']
G = json.load(open(os.path.join(PROTO, '..', 'renders', 'g_vowels.json')))['male']
out = json.load(open(out_f)) if os.path.exists(out_f) else {}
for k in keys:
    if k in out: continue
    x = np.array(T[k], float); F, a, seg = GV.formants(A, x, R)
    starts = [x] + [np.array(G[v]['x']) for v in ('a', 'i', 'o') if v in G]
    x2, _ = GC.fit_acoustic(k, np.array(F, float), np.array([1.0, 1.0, 0.02, 0.02]), starts)
    F2, a2, s2 = GV.formants(A, x2, R)
    out[k] = dict(x=np.round(x2, 4).tolist(), F=np.round(F2[:5]).tolist(), F_was=np.round(F[:5]).tolist(),
                  low_pharynx=round(float(np.min(a2[NE + 1:NE + 1 + NH])), 3), low_pharynx_was=round(float(np.min(a[NE + 1:NE + 1 + NH])), 3))
    print(k, 'F', np.round(F[:4]), '->', np.round(F2[:4]), 'low pharynx %.2f -> %.2f' % (out[k]['low_pharynx_was'], out[k]['low_pharynx']), flush=True)
    json.dump(out, open(out_f, 'w'), indent=1)
