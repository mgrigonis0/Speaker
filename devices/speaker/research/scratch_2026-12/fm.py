import sys, os; sys.path.insert(0, '.'); import cfg, voice, score as SC, v2, numpy as np
from gate import resonances
for w, v in (('see', 'IY'), ('said', 'EH'), ('saw', 'AA'), ('so', 'OW'), ('sue', 'UW')):
    M = voice.plan(w, [(60, 1.2)]); art = SC.body_geometry(M); A = np.asarray(art['areas']); L = np.asarray(art['lens'])
    k = int(0.7 * v2.CPS); r = resonances(v2.impulse(A[k], L[k]), v2.DT)[:6]
    print(os.environ.get('V2_BODY'), v, [(int(f), int(b)) for f, b in r])
