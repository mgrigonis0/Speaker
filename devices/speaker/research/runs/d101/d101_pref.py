"""d101: smarter darts (the user 05:37: "do something more intelligent with this method"): Bayesian preference search.
Two audible numbers of hers: her size (V2_FEM_S, 0.90-1.08: her tract 13.4-16.1 cm on a) and her voice weight (w: her
folds' rest gap x w, V2_GEO_XR1_F / XR2_F; 0.5 heavy / pressed .. 1.5 light / breathy; at w 0.4 / 1.0 / 1.6 her a's
H1-H2 is -3.8 / 1.7 / 6.6 dB). One A / B pair per round: A = the best so far, B = the most promising try.
  - a Gaussian-process preference model (probit on answers better / same / worse, "much" = stronger) learns a smooth
    liking over the two numbers from every answer, not only the last;
  - B maximises an optimistic guess (mean + 1.5 sd: try where it is likely better or still unknown), but at least
    ~2 just-noticeable steps from A on one number (round d100: smaller steps were inaudible) and at most 4 (a trust region);
  - man | woman on the same notes in every file; the man never changes (both numbers are hers).
    python3 -I d101_pref.py new           -> listen/p<N>_A.wav, p<N>_B.wav
    python3 -I d101_pref.py answer WORD    -> WORD: better / much_better / same / worse / much_worse (B against A)"""
import os, sys, json
import numpy as np
from scipy.stats import norm
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'd79'))
ST = os.path.join(HERE, 'pref.json')
RANGE = {'size': (0.90, 1.08, 1.0), 'weight': (0.5, 1.5, 1.0)}
JND = {'size': 0.025, 'weight': 0.2}           # ~3 % formant shift; ~2 dB H1-H2
KEYS = list(RANGE)
# the user 07:28: short, three words with many different sounds: bright jungle voices = b r ay t / jh ah ng g ah l /
# v oy s ih z (stops b t g, affricate jh, fricatives v s z, nasal ng, liquids r l, diphthongs ay oy, vowels ah ih)
TEXT = "bright jungle voices"
NOTES = [[57, .6], [55, .45], [53, .45], [57, .6], [55, 1.2]]   # 5 syllables
LS, SF, NOISE, TIE = 0.35, 1.0, 0.35, 0.25     # GP length scale (unit box), its spread, answer noise, "same" half-width
ANS = {'much_better': (1, 2.0), 'better': (1, 1.0), 'same': (0, 1.0), 'worse': (-1, 1.0), 'much_worse': (-1, 2.0)}


def unit(v): return np.array([(v[k] - RANGE[k][0]) / (RANGE[k][1] - RANGE[k][0]) for k in KEYS])
def real(u): return {k: round(float(RANGE[k][0] + u[i] * (RANGE[k][1] - RANGE[k][0])), 3) for i, k in enumerate(KEYS)}


def env_of(v):
    return {'V2_FEM_S': '%g' % v['size'], 'V2_GEO_XR1_F': '%g' % (0.0223 * v['weight']), 'V2_GEO_XR2_F': '%g' % (0.0604 * v['weight'])}


def posterior(obs, X):
    """MAP of the latent liking f at the points X (observed ones first) under the GP prior and the answers (Newton), with
    Laplace variances"""
    K = SF ** 2 * np.exp(-0.5 * ((X[:, None, :] - X[None, :, :]) ** 2).sum(-1) / LS ** 2) + 1e-6 * np.eye(len(X)); Ki = np.linalg.inv(K)
    f = np.zeros(len(X))
    for _ in range(60):
        g = -Ki @ f; H = -Ki.copy()
        for ia, ib, y, s in obs:
            d = f[ib] - f[ia]; sg = NOISE / s
            if y == 0:
                a1, a0 = (TIE - d) / sg, (-TIE - d) / sg; Z = max(norm.cdf(a1) - norm.cdf(a0), 1e-12)
                dl = (-norm.pdf(a1) + norm.pdf(a0)) / (Z * sg); h = -dl ** 2 + (-a1 * norm.pdf(a1) + a0 * norm.pdf(a0)) / (Z * sg ** 2)
            else:
                z = y * d / sg; Z = max(norm.cdf(z), 1e-12); r = norm.pdf(z) / Z
                dl = y * r / sg; h = -(r * (z + r)) / sg ** 2
            g[ib] += dl; g[ia] -= dl
            H[ib, ib] += h; H[ia, ia] += h; H[ia, ib] -= h; H[ib, ia] -= h
        step = np.linalg.solve(H, g); f = f - step
        if np.abs(step).max() < 1e-6: break
    var = np.clip(np.diag(np.linalg.inv(-H)), 1e-9, None)
    return f, np.sqrt(var)


def load():
    return json.load(open(ST)) if os.path.exists(ST) else dict(points=[{k: RANGE[k][2] for k in KEYS}], obs=[], rounds=[])


def render(v, fn):
    import d79_listen as L
    from scipy.io import wavfile
    L.TEXT = TEXT; L.NOTES = NOTES
    a, sr = L.sing(dict(os.environ, V2_BODY='male'), '/tmp/d101m.npy'); b, _ = L.sing(dict(os.environ, V2_BODY='female', **env_of(v)), '/tmp/d101f.npy')
    y = np.concatenate([a / np.abs(a).max(), np.zeros(int(0.6 * sr)), b / np.abs(b).max()]) * 0.5
    wavfile.write(fn, sr, (y * 32767).astype(np.int16))


def choose(s):
    P = np.array([unit(p) for p in s['points']]); g = np.linspace(0, 1, 21); G = np.array([[a, b] for a in g for b in g])
    X = np.vstack([P, G]); obs = [(o['a'], o['b'], o['y'], o['s']) for o in s['obs']]
    f, sd = posterior(obs, X); ia = int(np.argmax(f[:len(P)])); A = P[ia]
    jn = np.array([JND[k] / (RANGE[k][1] - RANGE[k][0]) for k in KEYS]); steps = np.abs(G - A) / jn
    ok = (steps.max(1) >= 2.0) & (steps.max(1) <= 4.0)
    ucb = np.where(ok, f[len(P):] + 1.5 * sd[len(P):], -9e9); ib = int(np.argmax(ucb))
    return ia, G[ib], f, sd, len(P)


if __name__ == '__main__':
    s = load()
    if sys.argv[1] == 'new':
        ia, ub, f, sd, nP = choose(s); A = s['points'][ia]; B = real(ub); r = len(s['rounds']) + 1
        render(A, os.path.join(HERE, 'listen', 'p%d_A.wav' % r)); render(B, os.path.join(HERE, 'listen', 'p%d_B.wav' % r))
        s['rounds'].append(dict(round=r, A=A, ia=ia, B=B, answer=None)); json.dump(s, open(ST, 'w'), indent=1)
        print('round', r, 'A', A, 'B', B)
    elif sys.argv[1] == 'rerender':     # the same pair, the line changed
        rd = s['rounds'][-1]; r = rd['round']
        render(rd['A'], os.path.join(HERE, 'listen', 'p%d_A.wav' % r)); render(rd['B'], os.path.join(HERE, 'listen', 'p%d_B.wav' % r)); print('ok', rd)
    elif sys.argv[1] == 'answer':
        rd = s['rounds'][-1]; y, st = ANS[sys.argv[2]]; s['points'].append(rd['B']); ib = len(s['points']) - 1
        s['obs'].append(dict(a=rd['ia'], b=ib, y=y, s=st)); rd['answer'] = sys.argv[2]; rd['words'] = ' '.join(sys.argv[3:])
        json.dump(s, open(ST, 'w'), indent=1)
        P = np.array([unit(p) for p in s['points']]); f, sd = posterior([(o['a'], o['b'], o['y'], o['s']) for o in s['obs']], P)
        print('best so far', s['points'][int(np.argmax(f))], 'liking', np.round(f, 2).tolist())
