"""
Tube engine v3 = tube engine v2 + slow (1/f) per-pulse fluctuation.

v2 draws period, amplitude and pulse-shape (Rd) perturbations as independent random numbers per glottal pulse
(white). Real voices fluctuate as 1/f sequences (Aoki & Ifukube 1999): each pulse partly remembers the last.
White per-pulse noise averages out over a few cycles, so the 10-20 Hz harmonic flicker the ear hears was
2-8x too small (research/notes/performance-dynamics.md, finding 5).

synth_tube3 takes three extra per-sample modulators, read at each pulse onset, multiplied onto the white terms:
  JM  period   (fraction, e.g. 0.004 = 0.4 %)
  SM  amplitude (fraction)
  RM  Rd (pulse shape) (fraction)
  KM  Rk (pulse skew) and GM  Rg (open-phase length), fractions, on top of the Rd-derived values:
      "waveform fluctuation" that reshapes the pulse spectrum harmonic by harmonic (Rd alone only tilts it,
      so all harmonics in a band move together)
Everything else (tract, sinuses, lips, aspiration) is identical to v2.
"""
import numpy as np
from numba import njit
from tube_engine import lf_params, lf_value, FS2
from tube_engine2 import _step, LIP_CUT


@njit(cache=True)
def lf_params_x(Rd, kq, gq):
    """lf_params with independent multiplicative perturbations of Rk and Rg. Falls back to the plain
    Rd shape if the perturbed set is not a valid LF pulse."""
    Rd = min(max(Rd, 0.5), 2.7)
    Ra = -0.01 + 0.048 * Rd
    Rk = (0.224 + 0.118 * Rd) * (1.0 + kq)
    Rg = (Rk / 4.0) * (0.5 + 1.2 * Rk) / (0.11 * Rd - Ra * (0.5 + 1.2 * Rk)) * (1.0 + gq)
    Ta = Ra
    Tp = 1.0 / (2.0 * Rg)
    Te = Tp + Tp * Rk
    if Te >= 0.98 or Ta <= 0.0:
        return lf_params(Rd)
    eps = 1.0 / Ta
    shift = np.exp(-eps * (1.0 - Te))
    Delta = 1.0 - shift
    rhs = (1.0 / eps) * (shift - 1.0) + (1.0 - Te) * shift
    rhs = rhs / Delta
    lower = -(Te - Tp) / 2.0 + rhs
    upper = -lower
    omega = np.pi / Tp
    sn = np.sin(omega * Te)
    y = -np.pi * sn * upper / (Tp * 2.0)
    if y <= 0.0 or sn >= 0.0:
        return lf_params(Rd)
    z = np.log(y)
    alpha = z / (Tp / 2.0 - Te)
    E0 = -1.0 / (sn * np.exp(alpha * Te))
    return alpha, E0, eps, shift, Delta, Te, omega


@njit(cache=True)
def synth_tube3(areas, hop, f0, AV, AH, AF, NPOS, RD, jit_sd, shim_sd, rd_sd, seed, bj, blen, barea, JM, SM, RM, KM, GM):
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
    dTe = 0.0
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
                jit = (1.0 + JM[i]) * (1.0 + jit_sd * np.random.randn())
                shim = (1.0 + SM[i]) * (1.0 + shim_sd * np.random.randn())
                rd_now = RD[i] * (1.0 + RM[i]) * (1.0 + rd_sd * np.random.randn())
                alpha, E0, eps, shift, Delta, Te, omega = lf_params_x(rd_now, KM[i], GM[i])
                # keep the main excitation (Te) where the unreshaped pulse has it, so skew/open-phase
                # fluctuation changes the spectrum without moving the excitation instant (no extra jitter)
                dTe = Te - lf_params(rd_now)[5]
            tl = t_in + dTe
            if tl < 0.0 or tl >= 1.0:
                g = 0.0
            else:
                g = lf_value(tl, alpha, E0, eps, shift, Delta, Te, omega) * AV[i] * shim
            mod = 0.15 + 0.85 * (1.0 if t_in + dTe < Te else 0.0)
            src = g * 0.02 + AH[i] * np.random.randn() * mod
            afv = AF[i] * np.random.randn() * 0.5 if AF[i] > 0.0 else 0.0
            lr = _step(A, R, L, jR, jL, n, src, la, lr, bj, blen, barea, bR, bL, bout, afv, int(NPOS[i]))
            acc += R[n - 1]
            leak = 0.995 * leak + 0.005 * g
        out[i] = 0.5 * acc + 0.004 * leak
    return out


