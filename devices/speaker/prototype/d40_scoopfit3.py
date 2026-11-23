"""d40: the per-note pitch attack refitted with both directions and a slow wander. Per note (cents re the note):
  from below with probability PU: -DU x lognormal(0, 0.7) x exp(-t / TAU)   (a scoop)
  from above with probability PD: +DD x lognormal(0, 0.7) x exp(-t / TAU)   (a fall-in)
  wander: OU, time constant TW, stationary sd SW.
Fitted (Nelder-Mead, common random numbers) to the NUS men's on_dev / trend / drift quantiles (5-95 %) under d40_organic's
own measures, with our measured rows as the base. Version 3 adds the vowel's first 0-40 / 40-80 / 80-120 ms (d40_vstart.py) as targets. -> research/runs/d40/scoopfit3.json"""
import json, numpy as np
from scipy.signal import butter, sosfiltfilt
from scipy.optimize import minimize
FR = 200.0; N = 900; rng = np.random.default_rng(7)
A = json.load(open('../research/runs/d40/organic_nus_M_rows.json')); B = json.load(open('../research/runs/d40/organic_ours_D40A_rows.json'))
Q = [5, 10, 25, 50, 75, 90, 95]; tgt = {k: np.percentile([r[k] for r in A], Q) for k in ('on_dev', 'trend', 'drift')}
VS = json.load(open('../research/runs/d40/vstart_men.json')); VO = json.load(open('../research/runs/d40/vstart_ours_D40A.json'))
for k in ('c0', 'c1', 'c2'): tgt[k] = np.array(VS[k])
CI = {k: rng.integers(len(VO[k]), size=N) for k in ('c0', 'c1', 'c2')}
durs = np.array([r['dur'] for r in A]); lp = butter(2, 3.0 / (FR / 2), 'lp', output='sos')
D = durs[rng.integers(len(durs), size=N)]; U1 = rng.random(N); U2 = rng.random(N); G1 = rng.standard_normal(N); G2 = rng.standard_normal(N)
WN = rng.standard_normal((N, int(max(durs) * FR) + 2)); BI = rng.integers(len(B), size=N)


def sim(p):
    PU, DU, PD, DD, TAU, SW, TW = p
    out = {'on_dev': [], 'trend': [], 'drift': [], 'c0': [], 'c1': [], 'c2': []}
    a = np.exp(-1 / (FR * max(TW, 0.02)))
    for i in range(N):
        d = D[i]; t = np.arange(0, d, 1 / FR); n = len(t)
        c = np.zeros(n)
        on = np.clip((t + 0.06) / 0.06, 0, 1); on = on ** 3 * (10 - 15 * on + 6 * on * on)      # as score.organic_pitch: t = 0 at the vowel
        env = on * np.exp(-np.maximum(t + 0.03, 0.0) / TAU)
        if U1[i] < PU: c -= DU * np.exp(0.7 * G1[i]) * env
        elif U1[i] < PU + PD: c += DD * np.exp(0.7 * G1[i]) * env
        w = np.zeros(n); w[0] = SW * WN[i, 0]
        for k in range(1, n): w[k] = a * w[k - 1] + SW * np.sqrt(1 - a * a) * WN[i, k]
        c += w; b = B[BI[i]]
        m = (t >= 0.15 * d) & (t <= 0.85 * d); tm = t[m]; cm = c[m] - np.median(c[m])
        fit = np.polyfit(tm - tm[0], cm, 1); r = cm - np.polyval(fit, tm - tm[0])
        out['on_dev'].append(np.mean(cm[:int(0.04 * FR)]) + b['on_dev']); out['trend'].append(fit[0] + b['trend'])
        out['drift'].append(np.hypot(np.std(sosfiltfilt(lp, r)) if len(r) > 15 else 0.0, b['drift']))
        med = np.median(c[m])
        for kk, (u, v) in zip(('c0', 'c1', 'c2'), ((0, .04), (.04, .08), (.08, .12))):
            w_ = (t >= u) & (t < v); out[kk].append(np.mean(c[w_]) - med + VO[kk][CI[kk][i]])
    return {k: np.percentile(v, Q) for k, v in out.items()}


def err(s):
    return float(np.sqrt(np.mean((s['on_dev'] - tgt['on_dev']) ** 2) / 50 ** 2 + np.mean((s['trend'] - tgt['trend']) ** 2) / 200 ** 2
                         + np.mean((s['drift'] - tgt['drift']) ** 2) / 8 ** 2 + sum(np.mean((s[k] - tgt[k]) ** 2) for k in ('c0', 'c1', 'c2')) / 60 ** 2))


lo = np.array([0, 20, 0, 20, 0.03, 0, 0.05]); hi = np.array([0.8, 600, 0.6, 400, 0.8, 40, 2.0])
f = lambda p: err(sim(np.clip(p, lo, hi))) + 10 * max(0, np.clip(p, lo, hi)[0] + np.clip(p, lo, hi)[2] - 0.9)
best = None
for x0 in ([0.3, 200, 0.15, 100, 0.2, 12, 0.5], [0.4, 120, 0.2, 80, 0.12, 15, 0.8]):
    o = minimize(f, x0, method='Nelder-Mead', options=dict(maxiter=260, xatol=1e-3, fatol=1e-4))
    print('start', x0, '->', np.round(np.clip(o.x, lo, hi), 3), 'err %.3f' % o.fun, flush=True)
    if best is None or o.fun < best.fun: best = o
p = np.clip(best.x, lo, hi); s = sim(p)
names = ['PU', 'DU', 'PD', 'DD', 'TAU', 'SW', 'TW']
print('fit', dict(zip(names, np.round(p, 3))), 'err %.3f' % err(s))
for k in tgt: print('%-7s singers %s\n        model   %s' % (k, ' '.join('%6.0f' % v for v in tgt[k]), ' '.join('%6.0f' % v for v in s[k])))
json.dump(dict(params=dict(zip(names, map(float, p))), err=err(s), singers={k: v.tolist() for k, v in tgt.items()}, model={k: v.tolist() for k, v in s.items()}),
          open('../research/runs/d40/scoopfit3.json', 'w'), indent=1)
