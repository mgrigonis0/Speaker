"""d36 fold feasibility (standalone, not the engine): is the drag toward F1 a property of the two-mass fold, or of any
fold? One fold (N masses stacked along the medial surface, inferior -> superior, each tied laterally to a rigid body and
to its neighbours by shear springs; Titze 1973's idea, N = 2 is IF72-like) drives a one-resonance tract: an
epilarynx inertance into a parallel R-L-C whose peak is F1 (R set so the peak impedance matches the engine's Pt swing).
Quasi-steady glottal flow with its own inertance; Bernoulli pressures up to the narrowest section, the jet's Pt past it.
F1 sweeps slowly from 1.3 x F0 to 0.6 x F0 at a fixed fold tuning; the F0 track says whether the fold follows F1.
    python3 d36_nmass.py            (N 2 / 4 / 8 / 12 table)"""
import sys
import numpy as np
from numba import njit

RHO, C = 0.00114, 35000.0


@njit(cache=True)
def sim(N, mtot, ktot, kc, zeta, x0, Lg, T, Ps, f1a, f1b, Zp, Aepi, lepi, dur, fs):
    n = int(dur * fs); dt = 1.0 / fs
    m = mtot / N; k = ktot / N; dz = T / N
    r = 2 * zeta * np.sqrt(m * k)
    x = np.zeros(N); v = np.zeros(N)
    for i in range(N): x[i] = 0.002 * (1.0 - i / max(N - 1, 1))        # a small kick
    U = 0.0; Pt = 0.0; IL = 0.0
    Le = RHO * lepi / Aepi; Lgl = RHO * T / (Lg * 0.02)                  # epilarynx + glottal air inertance
    ag = np.zeros(n); pt = np.zeros(n); f1t = np.zeros(n)
    P = np.zeros(N); kh = 3 * k
    for s in range(n):
        tt = s / n; f1 = f1a * (f1b / f1a) ** tt; f1t[s] = f1
        # parallel R L C: peak impedance Zp at f1, Q = Zp * w C with C from a fixed L (epilarynx-like 1/w^2 C)
        w1 = 2 * np.pi * f1; Cc = 1.0 / (w1 * Zp / 6.0); Lc = 1.0 / (w1 * w1 * Cc)
        # areas
        amin = 1e9; jm = 0
        for i in range(N):
            a = 2 * Lg * max(x0 + x[i], 0.0)
            if a < amin: amin = a; jm = i
        # flow: (Lgl + Le) dU/dt = Ps - Pt - 0.5 rho 1.37 U|U| / amin^2
        if amin > 1e-6:
            kin = 0.5 * RHO * 1.37 * U * abs(U) / (amin * amin)
            U += dt * (Ps - Pt - kin) / (Lgl + Le)
            if U < 0: U = 0.0
            umax = amin * np.sqrt(2 * max(Ps, 0) / RHO) * 1.2
            if U > umax: U = umax
        else:
            U = 0.0
        # tract: C dPt/dt = U - Pt / Zp - IL; Lc dIL/dt = Pt
        Pt += dt * (U - Pt / Zp - IL) / Cc
        IL += dt * Pt / Lc
        # pressures on the masses
        for i in range(N):
            if amin <= 1e-6:
                P[i] = Ps if i <= jm else Pt
            elif i <= jm:
                ai = 2 * Lg * max(x0 + x[i], 1e-6)
                P[i] = Ps - 0.5 * RHO * U * U / (ai * ai)
                if P[i] < Pt - Ps: P[i] = Pt - Ps
            else:
                P[i] = Pt
        for i in range(N):
            f = P[i] * Lg * dz - k * x[i] * (1 + 100 * x[i] * x[i]) - r * v[i]
            if x0 + x[i] < 0: f += -kh * (x0 + x[i]) - 2 * np.sqrt(m * kh) * v[i]
            if i > 0: f += kc * (x[i - 1] - x[i])
            if i < N - 1: f += kc * (x[i + 1] - x[i])
            v[i] += dt * f / m
        for i in range(N): x[i] += dt * v[i]
        ag[s] = max(amin, 0.0); pt[s] = Pt
    return ag, pt, f1t


def f0_track(ag, fs, win=0.03):
    """zero crossings of the area's AC part, per window"""
    hop = int(0.01 * fs); W = int(win * fs); out = []
    for i in range(0, len(ag) - W, hop):
        seg = ag[i:i + W] - ag[i:i + W].mean()
        if seg.std() < 1e-5: out.append(np.nan); continue
        z = np.where((seg[:-1] < 0) & (seg[1:] >= 0))[0]
        out.append((len(z) - 1) / ((z[-1] - z[0]) / fs) if len(z) > 2 and z[-1] > z[0] else np.nan)
    return np.array(out)


def run(N, f0_target, Ps_cm=10.0, Zp=None, dur=1.2, fs=352800, kc_ratio=None, zeta=0.15, show=True, sweep=(1.3, 0.6)):
    # tune: total mass for a female fold at f0_target; stiffness so the lateral natural frequency ~ f0_target
    mtot = 0.06; ktot = mtot * (2 * np.pi * f0_target) ** 2
    kc = (kc_ratio if kc_ratio is not None else 1.0) * ktot / N * (N / 2.0) ** 2   # shear stiffening with finer slicing
    Zp = Zp if Zp is not None else 600.0
    ag, pt, f1t = sim(N, mtot, ktot, kc, zeta, 0.01, 1.0, 0.3, Ps_cm * 980.0, sweep[0] * f0_target, sweep[1] * f0_target,
                      Zp, 0.5, 2.0, dur, fs)
    f = f0_track(ag, fs); tt = np.arange(len(f)) * 0.01 + 0.015
    f1 = np.interp(tt, np.arange(len(f1t)) / fs, f1t)
    ok = np.isfinite(f) & (tt > 0.15)
    if ok.sum() < 10: return dict(N=N, voiced=0.0)
    base = np.median(f[ok][:10]); c = 1200 * np.log2(f[ok] / base)
    rat = f1[ok] / f[ok]
    R = dict(N=N, f0=float(base), dev=float(np.max(np.abs(c))), dev_p90=float(np.percentile(np.abs(c), 90)),
             voiced=float(ok.sum() / (tt > 0.15).sum()), ptpp=float(np.ptp(pt[len(pt) // 4:len(pt) // 3]) / 980),
             amax=float(ag[len(ag) // 4:len(ag) // 3].max()))
    if show:
        print('N %2d target %4.0f: F0 start %5.0f  dev max %5.0f c  p90 %5.0f c  voiced %.2f  Pt pp %5.1f cmH2O  Amax %.3f'
              % (N, f0_target, R['f0'], R['dev'], R['dev_p90'], R['voiced'], R['ptpp'], R['amax']))
    return R


if __name__ == '__main__':
    f0 = float(sys.argv[1]) if len(sys.argv) > 1 else 500
    for N in [int(v) for v in (sys.argv[2] if len(sys.argv) > 2 else '2,4,8,12').split(',')]:
        run(N, f0)
