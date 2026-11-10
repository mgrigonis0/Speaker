"""Stage B(a): check Story's (2005) published model with our acoustic network.
1. Identify the ten Table IV vowels by their F1/F2 (nearest of our 11 MRI vowels in log F1-F2).
2. Fit q1, q2 of Story's modes to each of our MRI 2008 vowels' F1-F3 (17.46 cm tract, tier III length to match each
   vowel's MRI length via larynx/lip terms is left for the articulators): errors must be within 5-10 %.
Writes ../renders/sb_story_check.json and story_q.json (fitted q per vowel).
Usage (from prototype/): python3 sb_story_check.py"""
import sys, json; sys.path.insert(0, '.')
import numpy as np
from scipy.optimize import minimize
import story_vt as SV, vt_model as V
import phys_tract as P
N = 1 << 17


def formants(A, L, n=3):
    arr, k = P.build_voice(A, L, sub=False, glottis=False, nose=False)
    src = np.zeros(N); src[0] = P.FS_INT
    out = P.simulate(arr['A'], arr['dx'], arr['wall'], arr['S'], arr['wm'], arr['wr'], arr['wk'], arr['bl'], arr['br'],
                     arr['bt'], arr['bA'], arr['blen'], N, k['tract'][0], src, np.zeros(N), 8 * 980.0,
                     k['tract'][len(k['tract']) // 2], k.get('lip_b', -1), getattr(P, 'VISC_EFF', P.VISC_F), P.FS_INT, 1.0, 1.0)[0]
    f = np.fft.rfftfreq(N, 1 / P.FS_INT); H = 20 * np.log10(np.abs(np.fft.rfft(out)) + 1e-20)
    pk = [p[0] for p in P.peaks(f, H, 100, 4000, n)]
    return pk + [float('nan')] * (n - len(pk))


def rnd(x):
    return [round(v) if np.isfinite(v) else None for v in x]

if __name__ == '__main__':      # Routine 1: importing this module must not refit and rewrite story_q.json
    R = dict(table_iv={}, fit={})
    mri = {v: formants(V.vowel(v), V.section_length(v) * len(V.vowel(v))) for v in V.VOWELS}
    for k, (q1, q2) in enumerate(SV.TABLE_IV):
        A, L = SV.area_function(q1, q2); Au, tot = SV.to_uniform(A, L)
        f = formants(Au, tot)
        best = min(V.VOWELS, key=lambda v: (np.log(f[0] / mri[v][0])) ** 2 + (np.log(f[1] / mri[v][1])) ** 2) if np.isfinite(f[1]) else None
        R['table_iv'][k] = dict(q=[q1, q2], formants=rnd(f), nearest=best)
        print('Table IV row', k, (q1, q2), 'F', rnd(f), '->', best, (mri[best][:2] if best else None), flush=True)
    PREV = {v: tuple(x[:2]) for v, x in json.load(open('story_q.json')).items()}   # previous fit as start
    worst = 0.0
    for v in V.VOWELS:
        tgt = mri[v]; L_mri = V.section_length(v) * len(V.vowel(v))
        _av = np.asarray(V.vowel(v)); a_mri = float(np.min(_av[len(_av) // 10:]))
        def cost(qq):
            pg, pm = float(np.clip(qq[2], -2, 2)), float(np.clip(qq[3], -2, 2))     # tier III: larynx and lip length (cm)
            A, L = SV.area_function(qq[0], qq[1], pg=pg, pm=pm); Au, tot = SV.to_uniform(A, L * (L_mri - pg * 0 - 0) / SV.D / SV.N if False else L)
            r = formants(Au, tot)
            # length held near the MRI length (a measurement): 0.5 cm off costs about as much as a 5 % formant error
            # Stage B: the airway may not be narrower than the MRI's own narrowest point (outside the larynx tube): a
            # formant-only fit found unphysical pinches (/V/ 0.058 cm^2 vs MRI 0.17), which choke voicing in running
            # singing. 25 % narrower costs about as much as a 5 % formant error.
            amin = float(np.min(A[len(A) // 10:])); pinch = max(0.0, np.log(a_mri / max(amin, 1e-4)))
            return sum((np.log(a / b)) ** 2 if np.isfinite(a) else 1.0 for a, b in zip(r, tgt)) + np.log(1.05) ** 2 * ((tot - L_mri) / 0.5) ** 2 \
                + (np.log(1.05) / np.log(1.25)) ** 2 * pinch ** 2
        dL = float(np.clip(L_mri - SV.N * SV.D, -2, 2))
        def nm(x0):
            x0 = np.asarray(x0, float); simp = [x0] + [x0 + np.eye(4)[j] * (0.6 if j < 2 else 0.5) for j in range(4)]
            return minimize(cost, x0, method='Nelder-Mead', options=dict(xatol=1e-3, fatol=1e-7, maxiter=220, initial_simplex=np.array(simp)))
        q0 = PREV.get(v, (0.0, 0.0))
        o = min((nm(s0) for s0 in [(q0[0], q0[1], 0.0, dL), (q0[0], q0[1], -dL, 0.0), (q0[0], q0[1], 0.0, 0.0)]), key=lambda o: o.fun)
        pg, pm = float(np.clip(o.x[2], -2, 2)), float(np.clip(o.x[3], -2, 2))
        A, L = SV.area_function(o.x[0], o.x[1], pg=pg, pm=pm); Au, tot = SV.to_uniform(A, L); r = formants(Au, tot)
        err = [round(100 * (a - b) / b, 1) if np.isfinite(a) else 99.0 for a, b in zip(r, tgt)]
        worst = max(worst, max(abs(e) for e in err))
        R['fit'][v] = dict(q=[round(float(x), 3) for x in o.x[:2]], pg=round(pg, 2), pm=round(pm, 2), length=round(float(L.sum()), 2), mri_length=round(L_mri, 2), mri=rnd(tgt), model=rnd(r), err_pct=err)
        print(v, 'q', np.round(o.x[:2], 3), 'pg/pm', round(pg, 2), round(pm, 2), 'len', round(float(L.sum()), 2), '(MRI', round(L_mri, 2), ')', 'MRI', rnd(tgt), 'model', rnd(r), 'err', err, flush=True)
    R['worst_abs_err_pct'] = worst; print('worst |err|', worst, '%')
    json.dump(R, open('../renders/sb_story_check.json', 'w'), indent=1)
    json.dump({v: R['fit'][v]['q'] + [R['fit'][v]['pg'], R['fit'][v]['pm']] for v in R['fit']}, open('story_q.json', 'w'), indent=1)
