"""M24 / R15 probe (2026-11-05): where a render leaves the physical range. Renders a scorecard line with singer.DBG and
singer.PROBE, finds the first sample whose radiated pressure exceeds 30 x the line's median |out| (or is not finite),
and prints the per-sample record around it (out, jet source sum, radiated flow, membrane flow) and the chunk-end
network state (smallest areas, largest |P| and |U| and where). Usage: [env] python3 m24_blowup.py LINE"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import singer as S, lyrics as LY, score as SC, scorecard as K
name = sys.argv[1] if len(sys.argv) > 1 else 'moon'
text, notes = K.LINES[name]
art = SC.build(LY.parse(text, notes), S.CPS)
S.PROBE = []; S.DBG = []
y, log = S.sing(None, P0=5.7, art=art)
d = np.concatenate(S.DBG); fs = S.CH * S.CPS
o = d[:, 0]; med = np.median(np.abs(o[np.isfinite(o)])) + 1e-30
bad = np.nonzero(~np.isfinite(o) | (np.abs(o) > 30 * med))[0]
print('samples %d, median |out| %.3g, first bad %s' % (len(o), med, bad[:1]))
if len(bad):
    i = bad[0]; t = i / fs; print('t = %.5f s' % t)
    for k, ph, a, b, p in art['events']:
        if a - 0.05 <= t <= b + 0.05: print('  event', k, ph, round(a, 3), round(b, 3))
    for j in range(max(0, i - 40), min(len(o), i + 10), 5):
        print('  %.5f out %10.3g jet %10.3g rad U %10.3g mem %8.3g' % (j / fs, d[j, 0], d[j, 1], d[j, 4], d[j, 7]))
    c = i // S.CH
    for r in S.PROBE[max(0, c - 1):c + 1]:
        tr = r['tract']; A = r['A'][tr]; P = r['P']; U = r['U']
        js = np.argsort(A)[:4]
        print('  chunk %d: smallest areas %s at cells %s; max|P| %.3g cmH2O at sec %d; max|U| %.3g at boundary %d (type %d, %d->%d)'
              % (r['i'], np.round(A[js], 5), js, np.abs(P).max() / 980.665, int(np.abs(P).argmax()), np.abs(U).max(),
                 int(np.abs(U).argmax()), r['bt'][int(np.abs(U).argmax())], r['bl'][int(np.abs(U).argmax())], r['br'][int(np.abs(U).argmax())]))
