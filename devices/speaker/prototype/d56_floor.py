"""d56: the judge's per-line jitter floor. A change of 0.1% (sib hold 1.001) should change nothing audible; its per-line
differences re the rules show how much of the guard's 'worst lines' is chaos (timing shifts move the noise) not a real loss.
    python3 d56_floor.py   -> research/runs/d56/floor.json"""
import os, sys, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d56_cbrain as CB, d54_lines as DL
J = json.load(open(CB.FN)); lines = json.load(open(DL.FN))[CB.A:CB.B]
m, lp = CB.run({'hold': {'sib': 1.001}, 'tin': {}}, lines, os.path.join(CB.OUT, 'floor_try.json'))
d = np.asarray(lp) - np.asarray(J['base_lp'])
R = dict(mean=m, base=J['base'], score=CB.guarded(lp, J['base_lp']), sd=float(d.std()), worst4=float(np.sort(d)[:4].mean()), lp=lp)
json.dump(R, open(os.path.join(CB.OUT, 'floor.json'), 'w'), indent=1)
print('mean %.4f (rules %.4f)  guarded %.4f  per-line sd %.3f  worst-4 mean %.3f' % (m, J['base'], R['score'], R['sd'], R['worst4']), flush=True)
