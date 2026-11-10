"""M23 / C3b probe (2026-11-05): where the air goes during each stop hold, from per-sample flows averaged over the hold
(not the slow ulp state). Columns: mean glottal flow (PROBE ug, per chunk), mean radiated flow out of lips + nostrils
(DBG col 4, per sample), mean velum-membrane flow (DBG col 7), all cm^3/s. If radiated ~ glottal, the closure leaks out.
Usage: python3 m23_hold_flows.py [line]"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import singer as S, lyrics as LY, score as SC, scorecard as K
name = sys.argv[1] if len(sys.argv) > 1 else 'row'
text, notes = K.LINES[name]
art = SC.build(LY.parse(text, notes), S.CPS)
S.PROBE = []; S.DBG = []
y, log = S.sing(None, P0=5.7, art=art)
d = np.concatenate(S.DBG); fs = S.CH * S.CPS
ug = np.repeat([r['ug'] for r in S.PROBE], S.CH)
for k, ph, a, b, p in art['events']:
    if k not in ('stop', 'nasal') or b - a < 0.02: continue
    i0, i1 = int((a + 0.01) * fs), int(b * fs)
    print('%-3s %.3f-%.3f  glottis %6.1f  out (lips+nose) %6.1f  membrane %6.2f cm3/s' % (ph, a, b, ug[i0:i1].mean(), d[i0:i1, 4].mean(), d[i0:i1, 7].mean()))
