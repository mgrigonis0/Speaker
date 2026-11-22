"""d38: sung onset clusters vs singletons (NUS-48E sung labels): each consonant's duration as C1 of C1C2V, as C2 of
C1C2V, and alone (CV after a vowel or silence); cluster total vs the two singletons' sum."""
import glob, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import human_bench as HB
V = set('aa ae ah ao aw ax ay eh er ey ih iy ow oy uh uw'.split())
first, second, alone, tot = {}, {}, {}, {}
for f in sorted(glob.glob(os.path.join(HB.NUS_LAB, '*_sing_*.txt'))):
    seg = [s for s in HB.labels(os.path.basename(f)[:-4]) if s[2] != 'sp']
    for i in range(1, len(seg) - 2):
        p0 = seg[i - 1][2]; (a1, b1, c1), (a2, b2, c2), (_, _, v) = seg[i], seg[i + 1], seg[i + 2]
        if c1 not in V and c1 != 'sil' and c2 not in V and c2 != 'sil' and v in V and (p0 in V or p0 == 'sil'):
            first.setdefault((c1, c2), []).append(b1 - a1); second.setdefault((c1, c2), []).append(b2 - a2)
            tot.setdefault((c1, c2), []).append(b2 - a1)
    for i in range(1, len(seg) - 1):
        p0 = seg[i - 1][2]; a, b, c = seg[i]; v = seg[i + 1][2]
        if c not in V and c != 'sil' and v in V and (p0 in V or p0 == 'sil'):
            alone.setdefault(c, []).append(b - a)
med = lambda v: 1000 * np.median(v)
print('cluster  n   C1 in cl / alone   C2 in cl / alone   total / sum of singles   (ms)')
for k in sorted(first, key=lambda k: -len(first[k])):
    if len(first[k]) < 8 or k[0] not in alone or k[1] not in alone: continue
    print(f'{k[0]+k[1]:7s} {len(first[k]):3d}   {med(first[k]):4.0f} / {med(alone[k[0]]):4.0f}        {med(second[k]):4.0f} / {med(alone[k[1]]):4.0f}'
          f'        {med(tot[k]):4.0f} / {med(alone[k[0]]) + med(alone[k[1]]):4.0f}')
