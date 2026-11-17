"""C3 build check: a-C-a renders for a few phones under the current switches -> bands, centroid, level, distance.
    TAG=x python3 c3_try.py s z sh f th v"""
import os, sys, json
import numpy as np
import atlas as AT, human_bench as HB, cx_probe as CX
tag = os.environ.get('TAG', 'c3'); refs = AT.load_refs()
men = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'research', 'runs', 'cx1', 'men_bands.json')))
out = {}
for p in sys.argv[1:]:
    ds = []
    for v in AT.CTX:
        seg = AT.vcv(v, p, refs[p]['dur'])
        path, s = AT.render_seg(seg, '%s_%s_%s_%s' % (v, p, v, tag))
        sr, x = HB.read_wav(path)
        F = [F for q, F in AT.feats_of(x, sr, s)][1]; ds.append(AT.dist(F, refs[p]))
        if v == 'aa':
            b, c = CX.band_levels(x, sr, s, 1); lv = AT.level(F)
    mb = men[p]['bands'] if p in men else None
    out[p] = dict(bands=np.round(b, 1).tolist(), cen=round(c), lvl=round(lv, 1), dist=round(float(np.median(ds)), 2))
    print('%-3s ours %s cen %5d lvl %5.1f dist %.1f (p90 %.1f) | men %s cen %s lvl %.1f' % (
        p, np.round(b, 1), c, lv, np.median(ds), refs[p]['p90'], mb, int(men[p]['cen']) if p in men else '-',
        AT.level(refs[p]['template'])), flush=True)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'research', 'runs', 'c3', 'try_%s.json' % tag), 'w'), indent=1)
