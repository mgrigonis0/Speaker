"""Stage B(a)1: vowel tier of a Story-type area-function model, derived from the same speaker's MRI vowels the engine
uses (vt_model, Story 2008: 11 vowels x 44 sections).

  D(x) = sqrt(4 A(x) / pi)                 equivalent diameter per section
  D(x) = Omega(x) + q1 phi1(x) + q2 phi2(x)  (Omega = mean, phi = first principal components of D over the vowels)
  A(x) = pi / 4 * D(x)^2

The diameter form keeps areas positive. NOTE: believed to be Story's (2005) form; unverified until the paper is read
(PDF blocked in this session). Vowel length is kept per vowel here (the length tier comes with the articulators).
Check (Stage B pass criterion): F1-F3 of each 2-mode reconstruction within 5-10 % of the full MRI shape's (closed
glottis transfer function, the S1 network without nose / subglottal tract).
Writes out/sb_modes.npz (Omega, phi1, phi2, q per vowel) and ../renders/sb_vowel_modes.json.
Usage (from prototype/): python3 sb_vowel_modes.py"""
import sys, os, json; sys.path.insert(0, '.')
import numpy as np
import phys_tract as P, vt_model as V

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


A = np.array([V.vowel(v) for v in V.VOWELS]); Ls = np.array([V.section_length(v) * A.shape[1] for v in V.VOWELS])
D = np.sqrt(4 * A / np.pi)
Om = D.mean(0); X = D - Om
U, s, Vt = np.linalg.svd(X, full_matrices=False)
var = s ** 2 / np.sum(s ** 2)
phi = Vt[:3]; q = X @ phi.T
res = dict(variance_explained=[round(float(v), 3) for v in var[:4]], vowels={})
print('variance explained by modes 1..4:', np.round(var[:4], 3))
worst = 0.0
for i, v in enumerate(V.VOWELS):
    full = formants(A[i], Ls[i])
    rows = {}
    for nm in (2, 3):
        Dr = Om + q[i, :nm] @ phi[:nm]
        Ar = np.pi / 4 * np.maximum(Dr, 0.05) ** 2
        rec = formants(Ar, Ls[i])
        err = [round(100 * (r - f) / f, 1) for r, f in zip(rec, full)]
        rows[f'{nm}_modes'] = dict(formants=[round(x) if np.isfinite(x) else None for x in rec], err_pct=[e if np.isfinite(e) else None for e in err])
    # formant-to-coefficient fit (Story & Titze 1998 style): q1, q2 chosen to match F1-F3 (log-frequency error)
    from scipy.optimize import minimize
    def cost(qq):
        Ar = np.pi / 4 * np.maximum(Om + qq @ phi[:2], 0.05) ** 2
        r = formants(Ar, Ls[i])
        return sum((np.log(a / b)) ** 2 if np.isfinite(a) else 1.0 for a, b in zip(r, full))
    o = minimize(cost, q[i, :2], method='Nelder-Mead', options=dict(xatol=1e-3, fatol=1e-6, maxiter=60))
    Ar = np.pi / 4 * np.maximum(Om + o.x @ phi[:2], 0.05) ** 2; rec = formants(Ar, Ls[i])
    rows['2_modes_fit'] = dict(q=[round(float(x), 3) for x in o.x], formants=[round(x) if np.isfinite(x) else None for x in rec],
                               err_pct=[round(100 * (r - f) / f, 1) if np.isfinite(r) else None for r, f in zip(rec, full)])
    q[i, :2] = o.x
    worst = max(worst, max((abs(e) if e is not None else 99.0) for e in rows['2_modes_fit']['err_pct']))
    res['vowels'][v] = dict(full=[round(x) for x in full], q=[round(float(x), 3) for x in q[i, :3]], **rows)
    print(f"{v}: full {res['vowels'][v]['full']}  2 modes LSQ err {rows['2_modes']['err_pct']}  2 modes formant-fit err {rows['2_modes_fit']['err_pct']}", flush=True)
res['worst_abs_err_pct_2modes_fit'] = worst
print('worst |error| with 2 fitted modes:', worst, '%')
np.savez(os.path.join('out', 'sb_modes.npz'), Omega=Om, phi=phi, q=q, vowels=np.array(V.VOWELS), lengths=Ls)
json.dump(res, open('../renders/sb_vowel_modes.json', 'w'), indent=1)
