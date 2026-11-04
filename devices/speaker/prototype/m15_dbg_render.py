"""M15 (2026-11-04) - per-sample diagnostic render (singer.DBG): renders a line and saves, for every 176.4 kHz sample, the
columns recorded by phys_glottis.simulate_bcm_chunk(dbg=...):
  0 radiated output, 1 jet source sum (dyn/cm^2), 2 max |U| over contact boundaries, 3 contact element on,
  4 sum of radiating flows, 5 index of the boundary with the largest > 8 kHz swing, 6 that swing (cm^3/s),
  7 velum membrane flow (cm^3/s), 8 / 9 first / second radiating outlet flow (nostril, lips in build order),
  10 smallest true opening G over constrained cells (cm^2), 11 flow just downstream of that cell.
Environment switches apply as for any render (e.g. SPEAKER_CONTACT=1 SPEAKER_JETFC=500).
Usage (from prototype/): python3 m15_dbg_render.py TAG [--short]  ->  $PROBE_CACHE/dbg_TAG.pkl (default /tmp)
  --short renders "your boat gent-ly" (~3.5 min) instead of the row line (~6 min)."""
import os, sys, pickle
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import singer as S, lyrics as LY, score as SC, judge

if __name__ == '__main__':
    tag = sys.argv[1]
    if '--short' in sys.argv:
        art = SC.build(LY.parse('your boat gent-ly', [(50, 0.6), (52, 0.9), (52, 0.5), (50, 0.7)]), S.CPS)
    else:
        art = SC.build(LY.parse(judge.ROW_TEXT, judge.ROW_NOTES), S.CPS)
    S.DBG = []
    y, log = S.sing(None, P0=5.7, art=art)
    d = np.concatenate(S.DBG); S.DBG = None
    fn = os.path.join(os.environ.get('PROBE_CACHE', '/tmp'), 'dbg_%s.pkl' % tag)
    pickle.dump(dict(dbg=d, y=y, events=art['events'], cps=S.CPS, aopen=art['aopen'], areas=art['areas'],
                     bl=S.arr['bl'].copy(), br=S.arr['br'].copy(), bt=S.arr['bt'].copy(),
                     keys={k: (list(v) if hasattr(v, '__len__') else v) for k, v in S.keys.items()}), open(fn, 'wb'))
    print('saved', fn)
