"""d41: the note attack conditioned on the melodic step (rise >= 50 c / repeat / fall <= -50 c from the previous vowel).
NUS men: a start >= 60 c flat on 27-28 % of notes after a rise, 17 % on repeats, 11-13 % after a fall (d40 rows; the
pitch's rise is slower than its fall: Sundberg 1979, Xu & Sun 2002, so a rise finishes in the vowel). Model per note:
from below with probability PU[class] (-DU[class] x lognormal(0, 0.7)), from above with PD (+DD), relaxing with TAU; OU
wander (SW, TW) as before. Fitted to the singers' on_dev quantiles PER CLASS plus trend / drift and the vowel-start
windows overall, with our measured rows (D40A, now per class for on_dev) as the base. -> research/runs/d41/scoopfit.json"""
import json, os, numpy as np
from scipy.signal import butter, sosfiltfilt
from scipy.optimize import minimize
FR = 200.0; N = 900; rng = np.random.default_rng(11); os.makedirs('../research/runs/d41', exist_ok=True)
A = json.load(open('../research/runs/d40/organic_nus_M_rows.json')); B = json.load(open('../research/runs/d40/organic_ours_D40A_rows.json'))
VS = json.load(open('../research/runs/d40/vstart_men.json')); VO = json.load(open('../research/runs/d40/vstart_ours_D40A.json'))
Q = [5, 10, 25, 50, 75, 90, 95]
def cls(rows):
    out = []
    for a, b in zip(rows[:-1], rows[1:]):
        iv = 1200 * np.log2(b['pitch'] / a['pitch'])
        if abs(iv) < 1300: out.append((0 if iv >= 50 else (2 if iv <= -50 else 1), b))
    return out
CA, CB = cls(A), cls(B)
tgt = {('on', c): np.percentile([r['on_dev'] for k, r in CA if k == c], Q) for c in range(3)}
for k in ('trend', 'drift'): tgt[k] = np.percentile([r[k] for r in A], Q)
for k in ('c0', 'c1', 'c2'): tgt[k] = np.array(VS[k])
share = np.bincount([k for k, r in CA], minlength=3) / len(CA)
base = {c: [r for k, r in CB if k == c] or [r for k, r in CB] for c in range(3)}
durs = np.array([r['dur'] for r in A]); lp = butter(2, 3.0 / (FR / 2), 'lp', output='sos')
D = durs[rng.integers(len(durs), size=N)]; U1 = rng.random(N); G1 = rng.standard_normal(N)
C = rng.choice(3, size=N, p=share); WN = rng.standard_normal((N, int(max(durs) * FR) + 2)); BI = rng.integers(10 ** 6, size=N)
CI = {k: rng.integers(len(VO[k]), size=N) for k in ('c0', 'c1', 'c2')}
NAMES = ['PU_rise', 'DU_rise', 'PU_rep', 'DU_rep', 'PU_fall', 'DU_fall', 'PD', 'DD', 'TAU', 'SW', 'TW']


def sim(p):
    PU = p[[0, 2, 4]]; DU = p[[1, 3, 5]]; PD, DD, TAU, SW, TW = p[6:]
    out = {k: [] for k in tgt}; on = {c: [] for c in range(3)}
    a = np.exp(-1 / (FR * max(TW, 0.02)))
    for i in range(N):
        d = D[i]; t = np.arange(0, d, 1 / FR); n = len(t); c_ = C[i]
        o = np.clip((t + 0.06) / 0.06, 0, 1); o = o ** 3 * (10 - 15 * o + 6 * o * o); env = o * np.exp(-np.maximum(t + 0.03, 0.0) / TAU)
        c = np.zeros(n)
        if U1[i] < PU[c_]: c -= DU[c_] * np.exp(0.7 * G1[i]) * env
        elif U1[i] < PU[c_] + PD: c += DD * np.exp(0.7 * G1[i]) * env
        w = np.zeros(n); w[0] = SW * WN[i, 0]
        for k in range(1, n): w[k] = a * w[k - 1] + SW * np.sqrt(1 - a * a) * WN[i, k]
        c += w; b = base[c_][BI[i] % len(base[c_])]
        m = (t >= 0.15 * d) & (t <= 0.85 * d); tm = t[m]; cm = c[m] - np.median(c[m])
        fit = np.polyfit(tm - tm[0], cm, 1); r = cm - np.polyval(fit, tm - tm[0])
        on[c_].append(np.mean(cm[:int(0.04 * FR)]) + b['on_dev']); out['trend'].append(fit[0] + b['trend'])
        out['drift'].append(np.hypot(np.std(sosfiltfilt(lp, r)) if len(r) > 15 else 0.0, b['drift']))
        med = np.median(c[m])
        for kk, (u, v) in zip(('c0', 'c1', 'c2'), ((0, .04), (.04, .08), (.08, .12))):
            w_ = (t >= u) & (t < v); out[kk].append(np.mean(c[w_]) - med + VO[kk][CI[kk][i]])
    s = {k: np.percentile(v, Q) for k, v in out.items() if v}
    for c_ in range(3): s[('on', c_)] = np.percentile(on[c_], Q)
    return s


def err(s):
    e = sum(np.mean((s[('on', c)] - tgt[('on', c)]) ** 2) for c in range(3)) / 50 ** 2
    e += np.mean((s['trend'] - tgt['trend']) ** 2) / 200 ** 2 + np.mean((s['drift'] - tgt['drift']) ** 2) / 8 ** 2
    e += sum(np.mean((s[k] - tgt[k]) ** 2) for k in ('c0', 'c1', 'c2')) / 60 ** 2
    return float(np.sqrt(e))


lo = np.array([0, 20, 0, 20, 0, 20, 0, 20, 0.03, 0, 0.05]); hi = np.array([0.8, 500, 0.8, 500, 0.8, 500, 0.5, 400, 0.6, 30, 1.5])
f = lambda p: err(sim(np.clip(p, lo, hi))) + 10 * max(0, max(np.clip(p, lo, hi)[[0, 2, 4]]) + np.clip(p, lo, hi)[6] - 0.95)
o = minimize(f, [0.45, 250, 0.3, 200, 0.2, 150, 0.18, 110, 0.16, 11, 0.33], method='Nelder-Mead', options=dict(maxiter=500, xatol=1e-3, fatol=1e-4))
p = np.clip(o.x, lo, hi); s = sim(p)
print('fit', {k: round(float(v), 3) for k, v in zip(NAMES, p)}, 'err %.3f' % err(s), 'class shares', np.round(share, 2))
for k in tgt:
    print('%-12s singers %s\n             model   %s' % (k, ' '.join('%6.0f' % v for v in tgt[k]), ' '.join('%6.0f' % v for v in s[k])))
json.dump(dict(params={k: float(v) for k, v in zip(NAMES, p)}, err=err(s)), open('../research/runs/d41/scoopfit.json', 'w'), indent=1)
