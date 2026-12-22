import sys, os; sys.path.insert(0, '.'); import cfg, voice, score as SC, v2, numpy as np
from gate import resonances
M = voice.plan('see', [(60, 1.2)]); art = SC.body_geometry(M); A = np.asarray(art['areas']); L = np.asarray(art['lens']); k = int(0.7 * v2.CPS)
a = A[k]; print(os.environ.get('V2_BODY'), 'len %.2f cm, cells %d, min area %.3f at cell %d, lips %.2f' % (L[k], len(a), a.min(), a.argmin(), a[-1]))
print(np.round(a, 2).tolist())
for k_, v_ in (('V2_BL', '0'), ('V2_WRAD', '0')):
    os.environ[k_] = v_
import importlib
