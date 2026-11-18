"""D24: the plan's tract through a stop's release in a line: per frame from the closure to 60 ms after, the narrowest cell,
its area, and every other cell under 0.5 cm^2 (where a second, front channel could take the jet). python3 d24_kpath.py LINE PH"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lyrics as LY, score as SC, v2, lines as LN
text, notes = LN.LINES[sys.argv[1]]; ph = sys.argv[2]
art = SC.build(LY.parse(text, notes), v2.CPS); A = np.asarray(art['aopen'], float); cps = v2.CPS
for i, (t_, p) in enumerate(art["releases"]):
    fr = int(t_ * cps)
    if p != ph: continue
    print('release %d at frame %d (%.3f s); cells %d' % (i, fr, fr / cps, A.shape[1]))
    for f in range(int(fr - 0.02 * cps), int(fr + 0.06 * cps), max(1, int(0.004 * cps))):
        a = A[f, 4:]; k = int(np.argmin(a)) + 4
        low = [(c, round(float(A[f, c]), 2)) for c in range(4, A.shape[1]) if A[f, c] < 0.5 and abs(c - k) > 2]
        print('  %+5.0f ms  min cell %2d  %.3f   lip %.2f | other <0.5: %s' % ((f - fr) / cps * 1000, k, a.min(), A[f, -1], low[:8]))
