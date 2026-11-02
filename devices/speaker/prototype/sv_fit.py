"""Recalibrate the vowels to singers (2026-11-02): fit the shared lower tract (articulate.LOWER: epilarynx tube area,
larynx lowering, hypopharynx widening) and each vowel's Story coefficients (q1, q2, lip / larynx length terms) to the
male VocalSet singers' F1-F4 (sv_vowel_targets.py), then refit the vowels VocalSet does not sing by mapping their MRI
formants with the singers / MRI ratios of the nearest cardinal vowels.
Shared settings are searched on a grid inside documented ranges: epilarynx area 0.2-0.5 cm^2 (our speaker's /a/ tube
~0.2-0.33), larynx lowering 0.8-1.6 cm and hypopharynx widening 22-45 % (vt_model.singer: Mainka et al. 2015 averages
and the 'open throat' values already in singer.SUNG_KW comments).
Cost per vowel: sum of w_k ln(F_k / T_k)^2 over F1-F4 (w = 1, 1, 1, 0.5; /u/ F2 0.3: its singer spread is wide, the
tracker misses F2 for some singers), + an airway floor (no narrower than the MRI vowel's own narrowest point above
the epilarynx: 25 % narrower costs as much as a 5 % formant error) + lip / larynx length terms kept within +-2 cm.
Usage (from prototype/): python3 sv_fit.py  -> ../renders/sv_fit.json, story_q.json (old one kept as story_q_mri.json)"""
import sys, json, itertools, shutil, os; sys.path.insert(0, '.')
import numpy as np
from scipy.optimize import minimize
import articulate as AR, story_vt as SV, vt_model as V, phys_tract as P

N = 1 << 15
CARD = {'a': 'aa', 'e': 'eh', 'i': 'ii', 'o': 'oo', 'u': 'uu'}
W = np.array([1.0, 1.0, 1.0, 0.5])


def formants4(A, L):
    arr, k = P.build_voice(A, L, sub=False, glottis=False, nose=False)
    src = np.zeros(N); src[0] = P.FS_INT
    out = P.simulate(arr['A'], arr['dx'], arr['wall'], arr['S'], arr['wm'], arr['wr'], arr['wk'], arr['bl'], arr['br'],
                     arr['bt'], arr['bA'], arr['blen'], N, k['tract'][0], src, np.zeros(N), 8 * 980.0,
                     k['tract'][len(k['tract']) // 2], k.get('lip_b', -1), getattr(P, 'VISC_EFF', P.VISC_F), P.FS_INT, 1.0, 1.0)[0]
    f = np.fft.rfftfreq(N, 1 / P.FS_INT); H = 20 * np.log10(np.abs(np.fft.rfft(out)) + 1e-20)
    pk = [p[0] for p in P.peaks(f, H, 100, 4500, 5)]
    return np.array((pk + [np.nan] * 4)[:4])


def mri_floor(v):
    a = np.asarray(V.vowel(v)); x = (np.arange(len(a)) + 0.5) * V.section_length(v)
    return float(np.min(a[x > AR.LOWER['epi_len'] + 0.4]))


def fit_vowel(v, T, w, x0):
    floor = mri_floor(v)
    def cost(p):
        q1, q2, pg, pm = p
        if abs(pg) > 2 or abs(pm) > 2:
            return 10.0
        A, L = AR.frame(q1, q2, pg, pm, [], 45)
        F = formants4(A, L)
        e = np.where(np.isfinite(F), np.log(F / T), 1.0)
        xs = (np.arange(45) + 0.5) * L / 45
        amin = float(np.min(A[xs > AR.LOWER['epi_len'] + 0.4]))
        pinch = max(0.0, np.log(floor / max(amin, 1e-4)))
        return float(np.sum(w * e ** 2) + (np.log(1.05) / np.log(1.25)) ** 2 * pinch ** 2)
    simp = [x0] + [np.asarray(x0) + np.eye(4)[j] * (0.6 if j < 2 else 0.4) for j in range(4)]
    o = minimize(cost, x0, method='Nelder-Mead', options=dict(maxiter=160, xatol=1e-3, fatol=1e-7, initial_simplex=np.array(simp)))
    return o.x, o.fun


def run(mapped_only=False):
    T = json.load(open('../renders/sv_vowel_targets.json'))['summary']
    targets = {CARD[c]: np.array(T[c]['F_median'], float) for c in CARD}
    q_old = json.load(open('story_q.json'))
    AR.LOWER['epi_tube'] = True
    best = None; grid = []
    if mapped_only:                    # reuse the shared settings and cardinal fits of the last full run
        prev = json.load(open('../renders/sv_fit.json'))
        best = (0.0, prev['shared'], {v: (prev['vowels'][v]['q'], 0.0) for v in targets}); grid = prev['grid']
    for ea, dr, wd in ([] if mapped_only else itertools.product((0.2, 0.3, 0.4, 0.5), (0.8, 1.2, 1.6), (0.219, 0.45))):
        AR.LOWER.update(epi_area=ea, drop=dr, widen=wd)
        tot = 0.0; fits = {}
        for v, Tv in targets.items():
            w = W.copy()
            if v == 'uu':
                w[1] = 0.3
            x, c = fit_vowel(v, Tv, w, list(q_old[v]))
            fits[v] = (x.tolist(), c); tot += c
        grid.append(dict(epi_area=ea, drop=dr, widen=wd, cost=round(tot, 5)))
        print(grid[-1], flush=True)
        if best is None or tot < best[0]:
            best = (tot, dict(epi_area=ea, drop=dr, widen=wd), fits)
    tot, sh, fits = best
    AR.LOWER.update(sh)
    # vowels VocalSet does not sing: their MRI formants (singer's lower tract as before) times the singers / MRI
    # ratios of the cardinal vowels, inverse-distance weighted in the MRI log F1-F2 plane
    mri = {v: formants4(*V.sung(v)) for v in V.VOWELS}
    ratio = {v: targets[v] / mri[v] for v in targets}
    allT = dict(targets)
    for v in V.VOWELS:
        if v in targets:
            continue
        d = {c: np.hypot(*np.log(mri[v][:2] / mri[c][:2])) for c in targets}
        wts = {c: 1.0 / max(d[c], 1e-3) ** 2 for c in targets}; sw = sum(wts.values())
        allT[v] = mri[v] * sum(wts[c] * ratio[c] for c in targets) / sw
    out = dict(shared=sh, grid=grid, vowels={})
    qn = {}
    for v in V.VOWELS:
        w = W.copy()
        if v == 'uu':
            w[1] = 0.3
        if v not in targets:
            # mapped targets: MRI peak picking can mislabel F3 / F4 (/V/, /O/ gave F3 > F4): order them and trust
            # F3, F4 less than the singers' measured cardinal vowels
            allT[v] = np.sort(allT[v]); w = np.array([1.0, 1.0, 0.5, 0.25])
        x, c = (np.array(fits[v][0]), fits[v][1]) if v in fits else fit_vowel(v, allT[v], w, list(q_old[v]))
        A, L = AR.frame(*x, [], 45); F = formants4(A, L)
        out['vowels'][v] = dict(q=np.round(x, 3).tolist(), target=np.round(allT[v]).tolist(), model=np.round(F).tolist(),
                                err_pct=np.round(100 * (F / allT[v] - 1), 1).tolist(), length=round(L, 2),
                                source='VocalSet singers' if v in targets else 'MRI x cardinal ratios')
        qn[v] = [round(float(z), 3) for z in x]
        print(v, out['vowels'][v], flush=True)
    if not os.path.exists('story_q_mri.json'):
        shutil.copy('story_q.json', 'story_q_mri.json')
    json.dump(qn, open('story_q.json', 'w'), indent=1)
    json.dump(out, open('../renders/sv_fit.json', 'w'), indent=1)


if __name__ == '__main__':
    run(mapped_only='--mapped-only' in sys.argv)
