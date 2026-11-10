"""M22 / R12 diagnostic (2026-11-05): where the air goes during a closure. Renders the row line with singer.PROBE (network
state at every chunk end) and prints, for chunks inside the /b/ and first /d/ holds: mean glottal flow, the low-passed
flow (ulp) at the glottis, at the closure and at the lip exit, and the pressure behind / in front of the closure.
Usage: [SPEAKER_LIPEXIT=1] python3 m22_closure_flow.py"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import singer as S, lyrics as LY, score as SC, judge
art = SC.build(LY.parse(judge.ROW_TEXT, judge.ROW_NOTES), S.CPS)
S.PROBE = []
y, log = S.sing(None, P0=5.7, art=art)
holds = [(ph, a, b) for k, ph, a, b, p in art['events'] if ph in ('b', 'd')][:2]
for ph, a, b in holds:
    print('== %s hold %.3f-%.3f' % (ph, a, b))
    for r in S.PROBE:
        t = (r['i'] + 1) / S.CPS
        if not (a - 0.02 <= t <= b + 0.01): continue
        tr = r['tract']; A = r['A'][tr]; P = r['P'][tr] / 980.665
        j = int(np.argmin(A))
        bt, bl = r['bt'], r['bl']
        lip = [k for k in range(len(bt)) if bt[k] == 1 and bl[k] == tr[-1]]
        cb = [k for k in range(len(bt)) if bt[k] == 0 and bl[k] == tr[j]]
        print('t %.3f  ug %6.1f  ulp glottis %6.1f  closure(cell %d, A %.4f) %6.1f  lips %6.1f cm3/s | P behind %.2f  front %.2f cmH2O'
              % (t, r['ug'], r['ulp'][r['gb']], j, A[j], r['ulp'][cb[0]] if cb else np.nan, r['ulp'][lip[0]] if lip else np.nan,
                 P[max(j - 3, 0)], P[min(j + 1, len(P) - 1)]))
