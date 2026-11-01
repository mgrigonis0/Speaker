"""Physical voice engine, stage S2a: living glottis coupled to the S1 acoustic core (phys_tract.py).

What is here, and where every number comes from:
  - Lungs: a pressure source Pl(t) behind the absorbing far end of the Weibel tree. Pl is the singer's
    breath-support control (the user does not want inhalation sounds, so no breathing cycle is simulated).
  - Vocal folds: Ishizaka & Flanagan (1972) two-mass model with the parameter set and scaling of
    Birkholz, Kroger & Neuschaefer-Rube (2011, Interspeech, Table 1, values "adopted from [IF72]"):
        m1 = 0.125/q g, m2 = 0.025/q g, k1 = 80 q N/m, k2 = 8 q N/m, kc = 25 q^2 N/m,
        kcol1 = 240 q N/m, kcol2 = 24 q N/m (3 k), zeta1 = 0.1 + alpha1, zeta2 = 0.6 + alpha2,
        l = 1.3 sqrt(q) cm, d1 = 0.25/sqrt(q) cm, d2 = 0.05/sqrt(q) cm, d_in 4 mm, d_out 1 mm,
        r_i = 2 zeta_i sqrt(m_i k_i).
    Triangular prephonatory glottis (Birkholz 2011): rest half-width x_r (1 - z/l), wide at the posterior
    end, so contact grows gradually from the front (alpha_i = contact fraction of the fold length).
    Forces: F1 = P1 d1 l_open1 + 0.25 (Psub + P1) d_in l ;  F2 = P2 d2 l_open2 + 0.25 (P2 + Psupra) d_out l.
    q is the tension parameter: sqrt(k/m) scales with q, so F0 scales ~ q.
  - Posterior (cartilaginous) chink: a separate parallel orifice of area A_ch(t) (Birkholz 2011 keeps a
    leak for breathy voice; Holmberg/Södersten: most female and many male voices keep one).
  - Glottal flow, interactive and nonlinear (no Rothenberg linearisation): for each orifice
        L dU/dt + R_visc U + K |U| U = P_sub - P_supra
    with Bernoulli flow to the minimum area and pressure recovery at the tract entrance
    (Avanzini & Maratea 2006 eqs. 3-5, after Pelorson / Lous et al.):
        K = rho/2 [ (1 - k_e)/A_min^2 - 1/A_s^2 ],  k_e = 2 (A_min/A_e)(1 - A_min/A_e)
    viscous slit resistance (van den Berg 1957): R = 12 mu d l^2 / A^3; air inertance rho d / A.
    Pressures on the masses (same source): Bernoulli upstream of the minimum area, p_min at and after it.
  - Solved inside the S1 time-domain network at 176.4 kHz: the glottal flows are implicit (stable
    closed-form root of the quadratic), the masses use semi-implicit Euler.

Not here yet (honest list, see engine-architecture.md S2): the body layer and the Titze & Story (2002)
muscle rules (constants for the three-mass body are still unread; the two-mass rules of Avanzini 2006
are documented but give a different mass/stiffness scale), IF72's cubic spring nonlinearity, flow noise
(S5), lung recoil and volume (S6).
"""
import numpy as np
from numba import njit
import phys_tract as PT
from phys_tract import RHO, C, MU, FS_INT, GAMMA, KAPPA, VISC_F

B_LUNG = 4
CMH2O = 980.665          # dyn/cm^2 per cm H2O


def build(tract_areas, tract_len, sex='male', vp_area=0.0, nose=True, piriform=True):
    arr, keys = PT.build_voice(tract_areas, tract_len, sex=sex, glottis=True, vp_area=vp_area,
                               piriform=piriform, nose=nose, sub=True)
    # the subglottal tree is built first, so its far end (alveolar side) is section 0: that radiation-type
    # (absorbing) boundary becomes the lung pressure source
    hit = np.nonzero((arr['bt'] == 1) & (arr['bl'] == 0))[0]
    assert len(hit) == 1
    arr['bt'][hit[0]] = B_LUNG
    keys['lung_b'] = int(hit[0])
    return arr, keys


@njit(cache=True)
def _orifice(Uo, dP, L, Rv, K, dt):
    """implicit step of L dU/dt + Rv U + K|U|U = dP  (K >= 0)"""
    b = L / dt + Rv
    c = dP + L * Uo / dt
    if K <= 0.0:
        return c / b
    if c >= 0.0:
        return 2.0 * c / (b + np.sqrt(b * b + 4.0 * K * c))
    return -2.0 * (-c) / (b + np.sqrt(b * b + 4.0 * K * (-c)))


@njit(cache=True)
def _fold_geom(x, xr, l):
    """area, contact fraction, mean penetration for one mass row, triangular rest x_r(1-z/l)"""
    if xr <= 1e-6:                              # parallel (rectangular) rest shape, may be pressed (x_r < 0)
        w = xr + x
        if w >= 0.0:
            return 2.0 * l * w, 0.0, 0.0
        return 0.0, 1.0, -w
    if x >= 0.0:
        return 2.0 * l * (0.5 * xr + x), 0.0, 0.0
    if x > -xr:
        return l * (xr + x) * (xr + x) / xr, -x / xr, x * x / (2.0 * xr)
    return 0.0, 1.0, -x - 0.5 * xr


@njit(cache=True)
def simulate_voice(A, dx, wall, S, wm, wr, wk, bl, br, bt, bA, blen, n, gb, Pl, q, xr, ach, rec_every=1):
    """gb: glottis boundary index. Per-sample controls: Pl lung pressure (dyn/cm^2), q tension, xr rest
    half-width at the posterior end (cm; <0 pressed), ach posterior chink area (cm^2).
    Returns out (radiated dU/dt sum, lips+nostrils), Ug (total glottal flow), Ag (min fold area + chink),
    Psub, x1, x2."""
    dt = 1.0 / FS_INT
    ns = A.shape[0]; nb = bl.shape[0]
    P = np.zeros(ns); U = np.zeros(nb); Uw = np.zeros(ns); Xw = np.zeros(ns); ULr = np.zeros(nb)
    Cs = A * dx / (RHO * C * C)
    Rv = S * dx / (A * A) * np.sqrt(2 * np.pi * VISC_F * RHO * MU / 2.0)
    Gt = S * dx * (GAMMA - 1.0) / (RHO * C * C) * np.sqrt(2 * np.pi * VISC_F * KAPPA / 2.0)
    Lw = wm / (S * dx); Rw = wr / (S * dx); Cw = S * dx / wk
    Lb = np.zeros(nb); Rb = np.zeros(nb); Rr = np.zeros(nb); Lr = np.zeros(nb)
    for b in range(nb):
        l = bl[b]; r = br[b]
        if bt[b] == 1 or bt[b] == 4:
            Lb[b] = RHO * 0.5 * dx[l] / A[l]; Rb[b] = 0.5 * Rv[l]
            Rr[b] = 128.0 * RHO * C / (9.0 * np.pi * np.pi * A[l])
            Lr[b] = 8.0 * RHO / (3.0 * np.pi * np.sqrt(np.pi * A[l]))
        elif bt[b] == 2:
            a = bA[b]
            Lb[b] = RHO * (0.5 * dx[l] / A[l] + blen[b] / a + 0.5 * dx[r] / A[r])
            Sp = 2.0 * np.sqrt(np.pi * a)
            Rb[b] = 0.5 * (Rv[l] + Rv[r]) + Sp * blen[b] / (a * a) * np.sqrt(2 * np.pi * VISC_F * RHO * MU / 2.0)
        else:
            Lb[b] = RHO * 0.5 * (dx[l] / A[l] + dx[r] / A[r]); Rb[b] = 0.5 * (Rv[l] + Rv[r])
    gsub = bl[gb]; gsup = br[gb]
    As = A[gsub]; Ae = A[gsup]
    nrec = n // rec_every
    out = np.zeros(n); Ugr = np.zeros(nrec); Agr = np.zeros(nrec); Psr = np.zeros(nrec)
    x1r = np.zeros(nrec); x2r = np.zeros(nrec)
    # fold state
    x1 = 0.0; v1 = 0.0; x2 = 0.0; v2 = 0.0
    Uf = 0.0; Uc = 0.0
    for t in range(n):
        qq = q[t]; sq = np.sqrt(qq)
        m1 = 0.125 / qq; m2 = 0.025 / qq
        k1 = 80e3 * qq; k2 = 8e3 * qq; kc = 25e3 * qq * qq       # N/m -> dyn/cm (x1000)
        kc1 = 240e3 * qq; kc2 = 24e3 * qq
        lg = 1.3 * sq; d1 = 0.25 / sq; d2 = 0.05 / sq
        din = 0.4; dout = 0.1
        a1, al1, pen1 = _fold_geom(x1, xr[t], lg)
        a2, al2, pen2 = _fold_geom(x2, xr[t], lg)
        # ---- boundary flows
        for b in range(nb):
            l = bl[b]; r = br[b]
            if bt[b] == 1 or bt[b] == 4:
                old = U[b]
                drive = P[l] - (Pl[t] if bt[b] == 4 else 0.0)
                k1b = Lb[b] / dt + Rb[b] / 2.0 + Rr[b] / 2.0
                k0b = Lb[b] / dt - Rb[b] / 2.0 - Rr[b] / 2.0
                U[b] = (old * k0b + drive + Rr[b] * ULr[b]) / k1b
                Prad = Rr[b] * (0.5 * (U[b] + old) - ULr[b])
                ULr[b] += dt * Prad / Lr[b]
                if bt[b] == 1:
                    out[t] += (U[b] - old) / dt
            elif bt[b] == 3:
                dP = P[l] - P[r]
                amin = min(a1, a2)
                if amin > 1e-7:
                    ke = 2.0 * (amin / Ae) * (1.0 - amin / Ae)
                    K = 0.5 * RHO * ((1.0 - ke) / (amin * amin) - 1.0 / (As * As))
                    dd = d1 + d2
                    Rvf = 12.0 * MU * dd * lg * lg / (amin * amin * amin)
                    Lf = RHO * dd / amin + Lb[b]
                    Uf = _orifice(Uf, dP, Lf, Rvf + Rb[b], max(K, 0.0), dt)
                else:
                    Uf = 0.0
                ac = ach[t]
                if ac > 1e-7:
                    lc = 0.3                                   # cartilaginous gap length (cm), slit model
                    ke = 2.0 * (ac / Ae) * (1.0 - ac / Ae)
                    K = 0.5 * RHO * ((1.0 - ke) / (ac * ac) - 1.0 / (As * As))
                    Rvc = 12.0 * MU * 0.3 * lc * lc / (ac * ac * ac)
                    Lc = RHO * 0.3 / ac + Lb[b]
                    Uc = _orifice(Uc, dP, Lc, Rvc + Rb[b], max(K, 0.0), dt)
                else:
                    Uc = 0.0
                U[b] = Uf + Uc
            else:
                k1b = Lb[b] / dt + Rb[b] / 2.0
                k0b = Lb[b] / dt - Rb[b] / 2.0
                U[b] = (U[b] * k0b + P[l] - P[r]) / k1b
        # ---- intraglottal pressures on the masses (Bernoulli upstream of min area, p_min after)
        Psub = P[gsub]; Psup = P[gsup]
        amin = min(a1, a2)
        if amin > 1e-7:
            pmin = Psub - 0.5 * RHO * Uf * abs(Uf) * (1.0 / (amin * amin) - 1.0 / (As * As))
            if a1 > a2:
                p1 = Psub - 0.5 * RHO * Uf * abs(Uf) * (1.0 / (a1 * a1) - 1.0 / (As * As))
            else:
                p1 = pmin
            p2 = pmin
        else:
            if a1 <= 1e-7:
                p1 = Psub; p2 = Psup
            else:
                p1 = Psub; p2 = Psub                           # closed at the upper mass: static Psub below
        lo1 = lg * (1.0 - al1); lo2 = lg * (1.0 - al2)
        F1 = p1 * d1 * lo1 + 0.25 * (Psub + p1) * din * lg
        F2 = p2 * d2 * lo2 + 0.25 * (p2 + Psup) * dout * lg
        # ---- masses: semi-implicit Euler, damping implicit
        z1 = 0.1 + al1; z2 = 0.6 + al2
        r1 = 2.0 * z1 * np.sqrt(m1 * k1); r2 = 2.0 * z2 * np.sqrt(m2 * k2)
        f1 = F1 - k1 * x1 - kc * (x1 - x2) + kc1 * pen1
        f2 = F2 - k2 * x2 - kc * (x2 - x1) + kc2 * pen2
        v1 = (v1 + dt * f1 / m1) / (1.0 + dt * r1 / m1)
        v2 = (v2 + dt * f2 / m2) / (1.0 + dt * r2 / m2)
        x1 += dt * v1; x2 += dt * v2
        # ---- walls
        for s in range(ns):
            if wall[s]:
                k1w = Lw[s] / dt + Rw[s] / 2.0
                k0w = Lw[s] / dt - Rw[s] / 2.0
                Uw[s] = (Uw[s] * k0w + P[s] - Xw[s]) / k1w
                Xw[s] += dt * Uw[s] / Cw[s]
        # ---- pressures
        net = -Uw.copy()
        for b in range(nb):
            net[bl[b]] -= U[b]
            if br[b] >= 0:
                net[br[b]] += U[b]
        for s in range(ns):
            P[s] = (P[s] * (Cs[s] / dt - Gt[s] / 2.0) + net[s]) / (Cs[s] / dt + Gt[s] / 2.0)
        if t % rec_every == 0:
            i = t // rec_every
            if i < nrec:
                Ugr[i] = U[gb]; Agr[i] = amin + ach[t]; Psr[i] = Psub; x1r[i] = x1; x2r[i] = x2
    return out, Ugr, Agr, Psr, x1r, x2r


def run(arr, keys, dur, Pl, q=1.0, xr=0.02, ach=0.0, rec_every=1):
    n = int(dur * FS_INT)
    f = lambda v: np.broadcast_to(np.asarray(v, float), (n,)).copy() if np.ndim(v) == 0 else np.asarray(v, float)
    return simulate_voice(arr['A'], arr['dx'], arr['wall'], arr['S'], arr['wm'], arr['wr'], arr['wk'],
                          arr['bl'], arr['br'], arr['bt'], arr['bA'], arr['blen'], n, keys['glottis_b'],
                          f(Pl), f(q), f(xr), f(ach), rec_every)


def to44(x):
    """176.4 kHz -> 44.1 kHz: windowed-sinc low-pass then decimate by 4"""
    h = np.sinc(np.arange(-64, 65) / 4.0) * np.blackman(129) / 4.0
    return np.convolve(x, h, mode='same')[::4]
