"""d91 quick: her d release bands in os.environ.get('D91_TEXT', 'a dough a dream a down a day') (one render), same features as d91_burst (the
women's detector). Prints the median over the four d of: level re vowel and bands 0.5-1.5 / -2.5 / -3.5 / -5 / -7 / -10 kHz."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import d91_burst as DB      # (its module body only runs under __main__? no: guarded below)
sys.path.insert(0, DB.B.PROTO); os.chdir(DB.B.PROTO)
import line_probe as LP
sh = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
y, fs, art = LP.render_ours(os.environ.get('D91_TEXT', 'a dough a dream a down a day'), [(m + sh, d) for m, d in [(62, .35), (64, .45), (62, .35), (65, .45), (62, .35), (64, .45), (62, .35), (60, .8)]])
y = np.nan_to_num(np.asarray(y, float)); F = []
for e in art['events']:
    if e[1] == os.environ.get('D91_PH', 'd'): F.append(DB.feat(y, fs, DB.onset(y, fs, e[3] - 0.05, e[3] + 0.06)))
F = np.median(np.array(F), 0); print('level %+.1f bands' % F[1], np.round(F[2:]).astype(int).tolist(), 'centroid %.0f' % F[0])
