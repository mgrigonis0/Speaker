"""d110: the o vowels refitted to their own formants (F1-F4, weights 1 / 1 / 0.5 / 0.2, as d37_vopen) with the pharynx
(the tube above the epilarynx, below the lips) kept at or above FLOOR cm^2. d37_vopen's floor counted the epilarynx
itself (0.30 cm^2), so any floor above 0.30 left the pharynx free and it stayed at 0.36-0.46 in "row".
    V2_BODY=male python3 -I d110_ofit.py FLOOR KEYS OUT.json"""
import os, sys, json
import numpy as np
PROTO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'prototype'); sys.path.insert(0, PROTO); os.chdir(PROTO)
import g_vowels as GV, g_cons as GC, score as S
floor = float(sys.argv[1]); keys = sys.argv[2].split(','); out_f = sys.argv[3]
F34 = [float(v) for v in sys.argv[4].split(',')] if len(sys.argv) > 4 and sys.argv[4] != '-' else None   # optional F3,F4 targets (the singer's ring)
F12T = {kv.split(':')[0]: [float(v) for v in kv.split(':')[1].split('/')] for kv in sys.argv[5].split(',')} if len(sys.argv) > 5 else {}   # key:F1/F2 targets
NE = int(round(GV.GTR.EPI[0] / GV.GTR.STEP))
def phys(a, seg, x):
    nl = max(1, int(round((GV.MALE_LIP + x[8]) / GV.GTR.STEP)))
    m_all = float(np.min(a[:-nl])); m_ph = float(np.min(a[NE + 1:-nl]))
    return 100.0 * max(0.0, (GV.V_MIN_A - m_all) / GV.V_MIN_A) ** 2 + 100.0 * max(0.0, (floor - m_ph) / floor) ** 2
GV.phys_penalty = phys
T = S.targets(); A = GV.GTR.anatomy(GV.REF); R = json.load(open(os.path.join(PROTO, '..', 'renders', 'g_vowels.json')))['R']
G = json.load(open(os.path.join(PROTO, '..', 'renders', 'g_vowels.json')))['male']
out = {}
for k in keys:
    x = np.array(T[k], float); F, a, seg = GV.formants(A, x, R)
    tgt = np.array(F, float); w = np.array([1.0, 1.0, 0.5, 0.2])
    if F34: tgt[2], tgt[3] = F34; w = np.array([1.0, 1.0, 1.0, 0.6])
    if k in F12T: tgt[0], tgt[1] = F12T[k]
    x2, _ = GC.fit_acoustic(k, tgt, w, [x] + [np.array(G[v]['x']) for v in ('o', 'a')])
    F2, a2, seg2 = GV.formants(A, x2, R); nl2 = max(1, int(round((GV.MALE_LIP + x2[8]) / GV.GTR.STEP)))
    out[k] = dict(x=np.round(x2, 4).tolist(), F=np.round(F2).tolist(), F_was=np.round(F).tolist(), pharynx_min=round(float(np.min(a2[NE + 1:-nl2])), 3),
                  pharynx_min_was=round(float(np.min(a[NE + 1:-max(1, int(round((GV.MALE_LIP + x[8]) / GV.GTR.STEP)))])), 3))
    print(k, 'F', np.round(F[:4]), '->', np.round(F2[:4]), 'pharynx min', out[k]['pharynx_min_was'], '->', out[k]['pharynx_min'], flush=True)
json.dump(out, open(out_f, 'w'), indent=1)
