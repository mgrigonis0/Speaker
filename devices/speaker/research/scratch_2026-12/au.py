import sys, os; sys.path.insert(0, '.'); import cfg, voice, score as SC, v2, numpy as np
from gate import resonances
w = sys.argv[1]
M = voice.plan(w, [(55, 1.2)]); art = SC.body_geometry(M); A = np.asarray(art['areas']); L = np.asarray(art['lens']); k = int(0.7 * v2.CPS)
a = A[k]; print(w, 'len %.2f, min %.3f at %d of %d' % (L[k], a.min(), a.argmin(), len(a))); print(np.round(a, 2).tolist())
print([(int(f), int(b)) for f, b in resonances(v2.impulse(a, L[k]), v2.DT)[:5]])
os.environ['V2_NOSE'] = 'none'
