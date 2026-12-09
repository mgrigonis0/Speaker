"""lr6: what fills a real closure: a voice bar (energy below 400 Hz, the vowel's upper bands gone) or the room's echo
(the vowel's own spectrum, decaying). Per stop: low share (<400 Hz / all, dB) in the closure's middle vs in the 50 ms of
vowel before it, and the level 10 / 30 / 50 ms into the closure re that vowel.
    python3 -I fill.py OURS_F.npy"""
import sys, glob, pickle, numpy as np
from scipy.signal import resample_poly

def bands(x, fs):
    X = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2; f = np.fft.rfftfreq(len(x), 1 / fs)
    return X[(f > 60) & (f < 400)].sum(), X[(f > 1000) & (f < 5000)].sum(), X[f > 60].sum()

def one(y, fs, a, b, w=0.12):
    # the closure located by the signal: the quietest 20 ms within +-w of the label (labels are coarse)
    n = int(0.02 * fs); h = n // 4; i0 = max(0, int((a - w) * fs)); i1 = int((b + w) * fs)
    e = np.array([np.mean(y[i:i + n] ** 2) for i in range(i0, i1 - n, h)]); k = i0 + int(np.argmin(e)) * h
    m = y[k:k + n]; lm, hm, tm = bands(m, fs)
    loud = max(np.mean(y[i:i + n] ** 2) for i in range(max(0, k - int(0.2 * fs)), k, h))      # the vowel before, its loudest 20 ms
    jv = max(range(max(0, k - int(0.2 * fs)), k, h), key=lambda i: np.mean(y[i:i + n] ** 2)); lv, hv, tv = bands(y[jv:jv + n], fs)
    lev = [10 * np.log10(np.mean(m ** 2) / loud), 1000 * (k - jv) / fs, 10 * np.log10(lm / tm)]
    return 10 * np.log10(hv / tv), 10 * np.log10(hm / tm + 1e-12), lev

def show(label, rows):
    r = np.array([[x[0], x[1]] + list(x[2]) for x in rows])
    m = np.median(r, 0)
    print('%-26s vowel hi-band %5.1f dB, closure hi-band %5.1f dB; dip re vowel %5.1f dB, %4.0f ms after its peak, dip low-band share %5.1f dB' % (label, *m))

W = {'B': [], 'D': [], 'T': []}
for f in sorted(glob.glob('/home/claude/data/lr/female[0-9].pkl')):
    d = pickle.load(open(f, 'rb')); ph = d['ph']
    for q in ph:
        if q[0] == 'B' and q[1] == 4: W['B'].append(one(d['y'], 24000, q[2], q[3]))
        if q[0] == 'D' and q[1] == 6: W['D'].append(one(d['y'], 24000, q[2], q[3]))
        if q[0] == 'T' and q[1] == 5: W['T'].append(one(d['y'], 24000, q[2], q[3]))
for k in W: show('real women %s (%d)' % (k, len(W[k])), W[k])
y = np.load(sys.argv[1]); M = pickle.load(open(sys.argv[1] + '.M.pkl', 'rb')); st = M['stops']
for k, i in (('B', 0), ('D', 3), ('T', 2)): show('ours, her %s' % k, [one(y, 44100, st[i][1], st[i][2])])
