"""d75: search LINE_FINAL / LINE_HILOUD (score.line_gain) so that our line shape matches the fit men's (d75_men.json):
loss = sum over (st: dB per semitone, last: the line's last note) of ((ours - men median) / men IQR)^2, the 'all' fit
(three excerpts, one offset per song). Duration and stress are not targets: our short-note deficit is the l's share of a
short note (consonant timing, measured: pure vowels show none), not the breath. The RULEBOOK's random search: 3 chains
(one from off), random jumps of one or both numbers, annealing; seeds fixed. Re-checks: held-out men, the user's line.
    python3 -I d75_search.py fit | check"""
import json, os, sys, random, time
import numpy as np
import multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FIT = ['male%d' % k for k in range(1, 9)]; HELD = ['male10', 'male11']
SPACE = {'LINE_FINAL': (0.0, 5.0), 'LINE_HILOUD': (0.0, 0.6)}; TODAY = {'LINE_FINAL': 0.0, 'LINE_HILOUD': 0.0}
CHAINS = 3; STEPS = 6; SEED = 75; KEYS = ('st', 'last')


def men(singers):
    D = json.load(open(os.path.join(HERE, 'd75_men.json')))
    out = {}
    for k in KEYS:
        v = np.array([D[s]['all'][k] for s in singers if s in D]); q = np.percentile(v, [25, 50, 75])
        out[k] = (float(q[1]), float(max(q[2] - q[0], 0.1)))
    return out


def evaluate(p, tgt):
    import d75_model as MM
    co, rows = MM.coefficients(p)
    z = {k: (co['all'][k] - tgt[k][0]) / tgt[k][1] for k in KEYS}
    return float(sum(v * v for v in z.values())), {k: round(co['all'][k], 3) for k in co['all']}


def chain(args):
    k, tgt = args; rng = random.Random(SEED * 100 + k); names = list(SPACE)
    u = dict(TODAY) if k == 0 else {n: rng.uniform(*SPACE[n]) for n in names}
    loss, det = evaluate(u, tgt); best = (loss, dict(u), det); hist = [dict(u=u, loss=loss, co=det, kept=True)]
    for s in range(STEPS):
        temp = 0.5 * (1 - s / STEPS) + 1e-3; w = dict(u)
        for n in rng.sample(names, rng.randint(1, 2)):
            lo, hi = SPACE[n]; w[n] = min(hi, max(lo, w[n] + rng.gauss(0, 0.3 * (hi - lo) * (0.4 + temp))))
        lw, dw = evaluate(w, tgt); keep = lw < loss or rng.random() < np.exp(-(lw - loss) / temp)
        hist.append(dict(u=w, loss=lw, co=dw, kept=bool(keep)))
        if keep: u, loss = w, lw
        if lw < best[0]: best = (lw, dict(w), dw)
        print('chain %d step %d loss %.3f best %.3f %s' % (k, s, lw, best[0], {a: round(b, 2) for a, b in w.items()}), flush=True)
    return dict(chain=k, hist=hist, best=dict(loss=best[0], p=best[1], co=best[2]))


if __name__ == '__main__':
    if sys.argv[1] == 'fit':
        tgt = men(FIT)
        with mp.get_context('spawn').Pool(2) as pool:
            res = pool.map(chain, [(k, tgt) for k in range(CHAINS)], chunksize=1)
        best = sorted([r['best'] for r in res], key=lambda b: b['loss'])
        json.dump(dict(target=tgt, chains=res, best=best), open(os.path.join(HERE, 'd75_search.json'), 'w'), indent=1)
        for b in best: print(round(b['loss'], 3), b['p'], b['co'])
    if sys.argv[1] == 'check':
        S = json.load(open(os.path.join(HERE, 'd75_search.json'))); held = men(HELD); out = {}
        for name, p in [('today', TODAY), ('best', S['best'][0]['p'])]:
            out[name] = dict(p=p, held=evaluate(p, held)[0]); print(name, out[name], flush=True)
        json.dump(out, open(os.path.join(HERE, 'd75_check.json'), 'w'), indent=1)
