import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, parselmouth, asr_suite as A, line_probe as LP
ln = sys.argv[1]; a, b = float(sys.argv[2]), float(sys.argv[3])
T, N = A.SUITE[ln]; y, fs, art = LP.render_ours(T, N); x = np.nan_to_num(np.asarray(y, float))
P = parselmouth.Sound(x, int(fs)).to_pitch(time_step=0.01, pitch_floor=70, pitch_ceiling=400)
ed = np.r_[0, np.cumsum([d for m, d in art['notes']])]; notes = [m for m, d in art['notes']]
out = []
for t in np.arange(a, b, 0.02):
    i = min(np.searchsorted(ed, t) - 1, len(notes) - 1); f = P.get_value_at_time(t); tg = 440 * 2 ** ((notes[i] - 69) / 12)
    out.append('%+.0f' % (1200 * np.log2(f / tg)) if f and f == f else '--')
print('%-10s %s' % (os.environ.get('TAG', ''), ' '.join(out)))
