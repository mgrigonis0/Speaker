"""Stage A: F0-F1 interaction check. /ey/ near E3 (~165 Hz: H3 ~ F1 of /ey/) at CT 0.62, lung pressure 8.3-11.3 cmH2O
(the loud phrase's swell range), singer posture and TA schedule: F0 per pressure; a smooth rise means no pulling.
Usage (from prototype/): python3 sa_f0f1_lock.py <tag>"""
import sys; sys.path.insert(0, '.')
import numpy as np, parselmouth
import s2_suite as T, phys_glottis as G, singer as S, vt_model as V
tag = sys.argv[1]
for vw, ct in (('ey', 0.62), ('oo', 0.63)):
    A_, L_ = V.sung(vw); a = G.build(A_, L_); row = []
    for P in (8.3, 9.0, 9.8, 10.6, 11.3):
        n = int(0.9 * T.FS); post = dict(S.POSTURE, TA=float(S.ta_of(P)))
        (y, Ug, Ag, Ps, c1, c2), ach = T.sim(P * G.CMH2O * T.ramp(n), ct, post, a=a)
        x = G.to44(y); p = parselmouth.Sound(x / np.max(np.abs(x)), 44100).to_pitch(time_step=0.02, pitch_floor=60, pitch_ceiling=500)
        f = p.selected_array['frequency']; t = p.xs(); row.append(round(float(np.median(f[(t > 0.4) & (f > 0)])), 1))
    print(tag, vw, 'CT', ct, 'F0 at P 8.3/9.0/9.8/10.6/11.3:', row, flush=True)
