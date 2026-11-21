import os, sys, subprocess, json, itertools
import numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
code = r'''
import os,sys;sys.path.insert(0,%r)
import numpy as np, score as SC, sv_fit, json
T=SC.targets(); o={}
for v in ('ii','ih','eh','ae','aa','ah','aw','uh','uu'):
    A,L=SC.frame_areas(T[v],47); o[v]=list(map(float,sv_fit.formants4(A,L)[:3]))
print(json.dumps(o))
''' % HERE
def F(env):
    r = subprocess.run([sys.executable, '-c', code], env=dict(os.environ, **env), capture_output=True, text=True)
    return json.loads(r.stdout.strip().splitlines()[-1])
m = F({'V2_VOICE': '0'})
tgt = np.array([1.111, 1.139, 1.149])
best = []
for x, y in itertools.product([0.88, 0.89, 0.9], [0.84, 0.86, 0.88]):
    f = F({'V2_VOICE': '1', 'V2_FEM_X': str(x), 'V2_FEM_Y': str(y)})
    r = np.median([[f[v][i] / m[v][i] for i in range(3)] for v in m], 0)
    err = np.sqrt(np.mean((np.log(r / tgt)) ** 2)) * 100
    best.append((err, x, y, r)); print('x %.3f y %.3f ratios %s err %.1f %%' % (x, y, np.round(r, 3), err), flush=True)
print('BEST', sorted(best, key=lambda b: b[0])[:3])
