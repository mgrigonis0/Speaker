"""Stage A: loud phrase, loudness loop trace: per 50 ms the level, the loop's target (Lref + plan + note cap) and
the breath pressure (from the logged firmness ta = ta_of(P) inverted on the schedule's rising part), plus the
planned per-note level offsets Ltgt.
Usage (from prototype/): python3 sa_loud_trace.py <tag>"""
import sys, json; sys.path.insert(0, '.')
import numpy as np, singer as S, gate as GT
tag = sys.argv[1]
orig = S.sing
y, log = S.sing(GT.PHRASE, P0=10.0)
ta = log['ta']; lev = log['level']; ug = log['ug']; cps = S.CPS
print(tag, 'Pn', [round(p, 2) for p in log['Pn']], 'Ltgt', [round(float(x), 2) for x in log['Ltgt']])
for i in range(int(0.3 * cps), len(ta), int(0.1 * cps)):
    print(f"{i / cps:5.2f} level {lev[i]:6.1f}  target {log['loud_target'][i]:6.1f}  loop corr {log['loud_corr'][i]:6.2f} dB  ta {ta[i]:.3f}")
