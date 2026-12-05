"""d79: her vocal folds (v2.geo_params, the female end) searched against VocalSet's women's voice quality (d78).
Targets: H1-A3 (tilt), CPP (breath noise) and H1-H2 on a, e, o (i / u left out: their F1 sits on H1 and our close vowels
over-open, d78), women's low (55-62) and high (65-72) bands; median of the fit women (1-7; 8-9 held out), tolerance their
IQR (floor 2 dB). Ours: d78_model.py in a fresh process with V2_BODY=female and the fold numbers as environment.
Searched: rest gaps XR1 / XR2 (cm; incomplete closure), CHINK (the posterior gap's share), PHI (deg, the lower / upper
edge phase lag), SKEW (the pulse's skew). RULEBOOK random search: 3 chains (one from today), jumps of 1-3, annealing,
seeds fixed.   python3 -I d79_search.py fit | check"""
import json, os, sys, random, subprocess
import numpy as np
import multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__)); D78 = os.path.join(HERE, '..', 'd78')
FIT = ['female%d' % k for k in range(1, 8)]; HELD = ['female8', 'female9']
SPACE = {'XR1': (0.01, 0.09), 'XR2': (0.02, 0.12), 'CHINK': (0.0, 2.5), 'PHI': (30.0, 90.0), 'SKEW': (0.0, 0.5)}
TODAY = {'XR1': 0.03, 'XR2': 0.05, 'CHINK': 0.3, 'PHI': 50.0, 'SKEW': 0.2}
VOW = 'aeo'; MIDS = [57, 60, 62, 66, 69, 72]; BANDS = {'low': (55, 62), 'high': (65, 72)}; KEYS = {'H1H2': 3, 'H1A3': 4, 'CPP': 5}
CHAINS = 4; STEPS = 10; SEED = 79


def band(d, lo, hi, j):
    v = [x[j] for m, x in d.items() if lo <= int(m) <= hi and np.isfinite(x[j])]
    return float(np.median(v)) if v else np.nan


def women(singers):
    D = json.load(open(os.path.join(D78, 'd78_singers.json'))); out = {}
    for v in VOW:
        for b, (lo, hi) in BANDS.items():
            for k, j in KEYS.items():
                per = [band(D[s].get(v, {}), lo, hi, j) for s in singers]; per = [p for p in per if np.isfinite(p)]
                if len(per) >= 2:
                    q = np.percentile(per, [25, 50, 75]); out['%s.%s.%s' % (v, b, k)] = (float(q[1]), float(max(q[2] - q[0], 2.0)))
    return out


def ours(u):
    e = dict(os.environ, V2_BODY='female')
    for k, v in u.items(): e['V2_GEO_' + k] = '%.5f' % v
    r = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'd79_model.py'), ','.join(map(str, MIDS)), '5500', VOW],
                       env=e, capture_output=True, text=True)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        return {}


def evaluate(u, tgt):
    m = ours(u); z = []; det = {}
    for key, (med, tol) in tgt.items():
        v, b, k = key.split('.'); val = band(m.get(v, {}), *BANDS[b], KEYS[k]) if v in m else np.nan
        det[key] = None if not np.isfinite(val) else round(val, 1)
        z.append(min(((val - med) / tol) ** 2, 25.0) if np.isfinite(val) else 25.0)
    return float(np.mean(z)), det


def chain(args):
    k, tgt = args[:2]; rng = random.Random(SEED * 100 + k); names = list(SPACE)
    u = dict(args[2]) if len(args) > 2 else dict(TODAY) if k == 0 else {n: rng.uniform(*SPACE[n]) for n in names}
    loss, det = evaluate(u, tgt); best = (loss, dict(u), det); hist = [dict(u=u, loss=loss, det=det, kept=True)]
    for st in range(STEPS):
        temp = 0.5 * (1 - st / STEPS) + 1e-3; w = dict(u)
        for n in rng.sample(names, rng.randint(1, 3)):
            lo, hi = SPACE[n]; w[n] = min(hi, max(lo, w[n] + rng.gauss(0, 0.25 * (hi - lo) * (0.4 + temp))))
        lw, dw = evaluate(w, tgt); keep = lw < loss or rng.random() < np.exp(-(lw - loss) / temp)
        hist.append(dict(u=w, loss=lw, det=dw, kept=bool(keep)))
        if keep: u, loss = w, lw
        if lw < best[0]: best = (lw, dict(w), dw)
        print('chain %d step %d loss %.3f best %.3f' % (k, st, lw, best[0]), flush=True)
    return dict(chain=k, hist=hist, best=dict(loss=best[0], u=best[1], det=best[2]))


if __name__ == '__main__':
    if sys.argv[1] == 'fit':
        tgt = women(FIT)
        with mp.get_context('spawn').Pool(2) as pool:
            res = pool.map(chain, [(k, tgt) for k in range(CHAINS)], chunksize=1)
        best = sorted([r['best'] for r in res], key=lambda b: b['loss'])
        json.dump(dict(target=tgt, chains=res, best=best), open(os.path.join(HERE, 'd79_search.json'), 'w'), indent=1)
        for b in best: print(round(b['loss'], 3), {a: round(c, 3) for a, c in b['u'].items()})
    if sys.argv[1] == 'fit2':
        # round 2: round 1's best sat on the chink's bound (1.2): the bound raised to 2.5; two chains from round 1's two
        # best, seeds 79xx+20 / 21 (d79_search_r1.json)
        R1 = json.load(open(os.path.join(HERE, 'd79_search_r1.json'))); tgt = R1['target']
        with mp.get_context('spawn').Pool(2) as pool:
            res = pool.map(chain, [(20, tgt, R1['best'][0]['u']), (21, tgt, R1['best'][1]['u'])], chunksize=1)
        best = sorted([r['best'] for r in res] + R1['best'], key=lambda b: b['loss'])
        json.dump(dict(target=tgt, round1=R1['chains'], chains=res, best=best), open(os.path.join(HERE, 'd79_search.json'), 'w'), indent=1)
        for b in best[:3]: print(round(b['loss'], 3), {a: round(c, 3) for a, c in b['u'].items()})
    if sys.argv[1] == 'check':
        S = json.load(open(os.path.join(HERE, 'd79_search.json'))); fitt = women(FIT); held = women(HELD)
        held = {k: (v[0], fitt[k][1]) for k, v in held.items() if k in fitt}
        out = {}
        for name, u in [('today', TODAY)] + [('best%d' % i, b['u']) for i, b in enumerate(S['best'][:2])]:
            out[name] = dict(u=u, held=evaluate(u, held)[0]); print(name, out[name], flush=True)
        json.dump(out, open(os.path.join(HERE, 'd79_check.json'), 'w'), indent=1)
