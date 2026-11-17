"""D6: formant paths across vowel <-> consonant boundaries (+-60 ms): the largest 5 ms F1 / F2 jump and the travel / net
ratio (1 = a straight glide; large = the path goes back and forth: a "wobble"). Men vs ours (bench, his labels) vs CHIMERA.
    python3 trans_probe.py TAG"""
import os, sys, json
import numpy as np, parselmouth
import human_bench as HB, bench as BE
CLS = {'nasal': ('m', 'n', 'ng'), 'stop': ('p', 'b', 't', 'd', 'k', 'g'), 'fric': ('s', 'z', 'sh', 'f', 'v', 'th', 'dh', 'hh'),
       'liquid': ('l', 'r', 'w', 'y')}
def paths(path, seg):
    s = parselmouth.Sound(path); F = s.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5000)
    out = []
    for i in range(len(seg) - 1):
        (a, b, p), (c, d, q) = seg[i], seg[i + 1]
        if (p in HB.VOWELS) == (q in HB.VOWELS): continue
        cons = q if p in HB.VOWELS else p
        k = [n for n, v in CLS.items() if cons in v]
        if not k: continue
        ts = np.arange(b - 0.06, b + 0.06, 0.005); r = dict(cls=k[0], ph=cons)
        for j in (1, 2):
            f = np.array([F.get_value_at_time(j, u) for u in ts]); f = f[np.isfinite(f)]
            if len(f) < 6: break
            r['jump%d' % j] = float(np.abs(np.diff(f)).max()); r['ratio%d' % j] = float(np.abs(np.diff(f)).sum() / (abs(f[-1] - f[0]) + 50))
        else:
            out.append(r)
    return out
def collect(kind, tag):
    R = []
    for name, idx in BE.FAST:
        if kind == 'chimera':
            import cx_probe as CX
            fn = os.path.join(HB.REN, 'cx', 'cx_%s_p%02d' % (name, idx)); S = json.load(open(fn + '.seg.json'))['segments']
            R += paths(fn + '.wav', [(a, b, CX.IPA2.get(i, i)) for a, b, i, k in S]); continue
        fn = os.path.join(HB.REN, 'hb_%s_p%02d_%s' % (name, idx, tag)); J = json.load(open(fn + '.json'))
        seg = [(a + J['off'], b + J['off'], p) for a, b, p in J['seg']]
        R += paths(os.path.join(HB.REN, 'hb_%s_p%02d_man.wav' % (name, idx)) if kind == 'man' else fn + '.wav', seg)
    return R
tag = sys.argv[1]
for kind in ('man', 'ours', 'chimera'):
    R = collect(kind, tag)
    line = '%-8s' % kind
    for c in list(CLS) + ['all']:
        S = [r for r in R if c == 'all' or r['cls'] == c]
        if S: line += '  %s n%2d F1 jump %3.0f ratio %.1f | F2 jump %3.0f ratio %.1f' % (c, len(S), np.median([r['jump1'] for r in S]), np.median([r['ratio1'] for r in S]), np.median([r['jump2'] for r in S]), np.median([r['ratio2'] for r in S])) + '\n         '
    print(line)
