"""lr7: ours minus real, singer by singer (our render sings each woman's own notes and timing), lr2's long-term
spectrum on 1/6-octave bands; median and the count of singers where ours is higher.
    python3 -I paired.py TAG"""
import sys, json, glob, numpy as np
exec(open('../lr2/ltas.py').read().split('out = {}')[0])
D = []
for k in range(1, 10):
    r = '/home/claude/data/d105/vs_female%d_straight.json' % k; o = '/home/claude/data/d108_%s/ours_female%d.json' % (sys.argv[1], k)
    dr, do = json.load(open(r)), json.load(open(o))
    if not dr['phrases']: continue
    lr, _ = one(dr['take']['f'], [q for p in dr['phrases'] for q in p['ph']]); lo, _ = one(do['take']['f'], [q for p in do['phrases'] for q in p['ph']])
    D.append(lo - lr)
D = np.array(D); m = np.median(D, 0); up = (D > 0).sum(0)
for i in range(6, len(BANDS)):
    print('%5d Hz  %+5.1f dB  ours higher for %d of %d' % (BANDS[i], m[i], up[i], len(D)))
