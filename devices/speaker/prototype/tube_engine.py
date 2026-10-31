"""
Step A: throat-tube singing engine.
- Source: Liljencrants-Fant (LF) flow-derivative pulse from one shape parameter Rd (Fant 1995;
  formulation as in Pink Trombone), Rd varied slightly every cycle (Klatt: missing
  period-to-period source change makes synthesis lifeless), jitter, shimmer,
  flow-modulated aspiration noise injected at the glottis.
- Tract: Kelly-Lochbaum waveguide, run at 2x the sample rate; section length c/(2*fs2),
  so the number of sections sets the tract length (43 = 17 cm male, 36 = 14.3 cm female).
- Throat shapes: smooth area functions fitted to formant targets using this tube's own
  impulse response; stops close the tube at their real place (lips / alveolar / velar)
  and inject burst noise there, so place colour comes from the tube itself.
"""
import numpy as np
from numba import njit
from scipy.optimize import minimize
from scipy.ndimage import uniform_filter1d

SR = 44100
FS2 = 2 * SR
C_CM = 35000.0
DX = C_CM / FS2                       # ~0.397 cm per section
GLOT_REFL = 0.75
LIP_REFL = -0.85
FADE = 0.999
LIP_CUT = 5000.0                      # lips reflect less above this (sound escapes): broadens high resonances
EPI_CM = 2.0                          # epilarynx tube length


def n_sections(length_cm):
    return int(round(length_cm / DX))


# ------------------------------------------------------------------ LF source
@njit(cache=True)
def lf_params(Rd):
    Rd = min(max(Rd, 0.5), 2.7)
    Ra = -0.01 + 0.048 * Rd
    Rk = 0.224 + 0.118 * Rd
    Rg = (Rk / 4.0) * (0.5 + 1.2 * Rk) / (0.11 * Rd - Ra * (0.5 + 1.2 * Rk))
    Ta = Ra
    Tp = 1.0 / (2.0 * Rg)
    Te = Tp + Tp * Rk
    eps = 1.0 / Ta
    shift = np.exp(-eps * (1.0 - Te))
    Delta = 1.0 - shift
    rhs = (1.0 / eps) * (shift - 1.0) + (1.0 - Te) * shift
    rhs = rhs / Delta
    lower = -(Te - Tp) / 2.0 + rhs
    upper = -lower
    omega = np.pi / Tp
    s = np.sin(omega * Te)
    y = -np.pi * s * upper / (Tp * 2.0)
    z = np.log(y)
    alpha = z / (Tp / 2.0 - Te)
    E0 = -1.0 / (s * np.exp(alpha * Te))
    return alpha, E0, eps, shift, Delta, Te, omega


@njit(cache=True)
def lf_value(t, alpha, E0, eps, shift, Delta, Te, omega):
    if t > Te:
        return (-np.exp(-eps * (t - Te)) + shift) / Delta
    return E0 * np.exp(alpha * t) * np.sin(omega * t)


# ------------------------------------------------------------------ tract core
@njit(cache=True)
def _refl(A, k):
    n = A.shape[0]
    for i in range(1, n):
        k[i] = (A[i - 1] - A[i]) / (A[i - 1] + A[i] + 1e-12)


@njit(cache=True)
def impulse_response(A, nsteps):
    n = A.shape[0]
    k = np.zeros(n); _refl(A, k)
    R = np.zeros(n); L = np.zeros(n)
    jR = np.zeros(n + 1); jL = np.zeros(n + 1)
    out = np.zeros(nsteps)
    la = 1.0 - np.exp(-2.0 * np.pi * LIP_CUT / FS2)
    lr = 0.0
    for s in range(nsteps):
        src = 1.0 if s == 0 else 0.0
        jR[0] = L[0] * GLOT_REFL + src
        lr += la * (R[n - 1] - lr)
        jL[n] = lr * LIP_REFL
        for i in range(1, n):
            w = k[i] * (R[i - 1] + L[i])
            jR[i] = R[i - 1] - w
            jL[i] = L[i] + w
        for i in range(n):
            R[i] = jR[i] * FADE
            L[i] = jL[i + 1] * FADE
        out[s] = R[n - 1]
    return out


@njit(cache=True)
def synth_tube(areas, hop, f0, AV, AH, AF, NPOS, RD, jit_sd, shim_sd, rd_sd, seed, hf_cut=4500.0):
    """areas: (frames, n) cm^2 per control frame of `hop` output samples."""
    np.random.seed(seed)
    hf_a = 1.0 - np.exp(-2.0 * np.pi * hf_cut / FS2)
    gl1 = 0.0; gl2 = 0.0
    la = 1.0 - np.exp(-2.0 * np.pi * LIP_CUT / FS2)
    lr = 0.0
    nfr, n = areas.shape
    nout = f0.shape[0]
    out = np.zeros(nout)
    k = np.zeros(n)
    R = np.zeros(n); L = np.zeros(n)
    jR = np.zeros(n + 1); jL = np.zeros(n + 1)
    t_in = 0.0
    jit = 1.0; shim = 1.0
    alpha, E0, eps, shift, Delta, Te, omega = lf_params(1.0)
    leak = 0.0
    for i in range(nout):
        fr = min(i // hop, nfr - 1)
        if i % hop == 0:
            _refl(areas[fr], k)
        acc = 0.0
        for sub in range(2):
            t_in += f0[i] * jit / FS2
            if t_in >= 1.0:
                t_in -= 1.0
                jit = 1.0 + jit_sd * np.random.randn()
                shim = 1.0 + shim_sd * np.random.randn()
                rd = RD[i] * (1.0 + rd_sd * np.random.randn())
                alpha, E0, eps, shift, Delta, Te, omega = lf_params(rd)
            g = lf_value(t_in, alpha, E0, eps, shift, Delta, Te, omega) * AV[i] * shim
            # harmonics fade above ~hf_cut (2-pole); the upper band is left to breath noise
            gl1 += hf_a * (g - gl1)
            gl2 += hf_a * (gl1 - gl2)
            # aspiration: strongest while the glottis is open
            mod = 0.25 + 0.75 * (1.0 if t_in < Te else 0.0)
            asp = AH[i] * np.random.randn() * mod
            src = gl2 * 0.02 + asp
            jR[0] = L[0] * GLOT_REFL + src
            lr += la * (R[n - 1] - lr)
            jL[n] = lr * LIP_REFL
            for j in range(1, n):
                w = k[j] * (R[j - 1] + L[j])
                jR[j] = R[j - 1] - w
                jL[j] = L[j] + w
            # turbulence at a constriction (bursts, frication)
            if AF[i] > 0.0:
                p = int(NPOS[i])
                if p > n - 1:
                    p = n - 1
                nz = AF[i] * np.random.randn() * 0.5
                jR[p] += nz
                jL[p] += nz
            for j in range(n):
                R[j] = jR[j] * FADE
                L[j] = jL[j + 1] * FADE
            acc += R[n - 1]
            leak = 0.995 * leak + 0.005 * g        # low-passed source: neck/wall radiation
        out[i] = 0.5 * acc + 0.004 * leak
    return out


# ------------------------------------------------------------------ area functions
def base_shape(n, epi_area=1.2):
    e = max(2, int(round(EPI_CM / DX)))
    A = np.full(n, 3.0)
    A[:e] = epi_area
    A[e:e + 2] = [1.8, 2.5]
    return A, e


def shape_from_params(c, n, epi_area=1.2):
    A, e = base_shape(n, epi_area)
    u = (np.arange(n - e) / max(1, n - e - 1))
    logA = np.log(3.0) + sum(c[k] * np.cos((k + 1) * np.pi * u) for k in range(4))
    A[e:] = np.exp(logA)
    A[-3:] *= np.exp(c[4])                  # lip opening / rounding
    A[e:e + 2] = np.minimum(A[e:e + 2], [1.8, 2.5])
    return np.clip(A, 0.15, 9.0)


def formants_of(A, nf=4):
    h = impulse_response(A, 8192)
    H = np.abs(np.fft.rfft(h * np.hanning(len(h)), 1 << 15))
    f = np.fft.rfftfreq(1 << 15, 1 / FS2)
    m = (f > 150) & (f < 6000)
    Hm = 20 * np.log10(H[m] + 1e-12); fm = f[m]
    pk = np.nonzero((Hm[1:-1] > Hm[:-2]) & (Hm[1:-1] > Hm[2:]))[0] + 1
    return fm[pk][:nf]


_cache = {}


def fit_shape(target, n, epi_area=1.2, seed=0):
    key = (tuple(int(round(x)) for x in target), n, epi_area)
    if key in _cache:
        return _cache[key]
    T = np.array(target, float)
    w = np.array([1.0, 1.0, 0.6])

    def cost(c):
        F = formants_of(shape_from_params(c, n, epi_area), 3)
        if len(F) < 3:
            return 10.0
        return float(np.sum(w * np.log(F[:3] / T) ** 2) + 0.002 * np.sum(np.square(c)))

    rng = np.random.default_rng(seed)
    best = None
    for s in range(6):
        c0 = np.zeros(5) if s == 0 else rng.normal(0, 0.6, 5)
        r = minimize(cost, c0, method='Powell', options=dict(maxiter=4000, xtol=1e-3, ftol=1e-6))
        if best is None or r.fun < best.fun:
            best = r
    A = shape_from_params(best.x, n, epi_area)
    _cache[key] = (A, formants_of(A, 3), best.fun)
    return _cache[key]


PLACE = {'labial': 0.985, 'alveolar': 0.88, 'velar': 0.62}


def constrict(A, place, amin):
    n = len(A)
    p = PLACE[place] * (n - 1)
    i = np.arange(n)
    g = np.exp(-0.5 * ((i - p) / 1.2) ** 2)
    out = A * (1 - g) + np.minimum(A, amin) * g
    return out, int(round(p))
