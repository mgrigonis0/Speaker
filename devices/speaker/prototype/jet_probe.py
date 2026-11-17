"""D2 (2026-11-17): is our jet speed physical? Measurement only.
The jet source's speed (v2: U/A low-passed at 500 Hz, capped at the lungs' Bernoulli speed) against the Bernoulli speed of
the pressure drop actually across the constriction in the same render (sqrt(2 |p_before - p_after| / rho), the cells just
outside the contiguous narrow region). Per a-C-a phone, in three phases by the narrowest area: closing / opening through
0.02-0.15 cm^2, and held (the consonant's middle half).
    python3 jet_probe.py p d s z v dh m
"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import v2
v2.TRACE = 1
import atlas as AT, human_bench as HB
refs = AT.load_refs(); res = {}
for p in sys.argv[1:]:
    seg = AT.vcv('aa', p, refs[p]['dur'])
    path, s = AT.render_seg(seg, 'aa_%s_aa_jet' % p)
    T = v2.LAST_TRACE; fs = v2.FS; t = np.arange(len(T)) / fs
    off = HB.LEAD - seg[0][0]; a, b = seg[1][0] + off, seg[1][1] + off
    am, vu, uA, vdp, dp, uc = T.T
    win = (t > a - 0.06) & (t < b + 0.06)
    trans = win & (am > 0.02) & (am < 0.15)
    held = (t > a + 0.25 * (b - a)) & (t < b - 0.25 * (b - a))
    def st(m):
        if m.sum() < 10: return None
        r = vu[m] / np.maximum(vdp[m], 1.0)
        return dict(ms=round(1000 * m.sum() / fs, 1), v_used=round(float(np.median(vu[m]))), v_dp=round(float(np.median(vdp[m]))),
                    ratio_med=round(float(np.median(r)), 2), ratio_p90=round(float(np.percentile(r, 90)), 2),
                    amin=round(float(np.median(am[m])), 3))
    res[p] = dict(transition=st(trans), held=st(held))
    print(p, json.dumps(res[p]), flush=True)
os.makedirs(os.path.join(HERE, '..', 'research', 'runs', 'd2'), exist_ok=True)
json.dump(res, open(os.path.join(HERE, '..', 'research', 'runs', 'd2', 'jet_speed.json'), 'w'), indent=1)
