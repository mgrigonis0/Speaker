"""d80: the high-note opening rule for her (score.jaw_posture: OPEN_K, OPEN_JAW_MAX, OPEN_ABOVE), searched against
VocalSet's women's vowels across pitch (d78_singers.json). As d74 for the men: per vowel and test note, how far F1 / F2
move (log) from each woman's own notes on MIDI 60-64 (their lowest common notes); the fit women's (1-7) median, IQR as tolerance (floor 0.04).
Ours: V2_BODY=female (her new folds, d79), held vowels (d74_model), base MIDI 62. The jaw-tongue coordination
(JAWC_T / JAWC_L) stays the man's: one brain. Round 1 (three numbers; search_r1_partial.log) stalled at 5.75-5.81
against today's 6.9: with the tongue compensating 0.79 of the jaw, no jaw opening lifts her i / u F1 to the note (the
women's F1 doubles from C4 to F#5). Round 2 adds JAWC_N: the tongue's compensation for the note's extra jaw only (the
Knob's jaw keeps JAWC_T), to be checked on the men afterwards (one brain). RULEBOOK random search: 3 chains (one from today's numbers), jumps of
1-3, annealing, seeds fixed.   python3 -I d80_search.py fit | check"""
import json, os, sys, random
import numpy as np
import multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__)); D78 = os.path.join(HERE, '..', 'd78')
FIT = ['female%d' % k for k in range(1, 8)]; HELD = ['female8', 'female9']
BASE = (60, 64); BASE_SING = 62; TEST = [66, 68, 70, 72, 74, 76, 78]; VOWELS = 'aeiou'
SPACE = {'OPEN_K': (0.7, 1.8), 'OPEN_JAW_MAX': (0.6, 2.5), 'OPEN_ABOVE': (0.8, 2.0), 'JAWC_N': (0.0, 1.0)}
TODAY = {'OPEN_K': 1.426, 'OPEN_JAW_MAX': 1.735, 'OPEN_ABOVE': 1.753, 'JAWC_N': 0.792}
CHAINS = 3; STEPS = 10; SEED = 80


def curves(singers, test=TEST, min_n=3):
    D = json.load(open(os.path.join(D78, 'd78_singers.json')))
    per = {v: {m: [] for m in test} for v in VOWELS}
    for s in singers:
        for v in VOWELS:
            pts = {int(m): np.array(x[:2]) for m, x in D.get(s, {}).get(v, {}).items() if np.all(np.isfinite(x[:2]))}
            b = [pts[m] for m in pts if BASE[0] <= m <= BASE[1]]
            if len(b) < 2: continue
            lb = np.median(np.log(b), 0)
            for m in test:
                near = [pts[q] for q in (m - 1, m, m + 1) if q in pts]
                if near: per[v][m].append(np.median(np.log(near), 0) - lb)
    out = {}
    for v in VOWELS:
        out[v] = {}
        for m in test:
            L = np.array(per[v][m])
            if len(L) >= min_n:
                q = np.percentile(L, [25, 50, 75], 0)
                out[v][m] = (q[1][0], q[1][1], max(q[2][0] - q[0][0], 0.04), max(q[2][1] - q[0][1], 0.04), len(L))
    return out


def decode(u):
    p = dict(u)
    if p['OPEN_ABOVE'] < 1.0: p['OPEN_ABOVE'] = 0.0
    return p


_M = None


def _init():
    global _M
    os.environ['V2_BODY'] = 'female'
    sys.path.insert(0, os.path.join(HERE, '..', 'd74'))
    import d74_model as M
    M.set_vowel_map({'a': 'aa', 'e': 'eh', 'i': 'ii', 'o': 'oo', 'u': 'uu'}); _M = M


def evaluate(p, cv, test=TEST):
    _M.set_params({**p, 'SINGJAW': 0.0}); terms = []; det = {}
    for v in VOWELS:
        b = _M.point(v, BASE_SING)
        if b is None: return 1e9, {'fail': v}
        lb = np.log(b[:2])
        for m in test:
            if m not in cv[v]: continue
            r = _M.point(v, m)
            if r is None: terms += [25.0, 25.0]; continue
            d = np.log(r[:2]) - lb; c = cv[v][m]
            terms += [min(((d[0] - c[0]) / c[2]) ** 2, 25.0), min(((d[1] - c[1]) / c[3]) ** 2, 25.0)]
            det['%s%d' % (v, m)] = [round(float(x), 3) for x in (d[0], c[0], d[1], c[1])]
    return float(np.mean(terms)), det


def chain(args):
    k, cv = args[:2]; rng = random.Random(SEED * 100 + k); names = list(SPACE)
    u = dict(TODAY) if k == 0 else {n: rng.uniform(*SPACE[n]) for n in names}
    loss, det = evaluate(decode(u), cv); best = (loss, dict(u), det); hist = [dict(u=u, loss=loss, kept=True)]
    for st in range(STEPS):
        temp = 0.5 * (1 - st / STEPS) + 1e-3; w = dict(u)
        for n in rng.sample(names, rng.randint(1, 3)):
            lo, hi = SPACE[n]; w[n] = min(hi, max(lo, w[n] + rng.gauss(0, 0.25 * (hi - lo) * (0.4 + temp))))
        lw, dw = evaluate(decode(w), cv); keep = lw < loss or rng.random() < np.exp(-(lw - loss) / temp)
        hist.append(dict(u=w, loss=lw, kept=bool(keep)))
        if keep: u, loss = w, lw
        if lw < best[0]: best = (lw, dict(w), dw)
        print('chain %d step %d loss %.3f best %.3f' % (k, st, lw, best[0]), flush=True)
    return dict(chain=k, hist=hist, best=dict(loss=best[0], u=best[1], p=decode(best[1]), det=best[2]))


if __name__ == '__main__':
    if sys.argv[1] == 'fit':
        cv = curves(FIT)
        with mp.get_context('spawn').Pool(2, initializer=_init) as pool:
            res = pool.map(chain, [(k, cv) for k in range(CHAINS)], chunksize=1)
        best = sorted([r['best'] for r in res], key=lambda b: b['loss'])
        json.dump(dict(curves={v: {str(m): c for m, c in d.items()} for v, d in cv.items()}, chains=res, best=best),
                  open(os.path.join(HERE, 'd80_search.json'), 'w'), indent=1)
        for b in best: print(round(b['loss'], 3), {a: round(c, 3) for a, c in b['p'].items()})
    if sys.argv[1] == 'check':
        _init(); S = json.load(open(os.path.join(HERE, 'd80_search.json'))); cf = curves(FIT); ch = curves(HELD, min_n=2)
        ch = {v: {m: (c[0], c[1], cf[v][m][2], cf[v][m][3], c[4]) for m, c in d.items() if m in cf[v]} for v, d in ch.items()}
        out = {}
        for name, p in [('today', decode(TODAY))] + [('best%d' % i, b['p']) for i, b in enumerate(S['best'][:2])]:
            out[name] = dict(p=p, held=evaluate(p, ch)[0]); print(name, out[name], flush=True)
        json.dump(out, open(os.path.join(HERE, 'd80_check.json'), 'w'), indent=1)
