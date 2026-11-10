"""S2y: where the isolated 'pop' comes from. Slow lung-pressure ramp 4 -> 9 cmH2O (2 s) on /a/ and /i/, singer
TA schedule held at its 7 cmH2O value, adduction 0.5 vs 0.45: per cycle the contact fraction (share of the cycle
any cover layer touches) and MFDR; a 'pop' = a cycle whose MFDR is > 1.6 x the median of its 10 neighbours.
Usage (from prototype/): python3 s2y_contact_onset.py
"""
import sys, json; sys.path.insert(0, '.')
import numpy as np
import s2_suite as T, phys_glottis as G, singer as S, vt_model as V
from s2_closing_shape import lp, cycles
FS = T.FS
res = {}
for vow in ('aa', 'ii'):
    A_, L_ = V.sung(vow); a = G.build(A_, L_)
    for add in (0.5, 0.45):
        n = int(2.4 * FS); t = np.arange(n) / FS
        P = np.clip(4.0 + 5.0 * (t - 0.2) / 2.0, 4.0, 9.0) * G.CMH2O * T.ramp(n)
        (y, Ug, Ag, Ps, c1, c2), ach = T.sim(P, 0.3, dict(LCA=add, IA=add, PCA=0.0, TA=float(S.ta_of(7.0))), a=a)
        s0 = int(0.3 * FS); u = lp(Ug, 4000.0)
        b, T0 = cycles(lp(Ug[s0:], 1100.0)); b = b + s0
        rows = []
        for i0, i1 in zip(b[:-1], b[1:]):
            m = -np.diff(u[i0:i1]).min() * FS / 1e3
            cf = float(np.mean((c1[i0:i1] > 0) | (c2[i0:i1] > 0)))
            rows.append((i0 / FS, P[i0] / G.CMH2O, m, cf))
        R = np.array(rows); pops = []
        for k in range(len(R)):
            nb = np.r_[R[max(0, k - 5):k, 2], R[k + 1:k + 6, 2]]
            if len(nb) >= 6 and R[k, 2] > 1.6 * np.median(nb):
                pops.append([round(R[k, 0], 3), round(R[k, 1], 2), round(R[k, 2]), round(float(np.median(nb))), round(R[k, 3], 2)])
        # pressure where contact first becomes regular (contact in >= 9 of 10 consecutive cycles)
        has = R[:, 3] > 0.02; onset = None
        for k in range(len(has) - 10):
            if has[k:k + 10].sum() >= 9:
                onset = round(float(R[k, 1]), 2); break
        nocon = int((~has).sum())
        res[f'{vow}_{add}'] = dict(pops=pops, contact_regular_from_cmH2O=onset, cycles=len(R), cycles_without_contact=nocon,
                                   contact_switches=int(np.sum(np.diff(has.astype(int)) != 0)))
        print(vow, add, res[f'{vow}_{add}'], flush=True)
json.dump(res, open('../renders/s2y_contact_onset.json', 'w'), indent=1)
