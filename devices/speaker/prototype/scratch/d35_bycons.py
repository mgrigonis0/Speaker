import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, parselmouth, asr_suite as A, line_probe as LP
from collections import defaultdict
D = defaultdict(list)
for ln in ('n6', 'm0', 'n5', 'n2', 'm3', 'n0'):
    T, N = A.SUITE[ln]; y, fs, art = LP.render_ours(T, N); x = np.nan_to_num(np.asarray(y, float))
    P = parselmouth.Sound(x, int(fs)).to_pitch(time_step=0.005, pitch_floor=60, pitch_ceiling=400); t = P.xs(); f = P.selected_array['frequency']
    for e in art['events']:
        s = (t > e[2] - 0.04) & (t < e[2]) & (f > 0)
        if s.sum() >= 4: D[e[1]].append(1200 * np.log2(f[s][-1] / f[s][0]))
print(os.environ.get('TAG', ''), ' '.join('%s:%+.0f' % (k, np.median(v)) for k, v in sorted(D.items(), key=lambda kv: np.median(kv[1]))))
allv = [x for v in D.values() for x in v]; print('  all median %+.0f, 10th %+.0f' % (np.median(allv), np.percentile(allv, 10)))
