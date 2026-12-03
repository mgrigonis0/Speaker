"""d76: search the vibrato's shape (score.vibrato2) against VocalSet's men singing 'vibrato' (d76_men.json).
Per man: median rate, period CV, extent CV (within a note), onset, and the spread of depth across his notes (sd of ln
extent); target the fit men's median, tolerance their IQR (floors: rate 0.2 Hz, CVs 0.03, onset 0.03 s, ln sd 0.08).
Ours: d76_model.notes at the men's median depth. Loss: mean z^2. RULEBOOK random search: 4 chains (one from today),
jumps of 1-3 numbers, annealing, seeds fixed; winners re-checked on the held-out men and at the knob's default depth.
    python3 -I d76_search.py fit | check"""
import json, os, sys, random, time
import numpy as np
import multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FIT = ['male%d' % k for k in range(1, 9)]; HELD = ['male10', 'male11']
SPACE = {'VIB2_RATE': (4.5, 6.5), 'VIB2_LQ': (np.log(1.5), np.log(40.0)), 'VIB2_SINE': (0.0, 1.0),
         'VIB2_EXT_SD': (0.0, 0.8), 'VIB2_DELAY': (0.0, 0.4)}
TODAY = {'VIB2_RATE': 5.45, 'VIB2_LQ': float(np.log(2.8)), 'VIB2_SINE': 0.3, 'VIB2_EXT_SD': 0.6, 'VIB2_DELAY': 0.2}
STATS = ('rate', 'per_cv', 'ext_cv', 'onset', 'ext_lnsd'); FLOOR = {'rate': 0.2, 'per_cv': 0.03, 'ext_cv': 0.03, 'onset': 0.03, 'ext_lnsd': 0.08}
CHAINS = 4; STEPS = 10; SEED = 76


def stats(L):
    q = lambda k: float(np.nanmedian([r[k] for r in L]))
    return dict(rate=q('rate'), per_cv=q('per_cv'), ext_cv=q('ext_cv'), onset=q('onset'),
                ext_lnsd=float(np.std(np.log([r['ext'] for r in L]))), ext=q('ext'), n=len(L))


def men(singers, min_n=5):
    D = json.load(open(os.path.join(HERE, 'd76_men.json')))
    per = [stats(D[s]['vibrato']) for s in singers if len(D.get(s, {}).get('vibrato', [])) >= min_n]
    out = {}
    for k in STATS + ('ext',):
        v = np.array([p[k] for p in per]); q = np.percentile(v, [25, 50, 75])
        out[k] = (float(q[1]), float(max(q[2] - q[0], FLOOR.get(k, 0))))
    out['men'] = len(per)
    return out


def decode(u):
    p = dict(u); p['VIB2_Q'] = float(np.exp(p.pop('VIB2_LQ'))); return p


def evaluate(u, tgt):
    import d76_model as MM
    s = stats(MM.notes(decode(u), tgt['ext'][0]))
    z = {k: (s[k] - tgt[k][0]) / tgt[k][1] for k in STATS}
    return float(np.mean([v * v for v in z.values()])), {k: round(v, 3) for k, v in s.items()}


SCALE = 0.25


def _small():
    global SCALE
    SCALE = 0.1


def chain(args):
    k, tgt = args[:2]; rng = random.Random(SEED * 100 + k); names = list(SPACE)
    u = dict(args[2]) if len(args) > 2 else dict(TODAY) if k == 0 else {n: rng.uniform(*SPACE[n]) for n in names}
    loss, det = evaluate(u, tgt); best = (loss, dict(u), det); hist = [dict(u=u, loss=loss, s=det, kept=True)]
    for st in range(STEPS):
        temp = 0.5 * (1 - st / STEPS) + 1e-3; w = dict(u)
        for n in rng.sample(names, rng.randint(1, 3)):
            lo, hi = SPACE[n]; w[n] = min(hi, max(lo, w[n] + rng.gauss(0, SCALE * (hi - lo) * (0.4 + temp))))
        lw, dw = evaluate(w, tgt); keep = lw < loss or rng.random() < np.exp(-(lw - loss) / temp)
        hist.append(dict(u=w, loss=lw, s=dw, kept=bool(keep)))
        if keep: u, loss = w, lw
        if lw < best[0]: best = (lw, dict(w), dw)
        print('chain %d step %d loss %.3f best %.3f' % (k, st, lw, best[0]), flush=True)
    return dict(chain=k, hist=hist, best=dict(loss=best[0], u=best[1], p=decode(best[1]), s=best[2]))


if __name__ == '__main__':
    if sys.argv[1] == 'fit':
        tgt = men(FIT); print('target', tgt, flush=True)
        with mp.get_context('spawn').Pool(2) as pool:
            res = pool.map(chain, [(k, tgt) for k in range(CHAINS)], chunksize=1)
        best = sorted([r['best'] for r in res], key=lambda b: b['loss'])
        json.dump(dict(target=tgt, chains=res, best=best), open(os.path.join(HERE, 'd76_search.json'), 'w'), indent=1)
        for b in best: print(round(b['loss'], 3), {a: round(c, 3) for a, c in b['p'].items()}, b['s'])
    if sys.argv[1] == 'refine':
        # round 2: two chains from round 1's best and from a pure-sine probe (rate 5.2, ext sd 0.25, delay 0.15;
        # loss 2.67: steadier than the men), smaller jumps (SCALE 0.1), seeds 76xx+10/11
        globals()['SCALE'] = 0.1; R1 = json.load(open(os.path.join(HERE, 'd76_search.json'))); tgt = R1['target']
        probe = dict(VIB2_RATE=5.2, VIB2_LQ=float(np.log(2.8)), VIB2_SINE=1.0, VIB2_EXT_SD=0.25, VIB2_DELAY=0.15)
        with mp.get_context('spawn').Pool(2, initializer=_small) as pool:
            res = pool.map(chain, [(10, tgt, R1['best'][0]['u']), (11, tgt, probe)], chunksize=1)
        R1['refine'] = res; R1['best'] = sorted(R1['best'] + [r['best'] for r in res], key=lambda b: b['loss'])
        json.dump(R1, open(os.path.join(HERE, 'd76_search.json'), 'w'), indent=1)
        for b in R1['best'][:3]: print(round(b['loss'], 3), {a: round(c, 3) for a, c in b['p'].items()}, b['s'])
    if sys.argv[1] == 'check':
        S = json.load(open(os.path.join(HERE, 'd76_search.json'))); out = {}
        fitt = men(FIT); held = men(HELD, min_n=1)
        held = {k: ((held[k][0], fitt[k][1]) if k in STATS + ('ext',) else held[k]) for k in held}   # two men: the fit men's spread
        for name, u in [('today', TODAY)] + [('best%d' % i, b['u']) for i, b in enumerate(S['best'][:2])]:
            r = dict(p=decode(u), held=evaluate(u, held)[0])
            import d76_model as MM
            r['at_18c'] = stats(MM.notes(decode(u), 18.0))           # the knob's default depth: the shape still holds?
            out[name] = r; print(name, r, flush=True)
        json.dump(out, open(os.path.join(HERE, 'd76_check.json'), 'w'), indent=1)
