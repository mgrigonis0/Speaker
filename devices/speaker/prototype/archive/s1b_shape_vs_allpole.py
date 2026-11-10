"""S1b: singer /a/ tract transfer (lips volume velocity / glottal source, radiation included via 'out') with the
glottis closed and open (Ag 0.03 / 0.05 cm^2, subglottal tract attached) vs an all-pole reference with the same
formant frequencies and the bandwidths measured in men during phonation (Hanna, Smith & Wolfe 2016 JASA 139:2924,
Table II: R1 85, R2 90, R3 85 Hz; R4, R5 taken as 100 Hz, not measured there) and the same radiation (+6 dB/oct).
Both normalised at 80-1000 Hz; printed in 100 Hz steps 400-3500 Hz.
Usage (from prototype/): python3 s1b_shape_vs_allpole.py"""
import sys, json; sys.path.insert(0, '.')
import numpy as np
import phys_tract as P, vt_model as V

A, L = V.sung('aa')


def tf(Ag, **kw):
    if Ag > 0:
        arr, k = P.build_voice(A, L, sub=True, glottis=True, nose=False, **kw)
    else:
        arr, k = P.build_voice(A, L, sub=False, glottis=False, nose=False, **kw)
    return P.transfer(arr, k, Ag=Ag)


def allpole(f, F, B):
    s = 2j * np.pi * f; H = np.ones_like(s)
    for Fi, Bi in zip(F, B):
        p = -np.pi * Bi + 2j * np.pi * Fi
        H *= (p * np.conj(p)) / ((s - p) * (s - np.conj(p)))
    return 20 * np.log10(np.abs(H * s) + 1e-20)


def norm(f, H):
    m = (f > 80) & (f < 1000)
    return H - 10 * np.log10(np.mean(10 ** (H[m] / 10)))


if __name__ == '__main__':
    f, H0 = tf(0.0)
    pk = P.peaks(f, H0, 100, 4500, 5); F = [p[0] for p in pk]
    print('closed-glottis formants', [(round(p[0]), round(p[1])) for p in pk])
    ref = norm(f, allpole(f, F, [85, 90, 85, 100, 100]))
    curves = {'closed': norm(f, H0)}
    for ag in (0.03, 0.05):
        curves[f'open{ag}'] = norm(*tf(ag))
    grid = np.arange(400, 3600, 100); out = {}
    print(' f(Hz)  allpole(Hanna B)  ' + '  '.join(f'{k:>9s}' for k in curves))
    for g in grid:
        i = np.argmin(np.abs(f - g))
        print(f'{g:5d}   {ref[i]:8.1f}        ' + '  '.join(f'{curves[k][i]:9.1f}' for k in curves))
    out = dict(F=F, grid=grid.tolist(), allpole=[float(ref[np.argmin(np.abs(f - g))]) for g in grid],
               **{k: [float(v[np.argmin(np.abs(f - g))]) for g in grid] for k, v in curves.items()})
    json.dump(out, open('../renders/s1b_shape_vs_allpole.json', 'w'), indent=1)
