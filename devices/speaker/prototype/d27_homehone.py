import sys; sys.path.insert(0,'.')
import numpy as np, parselmouth, line_probe as LP, score as SC, lyrics as LY, v2
for w in ('home', 'hone'):
    y, fs, art = LP.render_ours(w, [(50, 0.9)]); x = np.asarray(y, float); sr = int(fs)
    e = [q for q in art['events'] if q[1] in ('m', 'n')][0]; a = e[2]
    F = parselmouth.Sound(x, sr).to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
    tr = [(round((t - a) * 1000), round(F.get_value_at_time(2, t) or 0), round(F.get_value_at_time(3, t) or 0)) for t in np.arange(a - 0.12, a + 0.04, 0.02)]
    A = np.asarray(art['aopen']); f = int((a + 0.05) * v2.CPS)
    print(w, 'F2/F3 into the nasal (ms re its start):', tr, '| areas at +50 ms, last 8 cells:', np.round(A[f, -8:], 2))
