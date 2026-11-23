"""d39: how much of the vowel-to-vowel interval do sung consonants take? NUS-48E sung: between two vowels (no pause
between), C = the consonants' summed label time, I = vowel onset to the next vowel onset; and the cluster's time vs the
sum of the same consonants' median single durations (compression). Binned by I. -> research/runs/d39/cshare.txt"""
import os, glob, numpy as np
V = set('aa ae ah ao aw ay eh er ey ih iy ow oy uh uw'.split())
rows = []
for lab in sorted(glob.glob('/home/claude/data/nus/*_sing_*.txt')):
    P = [l.split() for l in open(lab) if l.strip()]; P = [(float(a), float(b), p) for a, b, p in P]
    vi = [i for i, q in enumerate(P) if q[2] in V]
    for a, b in zip(vi[:-1], vi[1:]):
        mid = P[a + 1:b]
        if not mid or any(q[2] in ('sil', 'sp') for q in mid): continue
        C = sum(q[1] - q[0] for q in mid); I = P[b][0] - P[a][0]
        rows.append((I, C, [q[2] for q in mid], [q[1] - q[0] for q in mid]))
single = {}
for I, C, ph, d in rows:
    if len(ph) == 1: single.setdefault(ph[0], []).append(d[0])
med = {p: np.median(v) for p, v in single.items() if len(v) >= 10}
out = ['# d39: NUS sung, consonants between two vowels (no pause), n %d' % len(rows),
       'I bin (s)      n    C ms (med)   C / I (med, p90)   clusters (>=2 C): n   C / sum of singles (med)']
for lo, hi in [(0, .2), (.2, .3), (.3, .4), (.4, .5), (.5, .7), (.7, 1.0), (1.0, 9)]:
    R = [r for r in rows if lo <= r[0] < hi]
    if not R: continue
    sh = np.array([r[1] / r[0] for r in R]); cl = [r for r in R if len(r[2]) >= 2 and all(p in med for p in r[2])]
    comp = [r[1] / sum(med[p] for p in r[2]) for r in cl]
    out.append('%.1f-%.1f   %5d    %6.0f        %.2f  %.2f          %4d       %.2f' % (lo, hi, len(R), 1000 * np.median([r[1] for r in R]),
               np.median(sh), np.percentile(sh, 90), len(cl), np.median(comp) if comp else np.nan))
open(os.path.join(os.path.dirname(__file__), '..', 'research', 'runs', 'd39', 'cshare.txt'), 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
