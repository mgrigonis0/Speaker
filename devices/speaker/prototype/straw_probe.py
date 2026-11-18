"""D13 (2026-11-18): the in-vivo straw case rebuilt. Radolf, Laukkanen, Horacek et al. 2013 (one female voice trainer):
  [u:]  Psub 710 Pa, Poral 220, Ptrans 490, F0 162 Hz, CQ(EGG) 0.38
  straw (12.7 cm, 2.5 mm inner diameter) in air: Psub 1580, Poral 670, Ptrans 910, F0 153, CQ 0.46
Ours: the plan's held uw (V2_BODY from the environment), pitch command at the measured F0, lung pressure at the
measured Psub; for the straw a 12.7 cm tube of 0.049 cm² appended at the lips. Read: F0 per cycle, the oral pressure
(the mean pressure in the last cell before the straw, from v2's trace of cell pressures is not kept, so from the
straw's own drop: Poiseuille + exit Bernoulli at the mean flow), the closed quotient (share of each cycle with the
glottal area <= 0), collision. Also each case at the other's lung pressure (does the pressure carry it?).
    [V2_BODY=female] python3 straw_probe.py
"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import score as SC, human_bench as HB, v2, d9_cycles as D
v2.TRACE = 1      # the oral pressure: v2's trace column 4 = the drop across the narrowest constriction

PA = 10.0       # dyn/cm² per Pa
SL, SA = 12.7, np.pi * 0.125 ** 2


def plan(v='uw'):
    seg = [(0.0, 1.0, v)]
    real = SC.timeline; SC.timeline = lambda s, P0=5.7: HB.timeline_from(seg)
    try: art = SC.build([], v2.CPS)
    finally: SC.timeline = real
    i = int((HB.LEAD + 0.5) * v2.CPS)
    return np.array(art['aopen'], float)[i], float(art['lens'][i])


def with_straw(A, L):
    n0 = len(A); Ltot = L + SL; n = int(round(Ltot / (L / n0)))
    x = (np.arange(n) + 0.5) * Ltot / n
    out = np.where(x < L, np.interp(x, (np.arange(n0) + 0.5) * L / n0, A), SA)
    return out, Ltot


def held(A, L, Psub_pa, f0, straw):
    nf = int(1.0 * v2.CPS); AA = np.repeat(A[None, :], nf, 0); N = int(nf / v2.CPS * v2.FS)
    Pcm = Psub_pa * PA / v2.CMH2O
    y, ug, ag = v2.synth(AA, np.full(nf, L), np.zeros(nf), np.ones(nf), np.full(nf, f0), v2.lung(N, Pcm, start=0.0),
                         teeth=np.full(nf, 1.9), holds=[])
    ug = np.asarray(ug, float); ag = np.asarray(ag, float)
    t, f = D.cycles(ug); s = (t > 0.5) & (t < 0.9)
    w = slice(int(0.5 * v2.FS), int(0.9 * v2.FS)); U = ug[w].mean()
    Po = float(np.asarray(v2.LAST_TRACE)[w, 4].mean()) / PA      # measured in the engine (was a Poiseuille estimate)
    cq = float((ag[w] <= 0).mean())
    return dict(f0=round(float(np.median(f[s])), 1) if s.sum() else None, Poral=round(float(Po)), Ptrans=round(float(Psub_pa - Po)),
                CQ=round(cq, 2), U=round(float(U)), collide=bool(ag[w].min() <= 0))


if __name__ == '__main__':
    A, L = plan(); As, Ls = with_straw(A, L); res = {}
    for tag, AA, LL, P, f0, st in (('u: at 710 Pa (measured: F0 162, Poral 220?, CQ .38)', A, L, 710, 162.0, False),
                                   ('straw at 1580 Pa (measured: F0 153, Poral 670, CQ .46)', As, Ls, 1580, 153.0, True),
                                   ('straw at 710 Pa', As, Ls, 710, 153.0, True),
                                   ('u: at 1580 Pa', A, L, 1580, 162.0, False)):
        r = held(AA, LL, P, f0, st); res[tag] = r
        print('%-55s %s' % (tag, r), flush=True)
    d = os.path.join(HERE, '..', 'research', 'runs', 'd13'); os.makedirs(d, exist_ok=True)
    json.dump(res, open(os.path.join(d, 'straw_%s.json' % v2.BODY), 'w'), indent=1)
