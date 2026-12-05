"""d83: her tract's two proportions (score.body_kw: V2_FEM_X the horizontal / oral ratio, V2_FEM_Y the vertical /
pharynx ratio, both re the man) searched against VocalSet's women's vowel formants on their lowest common notes
(d78_singers.json, MIDI 59-62; women 1-7 fit, 8-9 held out). Bounds from Story, Vorperian et al. 2018's segment ratios
(women / men: lower pharynx 0.81, upper pharynx 0.86, oral 0.95, lips 0.98; +-1 sd of VTL ~ +-6 %): X 0.88-1.02,
Y 0.74-0.92. The high-note opening is off here (OPEN_K 0: on these notes the women keep i / u closed, d80), so the tract
alone is judged. Loss: mean z^2 of log F1, F2, F3 over the five vowels (tolerance = the women's IQR in log, floor 0.04).
RULEBOOK random search: 3 chains (one from today: Vorperian 2011's 0.956 / 0.767), jumps, annealing, seeds fixed.
    python3 -I d83_search.py fit | check"""
import json, os, sys, random
import numpy as np
import multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__)); D78 = os.path.join(HERE, '..', 'd78')
FIT = ['female%d' % k for k in range(1, 8)]; HELD = ['female8', 'female9']
BAND = (59, 62); NOTES = [59, 62]; VOWELS = 'aeiou'
SPACE = {'FEM_X': (0.88, 1.02), 'FEM_Y': (0.74, 0.92)}; TODAY = {'FEM_X': 8.11 / 8.48, 'FEM_Y': 5.09 / 6.64}
CHAINS = 3; STEPS = 10; SEED = 83


def women(singers, min_n=3):
    D = json.load(open(os.path.join(D78, 'd78_singers.json'))); out = {}
    for v in VOWELS:
        per = []
        for s in singers:
            pts = [np.log(x[:3]) for m, x in D.get(s, {}).get(v, {}).items() if BAND[0] <= int(m) <= BAND[1] and np.all(np.isfinite(x[:3]))]
            if pts: per.append(np.median(pts, 0))
        if len(per) >= min_n:
            q = np.percentile(per, [25, 50, 75], 0); out[v] = (q[1].tolist(), np.maximum(q[2] - q[0], 0.04).tolist(), len(per))
    return out


_M = None


def _init():
    global _M
    os.environ['V2_BODY'] = 'female'
    sys.path.insert(0, os.path.join(HERE, '..', 'd74')); sys.path.insert(0, D78)
    import d74_model as M, d78_measure as MS
    M.set_vowel_map({'a': 'aa', 'e': 'eh', 'i': 'ii', 'o': 'oo', 'u': 'uu'}); M.MS78 = MS; _M = M


def ours(u):
    os.environ['V2_FEM_X'] = '%.5f' % u['FEM_X']; os.environ['V2_FEM_Y'] = '%.5f' % u['FEM_Y']
    _M.SC._BODYKW.clear(); _M.set_params({'OPEN_K': 0.0, 'SINGJAW': 0.0}); out = {}
    for v in VOWELS:
        pts = []
        for m in NOTES:
            y, sr = _M.sing(v, m); r = _M.MS78.measure(y, sr, 5500.0)
            if r:
                k = max(r, key=lambda q: r[q][-1]); pts.append(np.log(r[k][:3]))
        if pts: out[v] = np.median(pts, 0).tolist()
    return out


def evaluate(u, tgt):
    m = ours(u); z = []
    for v, (med, tol, n) in tgt.items():
        if v not in m: z += [25.0] * 3; continue
        z += [min(((m[v][j] - med[j]) / tol[j]) ** 2, 25.0) for j in range(3)]
    return float(np.mean(z)), {v: np.round(np.exp(x)).tolist() for v, x in m.items()}


def chain(args):
    k, tgt = args[:2]; rng = random.Random(SEED * 100 + k); names = list(SPACE)
    u = dict(TODAY) if k == 0 else {n: rng.uniform(*SPACE[n]) for n in names}
    loss, det = evaluate(u, tgt); best = (loss, dict(u), det); hist = [dict(u=u, loss=loss, kept=True)]
    for st in range(STEPS):
        temp = 0.5 * (1 - st / STEPS) + 1e-3; w = dict(u)
        for n in rng.sample(names, rng.randint(1, 2)):
            lo, hi = SPACE[n]; w[n] = min(hi, max(lo, w[n] + rng.gauss(0, 0.25 * (hi - lo) * (0.4 + temp))))
        lw, dw = evaluate(w, tgt); keep = lw < loss or rng.random() < np.exp(-(lw - loss) / temp)
        hist.append(dict(u=w, loss=lw, kept=bool(keep)))
        if keep: u, loss = w, lw
        if lw < best[0]: best = (lw, dict(w), dw)
        print('chain %d step %d loss %.3f best %.3f' % (k, st, lw, best[0]), flush=True)
    return dict(chain=k, hist=hist, best=dict(loss=best[0], u=best[1], det=best[2]))


if __name__ == '__main__':
    if sys.argv[1] == 'fit':
        tgt = women(FIT)
        with mp.get_context('spawn').Pool(2, initializer=_init) as pool:
            res = pool.map(chain, [(k, tgt) for k in range(CHAINS)], chunksize=1)
        best = sorted([r['best'] for r in res], key=lambda b: b['loss'])
        json.dump(dict(target=tgt, chains=res, best=best), open(os.path.join(HERE, 'd83_search.json'), 'w'), indent=1)
        for b in best: print(round(b['loss'], 3), b['u'])
    if sys.argv[1] == 'check':
        _init(); S = json.load(open(os.path.join(HERE, 'd83_search.json'))); fitt = women(FIT)
        held = {v: (x[0], fitt[v][1], x[2]) for v, x in women(HELD, 1).items() if v in fitt}; out = {}
        for name, u in [('today', TODAY)] + [('best%d' % i, b['u']) for i, b in enumerate(S['best'][:2])]:
            l, d = evaluate(u, held); out[name] = dict(u=u, held=l, formants=d); print(name, round(l, 3), u, flush=True)
        json.dump(out, open(os.path.join(HERE, 'd83_check.json'), 'w'), indent=1)
