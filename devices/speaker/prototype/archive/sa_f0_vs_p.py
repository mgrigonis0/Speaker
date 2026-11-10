"""Stage A: F0 vs lung pressure at fixed CT (0.45) per vowel, steady sims with the singer's posture and TA schedule,
8.5 / 10 / 11.5 cmH2O -> Hz per cmH2O. Compare branches (new tract losses vs main).
Usage (from prototype/): python3 sa_f0_vs_p.py <tag>"""
import sys; sys.path.insert(0, '.')
import numpy as np, parselmouth
import s2_suite as T, phys_glottis as G, singer as S, vt_model as V

tag = sys.argv[1] if len(sys.argv) > 1 else 'x'
for vw in ('aa', 'ey', 'ii'):
    A_, L_ = V.sung(vw); a = G.build(A_, L_); f0 = []
    for P in (8.5, 10.0, 11.5):
        n = int(0.9 * T.FS); post = dict(S.POSTURE, TA=float(S.ta_of(P)))
        (y, Ug, Ag, Ps, c1, c2), ach = T.sim(P * G.CMH2O * T.ramp(n), 0.45, post, a=a)
        x = G.to44(y)
        p = parselmouth.Sound(x / np.max(np.abs(x)), 44100).to_pitch(time_step=0.02, pitch_floor=60, pitch_ceiling=500)
        f = p.selected_array['frequency']; t = p.xs(); f0.append(float(np.median(f[(t > 0.4) & (f > 0)])))
    print(tag, vw, 'F0 at 8.5/10/11.5:', [round(v, 1) for v in f0], ' Hz per cmH2O', round((f0[2] - f0[0]) / 3.0, 2), flush=True)
