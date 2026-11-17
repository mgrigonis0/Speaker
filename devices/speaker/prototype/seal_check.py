"""D3: the velum port during every obstruent hold of the test lines and the fast bench's phrases (the plan only).
    python3 seal_check.py"""
import os, sys
import numpy as np
import lines as LN, lyrics as LY, score as SC, v2, human_bench as HB, bench as BE
def check(art, ev, label):
    vp = np.asarray(art['vp']); bad = []
    for k, p, a, b in ev:
        if k not in ('stop', 'fric'): continue
        i0, i1 = int(a * v2.CPS), max(int(b * v2.CPS), int(a * v2.CPS) + 1)
        m = float(vp[i0:i1].max())
        if m > 0.05: bad.append((p.lower(), round(a, 2), round(m, 2)))
    return bad
tot = 0; nb = 0
for key, (text, notes) in LN.LINES.items():
    sy = LY.parse(text, notes); art = SC.build(sy, v2.CPS); _, _, ev, _ = SC.timeline(sy)
    b = check(art, ev, key); tot += sum(1 for e in ev if e[0] in ('stop', 'fric')); nb += len(b); print(key, b)
for name, idx in BE.FAST:
    seg = HB.phrases(name)[idx][2]; seg = [(a - seg[0][0] + HB.LEAD, b - seg[0][0] + HB.LEAD, p) for a, b, p in seg]
    real = SC.timeline; SC.timeline = lambda sylls, P0=5.7: HB.timeline_from(seg)
    try:
        art = SC.build([], v2.CPS); _, _, ev, _ = HB.timeline_from(seg)
    finally:
        SC.timeline = real
    b = check(art, ev, name); tot += sum(1 for e in ev if e[0] in ('stop', 'fric')); nb += len(b); print(name, idx, b)
print('obstruent holds with the port > 0.05 cm^2: %d of %d' % (nb, tot))
