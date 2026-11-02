"""Stage A: /o/ and /u/ (and /a/ as reference) steady at the loud phrase's note pressures, CT 0.45 and 0.50:
radiated level (dB, arbitrary ref), F0, F0 swing, contact quotient. Compare branches.
Usage (from prototype/): python3 sa_ou_level.py <tag>"""
import sys; sys.path.insert(0, '.')
import numpy as np, parselmouth
import s2_suite as T, phys_glottis as G, singer as S, vt_model as V
tag = sys.argv[1]
for vw, P in (('aa', 10.0), ('oo', 10.7), ('uu', 12.7)):
    A_, L_ = V.sung(vw); a = G.build(A_, L_)
    for ct in (0.45, 0.50):
        n = int(1.2 * T.FS); post = dict(S.POSTURE, TA=float(S.ta_of(P)))
        (y, Ug, Ag, Ps, c1, c2), ach = T.sim(P * G.CMH2O * T.ramp(n), ct, post, a=a)
        s = int(0.4 * T.FS); x = G.to44(y[s:]); lev = 10 * np.log10(np.mean(x ** 2))
        p = parselmouth.Sound(x / np.max(np.abs(x)), 44100).to_pitch(time_step=0.02, pitch_floor=60, pitch_ceiling=500)
        f = p.selected_array['frequency']; f = f[f > 0]
        sw = float(np.percentile(1200 * np.log2(f / np.median(f)), 90) - np.percentile(1200 * np.log2(f / np.median(f)), 10)) if len(f) else float('nan')
        cq = float(np.mean((c1[s:] > 0) | (c2[s:] > 0)))
        print(f'{tag} {vw} P {P} CT {ct}: level {lev:6.1f}  F0 {np.median(f) if len(f) else 0:6.1f}  swing {sw:5.1f} c  CQ {cq:.2f}  meanflow {Ug[s:].mean():.0f}', flush=True)
