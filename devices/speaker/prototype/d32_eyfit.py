"""d32: ey's glide refitted to the sung men (d32 diph_men.json: 526 / 1837 / 2502 at 30 % -> 457 / 2048 / 2568 at 85 %;
ours glided 382 / 1803 -> 307 / 1884 static, rendered 430 / 1811 -> 383 / 1875, a third of the men's F2 rise).
F1 targets divided by the engine's measured F1 offset on the current ey (rendered / static: 1.126 start, 1.25 end; F2
~1.00). d27's cost and the low2 lip areas. -> renders/g_ey_d32.json (ey0n, ey1n)"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d31_owfit as O
M = json.load(open(os.path.join(HERE, '..', 'research', 'runs', 'd32', 'diph_men.json')))['ey_sung']
L2 = O.L2; F4 = 3300.0
tg = {'ey0n': np.array([M['F30'][0] / 1.126, M['F30'][1], M['F30'][2], F4]), 'ey1n': np.array([M['F85'][0] / 1.25, M['F85'][1], M['F85'][2], F4])}
st = {'ey0n': L2['ey'], 'ey1n': L2['ey1']}; res = {}
for k, t in tg.items():
    x, F, la = O.fitlip(t, float(st[k].get('lipA', 1.0)), [np.array(st[k]['x']), np.r_[O.mu, 0.6, 0.0]])
    res[k] = dict(x=x.round(3).tolist(), F=np.round(F).tolist(), target=np.round(t).tolist(), lipA=round(la, 2))
    print(k, 'target', np.round(t[:3]).astype(int), '-> F', np.round(F[:3]).astype(int), 'lip %.2f' % la, flush=True)
json.dump(res, open(os.path.join(HERE, '..', 'renders', 'g_ey_d32.json'), 'w'), indent=1)
