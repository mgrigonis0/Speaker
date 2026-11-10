"""
Tube engine v2 (step A fixes, driven by the real-vocal time-frequency comparison):
- harmonics are NOT low-passed: real singers keep clean harmonic lines to 7-8 kHz
- piriform sinuses: two closed side branches at the top of the epilarynx carve the
  4-6 kHz spectral dips seen in real voices (N-way Kelly-Lochbaum junction)
- one shared tract step for synthesis and for shape fitting, so fitted vowels match
- frequency-dependent lip reflection kept (broadens high resonances, no ringing)
"""
import numpy as np
from numba import njit
from scipy.optimize import minimize
from tube_engine import lf_params, lf_value, FS2, DX, GLOT_REFL, LIP_REFL, FADE, EPI_CM, PLACE

LIP_CUT = 5000.0
SINUS_CM = (1.98, 1.59)        # -> closed-tube zeros near c/4L: ~4.4 and ~5.5 kHz
SINUS_AREA = (0.8, 0.6)
SINUS_REFL = 0.95


def sinus_spec(n):
    e = max(2, int(round(EPI_CM / DX)))
    lens = np.array([max(1, int(round(c / DX))) for c in SINUS_CM], np.int64)
    return e, lens, np.array(SINUS_AREA, float)


@njit(cache=True)
def _step(A, R, L, jR, jL, n, src, la, lr, bj, blen, barea, bR, bL, bout, af, apos):
    # glottis and lips
    jR[0] = L[0] * GLOT_REFL + src
    lr += la * (R[n - 1] - lr)
    jL[n] = lr * LIP_REFL
    for i in range(1, n):
        if i == bj:
            # N-way junction (Pink-Trombone convention): out_i = 2*A_i/S * sum_in - in_i
            S = A[i - 1] + A[i]
            sin = R[i - 1] + L[i]
            for b in range(blen.shape[0]):
                S += barea[b]
                sin += bL[b, 0]
            jL[i] = 2.0 * A[i - 1] / S * sin - R[i - 1]
            jR[i] = 2.0 * A[i] / S * sin - L[i]
            for b in range(blen.shape[0]):
                bout[b] = 2.0 * barea[b] / S * sin - bL[b, 0]
        else:
            k = (A[i - 1] - A[i]) / (A[i - 1] + A[i] + 1e-12)
            w = k * (R[i - 1] + L[i])
            jR[i] = R[i - 1] - w
            jL[i] = L[i] + w
    if af != 0.0:
        p = apos
        if p > n - 1:
            p = n - 1
        jR[p] += af
        jL[p] += af
    for i in range(n):
        R[i] = jR[i] * FADE
        L[i] = jL[i + 1] * FADE
    # side branches: uniform closed tubes
    for b in range(blen.shape[0]):
        m = blen[b]
        endv = bR[b, m - 1] * SINUS_REFL
        for q in range(m - 1, 0, -1):
            bR[b, q] = bR[b, q - 1] * FADE
        bR[b, 0] = bout[b] * FADE
        for q in range(0, m - 1):
            bL[b, q] = bL[b, q + 1] * FADE
        bL[b, m - 1] = endv * FADE
    return lr


@njit(cache=True)
def impulse_response2(A, nsteps, bj, blen, barea):
    n = A.shape[0]
    R = np.zeros(n); L = np.zeros(n); jR = np.zeros(n + 1); jL = np.zeros(n + 1)
    mb = 1
    for b in range(blen.shape[0]):
        mb = max(mb, blen[b])
    bR = np.zeros((blen.shape[0], mb)); bL = np.zeros((blen.shape[0], mb)); bout = np.zeros(blen.shape[0])
    la = 1.0 - np.exp(-2.0 * np.pi * LIP_CUT / FS2)
    lr = 0.0
    out = np.zeros(nsteps)
    for s in range(nsteps):
        lr = _step(A, R, L, jR, jL, n, 1.0 if s == 0 else 0.0, la, lr, bj, blen, barea, bR, bL, bout, 0.0, 0)
        out[s] = R[n - 1]
    return out


@njit(cache=True)
def synth_tube2(areas, hop, f0, AV, AH, AF, NPOS, RD, jit_sd, shim_sd, rd_sd, seed, bj, blen, barea):
    np.random.seed(seed)
    nfr, n = areas.shape
    nout = f0.shape[0]
    out = np.zeros(nout)
    R = np.zeros(n); L = np.zeros(n); jR = np.zeros(n + 1); jL = np.zeros(n + 1)
    mb = 1
    for b in range(blen.shape[0]):
        mb = max(mb, blen[b])
    bR = np.zeros((blen.shape[0], mb)); bL = np.zeros((blen.shape[0], mb)); bout = np.zeros(blen.shape[0])
    la = 1.0 - np.exp(-2.0 * np.pi * LIP_CUT / FS2)
    lr = 0.0
    t_in = 0.0; jit = 1.0; shim = 1.0
    alpha, E0, eps, shift, Delta, Te, omega = lf_params(1.0)
    leak = 0.0
    A = areas[0].copy()
    for i in range(nout):
        fr = i // hop
        if fr > nfr - 1:
            fr = nfr - 1
        if i % hop == 0:
            for q in range(n):
                A[q] = areas[fr, q]
        acc = 0.0
        for sub in range(2):
            t_in += f0[i] * jit / FS2
            if t_in >= 1.0:
                t_in -= 1.0
                jit = 1.0 + jit_sd * np.random.randn()
                shim = 1.0 + shim_sd * np.random.randn()
                alpha, E0, eps, shift, Delta, Te, omega = lf_params(RD[i] * (1.0 + rd_sd * np.random.randn()))
            g = lf_value(t_in, alpha, E0, eps, shift, Delta, Te, omega) * AV[i] * shim
            mod = 0.15 + 0.85 * (1.0 if t_in < Te else 0.0)
            src = g * 0.02 + AH[i] * np.random.randn() * mod
            afv = AF[i] * np.random.randn() * 0.5 if AF[i] > 0.0 else 0.0
            lr = _step(A, R, L, jR, jL, n, src, la, lr, bj, blen, barea, bR, bL, bout, afv, int(NPOS[i]))
            acc += R[n - 1]
            leak = 0.995 * leak + 0.005 * g
        out[i] = 0.5 * acc + 0.004 * leak
    return out


# ---------------------------------------------------------------- shapes (fit with the same tract)
from tube_engine import shape_from_params


def formants_of2(A, bj, blen, barea, nf=4):
    h = impulse_response2(A, 8192, bj, blen, barea)
    H = np.abs(np.fft.rfft(h * np.hanning(len(h)), 1 << 15))
    f = np.fft.rfftfreq(1 << 15, 1 / FS2)
    m = (f > 150) & (f < 6000)
    Hm = 20 * np.log10(H[m] + 1e-12); fm = f[m]
    pk = np.nonzero((Hm[1:-1] > Hm[:-2]) & (Hm[1:-1] > Hm[2:]))[0] + 1
    return fm[pk][:nf]


import os, pickle
_CACHE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'shape_cache2.pkl')
try:
    with open(_CACHE_FILE, 'rb') as fh:
        _cache = pickle.load(fh)
except Exception:
    _cache = {}


def fit_shape2(target, n, epi_area=1.2, seed=0):
    key = (tuple(int(round(x)) for x in target), n, epi_area)
    if key in _cache:
        return _cache[key]
    r = _fit_shape2(target, n, epi_area, seed, key)
    try:
        os.makedirs(os.path.dirname(_CACHE_FILE), exist_ok=True)
        with open(_CACHE_FILE, 'wb') as fh:
            pickle.dump(_cache, fh)
    except Exception:
        pass
    return r


def _fit_shape2(target, n, epi_area, seed, key):
    bj, blen, barea = sinus_spec(n)
    T = np.array(target, float); w = np.array([1.0, 1.0, 0.6])

    def cost(c):
        F = formants_of2(shape_from_params(c, n, epi_area), bj, blen, barea, 3)
        if len(F) < 3:
            return 10.0
        return float(np.sum(w * np.log(F[:3] / T) ** 2) + 0.002 * np.sum(np.square(c)))

    rng = np.random.default_rng(seed); best = None
    for s in range(6):
        c0 = np.zeros(5) if s == 0 else rng.normal(0, 0.6, 5)
        r = minimize(cost, c0, method='Powell', options=dict(maxiter=4000, xtol=1e-3, ftol=1e-6))
        if best is None or r.fun < best.fun:
            best = r
    A = shape_from_params(best.x, n, epi_area)
    _cache[key] = (A, formants_of2(A, bj, blen, barea, 3), best.fun)
    return _cache[key]


def constrict2(A, place, amin):
    n = len(A)
    p = PLACE[place] * (n - 1)
    g = np.exp(-0.5 * ((np.arange(n) - p) / 1.2) ** 2)
    return A * (1 - g) + np.minimum(A, amin) * g, int(round(p))
