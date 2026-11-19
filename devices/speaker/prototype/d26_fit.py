"""D26: w and r tract targets fitted to the library's men (d26_glide: w F1 325-342 / F2 639 spoken, 956 sung / F3 2207-2321;
r F1 383-441 / F2 1064-1250 / F3 1469-1506; mid of spoken and sung). Before: w = the English uu's tongue + small lips
(uu is fronted in English: F2 1335, so w F2 1297); r fitted to F2 / F3 only (F1 517). Writes g_cons.json w_lib, r_lib."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import g_cons as GC, score as SC
T = SC.targets(); G = json.load(open(os.path.join(HERE, '..', 'renders', 'g_vowels.json')))['male']
C = json.load(open(GC.OUT))
for name, F, starts in (('w_lib', [333, 800, 2264, 3000], [T['uu'], np.array(G['u']['x']), np.array(G['o']['x'])]),
                        ('r_lib', [412, 1157, 1488, 3000], [T['r'], np.array(G['o']['x']), np.array(G['u']['x'])])):
    x, Fo = GC.fit_acoustic(name, np.array(F, float), np.array([1.0, 1.0, 1.0, 0.0]), starts)
    C[name] = dict(x=np.round(x, 3).tolist(), F=np.round(Fo).tolist(), target=F)
    print(name, 'target', F[:3], 'got', np.round(Fo[:3]), 'x', np.round(x, 2), flush=True)
json.dump(C, open(GC.OUT, 'w'), indent=1)
