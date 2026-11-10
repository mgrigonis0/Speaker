"""Stage A: does F0 wander at fixed controls (no singer loops)? Steady sims per vowel (singer tract, posture,
TA schedule) at 10 cmH2O and CT 0.45 (F0 ~150-180 Hz): F0 per 20 ms (Praat) over 0.4-1.2 s; swing p90-p10 (cents)
and the share of frames with a subharmonic (half-F0 energy re harmonics > -20 dB).
Usage (from prototype/): python3 sa_f0_stability.py [tag]"""
import sys, json; sys.path.insert(0, '.')
import numpy as np, parselmouth
import s2_suite as T, phys_glottis as G, singer as S, vt_model as V
tag = sys.argv[1] if len(sys.argv) > 1 else 'x'
R = {}
for vw in ('aa', 'ey', 'ii', 'oo', 'uu'):
    A_, L_ = V.sung(vw); a = G.build(A_, L_); n = int(1.3 * T.FS)
    post = dict(S.POSTURE, TA=float(S.ta_of(10.0)))
    (y, Ug, Ag, Ps, c1, c2), ach = T.sim(10.0 * G.CMH2O * T.ramp(n), 0.45, post, a=a)
    x = G.to44(y); snd = parselmouth.Sound(x / np.max(np.abs(x)), 44100)
    p = snd.to_pitch(time_step=0.02, pitch_floor=60, pitch_ceiling=500); f = p.selected_array['frequency']; t = p.xs()
    f = f[(t > 0.4) & (t < 1.2)]; f = f[f > 0]
    c = 1200 * np.log2(f / np.median(f))
    R[vw] = dict(f0=round(float(np.median(f)), 1), swing=round(float(np.percentile(c, 90) - np.percentile(c, 10)), 1), n=len(f))
    print(tag, vw, R[vw], flush=True)
json.dump(R, open(f'../renders/sa_f0_stability_{tag}.json', 'w'), indent=1)
