"""d114 stage B source check: real (fit-set, blend, all pitches) minus ours (the engine's held vowels, d114_fast check),
per band, for the vowels both have with 4+ singers. The same gap in every vowel would be the source's tilt.
    python3 -I d114_srccheck.py -> srccheck.txt"""
import os, pickle, re
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
B = [(300, 600), (600, 1000), (1000, 1600), (1600, 2200), (2200, 2800), (2800, 3500), (3500, 4500)]
T = {}
for ln in open(os.path.join(HERE, 'targets.txt')):
    m = re.match(r'(man|woman)\s+(\w+)\s+f0\s+0-10000\s+(\d+) singers\s+(!?)\s*(.*)', ln)
    if m and not m.group(4): T[(m.group(1), m.group(2))] = (int(m.group(3)), np.array([float(x) for x in m.group(5).split()]))
out = []
for body, g in (('male', 'man'), ('female', 'woman')):
    R = pickle.load(open('/home/claude/data/d114/calib_%s.pkl' % body, 'rb')); G = []
    for v in ('IY', 'OW'):
        if (g, v) not in T: continue
        ours = []
        for r in R:
            if r['vowel'] != v: continue
            fk = r['f0'] * np.arange(1, len(r['meas']) + 1)
            ours.append([np.nanmedian(r['meas'][(fk >= a) & (fk < b)]) for a, b in B])
        ours = np.nanmedian(np.array(ours), 0); n, real = T[(g, v)]; gap = real - ours; G.append(gap)
        out.append('%-6s %s  real (%d singers) %s' % (g, v, n, ' '.join('%6.1f' % x for x in real)))
        out.append('%-6s %s  ours              %s' % (g, v, ' '.join('%6.1f' % x for x in ours)))
        out.append('%-6s %s  real - ours       %s' % (g, v, ' '.join('%+6.1f' % x for x in gap)))
    if len(G) > 1:
        G = np.array(G); out.append('%-6s shared part (mean of vowels) %s ; vowel-to-vowel difference %s' % (g, ' '.join('%+6.1f' % x for x in G.mean(0)), ' '.join('%6.1f' % x for x in np.abs(G[0] - G[1]))))
open(os.path.join(HERE, 'srccheck.txt'), 'w').write('bands ' + ' '.join('%d-%d' % b for b in B) + '\n' + '\n'.join(out) + '\n')
print(open(os.path.join(HERE, 'srccheck.txt')).read())
