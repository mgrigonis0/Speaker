"""lr6: how deep the line's stop closures go, ours vs the real singers (VocalSet Row line 1).
Per stop: the deepest 10 ms level inside the closure (dB re the line's loudest 10 ms) and the voiced share of the
closure (WORLD harvest f0 > 0). Real: the aligned labels (d105), +-20 ms. Ours: the plan's stop spans.
    python3 -I closures.py OURS_F.npy OURS_M.npy   (each with its .M.pkl plan beside it)"""
import sys, glob, pickle, numpy as np, pyworld as pw
from scipy.signal import resample_poly
STOPS = ['B', 'JH', 'T', 'D', 'T']          # boat, gently (g), gently (t), down, stream (t)
VOICED = {'B', 'JH', 'D'}

def measure(y, fs, spans):
    n = int(0.01 * fs); e = np.array([np.sqrt(np.mean(y[i:i + n] ** 2)) for i in range(0, len(y) - n, n // 2)])
    top = e.max(); y24 = resample_poly(y, 24000, fs) if fs != 24000 else y
    f0, t = pw.harvest(y24.astype(float), 24000, f0_floor=60, f0_ceil=1000, frame_period=5.0)
    out = []
    for a, b in spans:
        i0, i1 = int(a / 0.005), max(int(a / 0.005) + 1, int(b / 0.005))
        k0, k1 = int(a * 200), max(int(a * 200) + 1, int(b * 200))
        out.append((20 * np.log10(e[k0:k1].min() / top + 1e-9), float((f0[i0:i1] > 0).mean())))
    return out

def real(sex):
    rows = []
    for f in sorted(glob.glob('/home/claude/data/lr/%s[0-9].pkl' % sex)):
        d = pickle.load(open(f, 'rb')); ph = d['ph']
        sp = [(q[2] - 0.02, q[3] + 0.02) for q in ph if q[0] in ('B', 'JH', 'T', 'D') and q[1] >= 4]
        sp = [s for s, q in zip(sp, [q for q in ph if q[0] in ('B', 'JH', 'T', 'D') and q[1] >= 4])][:6]
        # boat's B, its final T (skipped: our plan carries it into JH), JH, gently T, down D, stream T
        labs = [q[0] for q in ph if q[0] in ('B', 'JH', 'T', 'D') and q[1] >= 4][:6]
        keep = [i for i, l in enumerate(labs) if not (l == 'T' and i == 1)]
        rows.append([measure(d['y'], 24000, sp)[i] for i in keep])
    return np.array(rows)

def ours(fn):
    y = np.load(fn); M = pickle.load(open(fn + '.M.pkl', 'rb'))
    return np.array([measure(y, 44100, [(s[1], s[2]) for s in M['stops']])])

for label, arr in (('real women', real('female')), ('ours, her', ours(sys.argv[1])),
                   ('real men', real('male')), ('ours, him', ours(sys.argv[2]))):
    med = np.median(arr, 0)
    print('%-11s' % label, '  '.join('%s %5.1f dB %3d%%' % (s, m[0], 100 * m[1]) for s, m in zip(STOPS, med)),
          '' if len(arr) == 1 else '(median of %d)' % len(arr))
