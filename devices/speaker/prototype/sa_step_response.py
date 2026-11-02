"""Stage A: dynamic F0 response (what the singer's loops act on) at fixed vowel, 10 cmH2O, CT 0.45, singer posture:
  ct   CT step +0.03 at 0.6 s (held)
  p    lung pressure step +10 % at 0.6 s (held)
F0 per glottal cycle (upward zero crossings of the 1.1 kHz low-passed flow); report the settled change, time to 63 %
and to 90 % of it, overshoot (% of the change) and the residual cycle-to-cycle F0 wobble after 0.3 s.
Usage (from prototype/): python3 sa_step_response.py <tag>"""
import sys, json; sys.path.insert(0, '.')
import numpy as np
import s2_suite as T, phys_glottis as G, singer as S, vt_model as V
from s2_closing_shape import lp
tag = sys.argv[1] if len(sys.argv) > 1 else 'x'
FS = T.FS


def run(vw, kind):
    A_, L_ = V.sung(vw); arr, k = G.build(A_, L_)
    n = int(1.4 * FS); nc = n // T.CD + 1; tr = np.arange(nc) * T.CD / FS
    post = dict(S.POSTURE, TA=float(S.ta_of(10.0)))
    prm0, ach = T.prm_for(n, 0.45, post)
    ct = np.full(nc, 0.45) + (0.03 * (tr >= 0.6) if kind == 'ct' else 0.0)
    prm = G.ts_rules(ct, np.full(nc, post['TA']), np.full(nc, post['LCA']), (0.0, 0.0))
    prm[:, 13] = prm0[:, 13]; prm[:, 14] = prm0[:, 14]
    t = np.arange(n) / FS
    Pl = 10.0 * G.CMH2O * T.ramp(n) * (1.0 + (0.1 * (t >= 0.6) if kind == 'p' else 0.0))
    y, Ug, Ag, Ps, c1, c2 = G.simulate_bcm(arr['A'], arr['dx'], arr['wall'], arr['S'], arr['wm'], arr['wr'], arr['wk'],
                                           arr['bl'], arr['br'], arr['bt'], arr['bA'], arr['blen'], n, k['glottis_b'], Pl,
                                           prm, T.CD, np.full(n, ach), S.COLK, 1.0, S.TRI, 1, T.DCFIX)
    u = lp(Ug, 1100.0); u = u - lp(u, 40.0)
    z = np.flatnonzero((u[:-1] < 0) & (u[1:] >= 0)); tz = z / FS; f = 1.0 / np.diff(tz); tc = tz[1:]
    before = np.median(f[(tc > 0.4) & (tc < 0.6)]); after = np.median(f[(tc > 1.1) & (tc < 1.4)]); d = after - before
    rel = (f - before) / d; s = tc >= 0.6
    t63 = float(tc[s][np.argmax(rel[s] >= 0.63)] - 0.6); t90 = float(tc[s][np.argmax(rel[s] >= 0.9)] - 0.6)
    over = float((np.max(rel[s & (tc < 1.0)]) - 1.0) * 100)
    wob = float(np.std(np.diff(f[(tc > 0.9) & (tc < 1.4)])))
    return dict(f0_before=round(float(before), 2), change_hz=round(float(d), 2), t63_ms=round(t63 * 1e3, 1),
                t90_ms=round(t90 * 1e3, 1), overshoot_pct=round(over, 1), wobble_hz=round(wob, 3))


R = {}
for vw in ('aa', 'ey', 'oo'):
    for kind in ('ct', 'p'):
        R[f'{vw}_{kind}'] = run(vw, kind); print(tag, vw, kind, R[f'{vw}_{kind}'], flush=True)
json.dump(R, open(f'../renders/sa_step_response_{tag}.json', 'w'), indent=1)
