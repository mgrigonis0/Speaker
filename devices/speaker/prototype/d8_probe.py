"""D8 (2026-11-18): m / n in a-C-a, i-C-i, u-C-u (the atlas plans, the men's median hold) with the nose in force
(V2_NOSE): atlas distance per context, murmur re the following vowel (aa context vs the men's), the murmur's own shape.
    [V2_NOSE=dang] python3 d8_probe.py TAG"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import atlas as AT, human_bench as HB, nasal_probe as NP, nose_tf as NT
tag = sys.argv[1]; refs = AT.load_refs(); out = {}
for c in ('m', 'n'):
    r = refs[c]; ds = []; mv = {}; shp = []
    for v in AT.CTX:
        seg = AT.vcv(v, c, r['dur']); path, s = AT.render_seg(seg, '%s_%s_%s_d8%s' % (v, c, v, tag))
        ds.append(AT.dist(AT.score_file(path, s, 1), r))
        mv[v] = NP.toks(path, s)[0][1]
        sr, x = HB.read_wav(path); a, b = s[1][0], s[1][1]
        from scipy.signal import welch
        y = x[int((a + 0.2 * (b - a)) * sr):int((b - 0.2 * (b - a)) * sr)]; f, P = welch(y, sr, nperseg=min(512, len(y)))
        bl = np.array([10 * np.log10(P[(f >= lo) & (f < hi)].mean()) for lo, hi in NP.B]); shp.append(bl - bl[0])
    sh = np.median(shp, 0)
    out[c] = dict(dist=[round(d, 2) for d in ds], p90=r['p90'], re_aa=np.round(mv['aa'], 1).tolist(),
                  err_aa=round(float(np.abs(mv['aa'] - NT.TGT['aa']).mean()), 1), shape=np.round(sh, 1).tolist(),
                  err_shape=round(float(np.abs(sh - NT.SHAPE_MEN).mean()), 1))
    print(c, out[c], flush=True)
os.makedirs(os.path.join(HERE, '..', 'research', 'runs', 'd8'), exist_ok=True)
json.dump(out, open(os.path.join(HERE, '..', 'research', 'runs', 'd8', 'mn_%s.json' % tag), 'w'), indent=1)
