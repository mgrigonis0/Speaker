"""P3 (plan-2026-11-11 step 2): the pitch the folds make for a command, on held vowels.

    V2_BODY=male|female python3 pitch_map.py [tag]    -> research/runs/p3/map_<body>.json and a table

v2's command is a tension factor Q = f0 target / F0_Q1 (masses / Q, stiffnesses x Q). Held vowel (aa, ii, uu: the
singers' extremes of F1 / F2), 0.7 s, lung pressure 5.7 and 10 cmH2O, Q from 0.6 to 3.2; F0 measured over 0.35-0.65 s.
"""
import os, sys, json, numpy as np
import v2, score as SC

QS = (0.6, 0.8, 1.0, 1.3, 1.6, 2.0, 2.5, 3.2)
def held(v, q, P0, n=47, dur=0.7):
    T = SC.targets(); A, L = SC.frame_areas(T[v], n)
    nf = int(dur * v2.CPS); N = int(nf / v2.CPS * v2.FS)
    y, ug, ag = v2.synth(np.repeat(A[None], nf, 0), np.full(nf, L), np.zeros(nf), np.ones(nf), np.full(nf, q * v2.F0_Q1), v2.lung(N, P0))
    seg = y[int(0.35 * 44100):int(0.65 * 44100)]
    return v2.f0_of(seg, 44100, lo=60, hi=1200), float(np.sqrt(np.mean(seg ** 2)))

if __name__ == '__main__':
    body = v2.BODY; out = dict(body=body, F0_Q1=v2.F0_Q1, rows=[])
    for P0 in (5.7, 10.0):
        for v in ('aa', 'ii', 'uu'):
            for q in QS:
                f, r = held(v, q, P0); c = 1200 * np.log2(f / (q * v2.F0_Q1)) if f > 0 else float('nan')
                out['rows'].append(dict(P0=P0, vowel=v, Q=q, target=q * v2.F0_Q1, f0=f, cents=c, rms=r))
                print('%s P0 %4.1f %-2s Q %.1f target %5.0f Hz -> %5.0f Hz  %+6.0f cents' % (body, P0, v, q, q * v2.F0_Q1, f, c), flush=True)
    json.dump(out, open(os.path.join(os.path.dirname(__file__), '..', 'research', 'runs', 'p3', 'map_%s.json' % body), 'w'), indent=1)
