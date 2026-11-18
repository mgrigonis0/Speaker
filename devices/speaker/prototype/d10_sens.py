"""D10 (2026-11-18): our folds' pitch sensitivities against the human ones. Held aa (the plan's aa), constant pitch
command (147 Hz), no ear; F0 per glottal cycle from v2's own flow (d9_cycles), median over 0.5-0.9 s.
  pressure : lung pressure 4 / 6 / 8 / 10 cmH2O                 -> dF0 / dPs (Hz per cmH2O)
  gap      : adduction (score's addu) 1 .. 0.5 at 6 cmH2O       -> F0 and whether the folds still collide
  narrow   : a lip constriction 2.0 .. 0.03 cm2 at 6 cmH2O      -> F0 vs the oral pressure it builds (dF0 / dPoral)
Human reference (pass marks): dF0 / dPtransglottal 2-4 Hz per cmH2O in the speech range (forced-pressure studies;
2-6 in Titze 1989). A narrowed tract acts through the transglottal pressure, so its F0 change should follow the same
2-4 Hz per cmH2O of oral pressure. Adduction: a small main effect on F0 (excised larynges; Zhang).
    python3 d10_sens.py
"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import atlas as AT, score as SC, human_bench as HB, v2, d9_cycles as D
v2.TRACE = 1      # the oral pressure: v2's trace column 4 = the drop across the narrowest constriction

F0T = 147.0


def aa_plan():
    seg = [(0.0, 1.0, 'aa')]
    real = SC.timeline; SC.timeline = lambda s, P0=5.7: HB.timeline_from(seg)
    try: art = SC.build([], v2.CPS)
    finally: SC.timeline = real
    i = int((HB.LEAD + 0.5) * v2.CPS)
    return np.array(art['aopen'], float)[i], float(art['lens'][i])


def held(A, L, P=6.0, addu=1.0, lip=None, dur=1.0):
    nf = int(dur * v2.CPS); AA = np.repeat(A[None, :], nf, 0)
    if lip is not None: AA[:, -2:] = lip
    N = int(nf / v2.CPS * v2.FS)
    y, ug, ag = v2.synth(AA, np.full(nf, L), np.zeros(nf), np.full(nf, addu), np.full(nf, F0T), v2.lung(N, P, start=0.0),
                         teeth=np.full(nf, 1.9), holds=[])
    ug = np.asarray(ug, float); ag = np.asarray(ag, float)
    t, f = D.cycles(ug); s = (t > 0.5) & (t < 0.9)
    w = slice(int(0.5 * v2.FS), int(0.9 * v2.FS))
    U = ug[w].mean(); Po = float(np.asarray(v2.LAST_TRACE)[w, 4].mean()) / v2.CMH2O if lip is not None else 0.0
    irregular = float(np.std(np.diff(f[s])) / np.median(f[s])) if s.sum() > 3 else np.nan
    return dict(f0=float(np.median(f[s])) if s.sum() else np.nan, collide=bool(ag[w].min() <= 0), U=float(U), Po=float(Po),
                jit=round(irregular * 100, 2))


if __name__ == '__main__':
    A, L = aa_plan(); out = {}
    print('pressure:')
    rp = []
    for P in (4.0, 6.0, 8.0, 10.0):
        r = held(A, L, P=P); rp.append((P, r['f0'])); print('  Ps %4.1f cmH2O  F0 %6.1f Hz  collide %s  jitter %.2f %%' % (P, r['f0'], r['collide'], r['jit']))
    slope = np.polyfit([p for p, f in rp], [f for p, f in rp], 1)[0]
    print('  -> dF0/dPs %.1f Hz per cmH2O (human 2-4)' % slope); out['pressure'] = dict(points=rp, slope=float(slope))
    print('gap (6 cmH2O):'); rg = []
    for ad in (1.0, 0.9, 0.8, 0.7, 0.6, 0.5):
        r = held(A, L, addu=ad); rg.append((ad, r['f0'], r['collide'], r['jit']))
        print('  addu %.1f  F0 %6.1f Hz (%+.1f st)  collide %s  jitter %.2f %%' % (ad, r['f0'], 12 * np.log2(r['f0'] / rg[0][1]), r['collide'], r['jit']))
    out['gap'] = rg
    print('narrow (6 cmH2O):'); rn = []
    for la in (2.0, 0.5, 0.2, 0.1, 0.05, 0.03):
        r = held(A, L, lip=la); rn.append((la, r['f0'], r['Po'], r['collide']))
        pred = rn[0][1] - np.array([2.0, 4.0]) * r['Po']
        print('  lip %.2f cm2  oral P %4.2f cmH2O  F0 %6.1f Hz (%+.1f st)  human-like %5.1f-%5.1f  collide %s' %
              (la, r['Po'], r['f0'], 12 * np.log2(r['f0'] / rn[0][1]), pred[1], pred[0], r['collide']))
    out['narrow'] = rn
    d = os.path.join(HERE, '..', 'research', 'runs', 'd10'); os.makedirs(d, exist_ok=True)
    json.dump(out, open(os.path.join(d, 'sens_%s.json' % (sys.argv[1] if len(sys.argv) > 1 else 'now')), 'w'), indent=1)
