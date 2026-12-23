"""wd1: which layer of the comparison agrees with the user's ear. Every WavLM layer: distance to the real singers of each 'one approved change undone' render minus today's
(plus = undoing a change the user liked moves us away, as it should). python3 near_layers.py SEX near_ear_X.jsonl"""
import sys, json, glob, numpy as np, near as NR
from transformers import WavLMModel
sex, log = sys.argv[1:3]; NR.LAY = list(range(1, 25)); D = NR.D
import os
c = D + 'near24_%s.npz' % sex
if not os.path.exists(c):
    O = {}
    for j in sorted(glob.glob(D + 'd105/vs_%s*_straight.json' % sex)): d = json.load(open(j)); p = d['phrases'][0]; O[d['take']['singer']] = NR.feat(d['take']['f'], (p['t0'], p['t0'] + (p['t1'] - p['t0']) * .62)).astype(np.float16)
    np.savez(c, **O)
z = np.load(c); X = {k: z[k].astype(np.float32) for k in z.files}; ref = np.concatenate(list(X.values()), 1)
R = [json.loads(l) for l in open(log)]; out = {}
for r in R: A = NR.feat(r['f']); L = NR.lab(NR.align(r['f']), A.shape[1]); out[r['c']] = NR.knn(A, ref)[:, L != ''].mean(1)
loo = np.array([NR.knn(X[k], np.concatenate([X[q] for q in X if q != k], 1)).mean(1) for k in list(X)[:5]]); sd = loo.std(0); m = loo.mean(0); np.save(D + 'layers_%s.npy' % sex, dict(out=out, sd=sd, m=m), allow_pickle=True)
print('layer         ' + ' '.join('%5d' % i for i in NR.LAY)); print('ours/real     ' + ' '.join('%5.2f' % v for v in out['BASE'] / m)); K = [k for k in out if k != 'BASE']
for k in K: print('%-14s' % k[:14] + ' '.join('%+5.1f' % v for v in 100 * (out[k] / out['BASE'] - 1)))
