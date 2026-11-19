import sys, os, glob; sys.path.insert(0,'.')
import numpy as np, trimesh, g_dvtd as GD
def loop_area(L):
    c = L.mean(0); u, s, vt = np.linalg.svd(L - c); P = (L - c) @ vt[:2].T
    ang = np.arctan2(P[:, 1], P[:, 0]); P = P[np.argsort(ang)]
    x, y = P[:, 0], P[:, 1]; return 0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))
for sub in ('s1', 's2'):
    for d in sorted(glob.glob('/home/claude/data/dvtd/subject-%s/%s-*' % (sub[1], sub))):
        n = os.path.basename(d)
        if not any(k in n for k in ('tense', 'lax', 'schwa')): continue
        m = trimesh.load(os.path.join(d, n + '-inner-surface.stl'))
        try: r = GD.ends(m)
        except Exception: print(n, "no loops"); continue
        lip = r[2]
        try: print(n, 'lip opening %.2f cm2' % (loop_area(np.asarray(lip)) / 100.0))
        except Exception as e: print(n, 'err', e, type(r))
