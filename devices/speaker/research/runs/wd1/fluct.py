"""wd1: how much the tone moves inside held vowels, ours against real singers of the same song: dB rms by speed (Hz) and by frequency band; and how
deep the fine shape across frequency is. python3 fluct.py SEX RENDER.wav.."""
import sys, numpy as np
import why as W, near as NR, soundfile as sf, scipy.ndimage as nd, scipy.signal as ss
from phsets import VOW
g = lambda S, w: nd.gaussian_filter1d(S, w, axis=0); BD = [(100, 1000), (1000, 2000), (2000, 3500), (3500, 5500), (5500, 8000)]; SP = [('1-4 Hz', 12, 40), ('4-8', 6, 12), ('8-16', 3, 6), ('16-40', 1, 3)]; h = 44100 / 2048
def st(S, L, f0):
    O = {k: [] for k, *_ in SP}; C = []; F0 = []
    i = 0
    while i < len(L):
        j = i
        while j < len(L) and L[j] == L[i]: j += 1
        if L[i] in VOW and j - i >= 40 and (f0[i:j] > 0).mean() > .9:
            a, b = i + 8, j - 8; X = S[a:b]
            for k, lo, hi in SP: q = g(X, lo) - g(X, hi); O[k].append([np.sqrt((q[:, int(p / h):int(r / h)] ** 2).mean()) for p, r in BD])
            Y = X.mean(0)[5:370]; Y = Y - nd.gaussian_filter1d(Y, 40); C.append([np.sqrt((Y[int(p / h) - 5 if p > 100 else 0:int(r / h) - 5] ** 2).mean()) for p, r in BD])
            l = 1200 * np.log2(np.maximum(f0[a:b], 50)); q = g(l[:, None], 1) - g(l[:, None], 6); F0.append(q.std())
        i = j
    return np.array([np.mean(O[k], 0) for k, *_ in SP] + [np.mean(C, 0)]), np.mean(F0)
if __name__ == '__main__':
    sex = sys.argv[1]; R = W.refs(sex); Q = [st(W.norm(r['s'], r['f'] > 0), r['l'], r['f']) for r in R.values()]; M = np.array([q[0] for q in Q]); med = np.median(M, 0); lo, hi = M.min(0), M.max(0)
    print('%-10s' % '', ''.join('%22s' % ('%.1f-%.1fk' % (a / 1e3, b / 1e3)) for a, b in BD)); 
    print('real singers, median (range)'); names = [k for k, *_ in SP] + ['shape']
    for n, a, b, c in zip(names, med, lo, hi): print('%-10s' % n, ''.join('%22s' % ('%.2f (%.2f-%.2f)' % t) for t in zip(a, b, c)))
    print('fast pitch wobble, cents: real %.1f (%.1f-%.1f)' % (np.median([q[1] for q in Q]), min(q[1] for q in Q), max(q[1] for q in Q)))
    for f in sys.argv[2:]:
        x, sr = sf.read(f); f0, S, A = W.ana(x, sr); S = W.norm(10 * np.log10(S + 1e-14), f0 > 0); m, p = st(S, W.lab5(NR.align(f), len(f0)), f0); print(f[-30:], 'pitch wobble %.1f' % p)
        for n, a in zip(names, m): print('%-10s' % n, ''.join('%22.2f' % t for t in a))
