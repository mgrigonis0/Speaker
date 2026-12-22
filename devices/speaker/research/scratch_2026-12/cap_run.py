import sys, os, json, numpy as np, pickle
sys.path.insert(0, os.getcwd())
import cfg, v2, voice
cap = []
orig = v2.run
names = orig.py_func.__code__.co_varnames[:orig.py_func.__code__.co_argcount]
def wrap(*a, **k):
    d = dict(zip(names, a)); d.update(k)
    cap.append(d)
    r = orig(*a, **k)
    d['_out'] = r
    return r
v2.run = wrap
job = json.load(open(sys.argv[1]))
voice.sing(job['text'], [tuple(n) for n in job['notes']])
pickle.dump(cap, open(sys.argv[2], 'wb'))
d = cap[0]
print("calls", len(cap))
for k in ('gate','glim','src','gfall','disp','kin','slit','branch','asplp','wrad','radkin','labfc','jfrom','jtol','gjet','wallg','walld','glo','npk','kleak','jlab','bll','rrk','trace'):
    print(k, d.get(k), end='; ')
print()
fp = d['fp']
refused = {15:'titze',19:'diag',20:'DIPLO',23:'GJTF',24:'PGAPQ',25:'ZIP',26:'GWALL',27:'GPQS',46:'RELJET',48:'OPOLE',49:'TEETHI',50:'JET2',51:'GJENV',52:'GJGATE',53:'GPOLE3',54:'LABPOLE2',55:'GJSUB',56:'RELTAU',57:'RELFOLLOW',28:'geo',40:'FL',41:'jit',45:'onset',47:'geoonset'}
print({v:fp[k] for k,v in refused.items()})
print('rel active samples', int((np.asarray(d['rel_idx'])>=0).sum()), 'vexp any', bool(np.any(d['vexp'])), 'tst', d['tst'] is None, 'jlabs', None if d['jlabs'] is None else (float(np.min(d['jlabs'])), float(np.max(d['jlabs']))), 'pgs>0', bool(np.any(np.asarray(d['pgs'])>0)) if d['pgs'] is not None else None, 'pcx', None if d.get('pcx') is None else int((np.asarray(d['pcx'])>0).sum()))
print('ncell', d['ncell'], 'nc', len(d['cA']), 'ne', len(d['E']), 'N', d['N'], 'Af cols', d['Af'].shape)
