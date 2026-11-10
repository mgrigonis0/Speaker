"""Stage A: loud phrase pitch / pressure / CT command traces (every 50 ms) to see the shape of the wandering.
Usage (from prototype/): python3 sa_trace.py <tag>"""
import sys, json; sys.path.insert(0, '.')
import numpy as np, singer as S, gate as GT
tag = sys.argv[1]
y, log = S.sing(GT.PHRASE, P0=10.0)
h, t, c, cmd, lev = log['heard'], log['target'], log['corr'], log['cmd'], log['level']
cps = S.CPS; idx = np.arange(int(0.3 * cps), len(h), int(0.05 * cps))
rows = [(round(i / cps, 2), round(float(1200 * np.log2(h[i] / t[i])), 1) if np.isfinite(h[i]) else None, round(float(cmd[i]), 4), round(float(c[i]), 4), round(float(lev[i]), 1) if np.isfinite(lev[i]) else None) for i in idx]
json.dump(rows, open(f'../renders/sa_trace_{tag}.json', 'w'))
print(tag, 'done')
