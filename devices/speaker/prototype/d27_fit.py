"""D27: vowel targets refitted to the men's vowels measured at voice F0 <= 180 Hz (d27_vowels: NUS / GTSinger sung men,
LibriSpeech spoken where the sung count is under 20), as d23_fit does it (posture prior, physical limits; F1-F3 from the
men, F4 from the nearest cardinal at low weight). Monophthongs at 50 %, diphthongs 25 % -> 90 % (the narrow ones, ow and ey, start at 50 %: at 25 % they are still in the
onset consonant's transition; the engine adds its own, LOCUS).
Lips: our fits so far left the lips free, and the optimizer opened them to the limit (5.03 cm^2) for nearly every vowel,
English o and ow included (unrounded). Measured lip openings (narrowest area in the last 1.5 cm, Dresden Vocal Tract
Dataset, two men, MRI; g_dvtd.py): tense u 0.35 / 0.50, tense o 0.54 / 0.83, lax u 0.95, lax o 1.74, schwa 1.69,
unrounded a 2.65-4.84, e / i / ih 0.80-2.65 (median ~2.2), ae 2.43-3.08. English keeps lip rounding for u and o and
fronts them with the tongue (Havenhill, ICPhS 2019). The lip area is now a fitted target too (LIP below).
-> renders/g_vowels_low.json (SPEAKER_VSET=low).  python3 d27_fit.py"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import g_tract as GTR, g_vowels as GV, g_tongue as GT
from scipy.optimize import minimize
CORR = os.environ.get('D27_CORR')        # engine pass (d27_engine): target x (men / rendered) -> g_vowels_low2
OUT = os.path.join(HERE, '..', 'renders', 'g_vowels_low%s%s.json' % ('2' if CORR else '', os.environ.get('D27_PART', '')))
M = json.load(open(os.path.join(HERE, '..', 'research', 'runs', 'd27', 'vowels_lowf0.json')))
def m(v, q):
    r = M.get(v + '|sung')
    if not r or r['n'] < 20: r = M[v + '|spoken']
    return r[q]
G = json.load(open(os.path.join(HERE, '..', 'renders', 'g_vowels.json')))['male']
F4 = {c: G[c]['F'][3] for c in 'aeiou'}
T = {'aa': (m('aa', 'F50'), 'a'), 'ae': (m('ae', 'F50'), 'a'), 'ah': (m('ah', 'F50'), 'a'), 'aw': (m('ao', 'F50'), 'o'),
     'eh': (m('eh', 'F50'), 'e'), 'ih': (m('ih', 'F50'), 'i'), 'ii': (m('iy', 'F50'), 'i'), 'uh': (m('uh', 'F50'), 'u'),
     'uu': (m('uw', 'F50'), 'u'), 'ax': (m('ah', 'F50'), 'a'),
     'ey': (m('ey', 'F50'), 'e'), 'ey1': (m('ey', 'F90'), 'i'), 'ay0': (m('ay', 'F25'), 'a'), 'ay1': (m('ay', 'F90'), 'i'),
     'oy0': (m('oy', 'F25'), 'o'), 'oy1': (m('oy', 'F90'), 'i'), 'ow0': (m('ow', 'F50'), 'o'), 'ow1': (m('ow', 'F90'), 'o'),
     'aw0': (m('aw', 'F25'), 'a'), 'aw1': (m('aw', 'F90'), 'u')}
LIP = {'uu': 0.43, 'uh': 0.95, 'ow0': 1.2, 'ow1': 0.69, 'aw': 1.74, 'oy0': 1.74, 'aw1': 0.95,
       'aa': 3.2, 'ah': 3.2, 'ae': 2.75, 'ay0': 3.2, 'aw0': 3.2, 'ax': 1.69,
       'eh': 2.2, 'ih': 2.2, 'ii': 2.2, 'ey': 2.2, 'ey1': 2.2, 'ay1': 2.2, 'oy1': 2.2}
# ends of ow and aw from open syllables (d27_diphend: no coda transition; sung men, 75 %)
DO = json.load(open(os.path.join(HERE, '..', 'research', 'runs', 'd27', 'diph_open.json')))
T['ax'] = ([416.0, 1470.0, 2490.0], 'a')    # the vowel of 'the' (bench refs: men spoken 417 / 1407, sung 415 / 1476 at 50 %)
T['ow1'] = (DO['ow|sung']['F75'], 'o'); T['aw1'] = (DO['aw|sung']['F75'], 'u')
A = GTR.anatomy(GV.REF); R, mu, Ci, Pp = GV.prior(GV.REF); res = json.load(open(OUT)) if os.path.exists(OUT) else {}
lo = np.r_[mu - 5 * np.sqrt(np.diag(np.linalg.inv(Ci))), GV.LIP_H[0], 0.0]; hi = np.r_[mu + 5 * np.sqrt(np.diag(np.linalg.inv(Ci))), GV.LIP_H[1], 1.5]
def fitlip(t, w, la, starts):
    def cost(x):
        x = np.clip(x, lo, hi); F, a, seg = GV.formants(A, x, R)
        e = np.where(np.isfinite(F), np.log(F / t), 1.0); m = (x[:7] - mu) @ Ci @ (x[:7] - mu)
        loop = max(0.0, GT.span(x[:7], R) - 1.2 * np.pi)
        return float(np.sum(w * e ** 2) + (np.log(1.025) ** 2 / 4) * m + 10 * loop + GV.phys_penalty(a, seg, x) + 0.02 * np.log(a[-1] / la) ** 2)
    best = None
    for s in starts:
        o = minimize(cost, np.clip(s, lo, hi), method='Nelder-Mead', options=dict(maxiter=500, xatol=1e-3, fatol=1e-8))
        if best is None or o.fun < best.fun: best = o
    return np.clip(best.x, lo, hi), best.fun
for k, (f, card) in T.items():
    if k in res or (len(sys.argv) > 1 and k not in sys.argv[1:]): continue
    t = np.array(list(f[:3]) + [F4[card]], float); w = np.array([1.0, 1.0, 0.5, 0.15])
    if CORR:
        RR = json.load(open(os.path.join(HERE, '..', 'research', 'runs', 'd27', CORR))); rend = RR[k if k in RR else 'ah']
        PV = json.load(open(os.path.join(HERE, '..', 'renders', 'g_vowels_low.json'))); prev = PV[k if k in RR else 'ah']['F'][:3]
        t[:3] = t[:3] * np.array(prev) / np.array(rend)    # the fit model's F -> what the engine renders from it
    starts = [np.array(G[c]['x']) for c in (card, 'a', 'e')] + [np.r_[mu, 0.6, 0.3]]
    x, c = fitlip(t, w, LIP[k], starts); F, a, seg = GV.formants(A, x, R)
    res[k] = dict(x=x.round(3).tolist(), F=np.round(F).tolist(), target=np.round(t).tolist(), err_pct=np.round(100 * (F / t - 1), 1).tolist(), lipA=round(float(a[-1]), 2), lip_target=LIP[k],
                  source='men at F0 <= 180 Hz (sung NUS + GTSinger; spoken LibriSpeech if sung n < 20), d27')
    json.dump(res, open(OUT, 'w'), indent=1)
    print('%-4s target %s -> F %s  lip %.2f (target %.2f)' % (k, np.round(t[:3]).astype(int), np.round(F[:3]).astype(int), a[-1], LIP[k]), flush=True)
