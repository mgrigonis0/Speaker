"""S2w: glottal inverse filtering (IAIF, Alku 1992 Speech Communication 11:109; iterative steps as in the
COVAREP / Aalto implementations: order-1 glottal pre-estimate, vocal-tract LPC, order-p_gl glottal LPC, final
vocal-tract LPC, leaky integration for the lip radiation) and per-cycle NAQ / ClQ on the estimated flow.

Also: an LF-model pulse generator (Fant, Liljencrants & Lin 1985; Rd parameterisation of Fant 1995) used to
validate the pipeline on signals with a known NAQ.

Functions:
  iaif(x, fs) -> (g, dg) glottal flow estimate and its derivative (arbitrary scale)
  pulse_measures(g, fs, f0) -> per-cycle median NAQ, ClQ, and cycle count
  lf_flow(Rd, f0, fs, dur) -> flow, derivative
"""
import numpy as np
from scipy.signal import lfilter, firwin, filtfilt
from scipy.linalg import solve_toeplitz
from scipy.optimize import brentq

RHO_INT = 0.99           # leaky integrator pole (COVAREP iaif default)


def lpc(x, p):
    x = np.asarray(x, float)
    r = np.correlate(x, x, 'full')[len(x) - 1:len(x) + p]
    r[0] *= 1.0 + 1e-9
    a = solve_toeplitz(r[:p], -r[1:p + 1])
    return np.concatenate(([1.0], a))


def integ(x):
    return lfilter([1.0], [1.0, -RHO_INT], x)


def iaif_frame(s, p_vt, p_gl):
    w = np.hanning(len(s))
    # 1. glottal contribution pre-estimate (order 1) and its removal
    hg1 = lpc(s * w, 1)
    y = lfilter(hg1, [1.0], s)
    # 2. first vocal-tract estimate, inverse filter + integrate -> first glottal estimate
    hvt1 = lpc(y * w, p_vt)
    g1 = integ(lfilter(hvt1, [1.0], s))
    # 3. glottal model of order p_gl, removed from the speech, integrated
    hg2 = lpc(g1 * w, p_gl)
    y = integ(lfilter(hg2, [1.0], s))
    # 4. final vocal tract, inverse filter -> glottal flow derivative (lip radiation still in) ; integrate -> flow
    hvt2 = lpc(y * w, p_vt)
    dg = lfilter(hvt2, [1.0], s)
    g = integ(dg)
    return g, dg


def iaif(x, fs, frame=0.04, hop=0.02, hp=40.0):
    """frame-wise IAIF with overlap-add of the flow derivative (Hann synthesis), then one integration"""
    x = np.asarray(x, float)
    b = firwin(int(fs / hp) | 1, hp, fs=fs, pass_zero=False)
    x = filtfilt(b, [1.0], x)
    p_vt = 2 * int(round(fs / 2000.0)) + 4
    p_gl = 2 * int(round(fs / 4000.0))
    n = int(frame * fs); h = int(hop * fs)
    dg = np.zeros(len(x)); wsum = np.zeros(len(x)); w = np.hanning(n)
    pre = n                                                  # pre-roll so filters settle inside each frame
    for st in range(0, len(x) - n, h):
        a = max(0, st - pre)
        seg = x[a:st + n]
        if np.std(seg) < 1e-9:
            continue
        _, d = iaif_frame(seg, p_vt, p_gl)
        d = d[st - a:]
        dg[st:st + n] += d * w; wsum[st:st + n] += w
    dg = np.where(wsum > 1e-6, dg / np.maximum(wsum, 1e-6), 0.0)
    g = integ(dg)
    g = g - filtfilt(firwin(int(fs / 20.0) | 1, 20.0, fs=fs), [1.0], g)   # remove integrator drift (< 20 Hz)
    return g, dg


def pulse_measures(g, fs, f0, rel=0.02):
    """per-cycle NAQ = AC / (MFDR T) on g (derivative taken as diff(g)), ClQ = (peak -> return to min + rel*AC)/T.
    cycles bounded by flow minima found with the known f0 (a scalar or a per-sample array)."""
    g = np.asarray(g, float)
    f0a = np.broadcast_to(np.asarray(f0, float), g.shape) if np.ndim(f0) else np.full(len(g), float(f0))
    out = []; i = 0
    T0 = int(fs / max(f0a[0], 1.0)) if f0a[0] > 0 else int(fs / 100)
    i = int(np.argmin(g[:T0]))
    while True:
        f = f0a[min(i, len(g) - 1)]
        if not f > 0:
            i += int(fs / 100)
            if i >= len(g) - 2:
                break
            continue
        T0 = fs / f
        j0 = i + int(0.7 * T0); j1 = i + int(1.3 * T0)
        if j1 >= len(g):
            break
        j = j0 + int(np.argmin(g[j0:j1]))
        seg = g[i:j + 1]
        if len(seg) > 8:
            ac = seg.max() - seg.min()
            d = np.diff(seg) * fs; m = -d.min()
            Tn = (j - i) / fs
            ip = int(np.argmax(seg))
            ic = ip + int(np.argmax(seg[ip:] <= seg.min() + rel * ac))
            if m > 0 and ac > 0:
                out.append((ac / (m * Tn), (ic - ip) / (j - i), f))
        i = j
    if not out:
        return dict(naq=np.nan, clq=np.nan, n=0)
    o = np.array(out)
    return dict(naq=float(np.median(o[:, 0])), clq=float(np.median(o[:, 1])), n=len(o), per_cycle=o)


def lf_flow(Rd, f0, fs, dur=0.5):
    """LF glottal flow derivative from Rd (Fant 1995: Rap, Rkp, Rgp formulas), unit Ee; returns (flow, dflow)"""
    T0 = 1.0 / f0
    Rap = (-1.0 + 4.8 * Rd) / 100.0; Rkp = (22.4 + 11.8 * Rd) / 100.0
    Rgp = Rkp / (4.0 * ((0.11 * Rd / (0.5 + 1.2 * Rkp)) - Rap))     # from Rd = (0.5+1.2Rkp)(Rkp/(4Rgp)+Rap)/0.11
    tp = T0 / (2.0 * Rgp); te = tp * (1.0 + Rkp); ta = Rap * T0
    tc = T0
    eps = brentq(lambda e: e * ta - 1.0 + np.exp(-e * (tc - te)), 1e-6, 1e7)
    wg = np.pi / tp
    t = np.arange(int(round(T0 * fs * 50))) / (fs * 50)       # fine grid for the alpha solve
    def shape(alpha):
        E0 = -1.0 / (np.exp(alpha * te) * np.sin(wg * te))
        d = np.where(t < te, E0 * np.exp(alpha * t) * np.sin(wg * t),
                     -(1.0 / (eps * ta)) * (np.exp(-eps * (t - te)) - np.exp(-eps * (tc - te))))
        return d
    alpha = brentq(lambda a: shape(a).sum(), -5e4, 5e4)
    d1 = shape(alpha)
    u1 = np.cumsum(d1) / (fs * 50)
    # resample one period to fs and tile
    tt = np.arange(int(round(T0 * fs))) / fs
    u = np.interp(tt, t, u1)
    n = int(dur * fs)
    reps = int(np.ceil(n / len(u))) + 1
    U = np.tile(u, reps)[:n]
    U = U - U.min()
    return U, np.gradient(U) * fs
