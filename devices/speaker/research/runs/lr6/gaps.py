"""lr6: how long each closure stays quiet, ours vs the real singers. Per stop of the start line: the run of 5 ms frames
around the deepest dip (within +-120 ms of the label) that stay 20 dB under the loudest 20 ms of the 200 ms before it.
    python3 -I gaps.py OURS.npy SEX   (the plan OURS.npy.M.pkl beside it)"""
import sys, glob, pickle, numpy as np
NAMES = ['b (boat)', 'j (gently)', 't (gently)', 'd (down)', 't (stream)']

def gap(y, fs, a, b, w=0.12, drop=20.0):
    n = int(0.005 * fs); e = np.array([np.mean(y[i:i + n] ** 2) for i in range(0, len(y) - n, n)]) + 1e-20
    k0, k1 = max(0, int((a - w) / 0.005)), int((b + w) / 0.005); k = k0 + int(np.argmin(e[k0:k1]))
    ref = e[max(0, k - 40):k].max(); thr = ref * 10 ** (-drop / 10)
    i = k
    while i > 0 and e[i - 1] < thr: i -= 1
    j = k
    while j < len(e) - 1 and e[j + 1] < thr: j += 1
    return 5 * (j - i + 1) * (e[k] < thr), 10 * np.log10(e[k] / ref)

def real(sex):
    out = []
    for f in sorted(glob.glob('/home/claude/data/lr/%s[0-9].pkl' % sex)):
        ph = pickle.load(open(f, 'rb'))['ph']; y = pickle.load(open(f, 'rb'))['y']
        pick = [next(q for q in ph if q[0] == 'B' and q[1] == 4), next(q for q in ph if q[0] == 'JH'),
                next(q for q in ph if q[0] == 'T' and q[1] == 5), next(q for q in ph if q[0] == 'D' and q[1] == 6),
                next(q for q in ph if q[0] == 'T' and q[1] == 8)]
        out.append([gap(y, 24000, q[2], q[3]) for q in pick])
    return np.array(out)

y = np.load(sys.argv[1]); M = pickle.load(open(sys.argv[1] + '.M.pkl', 'rb')); st = M['stops']
ours = [gap(y, 44100, s[1], s[2]) for s in st]
R = real(sys.argv[2])
print('%-12s %22s %22s' % ('', 'real %s (median, range)' % sys.argv[2], 'ours'))
for i, nm in enumerate(NAMES):
    g = R[:, i, 0]; d = R[:, i, 1]
    print('%-12s %4.0f ms (%3.0f-%3.0f) %5.1f dB    %4.0f ms %5.1f dB' % (nm, np.median(g), g.min(), g.max(), np.median(d), ours[i][0], ours[i][1]))
