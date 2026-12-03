"""d74: search the one-jaw rule (score.jaw_posture) against VocalSet's men (d74_vocalset.json).

Target: for each vowel and test note, how far the men's F1 and F2 move (log ratio) from their own notes in the base
band (BASE, MIDI 46-51); the median over the fit men, its spread (IQR over men) as the tolerance. Ours: the same, from
renders at the same notes. Loss: mean ((ours - men) / tol)^2 over vowels x test notes x (F1, F2), plus the Jaw knob
check: "ee" / "oo" at Jaw 1 cm on a base note may move no more than the men's own spread (excess squared, same scale).

Randomness goes into the search only (RULEBOOK): CHAINS chains, each from a random start (chain 0 from today's
setting), every step jumps 1-3 numbers at once by a random amount, and keeps a worse point with chance
exp(-d / temp) while temp falls (annealing). Measurements are never randomised.
    python3 -I d74_search.py fit            -> d74_search.json (every evaluation, the chains, the best)
    python3 -I d74_search.py check K        -> re-check the K best (held-out men, neighbour notes, longer notes)
"""
import json, os, sys, time, random
import numpy as np
import multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)

FIT = ['male%d' % k for k in range(1, 9)]; HELD = ['male10', 'male11']   # male9: countertenor (falsetto), left out
TECH = ('straight', 'vibrato', 'slow_forte', 'slow_piano')
BASE = (46, 51); TEST = [54, 57, 60, 63, 66]; BASE_SING = 48
VOWELS = 'aeiou'
# the searched numbers: (lo, hi); OPEN_ABOVE below 1.0 means off (0)
SPACE = {'JAWC_T': (0.0, 1.0), 'JAWC_L': (0.0, 1.0), 'OPEN_K': (1.0, 1.8), 'OPEN_JAW_MAX': (0.6, 2.5), 'OPEN_ABOVE': (0.8, 2.0)}
TODAY = {'JAWC_T': 0.0, 'JAWC_L': 0.0, 'OPEN_K': 1.35, 'OPEN_JAW_MAX': 1.2, 'OPEN_ABOVE': 0.8}
CHAINS = 4; STEPS = 13; SEED = 74


def men_curves(singers, test=TEST, min_men=3):
    """{vowel: {midi: (median dlogF1, median dlogF2, iqr1, iqr2, n_men)}} and the base spread for the Jaw check"""
    D = json.load(open(os.path.join(HERE, 'd74_vocalset.json')))
    per = {v: {m: [] for m in test} for v in VOWELS}; base_abs = {v: [] for v in VOWELS}
    for s in singers:
        for v in VOWELS:
            pts = {}
            for t in TECH:
                for mi, F in D.get(s, {}).get(t, {}).get(v, {}).items():
                    pts.setdefault(int(mi), []).append(F)
            pts = {m: np.median(np.array(L)[:, :2], 0) for m, L in pts.items()}
            b = [pts[m] for m in pts if BASE[0] <= m <= BASE[1]]
            if len(b) < 2: continue
            b = np.median(np.log(b), 0); base_abs[v].append(b)
            for m in test:
                near = [pts[q] for q in (m - 1, m, m + 1) if q in pts]
                if near: per[v][m].append(np.median(np.log(near), 0) - b)
    out = {}
    for v in VOWELS:
        out[v] = {}
        for m in test:
            L = np.array(per[v][m])
            if len(L) >= min_men:
                q = np.percentile(L, [25, 50, 75], 0)
                out[v][m] = (q[1][0], q[1][1], max(q[2][0] - q[0][0], 0.04), max(q[2][1] - q[0][1], 0.04), len(L))
    spread = {v: np.maximum(np.std(np.array(base_abs[v]), 0), 0.04).tolist() for v in VOWELS if len(base_abs[v]) >= 3}
    return out, spread


def decode(u):
    p = dict(u)
    if p['OPEN_ABOVE'] < 1.0: p['OPEN_ABOVE'] = 0.0
    return p


_M = None


def _init():
    global _M
    import d74_model as M
    M.set_vowel_map(VMAP); _M = M


def render_set(p, jobs):
    """jobs: [(vowel, midi, singjaw)] -> [[F1, F2, F3, midi] or None]"""
    out = []
    for v, m, sj in jobs:
        _M.set_params({**p, 'SINGJAW': sj})
        out.append(_M.point(v, m))
    return out


def evaluate(p, curves, spread, test=TEST):
    jobs = [(v, m, 0.0) for v in VOWELS for m in [BASE_SING] + test] + [(v, BASE_SING, 1.0) for v in 'iu']
    R = dict(zip(jobs, render_set(p, jobs)))
    terms = []; detail = {}
    for v in VOWELS:
        b = R[(v, BASE_SING, 0.0)]
        if b is None: return 1e9, {'fail': v}
        lb = np.log(b[:2])
        for m in test:
            if m not in curves[v]: continue
            r = R[(v, m, 0.0)]
            if r is None: terms += [25.0, 25.0]; continue
            d = np.log(r[:2]) - lb; c = curves[v][m]
            z = ((d[0] - c[0]) / c[2], (d[1] - c[1]) / c[3])
            terms += [min(z[0] ** 2, 25.0), min(z[1] ** 2, 25.0)]
            detail['%s%d' % (v, m)] = [round(float(x), 3) for x in (d[0], c[0], d[1], c[1])]
    jaw = 0.0
    for v in 'iu':
        b = R[(v, BASE_SING, 0.0)]; j = R[(v, BASE_SING, 1.0)]
        if j is None: jaw += 25.0; continue
        d = np.abs(np.log(j[:2]) - np.log(b[:2])); s = np.array(spread[v])
        ex = np.maximum(d - s, 0) / s; jaw += float((ex ** 2).sum())
        detail['jaw_' + v] = [round(float(x), 3) for x in d]
    loss = float(np.mean(terms)) + jaw
    return loss, detail


def chain(args):
    k, curves, spread = args
    rng = random.Random(SEED * 100 + k)
    names = list(SPACE)
    if k == 0: u = dict(TODAY)
    else: u = {n: rng.uniform(*SPACE[n]) for n in names}
    hist = []; t0 = time.time()
    loss, det = evaluate(decode(u), curves, spread); best = (loss, dict(u), det)
    hist.append({'u': u, 'loss': loss, 'kept': True, 'detail': det})
    temp0 = 0.5
    for s in range(STEPS):
        temp = temp0 * (1 - s / STEPS) + 1e-3
        w = dict(u)
        for n in rng.sample(names, rng.randint(1, 3)):                   # several numbers at once
            lo, hi = SPACE[n]; w[n] = min(hi, max(lo, w[n] + rng.gauss(0, 0.25 * (hi - lo) * (0.4 + temp))))
        lw, dw = evaluate(decode(w), curves, spread)
        keep = lw < loss or rng.random() < np.exp(-(lw - loss) / temp)
        hist.append({'u': w, 'loss': lw, 'kept': bool(keep), 'detail': dw})
        if keep: u, loss = w, lw
        if lw < best[0]: best = (lw, dict(w), dw)
        print('chain %d step %d loss %.3f (now %.3f, best %.3f) %.0fs' % (k, s, lw, loss, best[0], time.time() - t0), flush=True)
    return {'chain': k, 'hist': hist, 'best': {'loss': best[0], 'u': best[1], 'p': decode(best[1]), 'detail': best[2]}}


VMAP = json.load(open(os.path.join(HERE, 'd74_vmap.json'))) if os.path.exists(os.path.join(HERE, 'd74_vmap.json')) else {}

if __name__ == '__main__':
    if sys.argv[1] == 'fit':
        curves, spread = men_curves(FIT)
        ctx = mp.get_context('spawn')
        with ctx.Pool(2, initializer=_init) as pool:
            res = pool.map(chain, [(k, curves, spread) for k in range(CHAINS)], chunksize=1)
        allb = sorted([r['best'] for r in res], key=lambda b: b['loss'])
        json.dump({'curves': {v: {str(m): c for m, c in d.items()} for v, d in curves.items()}, 'spread': spread,
                   'space': SPACE, 'today': TODAY, 'chains': res, 'best': allb}, open(os.path.join(HERE, 'd74_search.json'), 'w'), indent=1)
        for b in allb: print('%.3f' % b['loss'], {k: round(v, 3) for k, v in b['p'].items()})
    if sys.argv[1] == 'check':
        # every winner re-checked (RULEBOOK): the held-out men, the notes between the fit's notes, longer notes
        K = int(sys.argv[2]); S = json.load(open(os.path.join(HERE, 'd74_search.json')))
        cands = [('today', decode(TODAY))] + [('best%d' % i, b['p']) for i, b in enumerate(S['best'][:K])]
        _init(); out = {}
        for name, p in cands:
            r = {}
            # two held-out men: their medians, judged with the fit men's tolerances (two men give no spread)
            cf, spf = men_curves(FIT); ch, _ = men_curves(HELD, min_men=2)
            ch = {v: {m: (c_[0], c_[1], cf[v][m][2], cf[v][m][3], c_[4]) for m, c_ in d.items() if m in cf[v]} for v, d in ch.items()}
            r['held'] = evaluate(p, ch, spf)[0]
            for sh in (-1, 1):
                t2 = [m + sh for m in TEST]; c, sp = men_curves(FIT, t2); r['fit_shift%+d' % sh] = evaluate(p, c, sp, t2)[0]
            _M.DUR = 1.6; c, sp = men_curves(FIT); r['long'] = evaluate(p, c, sp)[0]; _M.DUR = 0.9
            out[name] = {'p': p, **{k: round(v, 3) for k, v in r.items()}}
            print(name, out[name], flush=True)
        json.dump(out, open(os.path.join(HERE, 'd74_check.json'), 'w'), indent=1)
