import sys; sys.path.insert(0,'.')
import numpy as np, parselmouth, line_probe as LP, d27_bench as DB
for w in sys.argv[1:]:
    y, fs, art = LP.render_ours(w, DB.notes_for(w)); x = np.asarray(y, float); sr = int(fs)
    ph, seq = DB.our_phones(w, art); fe = DB.feats(x, sr, ph)
    print(w, {seq[i]: np.round(v, 1).tolist() for i, v in fe.items()})
