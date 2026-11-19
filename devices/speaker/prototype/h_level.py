import sys; sys.path.insert(0,'.')
import numpy as np, line_probe as LP, d27_bench as DB, d27_fric as DF
for text in ('a home', 'a heart'):
    y, fs, art = LP.render_ours(text, [(50, 0.6), (50, 0.9)]); x = np.asarray(y, float); sr = int(fs)
    e = [q for q in art['events'] if q[1] == 'hh'][0]
    print(text, 'hh', np.round(DF.meas(x, sr, e[2], e[3], e[3] + 0.1, e[3] + 0.3), 1))
