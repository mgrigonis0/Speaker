"""d31: ow's start / end targets fitted to the men's sung ow before a non-coronal (30 % / 85 %; runs/d31/ow_noncor.json)
with d27_fit's cost (posture prior, physical limits, lip targets 1.2 / 0.69 cm^2 as d27), then corrected through the
engine on a word: render "home" (bench notes) with SPEAKER_OWN=1, measure F1-F3 at 30 / 85 % of its vowel (Burg), move
the targets by men / rendered, refit. ITER passes. -> renders/g_ow_d31.json   python3 d31_owfit.py [ITER]"""
import os, sys, json, subprocess
import numpy as np
from scipy.optimize import minimize
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import g_tract as GTR, g_vowels as GV, g_tongue as GT
OUT = os.path.join(HERE, '..', 'renders', 'g_ow_d31.json')
MEN = json.load(open(os.path.join(HERE, '..', 'research', 'runs', 'd31', 'ow_noncor.json')))['sung']
G = json.load(open(os.path.join(HERE, '..', 'renders', 'g_vowels.json')))['male']; F4 = G['o']['F'][3]
A = GTR.anatomy(GV.REF); R, mu, Ci, Pp = GV.prior(GV.REF)
sd = np.sqrt(np.diag(np.linalg.inv(Ci))); lo = np.r_[mu - 5 * sd, GV.LIP_H[0], 0.0]; hi = np.r_[mu + 5 * sd, GV.LIP_H[1], 1.5]
LIP = {'ow0n': 1.2, 'ow1n': 0.69}
L2 = json.load(open(os.path.join(HERE, '..', 'renders', 'g_vowels_low2.json')))


def fitlip(t, la, starts):
    w = np.array([1.0, 1.0, 0.5, 0.15])
    def cost(x):
        x = np.clip(x, lo, hi); F, a, seg = GV.formants(A, x, R)
        e = np.where(np.isfinite(F), np.log(F / t), 1.0); m = (x[:7] - mu) @ Ci @ (x[:7] - mu)
        loop = max(0.0, GT.span(x[:7], R) - 1.2 * np.pi)
        return float(np.sum(w * e ** 2) + (np.log(1.025) ** 2 / 4) * m + 10 * loop + GV.phys_penalty(a, seg, x) + 0.02 * np.log(a[-1] / la) ** 2)
    best = None
    for s in starts:
        o = minimize(cost, np.clip(s, lo, hi), method='Nelder-Mead', options=dict(maxiter=600, xatol=1e-3, fatol=1e-8))
        if best is None or o.fun < best.fun: best = o
    x = np.clip(best.x, lo, hi); F, a, seg = GV.formants(A, x, R); return x, F, float(a[-1])


def fit_all(tgt):
    res = {}
    for k, t3 in tgt.items():
        t = np.array(list(t3) + [F4], float)
        x, F, la = fitlip(t, LIP[k], [np.array(L2['ow0' if k == 'ow0n' else 'ow1']['x']), np.array(G['o']['x']), np.r_[mu, 0.6, 0.3]])
        res[k] = dict(x=x.round(3).tolist(), F=np.round(F).tolist(), target=np.round(t).tolist(), lipA=round(la, 2))
        print('  %s target %s -> F %s lip %.2f' % (k, np.round(t[:3]).astype(int), np.round(F[:3]).astype(int), la), flush=True)
    json.dump(res, open(OUT, 'w'), indent=1); return res


def rendered():
    code = r"""
import sys, numpy as np, parselmouth; sys.path.insert(0, '.')
import line_probe as LP, d27_bench as B
y, fs, art = LP.render_ours('home', B.notes_for('home')); x = np.asarray(y, float)
ev = art['events']; a = [e for e in ev if e[1].lower() in ('h', 'hh')][0][3]; b = [e for e in ev if e[1].lower() == 'm'][0][2]
F = parselmouth.Sound(x, int(fs)).to_formant_burg(time_step=0.002, max_number_of_formants=5, maximum_formant=5000)
g = lambda q, p: float(np.nanmedian([F.get_value_at_time(q, u) for u in np.arange(a + p * (b - a) - 0.008, a + p * (b - a) + 0.0081, 0.002)]))
print('RES', [[g(q, p) for q in (1, 2, 3)] for p in (0.3, 0.85)])
"""
    env = dict(os.environ, SPEAKER_OWN='1')
    out = subprocess.run([sys.executable, '-c', code], cwd=HERE, env=env, capture_output=True, text=True).stdout
    return json.loads([l for l in out.splitlines() if l.startswith('RES')][0][4:].replace("'", '"'))


if __name__ == '__main__':
    men = {'ow0n': np.array(MEN['F30'], float), 'ow1n': np.array(MEN['F85'], float)}
    tgt = dict(men); log = []
    for it in range(int(sys.argv[1]) if len(sys.argv) > 1 else 2):
        print('pass', it, flush=True); fit_all(tgt)
        r = rendered(); rr = {'ow0n': np.array(r[0]), 'ow1n': np.array(r[1])}
        print('  rendered 30 %% %s  85 %% %s  (men %s / %s)' % (np.round(r[0]).astype(int), np.round(r[1]).astype(int), MEN['F30'], MEN['F85']), flush=True)
        log.append(dict(it=it, target={k: v.tolist() for k, v in tgt.items()}, rendered=r))
        tgt = {k: tgt[k] * men[k] / rr[k] for k in tgt}
    print('final pass', flush=True); fit_all(tgt); r = rendered()
    print('  rendered 30 %% %s  85 %% %s' % (np.round(r[0]).astype(int), np.round(r[1]).astype(int)))
    log.append(dict(final=True, target={k: v.tolist() for k, v in tgt.items()}, rendered=r))
    json.dump(log, open(os.path.join(HERE, '..', 'research', 'runs', 'd31', 'owfit_log.json'), 'w'), indent=1)
