"""d38 research measure: sung consonant duration vs the length of its syllable's vowel (NUS-48E labels, all singers).
Onset C = consonant directly before a vowel; coda C = directly after a vowel and before a non-vowel. Prints medians per class
in bins of the adjacent vowel's duration, sung and read."""
import glob, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import human_bench as HB
V = set('aa ae ah ao aw ax ay eh er ey ih iy ow oy uh uw'.split())
CLS = {'w': 'w', 'y': 'y', 'l': 'l', 'r': 'r', 'm': 'nasal', 'n': 'nasal', 'ng': 'nasal',
       'p': 'stop', 't': 'stop', 'k': 'stop', 'b': 'stop', 'd': 'stop', 'g': 'stop',
       's': 'fric', 'z': 'fric', 'f': 'fric', 'v': 'fric', 'sh': 'fric', 'th': 'fric', 'dh': 'fric', 'hh': 'h'}
BINS = [0, 0.2, 0.4, 0.7, 1.2, 99]
def collect(mode):
    rows = []
    for f in sorted(glob.glob(os.path.join(HB.NUS_LAB, f'*_{mode}_*.txt'))):
        seg = HB.labels(os.path.basename(f)[:-4])
        for i, (a, b, p) in enumerate(seg):
            if p not in CLS: continue
            nxt = seg[i + 1][2] if i + 1 < len(seg) else 'sil'; prv = seg[i - 1][2] if i else 'sil'
            if nxt in V:
                rows.append((CLS[p], 'onset', b - a, seg[i + 1][1] - seg[i + 1][0], prv in V))
            elif prv in V:
                rows.append((CLS[p], 'coda', b - a, seg[i - 1][1] - seg[i - 1][0], False))
    return rows
for mode in ('sing', 'read'):
    R = collect(mode); print(f'== {mode}  n={len(R)}')
    for pos in ('onset', 'coda'):
        print(f' {pos:5s} class   ' + '  '.join(f'V{BINS[k]:.1f}-{BINS[k+1]:.1f}' for k in range(len(BINS) - 1)) + '   all(ms, n)')
        for c in ('w', 'y', 'l', 'r', 'nasal', 'stop', 'fric', 'h'):
            xs = [(d, v) for cc, pp, d, v, _ in R if cc == c and pp == pos]
            if len(xs) < 10: continue
            cells = []
            for k in range(len(BINS) - 1):
                s = [d for d, v in xs if BINS[k] <= v < BINS[k + 1]]
                cells.append(f'{1000*np.median(s):5.0f}({len(s):3d})' if len(s) >= 5 else '    -     ')
            d_ = np.array([d for d, v in xs]); v_ = np.array([v for d, v in xs])
            sl = np.polyfit(np.minimum(v_, 1.2), d_, 1)
            print(f'       {c:6s} ' + '  '.join(cells) + f'   {1000*np.median(d_):4.0f} {len(xs):4d}  fit d = {1000*sl[1]:.0f} ms + {sl[0]:.3f} x V(<=1.2s)')
