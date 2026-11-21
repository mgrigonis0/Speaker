import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, parselmouth, line_probe as LP
for w in ('a sa', 'a ta', 'a ha', 'a pa', 'a da'):
    y, fs, art = LP.render_ours(w, [(50, 0.5), (50, 0.6)]); x = np.nan_to_num(np.asarray(y, float))
    P = parselmouth.Sound(x, int(fs)).to_pitch(time_step=0.005, pitch_floor=60, pitch_ceiling=400); t = P.xs(); f = P.selected_array['frequency']
    e = art['events'][-1]
    tr = ' '.join('%+.0f' % (1200 * np.log2(P.get_value_at_time(u) / 146.8)) if P.get_value_at_time(u) else '--' for u in np.arange(e[2] - 0.1, e[2] + 0.01, 0.01))
    tr2 = ' '.join('%+.0f' % (1200 * np.log2(P.get_value_at_time(u) / 146.8)) if P.get_value_at_time(u) else '--' for u in np.arange(e[3], e[3] + 0.1, 0.01))
    print('%-5s %s  before: %s | after: %s' % (w, os.environ.get('V2_CTV', '0'), tr, tr2), flush=True)
