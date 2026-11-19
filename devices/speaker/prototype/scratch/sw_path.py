"""d28: the plan's tract through "sweet" (s -> w -> iy) in the sells line: per 5 ms the area function (cells from the
glottis to the lips, cm^2), and the events. python3 scratch/sw_path.py [LINE] [WORDIDX]"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE)
import cfg, lyrics as LY, score as SC, v2, lines as LN
text, notes = LN.LINES[sys.argv[1] if len(sys.argv) > 1 else 'sells']
art = SC.build(LY.parse(text, notes), v2.CPS); A = np.asarray(art['aopen'], float); cps = v2.CPS
ev = art['events']
print('cells', A.shape[1], 'lens', None)
for e in ev: print(e)
t0, t1 = float(sys.argv[2]) if len(sys.argv) > 2 else 0.98, float(sys.argv[3]) if len(sys.argv) > 3 else 1.22
L = np.asarray(art['lens'], float)
for f in range(int(t0 * cps), int(t1 * cps), max(1, int(0.005 * cps))):
    a = A[f]; n = len(a); x = np.cumsum(np.full(n, L[f] / n))
    k = int(np.argmin(a[4:])) + 4
    row = ' '.join('%4.1f' % min(v, 9.9) if v >= 0.1 else '%4.2f' % v for v in a[8::2])
    print('%.3f min@%4.1fcm %.3f lip %.2f | %s' % (f / cps, L[f] - x[k], a[k], a[-1], row))
