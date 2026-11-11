"""3b-1 (runs/b1): grid fit of the breath per note on the fit songs. python3 b1_fit.py -> research/runs/b1/grid.json"""
import os, sys, json, numpy as np
import cfg  # noqa: F401
import bench, yardsticks as Y
GRID = [(0, 1.0)] + [(p, s) for s in (0.0, 1.0) for p in (6.5, 7.5, 8.5, 10.0)]
FIT = [(f, i) for f, i in bench.FULL if f.split('_')[2] in bench.FIT_SONGS]
BI = (2, 3, 4)          # 2-3, 3-5, 5-8 kHz
def tag_of(p, s): return 'b1_off' if p == 0 else 'b1_p%g_s%g' % (p, s)
if __name__ == '__main__':
    out = os.path.join(bench.RUNS, 'b1', 'grid.json'); R = json.load(open(out)) if os.path.exists(out) else {}
    for p, s in GRID:
        tag = tag_of(p, s)
        if tag in R: continue
        env = dict(os.environ, SPEAKER_BREATH_P=str(p), SPEAKER_BREATH_S=str(s))
        bench.render_all(tag, FIT, env, 2)
        B = np.array([Y.diffs(bench.fn_of(f, i, tag))[2] for f, i in FIT])
        med = np.median(B, 0)
        R[tag] = dict(P=p, s=s, balance=dict(zip(['0.5-1', '1-2', '2-3', '3-5', '5-8', '8-12'], med.round(2).tolist())),
                      obj=float(np.sum(med[list(BI)] ** 2)), per_phrase=B.round(2).tolist())
        json.dump(R, open(out, 'w'), indent=1)
        print('%-12s obj %6.1f  ' % (tag, R[tag]['obj']) + '  '.join('%s %+5.1f' % kv for kv in R[tag]['balance'].items()), flush=True)
