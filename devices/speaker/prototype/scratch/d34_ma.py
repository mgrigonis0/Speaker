import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, parselmouth, line_probe as LP
W = os.environ.get('WORD', 'ma')
for p in [int(v) for v in sys.argv[1].split(',')]:
    y, fs, art = LP.render_ours(W, [(p, 1.2)]); x = np.nan_to_num(np.asarray(y, float))
    S = parselmouth.Sound(x, int(fs)); t = 440 * 2 ** ((p - 69) / 12)
    f = S.to_pitch(time_step=0.05, pitch_floor=max(30, t / 2), pitch_ceiling=min(2000, t * 2.5)).selected_array['frequency']
    v = f[8:30]; v = v[v > 0]; seg = parselmouth.Sound(x[int(0.5 * fs):int(1.1 * fs)], int(fs))
    hnr = parselmouth.praat.call(seg.to_harmonicity_cc(minimum_pitch=max(60, t / 2)), 'Get mean', 0, 0)
    print('%s %s %d target %4.0f out %4.0f cents %5.0f hnr %.1f' % (os.environ.get('V2_BODY', 'male'), W, p, t, np.median(v) if len(v) else 0, 1200 * np.log2(np.median(v) / t) if len(v) else 0, hnr), flush=True)
