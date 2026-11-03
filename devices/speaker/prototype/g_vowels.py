"""Phase G-a3: vowels as articulator targets.
1. Male: for the reference person's anatomy (measured walls, g_tract) and the singer's technique, fit each cardinal
   vowel's tongue + lips (9 numbers) to the male VocalSet singers' F1-F4 (sv_vowel_targets.json), with a posture prior:
   the tongue must stay within what this person's tongue did in their own MRI frames ( Mahalanobis penalty,
   2 standard deviations cost as much as a 2.5 % formant error). Pass: F1, F2 within 5 %, F3 within 8 %.
2. Female (held out, no refit): the same targets in the anatomy scaled by Vorperian et al. 2011's female / male ratios
   (vertical: posterior cavity length 5.09 / 6.64; horizontal: VT-O 8.11 / 8.48; lip thickness 1.31 cm; epilarynx
   length by the vertical ratio), compared with VocalSet women (sv_vowel_targets_f.json; their o and e F1 are locked to
   2 F0 and are not used; o uses the women's "row" vowel). Pass: F1, F2 within 10 %, F3 within 12 %.
3. Story check: fit the tongue to Story's MRI area functions (1996 / 2008 male, 1998 female, shape on normalised
   length): log-area rms <= 0.35 (male) / 0.45 (female).
Output: renders/g_vowels.json (targets = articulator positions), fig/g_vowels.png."""
import os, sys, json
import numpy as np
from scipy.optimize import minimize
import g_tract as GTR, g_tongue as GT, sv_fit, vt_model as V

HERE = os.path.dirname(os.path.abspath(__file__))
REF = int(os.environ.get('G_REF', '4'))
W = np.array([1.0, 1.0, 1.0, 0.5])
FEM = dict(y=5.09 / 6.64, x=8.11 / 8.48, lip_th=1.31)
MALE_LIP = 1.47


def prior(s):
    F = json.load(open(os.path.join(HERE, '..', 'renders', 'g_tongue_fit.json')))['S%d' % s]
    P = np.array([p for p, e in zip(F['params'], F['rms']) if p is not None and e is not None and e <= 0.20
                  and GT.span(np.array(p), F['R']) <= 1.2 * np.pi])        # clean fits only (no loops)
    mu = P.mean(0); C = np.cov(P.T) + np.eye(P.shape[1]) * 0.01
    return F['R'], mu, np.linalg.inv(C), P


def uniform(a, seg, n=44):
    s = np.r_[0, np.cumsum(seg)]; L = s[-1]; c = 0.5 * (s[:-1] + s[1:])
    g = (np.arange(n) + 0.5) * L / n
    return np.interp(g, c, a), L


def formants(A, x, R, sing=True, scale=None, lip_th=MALE_LIP, epi=GTR.EPI):
    a, seg = GTR.area_function(A, x[:7], R, x[7], x[8], lip_th=lip_th, sing=sing, scale=scale, epi=epi)
    au, L = uniform(a, seg)
    return sv_fit.formants4(au, L), a, seg


# Physical limits of a vowel (slice 1, 2026-11-03), measured on Story's MRI vowels (1996 + 2008, same man): no
# section between the epilarynx and the lips narrower than 0.09 cm^2 (his narrowest vowel constriction, /i/ 1996), and
# a lip opening between 0.11 and 5.03 cm^2 (his /u/ and /a/). Without them the fit reached its formants with a tongue-tip
# near-closure in /o/ and /U/ (0.06 / 0.04 cm^2: voicing stopped in "row") and lips up to 7.8 cm^2.
V_MIN_A = 0.09
LIP_A = (0.11, 5.03)
LIP_H = tuple((a / GTR.LIPS[0]) ** (1 / GTR.LIPS[1]) for a in LIP_A)


def phys_penalty(a, seg, x):
    nl = max(1, int(round((MALE_LIP + x[8]) / GTR.STEP)))
    m = float(np.min(a[:-nl]))
    return 100.0 * max(0.0, (V_MIN_A - m) / V_MIN_A) ** 2


def fit(A, T, R, mu, Ci, x0, w=W, lam=1.0, phys=True):
    # hard limits +-5 sd of the person's counting postures (sung cardinal vowels are more extreme than counting: at +-3
    # sd, a and i sat on the limits, 2026-11-03); the soft posture penalty is unchanged
    lh = LIP_H if phys else (0.05, 2.0)
    lo = np.r_[mu - 5 * np.sqrt(np.diag(np.linalg.inv(Ci))), lh[0], 0.0]; hi = np.r_[mu + 5 * np.sqrt(np.diag(np.linalg.inv(Ci))), lh[1], 1.5]
    def cost(x):
        x = np.clip(x, lo, hi)
        F, a, seg = formants(A, x, R)
        e = np.where(np.isfinite(F), np.log(F / T), 1.0)
        m = (x[:7] - mu) @ Ci @ (x[:7] - mu)
        loop = max(0.0, GT.span(x[:7], R) - 1.2 * np.pi)
        return float(np.sum(w * e ** 2) + lam * (np.log(1.025) ** 2 / 4) * m + 10 * loop + (phys_penalty(a, seg, x) if phys else 0.0))
    best = None
    for start in x0:
        o = minimize(cost, np.clip(start, lo, hi), method='Nelder-Mead', options=dict(maxiter=500, xatol=1e-3, fatol=1e-8))
        if best is None or o.fun < best.fun: best = o
    return np.clip(best.x, lo, hi), best.fun


def main(only=None):
    out = os.path.join(HERE, '..', 'renders', 'g_vowels.json')
    old = json.load(open(out)) if os.path.exists(out) else {}
    A = GTR.anatomy(REF)
    R, mu, Ci, P = prior(REF)
    T = json.load(open(os.path.join(HERE, '..', 'renders', 'sv_vowel_targets.json')))['summary']
    Tf = json.load(open(os.path.join(HERE, '..', 'renders', 'sv_vowel_targets_f.json')))['summary']
    res = dict(ref=REF, R=R, male=old.get('male', {}) if old.get('ref') == REF else {}, female={})
    # starts: the person's own MRI postures closest in shape class (all frames, a few spread ones) + mean
    idx = np.linspace(0, len(P) - 1, 3).astype(int)
    for v in 'aeiou':
        if (only and v not in only) or (not only and v in res['male']):
            continue
        t = np.array(T[v]['F_median'], float)
        w = W.copy()
        if v == 'u': w[1] = 0.3
        starts = [np.r_[P[i], 0.6, 0.3] for i in idx] + [np.r_[mu, 0.5, 0.5]]
        x, c = fit(A, t, R, mu, Ci, starts, w)
        F, a, seg = formants(A, x, R)
        err = 100 * (F / t - 1)
        ok = bool(abs(err[0]) <= 5 and abs(err[1]) <= 5 and abs(err[2]) <= 8)
        res['male'][v] = dict(x=x.round(3).tolist(), F=np.round(F).tolist(), target=t.tolist(), err_pct=np.round(err, 1).tolist(), pass_=ok,
                              length=round(float(seg.sum()), 2), area=np.round(a, 3).tolist())
        print('male %s F %s target %s err %% %s %s L %.2f' % (v, np.round(F), t, np.round(err, 1), 'PASS' if ok else 'FAIL', seg.sum()), flush=True)
        json.dump(res, open(out, 'w'), indent=1)
    if any(v not in res['male'] for v in 'aeiou'):
        return
    # female: scale about the glottis end of the posterior wall (bottom) / incisor x
    O = GTR.outer_wall(A)
    about = (O[-1, 0], O[-1, 1])
    sc = dict(x=FEM['x'], y=FEM['y'], about=about)
    epi_f = (GTR.EPI[0] * FEM['y'], GTR.EPI[1])
    row = json.load(open(os.path.join(HERE, '..', 'renders', 'm3_row_measure.json')))['female']['summary']
    for v in 'aeiou':
        x = np.array(res['male'][v]['x'])
        F, a, seg = formants(A, x, R, scale=sc, lip_th=FEM['lip_th'], epi=epi_f)
        t = np.array(Tf[v]['F_median'], float)
        use = [True, True, True]
        if v == 'e': use[0] = False
        if v == 'o': t[0], t[1] = row['ow_F1_20']['med'], row['ow_F2_20']['med']
        err = 100 * (F / t - 1)
        ok = bool((not use[0] or abs(err[0]) <= 10) and abs(err[1]) <= 10 and abs(err[2]) <= 12)
        res['female'][v] = dict(F=np.round(F).tolist(), target=t.tolist(), err_pct=np.round(err, 1).tolist(), pass_=ok,
                                f1_used=use[0], length=round(float(seg.sum()), 2))
        print('female %s F %s target %s err %% %s %s L %.2f' % (v, np.round(F), t, np.round(err, 1), 'PASS' if ok else 'FAIL', seg.sum()), flush=True)
    json.dump(res, open(out, 'w'), indent=1)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else None)
