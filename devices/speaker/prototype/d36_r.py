"""d36: r's F3 dip (its main cue) in clusters and alone: the lowest F3 (Burg LPC) within +-80 ms of the r event, ours;
the library men's sung r median F3 2132 Hz (d36_wl), clusters from the bench (dream / stream: men 1785 / 1778).
python3 d36_r.py   (env = body)"""
import os, sys
import numpy as np, parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import line_probe as LP
WORDS = os.environ.get('RWORDS', 'row,rain,red,dream,stream,grain,grace,bright,free,brown,tree,cry,pray').split(',')
res = []
for w in WORDS:
    y, fs, art = LP.render_ours(w, [(52, 0.7)])
    ev = [(a, b) for k_, ph, a, b, p in art['events'] if ph == 'r']
    if not ev: print(w, 'no r'); continue
    a, b = ev[0]; x = np.nan_to_num(np.asarray(y, float))
    F = parselmouth.Sound(x, int(fs)).to_formant_burg(time_step=0.003, max_number_of_formants=5, maximum_formant=5000)
    ts = np.arange(a - 0.08, b + 0.08, 0.003)
    f3 = np.array([F.get_value_at_time(3, t) for t in ts]); f3 = f3[np.isfinite(f3)]
    m = float(np.percentile(f3, 5)) if len(f3) else np.nan
    res.append(m); print('%-7s r F3 min %4.0f Hz' % (w, m))
print('median %.0f (alone %s | clusters %.0f)' % (np.nanmedian(res), [int(v) for v in res[:3]], np.nanmedian(res[3:])))
