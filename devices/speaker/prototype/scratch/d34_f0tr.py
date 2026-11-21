import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, line_probe as LP, asr_suite as A, parselmouth
name, p, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
T, N = A.SUITE[name]; med = float(np.median([m for m, d in N])); NN = [(m + (p - med), d) for m, d in N]
y, fs, art = LP.render_ours(T, NN); x = np.nan_to_num(np.asarray(y, float))
P = parselmouth.Sound(x, int(fs)).to_pitch(time_step=0.01, pitch_floor=150, pitch_ceiling=1200)
print(' '.join('%.2f:%.0f' % (t, P.get_value_at_time(t) or 0) for t in np.arange(a, b, 0.02)))
print([(o[0], o[1], o[2], o[4]) for o in art.get('opening', [])][:8])
