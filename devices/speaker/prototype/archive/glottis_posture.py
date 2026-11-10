"""Fold parameters from the five-muscle posture: strain and vocal-process position from posture.py, the
Titze & Story (2002) shape/stiffness rules for the body-cover masses, the TS convergence rule for the lower
mass (x01 = x02 + T (0.05 - 0.15 aTA)), and the posterior glottal opening as the parallel chink."""
import numpy as np
import posture as PO
import phys_glottis as G


def fold_setting(act):
    r = PO.posture(act)
    eps = r['strain']; x02 = max(r['x02_mm'], 0.0) * 0.1                 # cm
    T = G.TS['T0'] / (1 + 0.8 * eps)
    x01 = x02 + T * (0.05 - 0.15 * act.get('TA', 0.0))
    return dict(eps=eps, x0=(x01, x02), ach=r['pgo_mm2'] * 0.01, posture=r)


def run(arr, keys, dur, Pl, act, tri=2.0):
    s = fold_setting(act)
    n = int(dur * G.FS_INT); nc = n // 16 + 1
    prm = G.ts_rules(np.full(nc, act.get('CT', 0.0)), np.full(nc, act.get('TA', 0.0)), np.full(nc, act.get('LCA', 0.0)),
                     s['x0'], eps=np.full(nc, s['eps']), p=G.TS_TBCM if tri >= 3.0 else G.TS)
    out = G.simulate_bcm(arr['A'], arr['dx'], arr['wall'], arr['S'], arr['wm'], arr['wr'], arr['wk'], arr['bl'], arr['br'],
                         arr['bt'], arr['bA'], arr['blen'], n, keys['glottis_b'], np.asarray(Pl, float), prm, 16,
                         np.full(n, s["ach"]), 1.0, 1.0, tri)
    return out, s
