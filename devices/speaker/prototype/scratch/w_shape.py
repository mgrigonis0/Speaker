import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import cfg, numpy as np, lyrics as LY, score as SC, v2, d27_bench as B
art = SC.build(LY.parse('sweet', B.notes_for('sweet')), v2.CPS); A = np.asarray(art['areas']); L = np.asarray(art['lens']); cps = v2.CPS
for t in np.arange(float(sys.argv[1]), float(sys.argv[2]), 0.01):
    f = int(t * cps); a = A[f]; n = len(a); dx = L[f] / n
    print('%.3f L %.1f | %s' % (t, L[f], ' '.join('%4.2f' % v if v < 1 else '%4.1f' % v for v in a[6::2])))
