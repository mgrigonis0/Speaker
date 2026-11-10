"""Stage A: F0 vs CT at 10 cmH2O per vowel (steady sims, singer posture and TA schedule): CT 0.35 / 0.45 / 0.55
-> Hz per 0.1 CT and the F0 jitter across the three, to compare the pitch loop's plant gain between branches.
Usage (from prototype/): python3 sa_f0_vs_ct.py <tag>"""
import sys; sys.path.insert(0, '.')
import numpy as np, parselmouth
import s2_suite as T, phys_glottis as G, singer as S, vt_model as V

tag = sys.argv[1] if len(sys.argv) > 1 else 'x'
for vw in ('aa', 'ey', 'oo'):
    A_, L_ = V.sung(vw); a = G.build(A_, L_); f0 = []
    for ct in (0.35, 0.45, 0.55):
        n = int(0.9 * T.FS); post = dict(S.POSTURE, TA=float(S.ta_of(10.0)))
        (y, Ug, Ag, Ps, c1, c2), ach = T.sim(10.0 * G.CMH2O * T.ramp(n), ct, post, a=a)
        x = G.to44(y)
        p = parselmouth.Sound(x / np.max(np.abs(x)), 44100).to_pitch(time_step=0.02, pitch_floor=60, pitch_ceiling=500)
        f = p.selected_array['frequency']; t = p.xs(); f0.append(float(np.median(f[(t > 0.4) & (f > 0)])))
    print(tag, vw, 'F0 at CT 0.35/0.45/0.55:', [round(v, 1) for v in f0], ' Hz per 0.1 CT', round((f0[2] - f0[0]) / 2.0, 1), flush=True)
