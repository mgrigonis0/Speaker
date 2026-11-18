"""D24 (2026-11-19): how fast our stops open. The plan's narrowest oral area (front of the velum) through each release,
evaluated per sample as v2 does (monotone cubic between plan frames); the linear rate of area increase over the first
10 ms after the area leaves the floor (as Poort 1995 measured: labial 35-50, alveolar 20-30 cm²/s; Stevens & Bickley's
synthesis range for velars 10-50, for b / d 15-100), and the time from 0.01 to 0.3 cm².
    python3 d24_release.py"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import atlas as AT, score as SC, human_bench as HB, v2
def plan(c, v='aa'):
    seg = AT.vcv(v, c, AT.load_refs()[c]['dur'])
    real = SC.timeline; SC.timeline = lambda s, P0=5.7: HB.timeline_from(seg)
    try: art = SC.build([], v2.CPS)
    finally: SC.timeline = real
    return seg, art, HB.LEAD - seg[0][0]
def per_sample(art, t0, t1):
    A = np.array(art['areas'], float); n = A.shape[1]; i0 = int(0.55 * (n - 1)) + 1
    amin = A[:, i0:].min(1); tf = np.arange(len(amin)) / v2.CPS
    from scipy.interpolate import PchipInterpolator
    f = PchipInterpolator(tf, amin); t = np.arange(t0, t1, 1 / 44100.0); return t, np.maximum(f(t), v2.FLOOR)
if __name__ == '__main__':
    out = {}
    for c in ('p', 't', 'k', 'b', 'd', 'g'):
        R = []
        for v in ('aa', 'iy', 'uw'):
            seg, art, off = plan(c, v); b = seg[1][1] + off
            t, a = per_sample(art, b - 0.05, b + 0.1)
            k = np.where(a > 0.002)[0]
            k = k[t[k] > b - 0.04]
            if not len(k): continue
            t_open = t[k[0]]; s = (t >= t_open) & (t < t_open + 0.010)
            rate = np.polyfit(t[s] - t_open, a[s], 1)[0]
            t30 = t[np.where(a > 0.3)[0][0]] - t_open if (a > 0.3).any() else np.nan
            R.append((rate, t30 * 1000))
        R = np.array(R); out[c] = dict(rate=round(float(np.median(R[:, 0])), 1), t_to_0_3=round(float(np.median(R[:, 1])), 1))
        print('%s  initial rate %6.1f cm²/s  time 0.002 -> 0.3 cm² %5.1f ms' % (c, out[c]['rate'], out[c]['t_to_0_3']), flush=True)
    os.makedirs(os.path.join(HERE, '..', 'research', 'runs', 'd24'), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, '..', 'research', 'runs', 'd24', 'release_ours.json'), 'w'), indent=1)
