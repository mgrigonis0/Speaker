"""D18 (2026-11-18): coronal tongue bodies from the men's locus equations (d18_locus.py, NUS sung). A coronal (th dh,
t d, n, s z, l) moved only its tip and blade, so the tongue body stayed the vowel's, and a front constriction then
lowers F2 like a lip closure: our "the" started at F2 ~1175 and rose into the vowel (/w/-like: "wa"); the men's onsets
sit near their loci (dental 1558, alveolar stop 1826, nasal 1780, fricative 1670, lateral 1360 Hz). Locus theory: the
onset mixes the vowel's posture and a fixed consonant posture with weight 1 - slope. Per group: fit once the tongue
body (centre x, y, root) whose release (0.15 cm²) has F2 = the locus (posture prior as the vowel fits), saved as
g_cons.json 'locus_body'; g_cons.target moves the body by 1 - slope toward it (SPEAKER_LOCUS=1).
    python3 d18_dental.py"""
import os, sys, json
import numpy as np
from scipy.optimize import minimize
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import g_tract as GTR, g_vowels as GV, g_cons as GC
REP = dict(dental='dh', alveolar_stop='d', alveolar_nasal='n', alveolar_fric='s', lateral='l')
if __name__ == '__main__':
    L = json.load(open(os.path.join(HERE, '..', 'research', 'runs', 'd18', 'locus_men.json')))
    A = GTR.anatomy(GV.REF); R, mu, Ci, P = GV.prior(GV.REF)
    M = json.load(open(os.path.join(HERE, '..', 'renders', 'g_vowels_more.json')))
    G = json.load(open(os.path.join(HERE, '..', 'renders', 'g_vowels.json')))['male']
    x0 = np.array(M['ax']['x'], float); C = json.load(open(GC.OUT)); out = {}
    for grp, cons in REP.items():
        loc = float(L[grp]['locus']); keep = GC.PLACE[cons]; GC.PLACE[cons] = (keep[0], GC.gap_oral(0.15))
        def f2(body):
            x = x0.copy(); x[0:3] = body; y = GC.target(cons, x); F, a, seg = GV.formants(A, y, R); return F, y
        def cost(body):
            F, y = f2(body); d = y[:7] - mu
            return ((F[1] - loc) / loc * 100) ** 2 + 0.5 * float(d @ Ci @ d) / 4.0
        best = None
        for s in (x0[0:3], np.array(G['e']['x'])[0:3], np.array(G['i']['x'])[0:3]):
            r = minimize(cost, s, method='Nelder-Mead', options=dict(maxiter=400, xatol=1e-3, fatol=1e-3))
            if best is None or r.fun < best.fun: best = r
        F, y = f2(best.x); F0, _ = f2(x0[0:3]); GC.PLACE[cons] = keep
        out[grp] = dict(body=best.x.round(4).tolist(), F_release=np.round(F).tolist(), locus=loc, weight=round(1 - L[grp]['slope'], 3))
        print('%-15s locus %4.0f | schwa body at release F2 %4.0f -> fitted body F2 %4.0f (F1 %3.0f)' % (grp, loc, F0[1], F[1], F[0]), flush=True)
    C['locus_body'] = out; C.pop('dental_body', None); json.dump(C, open(GC.OUT, 'w'), indent=1)
