"""d77: search the sung r's lightness and timing and the y's timing against VocalSet's men singing "Row row row your
boat" (d77_singers.json; men 1-8 fit, 10-11 held out, 9 countertenor left out). Each point is a fresh process with the
settings as environment variables (the device's own path). Targets per case (row x3, ri x4, stream, dream; y): the fit
men's median of r depth (F3 r / F3 vowel), r width (ms) and the y's arrival (ms); tolerance = their IQR (floors 0.03,
15 ms, 15 ms). Loss = mean z^2. RULEBOOK random search: 3 chains (one from today), jumps of 1-3 numbers, annealing,
seeds fixed.
    python3 -I d77_search.py fit | check"""
import json, os, sys, random, subprocess
import numpy as np
import multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__))
FIT = ['male%d' % k for k in range(1, 9)]; HELD = ['male10', 'male11']
R_CASES = ['row1', 'row2', 'row3', 'ri1', 'ri2', 'ri3', 'ri4', 'stream', 'dream']
SPACE = {'R_LIGHT': (0.0, 1.0), 'R_IN': (0.4, 1.3), 'R_OUT': (0.4, 1.3), 'Y_TR': (0.4, 1.3), 'YHOLD_K': (0.4, 1.3), 'Y_CARRY': (0.0, 0.9)}
TODAY = {'R_LIGHT': 0.0, 'R_IN': 1.0, 'R_OUT': 1.0, 'Y_TR': 1.0, 'YHOLD_K': 1.0, 'Y_CARRY': 0.0}
CHAINS = 3; STEPS = 8; SEED = 77


def men(singers):
    D = json.load(open(os.path.join(HERE, 'd77_singers.json'))); out = {}
    keys = [(c, 'depth', 0.03) for c in R_CASES] + [(c, 'width_ms', 15.0) for c in R_CASES] + [('y', 'arrival_ms', 15.0)]
    for c, k, fl in keys:
        per = []
        for s in singers:
            v = [t['m'][c][k] for t in D.get(s, {}).get('takes', []) if c in t['m'] and np.isfinite(t['m'][c][k])]
            if v: per.append(np.median(v))
        if len(per) >= 2:
            q = np.percentile(per, [25, 50, 75]); out['%s.%s' % (c, k)] = (float(q[1]), float(max(q[2] - q[0], fl)))
    return out


def env_of(u):
    e = dict(os.environ)
    e['SPEAKER_R_LIGHT'] = '%.4f' % u['R_LIGHT']; e['SPEAKER_Y_CARRY'] = '%.4f' % u.get('Y_CARRY', 0.0); e['SPEAKER_YHOLD_K'] = '%.4f' % u['YHOLD_K']
    e['SPEAKER_SKIN'] = json.dumps({'r': [u['R_IN'], u['R_OUT']], 'y': [u['Y_TR'], u['Y_TR']]})
    return e


def ours(u):
    r = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'd77_row.py'), 'model'], env=env_of(u), capture_output=True, text=True)
    return json.loads(r.stdout.strip().splitlines()[-1])


def evaluate(u, tgt):
    m = ours(u); z = []
    for key, (med, tol) in tgt.items():
        c, k = key.split('.'); v = m.get(c, {}).get(k, np.nan)
        z.append(min(((v - med) / tol) ** 2, 25.0) if np.isfinite(v) else 25.0)
    return float(np.mean(z)), m


def chain(args):
    k, tgt = args[:2]; rng = random.Random(SEED * 100 + k); names = list(SPACE)
    u = dict(args[2]) if len(args) > 2 else dict(TODAY) if k == 0 else {n: rng.uniform(*SPACE[n]) for n in names}
    loss, m = evaluate(u, tgt); best = (loss, dict(u), m); hist = [dict(u=u, loss=loss, kept=True)]
    for st in range(STEPS):
        temp = 0.5 * (1 - st / STEPS) + 1e-3; w = dict(u)
        for n in rng.sample(names, rng.randint(1, 3)):
            lo, hi = SPACE[n]; w[n] = min(hi, max(lo, w[n] + rng.gauss(0, 0.25 * (hi - lo) * (0.4 + temp))))
        lw, mw = evaluate(w, tgt); keep = lw < loss or rng.random() < np.exp(-(lw - loss) / temp)
        hist.append(dict(u=w, loss=lw, kept=bool(keep)))
        if keep: u, loss = w, lw
        if lw < best[0]: best = (lw, dict(w), mw)
        print('chain %d step %d loss %.3f best %.3f' % (k, st, lw, best[0]), flush=True)
    return dict(chain=k, hist=hist, best=dict(loss=best[0], u=best[1], m=best[2]))


if __name__ == '__main__':
    if sys.argv[1] == 'fit':
        tgt = men(FIT)
        with mp.get_context('spawn').Pool(2) as pool:
            res = pool.map(chain, [(k, tgt) for k in range(CHAINS)], chunksize=1)
        best = sorted([r['best'] for r in res], key=lambda b: b['loss'])
        json.dump(dict(target=tgt, chains=res, best=best), open(os.path.join(HERE, 'd77_search.json'), 'w'), indent=1)
        for b in best: print(round(b['loss'], 3), {a: round(c, 3) for a, c in b['u'].items()})
    if sys.argv[1] == 'fit2':
        # round 2 (after Y_CARRY was added: round 1 could not move the y, whose vowel stayed back; d77_search_r1.json):
        # one chain from round 1's best (Y_CARRY 0), two from random points; seeds 77xx+20..22
        R1 = json.load(open(os.path.join(HERE, 'd77_search_r1.json'))); tgt = R1['target']
        b1 = dict(R1['best'][0]['u'], Y_CARRY=0.0)
        with mp.get_context('spawn').Pool(2) as pool:
            res = pool.map(chain, [(20, tgt, b1), (21, tgt), (22, tgt)], chunksize=1)
        best = sorted([r['best'] for r in res] + R1['best'], key=lambda b: b['loss'])
        json.dump(dict(target=tgt, round1=R1['chains'], chains=res, best=best), open(os.path.join(HERE, 'd77_search.json'), 'w'), indent=1)
        for b in best[:3]: print(round(b['loss'], 3), {a: round(c, 3) for a, c in b['u'].items()})
    if sys.argv[1] == 'check':
        S = json.load(open(os.path.join(HERE, 'd77_search.json'))); held = men(HELD); fitt = men(FIT)
        held = {k: (v[0], fitt[k][1]) for k, v in held.items() if k in fitt}       # two men: the fit men's spread
        out = {}
        for name, u in [('today', TODAY)] + [('best%d' % i, b['u']) for i, b in enumerate(S['best'][:2])]:
            out[name] = dict(u=u, held=evaluate(u, held)[0]); print(name, out[name], flush=True)
        json.dump(out, open(os.path.join(HERE, 'd77_check.json'), 'w'), indent=1)
