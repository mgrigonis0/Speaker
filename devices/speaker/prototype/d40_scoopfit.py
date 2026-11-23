"""d40: fit the per-note pitch attack (scoop) and wander to the NUS men's vowel pitch statistics, by simulating d40_organic's
own measures (vowel middle 70 %; on_dev = the first 40 ms re the median, trend = the straight-line slope, drift = the
< 3 Hz sd after the trend) on the singers' vowel durations. Model per note (cents re the note):
    scoop: with probability P the pitch starts D below (D lognormal, median DM, sd 0.7 in log) at the vowel's start and
           relaxes as exp(-t / TAU);
    wander: an Ornstein-Uhlenbeck process (time constant 0.3 s, sd SW) per note.
Our base (vibrato etc.) is in the target as measured on our renders (ours' quantiles are small): the fit adds to it by
sampling our measured rows' on_dev / trend / drift as the base and adding the model's.
    python3 d40_scoopfit.py   -> research/runs/d40/scoopfit.json"""
import json, itertools, numpy as np
from scipy.signal import butter, sosfiltfilt
FR = 200.0; rng = np.random.default_rng(1)
A = json.load(open('../research/runs/d40/organic_nus_M_rows.json')); B = json.load(open('../research/runs/d40/organic_ours_D40A_rows.json'))
Q = [5, 10, 25, 50, 75, 90, 95]
tgt = {k: np.percentile([r[k] for r in A], Q) for k in ('on_dev', 'trend', 'drift')}
durs = np.array([r['dur'] for r in A]); lp = butter(2, 3.0 / (FR / 2), 'lp', output='sos')


def sim(P, DM, TAU, SW, n=1500):
    out = {'on_dev': [], 'trend': [], 'drift': []}
    for i in range(n):
        d = durs[rng.integers(len(durs))]; t = np.arange(0, d, 1 / FR)
        c = np.zeros_like(t)
        if rng.random() < P:
            c -= DM * np.exp(0.7 * rng.standard_normal()) * np.exp(-t / TAU)
        if SW > 0:                                   # OU, tau 0.3 s, stationary sd SW
            a = np.exp(-1 / (FR * 0.3)); w = np.zeros_like(t); w[0] = SW * rng.standard_normal()
            for k in range(1, len(t)): w[k] = a * w[k - 1] + SW * np.sqrt(1 - a * a) * rng.standard_normal()
            c += w
        base = B[rng.integers(len(B))]
        m = (t >= 0.15 * d) & (t <= 0.85 * d); tm = t[m]; cm = c[m] - np.median(c[m])
        if len(tm) < 20: continue
        fit = np.polyfit(tm - tm[0], cm, 1); r = cm - np.polyval(fit, tm - tm[0])
        out['on_dev'].append(np.mean(cm[:int(0.04 * FR)]) + base['on_dev'])
        out['trend'].append(fit[0] + base['trend'])
        out['drift'].append(np.hypot(np.std(sosfiltfilt(lp, r)) if len(r) > 15 else 0.0, base['drift']))
    return {k: np.percentile(v, Q) for k, v in out.items()}


def err(s):
    return float(np.sqrt(np.mean((s['on_dev'] - tgt['on_dev']) ** 2) / 50 ** 2 + np.mean((s['trend'] - tgt['trend']) ** 2) / 200 ** 2
                         + np.mean((s['drift'] - tgt['drift']) ** 2) / 8 ** 2))


best = None
for P, DM, TAU, SW in itertools.product([0.15, 0.25, 0.35, 0.5], [60, 100, 160, 240], [0.06, 0.12, 0.2, 0.3], [0, 6, 10]):
    s = sim(P, DM, TAU, SW, 600); e = err(s)
    if best is None or e < best[0]: best = (e, (P, DM, TAU, SW))
e, (P, DM, TAU, SW) = best
s = sim(P, DM, TAU, SW, 3000)
print('best P %.2f DM %.0f c TAU %.2f s SW %.0f c  (err %.3f)' % (P, DM, TAU, SW, err(s)))
for k in tgt:
    print('%-7s singers %s\n        model   %s' % (k, ' '.join('%6.0f' % v for v in tgt[k]), ' '.join('%6.0f' % v for v in s[k])))
json.dump(dict(P=P, DM=DM, TAU=TAU, SW=SW, err=err(s), singers={k: v.tolist() for k, v in tgt.items()}, model={k: v.tolist() for k, v in s.items()}),
          open('../research/runs/d40/scoopfit.json', 'w'), indent=1)
