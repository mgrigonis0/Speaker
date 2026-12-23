"""wd1: a long search (CMA-ES) over posture numbers and settings against the comparison with real singers. Resumable: every point goes to opt_<NAME>.jsonl.
python3 opt.py NAME SEX TEXTKEY BASEFILE SPEC.json HOURS     SPEC: {"post": [vowel keys], "env": {NAME: [start, step, low, high]}, "sigma": 0.4, "start": optional best.json}
Units: a posture number moves in steps of 0.25 of its spread across vowels (lip opening and protrusion 0.15 cm). Cost = distance (layers 14-16, 1 = a real singer)
+ 0.02 x the physical penalties + 0.004 x the growth of the posture's distance from the known vowels + 0.002 x |step|^2 (small moves preferred)."""
import os, sys, json, subprocess, time, threading, queue
import numpy as np
name, sex, key, basef, specf, hours = sys.argv[1:7]; HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); SP = json.load(open(specf)); LOG = 'opt_%s.jsonl' % name; NW = int(os.environ.get('OPT_W', '4'))
env = dict(os.environ, OMP_NUM_THREADS='1', NEAR_THREADS='1'); env.update(p.split('=', 1) for p in open(basef).read().split() if '=' in p)
env['WK_LINES'] = ','.join(SP.get('lines', []))
W = [subprocess.Popen([sys.executable, 'worker.py', sex, key], env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=open('/tmp/log/opt_%s_%d.err' % (name, i), 'w'), text=True) for i in range(NW)]
H = [json.loads(w.stdout.readline()) for w in W]; T = {k: np.array(v) for k, v in H[0]['T'].items()}; sd = np.array(H[0]['sd']); U = np.r_[.25 * sd, .15, .15]; PK = SP['post']; EK = list(SP.get('env', {})); n = 9 * len(PK) + len(EK)
def dec(v):
    x = {}
    for i, k in enumerate(PK): p = T[k] + v[9 * i:9 * i + 9] * U; p[7] = max(p[7], .15); p[8] = np.clip(p[8], 0, 1.5); x[k] = p.round(4).tolist()
    e = {}
    for i, k in enumerate(EK): s, d, lo, hi = SP['env'][k]; e[k] = '%.5g' % np.clip(s + d * v[9 * len(PK) + i], lo, hi)
    return dict(x=x, env=e)
def run(vs):
    q = queue.Queue(); [q.put(i) for i in range(len(vs))]; R = [None] * len(vs)
    def th(w):
        while True:
            try: i = q.get_nowait()
            except queue.Empty: return
            w.stdin.write(json.dumps(vs[i] if isinstance(vs[i], dict) else dict(dec(vs[i]) if vs[i] is not None else {}, **XQ)) + '\n'); w.stdin.flush(); R[i] = json.loads(w.stdout.readline())
    t = [threading.Thread(target=th, args=(w,)) for w in W]; [x.start() for x in t]; [x.join() for x in t]; return R
XQ = dict(norow=1) if SP.get('norow') else {}; POOL = SP.get('pool')          # wd2: a pool of practice lines, two drawn anew each round, so that no line can be learned by heart (then only the running mean is a result)
P0 = None; WW = SP.get('words', .25); TW = SP.get('tone', .012); D0 = None                    # with lines (SPEC "lines"): near = mean change over the lines, 1 = today; minus WW x the gain in words (nats a token)
def cost(v, r):
    if 'd' not in r: return 9.
    p = np.array(r['pen']).reshape(-1, 2); near = np.mean(np.array(r['d'])[1:]) if not r.get('w') else np.mean([np.mean(a[1:]) / np.mean(b[1:]) for a, b in zip(r['d'], D0['d'])]) - WW * np.mean(np.array(r['w']) - D0['w'])
    return float(near + .02 * max(0, p[:, 0].sum() - P0[:, 0].sum()) + .004 * np.maximum(0, p[:, 1] - P0[:, 1]).sum() + .002 * (v @ v) + TW * np.mean(r.get('tone') or [0]))
r0 = run([np.zeros(n)])[0]; assert 'd' in r0, r0; P0 = np.array(r0['pen']).reshape(-1, 2); D0 = run([None])[0]; c0 = cost(np.zeros(n), r0); print('start %.4f %s  %d numbers' % (c0, r0['d'], n), flush=True)
TL = lambda r: ([round(float(np.mean(a[1:]) / np.mean(b[1:])), 3) for a, b in zip(r['d'], D0['d'])], [round(a - b, 2) for a, b in zip(r['w'], D0['w'])]) if r.get('w') else (r['d'], '')
if POOL:
    Z0 = run([dict(lines=['d4'])] + [dict(norow=1, lines=[k]) for k in POOL]); L0 = {k: (z['d'][0], z['w'][0]) for k, z in zip(['row'] + POOL, Z0)}; print('pool words today %.3f' % np.mean([v[1] for v in L0.values()]), flush=True)
def draw():
    global D0
    k = [str(a) for a in rng.choice(POOL, SP.get('nline', 2), replace=False)]; XQ['lines'] = k; j = ([] if SP.get('norow') else ['row']) + k; D0 = dict(d=[L0[a][0] for a in j], w=[L0[a][1] for a in j]); return k
rng = np.random.default_rng(int(SP.get('seed', 3))); m = np.zeros(n); s = SP.get('sigma', .4); best = (c0, m.copy(), r0['d'])
if 'start' in SP: m = np.array(SP['start'], float)
if os.path.exists(LOG):
    for l in open(LOG):
        q = json.loads(l)
        if q['c'] < best[0] and len(q['v']) == n: best = (q['c'], np.array(q['v']), q['d'])
    m = best[1].copy()
if os.path.exists('opt_%s_mean.json' % name): q = json.load(open('opt_%s_mean.json' % name)); m = np.array(q['v']); s = q['s']; rng = np.random.default_rng(1000 + q['g']); print('carried on from round', q['g'], flush=True)
lam = max(4 * NW, 4 + int(3 * np.log(n))); mu_ = lam // 2; w = np.log(mu_ + .5) - np.log(np.arange(1, mu_ + 1)); w /= w.sum(); me = 1 / (w ** 2).sum()
cc = (4 + me / n) / (n + 4 + 2 * me / n); cs = (me + 2) / (n + me + 5); c1 = 2 / ((n + 1.3) ** 2 + me); cm = min(1 - c1, 2 * (me - 2 + 1 / me) / ((n + 2) ** 2 + me)); da = 1 + 2 * max(0, np.sqrt((me - 1) / (n + 1)) - 1) + cs; c1 *= 3; cm = min(.5, cm * 3); chi = np.sqrt(n) * (1 - 1 / (4 * n) + 1 / (21 * n * n)); C = np.eye(n); pc = np.zeros(n); ps = np.zeros(n); g = 0; t0 = time.time()
while time.time() - t0 < float(hours) * 3600:
    d, B = np.linalg.eigh(C); d = np.sqrt(np.maximum(d, 1e-12)); Z = rng.standard_normal((lam // 2, n)); Z = np.r_[Z, -Z]; Y = (Z * d) @ B.T; V = m + s * Y; kl = draw() if POOL else ''; R = run(V); c = np.array([cost(v, r) for v, r in zip(V, R)]); o = np.argsort(c); g += 1
    with open(LOG, 'a') as f:
        for v, r, q in zip(V, R, c):
            if 'd' in r: f.write(json.dumps(dict(c=round(float(q), 5), d=r['d'], w=r.get('w'), t=r.get('tone'), v=v.round(3).tolist())) + '\n')
    if c[o[0]] < best[0]: best = (float(c[o[0]]), V[o[0]].copy(), R[o[0]]['d']); json.dump(dict(cost=best[0], start=c0, d=best[2], d_start=r0['d'], v=best[1].round(4).tolist(), **dec(best[1])), open('opt_%s_best.json' % name, 'w'), indent=1)
    y = w @ Y[o[:mu_]]; m = m + s * y; ps = (1 - cs) * ps + np.sqrt(cs * (2 - cs) * me) * (B @ ((B.T @ y) / d)); hs = np.linalg.norm(ps) / np.sqrt(1 - (1 - cs) ** (2 * g)) < (1.4 + 2 / (n + 1)) * chi; pc = (1 - cc) * pc + hs * np.sqrt(cc * (2 - cc) * me) * y
    C = (1 - c1 - cm) * C + c1 * np.outer(pc, pc) + cm * (Y[o[:mu_]].T * w) @ Y[o[:mu_]]; s *= np.exp((cs / da) * (np.linalg.norm(ps) / chi - 1)); json.dump(dict(g=g, v=m.round(4).tolist(), s=s, **dec(m)), open('opt_%s_mean.json' % name, 'w'), indent=1); print('%3d  tone %.1f  mean %.4f  best %.4f  all-time %.4f  near %s words %s  step %.2f  %.0f min' % (g, np.mean([np.mean(r.get('tone') or [0]) for r in R]), c.mean(), c[o[0]], best[0], *TL(R[o[0]]), s, (time.time() - t0) / 60), ' '.join(kl) if POOL else '', flush=True)
[x.stdin.close() for x in W]
