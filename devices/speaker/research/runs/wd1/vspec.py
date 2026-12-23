"""wd1: the tone of each vowel of Row in 250 Hz steps (dB re the vowel's 0.1-1 kHz power), ours against real singers. python3 vspec.py SEX RENDER.wav.."""
import sys, numpy as np, why as W, near as NR, soundfile as sf
sex = sys.argv[1]; R = W.refs(sex); h = 44100 / 2048; E = np.arange(750, 6001, 350)
def prof(S, L, p):
    P = 10 ** (S[L == p] / 10); i = np.arange(P.shape[1]) * h; lo = P[:, (i > 100) & (i < 1000)].sum(1); g = lo > np.median(lo) * .3; P = P[g] / lo[g, None]; return np.array([10 * np.log10(P[:, (i >= a) & (i < a + 350)].sum(1).mean()) for a in E])
o = []
for f in sys.argv[2:]: x, sr = sf.read(f); f0, S, A = W.ana(x, sr); o.append((f, 10 * np.log10(S + 1e-14), W.lab5(NR.align(f), len(f0))))
print('kHz mid      ' + ' '.join('%5.1f' % ((a + 175) / 1e3) for a in E))
for p in 'OW AO EH AH IY AW R L N Y'.split():
    X = np.array([prof(r['s'], r['l'], p) for r in R.values()]); m = np.median(X, 0); s = X.std(0); print('%-3s real     ' % p + ' '.join('%5.0f' % v for v in m)); print('    range    ' + ' '.join('%5.0f' % v for v in s))
    for f, S, L in o: q = prof(S, L, p) - m; print('    ours-real' + ' '.join('%+5.0f' % v if abs(v) < 2 * t else '%+4.0f*' % v for v, t in zip(q, s)))
