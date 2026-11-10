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
from phys_tract import RHO, C, MU, FS_INT, GAMMA, KAPPA, VISC_EFF, A_WALL, KIN_LOSS, KIN_A, KIN_A0
import os as _os
IMPLICIT_BC = _os.environ.get('SPEAKER_IMPBC', '0') == '1'   # consonant-release stage: implicit Borda-Carnot everywhere; default OFF (no measured effect, rs2 = rs1; keeps the gate-validated numerics). NB numba bakes this global at compile time: delete __pycache__ after changing it
A_SHUT = 0.02        # cm^2: a section at or below this is a closure (the singer floors closures at 0.01 for the solver):
                     # no physical flow, no jet noise (the floor's leak jet filled every closure with spikes, slice 1)
TURB_A = 1.0         # cm^2: sections wider than this never get a turbulence source (their U^3 A^-2.5 is negligible)
# C4 (R8, 2026-11-05): published jet-source law p_s = G |v|^3 sqrt(A) (Birkholz 2014 after Stevens 1998 p. 103): the source
# also scales with sqrt(constriction area), which quietens jets at near-closed openings. Written as the option-B law times
# sqrt(A / JET_SQA): JET_SQA = our /s/ constriction area (0.07 cm^2, the sells line) so the fitted /s/ gain carries over
# at /s/ itself (normalisation, not a new number). 0 = off (old law). NB numba bakes this global: clear __pycache__.
JET_SQA = float(_os.environ.get('SPEAKER_JET_SQA', '0.07'))   # R8: default ON
# I2 / C3a (R12, 2026-11-05): the jet leaving the lips (or nostrils) into free air loses its dynamic pressure, as at
# any sudden expansion (Borda-Carnot with A_down -> infinity: dP = KIN_LOSS rho/2 (U/A)^2, same fade KIN_A0..KIN_A as
# inside). Without it the lip end was an open pipe at DC (Flanagan's radiation load is a parallel R-L): 0.14 cmH2O
# behind /b/. 1 = on. NB numba bakes this global: clear __pycache__.
LIP_EXIT = _os.environ.get('SPEAKER_LIPEXIT', '1') == '1'   # R12: default on
# I2 / C3c (R17, 2026-11-05): steady viscous (Poiseuille) resistance of a SLIT-shaped narrow section, R = 12 mu dx w^2 / A^3
# with w = S / 2 (half the perimeter: the width of a flat slit) - the law the folds already use (Ishizaka & Flanagan
# 1972). A closing tongue / lip constriction is a slit: its flow must fall continuously to 0 as the gap closes; the
# tract had only the sqrt(f) boundary layer and a lagged, clamped circular Poiseuille term, so 180 cm^3/s still passed
# a closing gap until the hard shut cut it (M24). Negligible in open sections (A > 0.3: < 0.1 dyn s/cm^5). Chunk solver only.
SLIT_R = _os.environ.get('SPEAKER_SLIT', '0') == '1'
TURB_REC = 1800.0    # critical Reynolds number for supraglottal turbulence (commonly used value; primary not read)

B_LUNG = 4

# /a/ ("aa") area function from MRI, Story, Titze & Hoffman (1996, JASA 100:537), glottis -> lips,
# 44 sections of 0.397 cm. Kept here because it carries the measured narrow epilarynx (0.2-0.5 cm^2 over
# the first ~3 cm) that the old engine's fitted shapes lack; the epilarynx sets the glottal load
# (Titze 2004) and is part of the S3 geometry.
STORY96_AA = np.array([0.56, 0.46, 0.21, 0.27, 0.21, 0.33, 0.32, 0.38, 1.08, 1.08, 0.77, 0.62, 0.39, 0.29,
                       0.22, 0.28, 0.30, 0.29, 0.30, 0.50, 0.90, 1.17, 1.25, 1.90, 2.38, 2.70, 2.86, 2.89,
                       3.44, 4.35, 4.97, 5.68, 6.59, 6.31, 6.29, 6.05, 5.36, 4.82, 3.92, 4.10, 4.25, 4.27,
                       4.67, 5.03])
STORY96_LEN = 44 * 0.396825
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
def _orifice_c(c, b, K):
    """root of b U + K |U| U = c (b > 0, K >= 0): implicit flow with a Bernoulli-type loss (M14)"""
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
    Rv = S * dx / (A * A) * np.sqrt(2 * np.pi * VISC_EFF * RHO * MU / 2.0)
    Gt = S * dx * (GAMMA - 1.0) / (RHO * C * C) * np.sqrt(2 * np.pi * VISC_EFF * KAPPA / 2.0)
    Sw = S * np.minimum(1.0, A / A_WALL)   # Stage B: wall coupling shrinks with the area near closure (A_WALL)
    Lw = wm / (Sw * dx); Rw = wr / (Sw * dx); Cw = Sw * dx / wk
    Lb = np.zeros(nb); Rb = np.zeros(nb); Rr = np.zeros(nb); Lr = np.zeros(nb)
    Ab = bA.copy()                                   # Stage B: current port areas (Borda-Carnot loss)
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
            Rb[b] = 0.5 * (Rv[l] + Rv[r]) + Sp * blen[b] / (a * a) * np.sqrt(2 * np.pi * VISC_EFF * RHO * MU / 2.0)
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
                # Stage B: radiation-mass flow updated implicitly (trapezoidal): the explicit step went unstable for
                # lip / nostril openings below ~0.05 cm^2 (dt Rr / Lr > 2), i.e. at a lip closure
                g_r = dt * Rr[b] / Lr[b]
                ULr[b] = (ULr[b] * (1.0 - 0.5 * g_r) + g_r * 0.5 * (U[b] + old)) / (1.0 + 0.5 * g_r)   # trapezoidal: A-stable, 2nd order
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


# ====================================================================== S2b: body-cover folds + muscle rules
# Story & Titze (1995) three-mass body-cover model, controlled by Titze & Story (2002) muscle rules
# (equation numbers below are theirs), driven by the Titze (2002, JASA 111:367, Appendix) intraglottal
# pressure model. Constants as published (cross-checked against B. Story's LeTalker as repackaged in
# pyLeTalker 0.1.0 - used as a reference for the numbers only, no code taken):
#   G 0.2 (elongation gain), R 3.0 (CT/TA torque ratio), H 0.2 (adductory strain), sigma_am 1.05e6 dyn/cm^2
#   (max active TA stress), mu_body = mu_cover = 5000 dyn/cm^2, tissue density 1.04 g/cm^3,
#   L0 1.6, T0 0.3, Dmuscle0 0.4, Dligament0 0.2, Dcover0 0.2 cm (male); damping ratios 0.1/0.6/0.1.
# Passive stress-strain (cover, ligament, muscle):  sigma = -sig0/eps1 (eps - eps1)
#   + sig2 [exp(C (eps - eps2)) - 1 - C (eps - eps2)] for eps > eps2,
#   eps1 -0.5 (all), eps2 -0.35/0/-0.05, sig0 5000/4000/10000, sig2 300000/13930/15000, C 4.4/17/6.5.
# Prephonatory adduction and convergence rules (Titze & Story 2002 as reported by Avanzini & Maratea 2006):
#   x02 = 0.25 L0 (1 - 2 aLC),  x01 = x02 + T (0.05 - 0.15 aTA). Can be overridden directly.
TS_SIGAM = 1.05e6; TS_DLO = 0.2; TS_DMO = 0.4; TS_DCO = 0.2; TS_MUC = 5000.0
TS = dict(G=0.2, R=3.0, H=0.2, sigam=1.05e6, mub=5000.0, muc=5000.0, rho=1.04,
          L0=1.6, T0=0.3, Dmo=0.4, Dlo=0.2, Dco=0.2, zeta=(0.1, 0.6, 0.1))

# TBCM shear moduli (CalcBodyCoverParameters / MuscleControlModel constants): cover 500 Pa, body 1000 Pa
TS_TBCM = dict(TS, mub=10000.0, muc=5000.0)


def _passive_stress(eps):
    e1 = -0.5
    out = []
    for e2, s0, s2, Ce in ((-0.35, 5000.0, 300000.0, 4.4), (0.0, 4000.0, 13930.0, 17.0), (-0.05, 10000.0, 15000.0, 6.5)):
        s = (-s0 / e1) * (eps - e1)
        d = eps - e2
        s = s + np.where(d > 0, s2 * (np.exp(Ce * d) - 1 - Ce * d), 0.0)
        out.append(s)
    return out                                  # cover (mucosa), ligament, passive muscle


def ts_rules(act, ata, alc, x0=None, p=TS, ata_shape=None, eps=None):
    """muscle activations (arrays, 0..1) -> per-sample mechanical parameters of the three-mass model.
    ata_shape: TA activation used for the fold SHAPE rules (nodal point, body depth). The shape rules
    describe the posture of a muscle bulk that has to move tissue to change shape; the twitch ripple of
    single motor units acts as tension (stress, strain), not as an instantaneous change of fold shape.
    Default: same as ata."""
    act, ata, alc = (np.asarray(v, float) for v in (act, ata, alc))
    ats = ata if ata_shape is None else np.asarray(ata_shape, float)
    if eps is None:
        eps = p['G'] * (p['R'] * act - ata) - p['H'] * alc              # strain (55)
    else:                                                               # strain from the posture model
        eps = np.broadcast_to(np.asarray(eps, float), act.shape) * 1.0
    L = p['L0'] * (1 + eps)                                             # length
    T = p['T0'] / (1 + 0.8 * eps)                                       # thickness (59)
    zn = T * (1 + ats) / 3                                              # nodal point (58)
    Db = (ats * p['Dmo'] + 0.5 * p['Dlo']) / (1 + 0.2 * eps)            # body depth (60)
    Dc = (p['Dco'] + 0.5 * p['Dlo']) / (1 + 0.2 * eps)                  # cover depth (61)
    smuc, slig, smus = _passive_stress(eps)
    sigm = ata * p['sigam'] * np.maximum(0, 1 - 1.07 * (eps - 0.4) ** 2) + smus
    sigb = (0.5 * slig * p['Dlo'] + sigm * p['Dmo']) / Db               # body fibre stress
    sigc = (smuc * p['Dco'] + 0.5 * slig * p['Dlo']) / Dc               # cover fibre stress
    area = L * T
    m = p['rho'] * area * Dc                                            # (30)
    ksh = 2 * p['muc'] * area / Dc                                      # (25)
    a = zn / T; b = 1 - a
    kk = ksh + np.pi ** 2 * sigc * (Dc / L) * T
    k1 = kk * a; k2 = kk * b                                            # (44), (45)
    K = 2 * p['mub'] * area / Db + np.pi ** 2 * sigb * Db * T / L       # body (49)
    m1 = m * a; m2 = m * b; M = p['rho'] * area * Db                    # (47), (48), (50)
    kappa = 0.5 * p['muc'] * L * Dc / T                                 # (29)
    kc = (kappa / (1.0 / 3.0 - a * b) - ksh) * a * b                    # (46)
    z = p['zeta']
    b1 = 2 * z[0] * np.sqrt(m1 * k1); b2 = 2 * z[1] * np.sqrt(m2 * k2); bB = 2 * z[2] * np.sqrt(M * K)
    if x0 is None:
        x02 = 0.25 * p['L0'] * (1 - 2 * alc)
        x01 = x02 + T * (0.05 - 0.15 * ata)
    else:
        x01 = np.broadcast_to(x0[0], eps.shape) * 1.0; x02 = np.broadcast_to(x0[1], eps.shape) * 1.0
    kshb = 2 * p['mub'] * area / Db
    cols = [m1, m2, M, k1, k2, K, kc, b1, b2, bB, L, T, zn, x01, x02, eps, Dc, Db, ata, ksh, kshb, a]
    return np.stack([np.broadcast_to(c, eps.shape) for c in cols], -1).astype(float)


@njit(cache=True)
def _fibre_stress(eps, ata, Dc, Db):
    """same published curves as _passive_stress / ts_rules, scalar, for the dynamic strain"""
    e1 = -0.5
    d = eps + 0.35
    smuc = 10000.0 * (eps - e1) + (300000.0 * (np.exp(4.4 * d) - 1 - 4.4 * d) if d > 0 else 0.0)
    d = eps
    slig = 8000.0 * (eps - e1) + (13930.0 * (np.exp(17.0 * d) - 1 - 17.0 * d) if d > 0 else 0.0)
    d = eps + 0.05
    smus = 20000.0 * (eps - e1) + (15000.0 * (np.exp(6.5 * d) - 1 - 6.5 * d) if d > 0 else 0.0)
    sigm = ata * TS_SIGAM * max(0.0, 1 - 1.07 * (eps - 0.4) ** 2) + smus
    sigb = (0.5 * slig * TS_DLO + sigm * TS_DMO) / Db
    sigc = (smuc * TS_DCO + 0.5 * slig * TS_DLO) / Dc
    return sigc, sigb


@njit(cache=True)
def _titze_forces(psg, pe, xi1, xi2, Ae, zn, L, T, delta):
    """Titze 2002 appendix: forces on lower/upper cover masses (A14-A38), areas (A5, A6)"""
    znot = zn / T
    xin = (1 - znot) * xi1 + znot * xi2
    tangent = (xi1 - xi2) / T
    if abs(tangent) < 1e-12:
        tangent = 1e-12
    zd = min(T, max(0.0, -0.2 * xi1 / tangent))
    zc = min(T, max(0.0, zn + xin / tangent))
    a1 = max(delta, 2 * L * xi1); a2 = max(delta, 2 * L * xi2); an = max(delta, 2 * L * xin)
    ad = min(a2, 1.2 * a1)
    ke = 2 * ad / Ae * (1 - ad / Ae)
    pkd = (psg - pe) / (1 - ke)
    ph = 0.5 * (psg + pe)
    if a1 > delta and a2 <= delta:
        if zc >= zn:
            f1 = L * zn * psg; f2 = L * ((zc - zn) * psg + (T - zc) * ph)
        else:
            f1 = L * (zc * psg + (zn - zc) * ph); f2 = L * (T - zn) * ph
    elif a1 <= delta and a2 > delta:
        if zc < zn:
            f1 = L * (zc * ph + (zn - zc) * pe); f2 = L * (T - zn) * pe
        else:
            f1 = L * zn * ph; f2 = L * ((zc - zn) * ph + (T - zc) * pe)
    elif a1 <= delta and a2 <= delta:
        f1 = L * zn * ph; f2 = L * (T - zn) * ph
    else:
        if a1 < a2:
            if zd <= zn:
                f1 = L * (zn * psg - (zn - zd + (ad / a1) * zd) * pkd); f2 = L * (T - zn) * (psg - pkd)
            else:
                f1 = L * zn * (psg - (ad * ad / (an * a1)) * pkd)
                f2 = L * ((T - zn) * psg - ((T - zd) + (ad / an) * (zd - zn)) * pkd)
        else:
            f1 = L * zn * (psg - (a2 * a2 / (an * a1)) * pkd); f2 = L * (T - zn) * (psg - (a2 / an) * pkd)
    return f1, f2, a1, a2



# steady-flow friction and sqrt(f) wall-loss bands: defined once in phys_tract (shared with the S1 simulator)
from phys_tract import DC_FC, HF_FC, HF_MULT, _rdc

NSLICE = 12
ETA_K = 100.0      # cm^-2, cover spring nonlinearity (Story & Titze 1995; IF72)
CDAMP = 1.0        # contact damping ratio added while a section is in contact (IF72 convention)
# In-vivo contact law (colk < 0 selects it, scale |colk|): Diaz-Cadiz, Peterson, Galindo, Espinoza, Motie-Shirazi,
# Erath & Zanartu 2019 (Appl. Sci. 9:2384), parallel-cylinder Hertz contact fitted to human high-speed video:
# contact pressure p = 4 alpha E* delta / L_c, alpha = 1.679, E* = 16.5 kPa (human, in vivo), elastic (no contact
# damping). delta = overlap of the two folds (2 x one fold's crossing), L_c = contact line length (fold length).
# Force on a section = p x its contact height (zn lower, T - zn upper) x dz. Gives 1.03 / 1.77 / 3.76 kPa
# at 73 / 82 / 93 dB in their subjects.
HZ_ALPHA = 1.679
HZ_ESTAR = 16.5e4  # dyn/cm^2
ETA_H = 500.0      # cm^-2, collision spring nonlinearity (Story & Titze 1995 eq. 6; IF72)


@njit(cache=True)
def _slices(psg, pe, y0, y1, x01, x02, L, T, zn, Ae, k1, k2, colk):
    """Glottis in NSLICE slices along the fold length. The membranous fold is clamped at the anterior
    commissure and at the vocal process, so its first longitudinal mode is a half-sine: the half-width
    at position z (0 = posterior) is the triangular rest shape plus the mid-length displacement times
    sin(pi z / L). The same mode shape is behind the dynamic-strain term. Each slice gets the Titze (2002)
    pressures for its own convergent/divergent areas. Forces, collision and contact enter the lumped
    masses as generalised (modal) forces: 2 * sum f(z) sin(pi z / L).
    Returns F1, F2 (generalised), total minimal area, contact fractions al1, al2."""
    dz = L / NSLICE
    F1 = 0.0; F2 = 0.0; ga = 0.0; c1 = 0.0; c2 = 0.0
    for k in range(NSLICE):
        z = (k + 0.5) * dz
        sn = np.sin(np.pi * z / L)
        r = 1.0 - z / L
        xi1 = x01 * r + y0 * sn
        xi2 = x02 * r + y1 * sn
        f1, f2, a1, a2 = _titze_forces(psg, pe, xi1, xi2, Ae, zn, dz, T, 1e-9)
        F1 += 2.0 * f1 * sn; F2 += 2.0 * f2 * sn
        ga += max(0.0, min(2 * dz * xi1, 2 * dz * xi2))
        if colk > 0.0:
            if xi1 < 0.0:
                F1 += 2.0 * colk * 3.0 * k1 / L * (-xi1 + ETA_H * (-xi1) ** 3) * sn * dz; c1 += 1.0
            if xi2 < 0.0:
                F2 += 2.0 * colk * 3.0 * k2 / L * (-xi2 + ETA_H * (-xi2) ** 3) * sn * dz; c2 += 1.0
    return F1, F2, ga, c1 / NSLICE, c2 / NSLICE


@njit(cache=True)
def _eom(y, f1, f2, pr):
    m1, m2, M, k1, k2, K, kc, b1, b2, bB = pr[0], pr[1], pr[2], pr[3], pr[4], pr[5], pr[6], pr[7], pr[8], pr[9]
    d = np.empty(6)
    d[0] = y[3]; d[1] = y[4]; d[2] = y[5]
    # cover springs nonlinear: k (D + eta D^3), eta = 100 cm^-2 (Story & Titze 1995 eqs. 2-3; also IF72's
    # eta_k = 100); body spring linear (no body coefficient in the sources read)
    D1 = y[0] - y[2]; D2 = y[1] - y[2]
    s1 = k1 * (D1 + ETA_K * D1 * D1 * D1); s2 = k2 * (D2 + ETA_K * D2 * D2 * D2)
    d[3] = (f1 - b1 * (y[3] - y[5]) - s1 - kc * (y[0] - y[1])) / m1
    d[4] = (f2 - b2 * (y[4] - y[5]) - s2 - kc * (y[1] - y[0])) / m2
    d[5] = (s1 + s2 + b1 * (y[3] - y[5]) + b2 * (y[4] - y[5]) - K * y[2] - bB * y[5]) / M
    return d



# ====================================================================== sectioned fold (tri = 4)
# S2l: each fold is NSLICE sections along its length, each with its own lower/upper cover and body masses,
# coupled along the length by the fold's tension (a finite-difference string, clamped at the anterior
# commissure and the vocal process). The tension is the same published fibre stress that ts_rules turns into
# the pi^2 string-stiffness term: k_total = k_shear + pi^2 T_tension / L, so T_tension = (k - k_shear) L / pi^2.
# With per-length mass and shear stiffness this reproduces the lumped model's first-mode frequency
# (Titze & Story 2002 eqs. 25, 44-50), but the shape is free: contact stops only the sections that touch.
# Per section: Titze (2002) pressures for its own areas, collision 3 k (pen + 500 pen^3) on its own
# penetration (IF72 / Story & Titze 1995, scaled by colk), contact damping +1 critical ratio while in contact.
# Dynamic strain from the actual shape: elongation (1/L) int 1/2 (dx/dz)^2 dz.


@njit(cache=True)
def _ms_lap(x, k, n):
    """second difference along the fold with clamped ends half a section beyond the outer centres"""
    xl = x[k - 1] if k > 0 else -x[k]
    xr = x[k + 1] if k < n - 1 else -x[k]
    return xl - 2.0 * x[k] + xr


@njit(cache=True)
def _ms_deriv(y, f1, f2, c, x01, x02, colk):
    """y: [x1(N), x2(N), xb(N), v1(N), v2(N), vb(N)]; c: per-section constants"""
    n = f1.shape[0]
    m1, m2, mb, k1l, k2l, kbl, kcs, b1, b2, bb, k1f, k2f, T1, T2, Tb, dz = (c[0], c[1], c[2], c[3], c[4], c[5], c[6], c[7],
                                                                         c[8], c[9], c[10], c[11], c[12], c[13], c[14], c[15])
    zn_ = c[16]; T_ = c[17]
    L = dz * n
    x1 = y[0:n]; x2 = y[n:2 * n]; xb = y[2 * n:3 * n]
    v1 = y[3 * n:4 * n]; v2 = y[4 * n:5 * n]; vb = y[5 * n:6 * n]
    d = np.empty(6 * n)
    d[0:3 * n] = y[3 * n:6 * n]
    # cover tension acts on the cover's displacement relative to the body (the Titze & Story cover spring
    # k1 = k_shear + pi^2 tension term couples cover to body), the body's own tension on its displacement
    Dl = x1 - xb; Du = x2 - xb
    for k in range(n):
        z = (k + 0.5) * dz; r = 1.0 - z / L
        D1 = Dl[k]; D2 = Du[k]
        s1 = k1l * D1 - T1 * _ms_lap(Dl, k, n) / dz + k1f * ETA_K * D1 * D1 * D1
        s2 = k2l * D2 - T2 * _ms_lap(Du, k, n) / dz + k2f * ETA_K * D2 * D2 * D2
        g1 = 0.0; g2 = 0.0
        gb = Tb * _ms_lap(xb, k, n) / dz
        bb1 = b1; bb2 = b2
        F1 = f1[k]; F2 = f2[k]
        xi1 = x01 * r + x1[k]; xi2 = x02 * r + x2[k]
        if colk > 0.0:
            if xi1 < 0.0:
                p = -xi1; F1 += colk * 3.0 * k1f * (p + ETA_H * p * p * p); bb1 += CDAMP * 2.0 * np.sqrt(m1 * k1f)
            if xi2 < 0.0:
                p = -xi2; F2 += colk * 3.0 * k2f * (p + ETA_H * p * p * p); bb2 += CDAMP * 2.0 * np.sqrt(m2 * k2f)
        elif colk < 0.0:
            if xi1 < 0.0:
                F1 += -colk * 4.0 * HZ_ALPHA * HZ_ESTAR * (-2.0 * xi1) / L * zn_ * dz
            if xi2 < 0.0:
                F2 += -colk * 4.0 * HZ_ALPHA * HZ_ESTAR * (-2.0 * xi2) / L * (T_ - zn_) * dz
        cpl = kcs * (x1[k] - x2[k])
        d[3 * n + k] = (F1 - bb1 * (v1[k] - vb[k]) - s1 - cpl + g1) / m1
        d[4 * n + k] = (F2 - bb2 * (v2[k] - vb[k]) - s2 + cpl + g2) / m2
        d[5 * n + k] = (s1 + s2 + bb1 * (v1[k] - vb[k]) + bb2 * (v2[k] - vb[k]) - kbl * xb[k] - bb * vb[k] + gb) / mb
    return d


@njit(cache=True)
def _ms_area(y, x01, x02, L):
    n = NSLICE; dz = L / n
    ga = 0.0; c1 = 0.0; c2 = 0.0
    for k in range(n):
        r = 1.0 - (k + 0.5) / n
        xi1 = x01 * r + y[k]; xi2 = x02 * r + y[n + k]
        ga += max(0.0, min(2.0 * dz * xi1, 2.0 * dz * xi2))
        if xi1 < 0.0:
            c1 += 1.0
        if xi2 < 0.0:
            c2 += 1.0
    return ga, c1 / n, c2 / n


@njit(cache=True)
def _ms_step(y, psg, pe, pr, Ae, colk, dyn, dt):
    """one RK4 step of the sectioned fold; pressure forces held over the step"""
    n = NSLICE
    L = pr[10]; T = pr[11]; zn = pr[12]; x01 = pr[13]; x02 = pr[14]; a = pr[21]
    dz = L / n
    ksh = pr[19]; kshb = pr[20]
    kk = pr[3] + pr[4]; Kt = pr[5]
    if dyn > 0.0:
        ec = 0.0; eb = 0.0
        for k in range(n + 1):
            wl = ((1 - a) * y[k - 1] + a * y[n + k - 1]) if k > 0 else 0.0
            wr = ((1 - a) * y[k] + a * y[n + k]) if k < n else 0.0
            bl_ = y[2 * n + k - 1] if k > 0 else 0.0
            br_ = y[2 * n + k] if k < n else 0.0
            h = dz if (k > 0 and k < n) else 0.5 * dz
            ec += 0.5 * ((wr - wl) / h) ** 2 * h
            eb += 0.5 * ((br_ - bl_) / h) ** 2 * h
        ec = pr[15] + dyn * ec / L; eb = pr[15] + dyn * eb / L
        sgc, _ = _fibre_stress(ec, pr[18], pr[16], pr[17])
        _, sgb = _fibre_stress(eb, pr[18], pr[16], pr[17])
        kk = ksh + 9.8696 * sgc * (pr[16] / L) * T
        Kt = kshb + 9.8696 * sgb * pr[17] * T / L
    Tt = max(0.0, kk - ksh) * L / 9.8696; Tbt = max(0.0, Kt - kshb) * L / 9.8696
    f = dz / L
    c = np.empty(18)
    c[16] = zn; c[17] = T
    c[0] = pr[0] * f; c[1] = pr[1] * f; c[2] = pr[2] * f
    c[3] = ksh * a * f; c[4] = ksh * (1 - a) * f; c[5] = kshb * f; c[6] = pr[6] * f
    c[7] = pr[7] * f; c[8] = pr[8] * f; c[9] = pr[9] * f
    c[10] = kk * a * f; c[11] = kk * (1 - a) * f
    c[12] = Tt * a; c[13] = Tt * (1 - a); c[14] = Tbt; c[15] = dz
    f1 = np.empty(n); f2 = np.empty(n)
    for k in range(n):
        r = 1.0 - (k + 0.5) / n
        xi1 = x01 * r + y[k]; xi2 = x02 * r + y[n + k]
        a1_, a2_, _, _ = _titze_forces(psg, pe, xi1, xi2, Ae, zn, dz, T, 1e-9)
        f1[k] = a1_; f2[k] = a2_
    k1v = dt * _ms_deriv(y, f1, f2, c, x01, x02, colk)
    k2v = dt * _ms_deriv(y + 0.5 * k1v, f1, f2, c, x01, x02, colk)
    k3v = dt * _ms_deriv(y + 0.5 * k2v, f1, f2, c, x01, x02, colk)
    k4v = dt * _ms_deriv(y + k3v, f1, f2, c, x01, x02, colk)
    return y + (k1v + 2 * k2v + 2 * k3v + k4v) / 6.0



# ====================================================================== layered cover (tri = 5)
# S2r: each of the NSLICE sections has NV cover layers through the cover thickness T (inferior -> superior) plus
# its body mass. Layers share the section's cover mass, shear spring to the body, tension (acting on the
# layer's displacement relative to the body, as the cover spring of the body-cover model) and damping; adjacent
# layers are coupled by the cover's shear stiffness mu_c * dz * Dc / (T / NV) (Titze & Story 2002 cover shear
# modulus), so the medial surface can carry a vertical (mucosal) wave and contact can start at the inferior
# edge and spread upward (DeJonckere & Lebacq 2020; Jiang & Titze 1994). Rest shape: linear in z from x01
# (inferior) to x02 (superior), times the triangular taper along the length.
# Pressures along the channel of each section (quasi-steady, Titze 2002 conventions per point): with the
# narrowest area a_min, detachment area a_d = min(a_exit, 1.2 a_min); upstream of detachment
# p(z) = Psub - pkd (a_d / a(z))^2, pkd = (Psub - Pe)/(1 - ke), ke = 2 (a_d/Ae)(1 - a_d/Ae); downstream p = Psub - pkd.
# Channel blocked (a layer in contact): Psub below the lowest contact, Pe above the highest, (Psub+Pe)/2 in
# contact (A29). Collision per layer as in tri = 4 (colk law), on its share of the contact height.
NV = 5


@njit(cache=True)
def _lc_deriv(y, fp, c, x0v, colk):
    """y: [x(N*NV) cover, xb(N) body, v(N*NV), vb(N)], cover index s*NV + j; fp: pressure force per layer"""
    n = NSLICE; nv = NV; nc = n * nv
    mL, mb, kshL, kbl, kv, bL, bb, kfL, TcL, Tb, dz = c[0], c[1], c[2], c[3], c[4], c[5], c[6], c[7], c[8], c[9], c[10]
    L = dz * n
    x = y[0:nc]; xb = y[nc:nc + n]; v = y[nc + n:2 * nc + n]; vb = y[2 * nc + n:2 * nc + 2 * n]
    d = np.empty(2 * nc + 2 * n)
    d[0:nc + n] = y[nc + n:]
    fb = np.zeros(n)
    for s in range(n):
        r = 1.0 - (s + 0.5) / n
        for j in range(nv):
            i = s * nv + j
            D = x[i] - xb[s]
            Dl = (x[i - nv] - xb[s - 1]) if s > 0 else -D
            Dr = (x[i + nv] - xb[s + 1]) if s < n - 1 else -D
            sp = kshL * D - TcL * (Dl - 2.0 * D + Dr) / dz + kfL * ETA_K * D * D * D
            cpl = 0.0
            if j > 0:
                cpl += kv * (x[i] - x[i - 1])
            if j < nv - 1:
                cpl += kv * (x[i] - x[i + 1])
            F = fp[i]; bbx = bL
            xi = x0v[j] * r + x[i]
            if xi < 0.0:
                p = -xi
                if colk > 0.0:
                    F += colk * 3.0 * kfL * (p + ETA_H * p * p * p); bbx += CDAMP * 2.0 * np.sqrt(mL * kfL)
            d[nc + n + i] = (F - bbx * (v[i] - vb[s]) - sp - cpl) / mL
            fb[s] += sp + bbx * (v[i] - vb[s])
    for s in range(n):
        bl_ = xb[s - 1] if s > 0 else -xb[s]
        br_ = xb[s + 1] if s < n - 1 else -xb[s]
        d[2 * nc + n + s] = (fb[s] - kbl * xb[s] - bb * vb[s] + Tb * (bl_ - 2.0 * xb[s] + br_) / dz) / mb
    return d


@njit(cache=True)
def _lc_area(y, x01, x02, L):
    n = NSLICE; nv = NV; dz = L / n
    ga = 0.0; cl = 0.0; cu = 0.0
    for s in range(n):
        r = 1.0 - (s + 0.5) / n
        amin = 1e9
        for j in range(nv):
            x0 = x01 + (x02 - x01) * (j + 0.5) / nv
            xi = x0 * r + y[s * nv + j]
            amin = min(amin, 2.0 * dz * xi)
            if xi < 0.0:
                if j < nv // 2:
                    cl += 1.0
                else:
                    cu += 1.0
        ga += max(0.0, amin)
    return ga, cl / (n * (nv // 2)), cu / (n * (nv - nv // 2))


@njit(cache=True)
def _lc_pressures(y, x0v, psg, pe, Ae, dz, T, n, nv):
    fp = np.zeros(n * nv)
    h = T / nv
    ph = 0.5 * (psg + pe)
    a = np.empty(nv)
    for s in range(n):
        r = 1.0 - (s + 0.5) / n
        lo = -1; hi = -1
        for j in range(nv):
            a[j] = 2.0 * dz * (x0v[j] * r + y[s * nv + j])
            if a[j] <= 1e-9:
                if lo < 0:
                    lo = j
                hi = j
        if lo >= 0:
            for j in range(nv):
                pj = psg if j < lo else (pe if j > hi else ph)
                fp[s * nv + j] = pj * h * dz
            continue
        m = 0
        for j in range(1, nv):
            if a[j] < a[m]:
                m = j
        ad = min(a[nv - 1], 1.2 * a[m])
        ke = 2.0 * (ad / Ae) * (1.0 - ad / Ae)
        pkd = (psg - pe) / (1.0 - ke)
        det = nv
        for j in range(m + 1, nv):
            if a[j] >= ad:
                det = j
                break
        for j in range(nv):
            if j < det:
                pj = psg - pkd * (ad / a[j]) ** 2
            else:
                pj = psg - pkd
            fp[s * nv + j] = pj * h * dz
    return fp


@njit(cache=True)
def _lc_step(y, psg, pe, pr, Ae, colk, dyn, dt):
    n = NSLICE; nv = NV; nc = n * nv
    L = pr[10]; T = pr[11]; x01 = pr[13]; x02 = pr[14]
    dz = L / n
    ksh = pr[19]; kshb = pr[20]
    kk = pr[3] + pr[4]; Kt = pr[5]
    if dyn > 0.0:
        ec = 0.0; eb = 0.0
        for k in range(n + 1):
            wl = 0.0; wr = 0.0
            if k > 0:
                for j in range(nv):
                    wl += y[(k - 1) * nv + j] / nv
            if k < n:
                for j in range(nv):
                    wr += y[k * nv + j] / nv
            bl_ = y[nc + k - 1] if k > 0 else 0.0
            br_ = y[nc + k] if k < n else 0.0
            hh = dz if (k > 0 and k < n) else 0.5 * dz
            ec += 0.5 * ((wr - wl) / hh) ** 2 * hh
            eb += 0.5 * ((br_ - bl_) / hh) ** 2 * hh
        ec = pr[15] + dyn * ec / L; eb = pr[15] + dyn * eb / L
        sgc, _ = _fibre_stress(ec, pr[18], pr[16], pr[17])
        _, sgb = _fibre_stress(eb, pr[18], pr[16], pr[17])
        kk = ksh + 9.8696 * sgc * (pr[16] / L) * T
        Kt = kshb + 9.8696 * sgb * pr[17] * T / L
    Tt = max(0.0, kk - ksh) * L / 9.8696; Tbt = max(0.0, Kt - kshb) * L / 9.8696
    f = dz / L
    c = np.empty(11)
    c[0] = (pr[0] + pr[1]) * f / nv; c[1] = pr[2] * f
    c[2] = ksh * f / nv; c[3] = kshb * f
    c[4] = TS_MUC * dz * pr[16] / (T / nv)
    c[5] = (pr[7] + pr[8]) * f / nv; c[6] = pr[9] * f
    c[7] = kk * f / nv; c[8] = Tt / nv; c[9] = Tbt; c[10] = dz
    x0v = np.empty(nv)
    for j in range(nv):
        x0v[j] = x01 + (x02 - x01) * (j + 0.5) / nv
    fp = _lc_pressures(y, x0v, psg, pe, Ae, dz, T, n, nv)
    k1v = dt * _lc_deriv(y, fp, c, x0v, colk)
    k2v = dt * _lc_deriv(y + 0.5 * k1v, fp, c, x0v, colk)
    k3v = dt * _lc_deriv(y + 0.5 * k2v, fp, c, x0v, colk)
    k4v = dt * _lc_deriv(y + k3v, fp, c, x0v, colk)
    return y + (k1v + 2 * k2v + 2 * k3v + k4v) / 6.0



# ====================================================================== TBCM (tri = 3)
# Triangular body-cover model, Galindo et al. 2017 / Alzamendi et al. 2022 (JASA 151:17), following the
# equations of the Zañartu lab's published implementation (modelTBCM / getConstants / CalcBodyCoverParameters
# in the Membrane-beam-VF-model repository; equations and numbers only):
#   rigid upper/lower cover blocks and a body block; each cover block's medial edge is x + z x_d0 / Lg
#   (z = 0 anterior, opening posteriorly); contact fraction alpha = clip((x_col - x) / x_d0, 0, 1);
#   collision force integrated over the contact length:
#     F_col = -h alpha [ (alpha x_d0 / 2 + (x - x_col)) + eta_col ( (alpha x_d0)^3 / 4 + (alpha x_d0)^2 (x - x_col)
#             + 1.5 (alpha x_d0) (x - x_col)^2 + (x - x_col)^3 ) ],  h = 3 k, eta_col = 500 cm^-2;
#   contact damping 2 zeta_col sqrt(m k) (v - v_b) alpha, zeta_col = 1 (continuous in alpha);
#   springs k (D + eta D^3) with eta = 100 cm^-2 for upper, lower and body; damping ratios 0.6 / 0.1 / 0.1;
#   pressures: F_u = T_u L_ou [Ps - (a_u/a_l)(Ps - Pe)] if convergent else T_u Pe L_ou;
#              F_l = T_l Ps L_ol - T_l (Ps - Pe) R_el, R_el = sum over open regions of dz (x_u/x_l)^2 if
#              convergent, dz if divergent;
#   body rest x_b0 = 0.3 cm; cover rests x_u0 = x02/2, x_l0 = x01/2 (CalcBodyCoverParameters), triangular
#   displacement x_d0 = x0/2 so the posterior end sits at the vocal process (our reading: the class that sets
#   x_d0 is not in the repository).
TB_ETA = 100.0; TB_ETA_COL = 500.0; TB_ZETA = (0.1, 0.6, 0.1); TB_ZETA_COL = 1.0; TB_XB0 = 0.3


@njit(cache=True)
def _tb_col(x, xd0, h):
    if xd0 <= 1e-9:
        al = 1.0 if x < 0.0 else 0.0
    else:
        al = min(1.0, max(0.0, -x / xd0))
    if al <= 0.0:
        return 0.0, 0.0
    ad = al * xd0
    F = -h * al * ((0.5 * ad + x) + TB_ETA_COL * (0.25 * ad ** 3 + ad * ad * x + 1.5 * ad * x * x + x ** 3))
    return F, al


@njit(cache=True)
def _tb_pressure(xu, xl, xdu, xdl, Lg, Tu, Tl, Ps, Pe):
    """open lengths/areas and the pressure forces, region by region between the crossing/contact points"""
    zc = 0.0 if abs(xdu - xdl) < 1e-12 else min(Lg, max(0.0, (xl - xu) * Lg / (xdu - xdl)))
    zu = Lg if xdu <= 1e-12 else min(Lg, max(0.0, -xu * Lg / xdu))
    zl = Lg if xdl <= 1e-12 else min(Lg, max(0.0, -xl * Lg / xdl))
    pts = np.sort(np.array([0.0, zc, zu, zl, Lg]))
    Lou = 0.0; Lol = 0.0; au = 0.0; al = 0.0; am = 0.0; Rel = 0.0
    for k in range(4):
        z1 = pts[k]; z2 = pts[k + 1]
        if z2 - z1 <= 0.0:
            continue
        u1 = max(0.0, xu + z1 * xdu / Lg); u2 = max(0.0, xu + z2 * xdu / Lg)
        l1 = max(0.0, xl + z1 * xdl / Lg); l2 = max(0.0, xl + z2 * xdl / Lg)
        um = 0.5 * (u1 + u2); lm = 0.5 * (l1 + l2)
        auz = (u1 + u2) * (z2 - z1); alz = (l1 + l2) * (z2 - z1)
        if um > 0.0:
            Lou += z2 - z1; au += auz
        if lm > 0.0:
            Lol += z2 - z1; al += alz
            if um > 0.0:
                if lm > um:
                    am += auz; Rel += (z2 - z1) * (um / lm) ** 2
                else:
                    am += alz; Rel += (z2 - z1)
    if au > 0.0:
        if al > au:
            Fu = Tu * Lou * (Ps - au / al * (Ps - Pe))
        else:
            Fu = Tu * Pe * Lou
    else:
        Fu = 0.0
    Fl = Tl * Ps * Lol - Tl * (Ps - Pe) * Rel
    return Fu, Fl, am


@njit(cache=True)
def _tb_deriv(y, Fu_p, Fl_p, pr, xdu, xdl):
    """y: displacements (lower, upper, body) from rest and velocities; pressure forces held over the step"""
    m1, m2, M, k1, k2, K, kc = pr[0], pr[1], pr[2], pr[3], pr[4], pr[5], pr[6]
    xl = pr[13] * 0.5 + y[0]; xu = pr[14] * 0.5 + y[1]
    Dl = y[0] - y[2]; Du = y[1] - y[2]; Db = y[2]
    Fkl = -k1 * (Dl + TB_ETA * Dl ** 3); Fku = -k2 * (Du + TB_ETA * Du ** 3); Fkb = -K * (Db + TB_ETA * Db ** 3)
    Fkc = -kc * (y[0] - y[1])
    bl = 2 * TB_ZETA[0] * np.sqrt(m1 * k1); bu = 2 * TB_ZETA[1] * np.sqrt(m2 * k2); bb = 2 * TB_ZETA[2] * np.sqrt(M * K)
    Fcl, all_ = _tb_col(xl, xdl, 3 * k1); Fcu, alu = _tb_col(xu, xdu, 3 * k2)
    Fdl = -bl * (y[3] - y[5]); Fdu = -bu * (y[4] - y[5]); Fdb = -bb * y[5]
    Fdcl = -2 * TB_ZETA_COL * np.sqrt(m1 * k1) * (y[3] - y[5]) * all_
    Fdcu = -2 * TB_ZETA_COL * np.sqrt(m2 * k2) * (y[4] - y[5]) * alu
    Fu = Fku + Fdu - Fkc + Fu_p + Fcu + Fdcu
    Fl = Fkl + Fdl + Fkc + Fl_p + Fcl + Fdcl
    Fb = Fkb + Fdb - (Fku + Fdu + Fdcu + Fkl + Fdl + Fdcl)
    d = np.empty(6)
    d[0] = y[3]; d[1] = y[4]; d[2] = y[5]
    d[3] = Fl / m1; d[4] = Fu / m2; d[5] = Fb / M
    return d


@njit(cache=True)
def simulate_bcm(A, dx, wall, S, wm, wr, wk, bl, br, bt, bA, blen, n, gb, Pl, prm, cdec, ach, colk=1.0, dyn=1.0, tri=0.0, rec_every=1, dcfix=1.0, hffix=1.0):
    """S1 network + three-mass body-cover folds. prm: control-rate rows from ts_rules (row t // cdec).
    Returns out, Ug, Ag, Psub, x1, x2 (absolute half-widths, cm)."""
    dt = 1.0 / FS_INT
    ns = A.shape[0]; nb = bl.shape[0]
    P = np.zeros(ns); U = np.zeros(nb); Uw = np.zeros(ns); Xw = np.zeros(ns); ULr = np.zeros(nb)
    Cs = A * dx / (RHO * C * C)
    Rv = S * dx / (A * A) * np.sqrt(2 * np.pi * VISC_EFF * RHO * MU / 2.0)
    Gt = S * dx * (GAMMA - 1.0) / (RHO * C * C) * np.sqrt(2 * np.pi * VISC_EFF * KAPPA / 2.0)
    Sw = S * np.minimum(1.0, A / A_WALL)   # Stage B: wall coupling shrinks with the area near closure (A_WALL)
    Lw = wm / (Sw * dx); Rw = wr / (Sw * dx); Cw = Sw * dx / wk
    Lb = np.zeros(nb); Rb = np.zeros(nb); Rr = np.zeros(nb); Lr = np.zeros(nb)
    Ab = bA.copy()                                   # Stage B: current port areas (Borda-Carnot loss)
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
            Rb[b] = 0.5 * (Rv[l] + Rv[r]) + Sp * blen[b] / (a * a) * np.sqrt(2 * np.pi * VISC_EFF * RHO * MU / 2.0)
        else:
            Lb[b] = RHO * 0.5 * (dx[l] / A[l] + dx[r] / A[r]); Rb[b] = 0.5 * (Rv[l] + Rv[r])
    gsub = bl[gb]; gsup = br[gb]
    As = A[gsub]; Ae = A[gsup]
    nrec = n // rec_every
    out = np.zeros(n); Ugr = np.zeros(nrec); Agr = np.zeros(nrec); Psr = np.zeros(nrec)
    x1r = np.zeros(nrec); x2r = np.zeros(nrec)
    y = np.zeros(2 * NSLICE * (NV + 1))
    Uf = 0.0; Uc = 0.0
    delta = 1e-7
    Ulp = np.zeros(1); hfst = np.zeros(1)
    ulp_ok = Ulp.shape[0] == nb
    Ul = Ulp if ulp_ok else np.zeros(nb)
    Rd = np.zeros(nb)
    alp = 1.0 - np.exp(-2.0 * np.pi * DC_FC * dt)
    hf_ok = hfst.shape[0] == 4 * nb + 4 * ns
    Hs = hfst if hf_ok else np.zeros(4 * nb + 4 * ns)
    hp0 = 4 * nb                                     # pressure band states start here
    ah0 = 1.0 - np.exp(-2.0 * np.pi * HF_FC[0] * dt); ah1 = 1.0 - np.exp(-2.0 * np.pi * HF_FC[1] * dt)
    ah2 = 1.0 - np.exp(-2.0 * np.pi * HF_FC[2] * dt); ah3 = 1.0 - np.exp(-2.0 * np.pi * HF_FC[3] * dt)
    for t in range(n):
        pr = prm[min(t // cdec, prm.shape[0] - 1)]
        L = pr[10]; T = pr[11]; zn = pr[12]
        if tri >= 5.0:
            ga_s, al1, al2 = _lc_area(y, pr[13], pr[14], L)
            xi1 = ga_s / (2 * L); xi2 = xi1; pn1 = 0.0; pn2 = 0.0
        elif tri >= 4.0:
            ga_s, al1, al2 = _ms_area(y, pr[13], pr[14], L)
            xi1 = ga_s / (2 * L); xi2 = xi1; pn1 = 0.0; pn2 = 0.0
        elif tri >= 3.0:
            xdl = 0.5 * pr[13]; xdu = 0.5 * pr[14]
            _fu, _fl, ga_s = _tb_pressure(0.5 * pr[14] + y[1], 0.5 * pr[13] + y[0], xdu, xdl, L, T - zn, zn, P[gsub], P[gsup])
            xi1 = ga_s / (2 * L); xi2 = xi1; al1 = 0.0; al2 = 0.0; pn1 = 0.0; pn2 = 0.0
        elif tri >= 2.0:
            sF1, sF2, ga_s, sal1, sal2 = _slices(P[gsub], P[gsup], y[0], y[1], pr[13], pr[14], L, T, zn, Ae, pr[3], pr[4], colk)
            xi1 = ga_s / (2 * L); xi2 = xi1; al1 = sal1; al2 = sal2; pn1 = 0.0; pn2 = 0.0
        elif tri > 0.0:
            # triangular glottis (Birkholz 2011; TBCM of Galindo 2017 / Alzamendi 2022 eqs. 7a-b): the rest
            # half-width is x0 at the vocal process and 0 at the anterior commissure, so closure zips
            # from the front; areas, contact fractions and mean penetration from _fold_geom
            ar1, al1, pn1 = _fold_geom(y[0], pr[13], L)
            ar2, al2, pn2 = _fold_geom(y[1], pr[14], L)
            xi1 = ar1 / (2 * L); xi2 = ar2 / (2 * L)               # area-equivalent half-widths
            if ar1 <= 0.0:
                xi1 = -pn1
            if ar2 <= 0.0:
                xi2 = -pn2
        else:
            xi1 = pr[13] + y[0]; xi2 = pr[14] + y[1]
            al1 = 0.0; al2 = 0.0; pn1 = 0.0; pn2 = 0.0
        ga = max(0.0, min(2 * L * xi1, 2 * L * xi2))
        if dcfix > 0.0 and t % 32 == 0:
            for b in range(nb):
                l = bl[b]; r = br[b]
                if bt[b] == 1 or bt[b] == 4:
                    Rd[b] = 0.5 * _rdc(A[l], dx[l], Ul[b])
                elif bt[b] == 0:
                    Rd[b] = 0.5 * (_rdc(A[l], dx[l], Ul[b]) + _rdc(A[r], dx[r], Ul[b]))
                else:
                    Rd[b] = Rb[b]
        for b in range(nb):
            l = bl[b]; r = br[b]
            if bt[b] == 1 or bt[b] == 4:
                old = U[b]
                drive = P[l] - (Pl[t] if bt[b] == 4 else 0.0)
                if dcfix > 0.0:
                    drive -= min(max(Rd[b] - Rb[b], -Lb[b] / dt), Lb[b] / dt) * Ul[b]
                if hffix > 0.0:
                    h0 = Hs[4 * b]; h1 = Hs[4 * b + 1]; h2 = Hs[4 * b + 2]; h3 = Hs[4 * b + 3]
                    drive -= min(Rb[b], 0.2 * Lb[b] / dt) * ((HF_MULT[0] - 1.0) * (h1 - h0) + (HF_MULT[1] - 1.0) * (h2 - h1) + (HF_MULT[2] - 1.0) * (h3 - h2) + (HF_MULT[3] - 1.0) * (old - h3))
                k1b = Lb[b] / dt + Rb[b] / 2.0 + Rr[b] / 2.0
                k0b = Lb[b] / dt - Rb[b] / 2.0 - Rr[b] / 2.0
                U[b] = (old * k0b + drive + Rr[b] * ULr[b]) / k1b
                Ul[b] += alp * (U[b] - Ul[b])
                Hs[4 * b] += ah0 * (U[b] - Hs[4 * b]); Hs[4 * b + 1] += ah1 * (U[b] - Hs[4 * b + 1]); Hs[4 * b + 2] += ah2 * (U[b] - Hs[4 * b + 2]); Hs[4 * b + 3] += ah3 * (U[b] - Hs[4 * b + 3])
                # Stage B: radiation-mass flow updated implicitly (trapezoidal): the explicit step went unstable for
                # lip / nostril openings below ~0.05 cm^2 (dt Rr / Lr > 2), i.e. at a lip closure
                g_r = dt * Rr[b] / Lr[b]
                ULr[b] = (ULr[b] * (1.0 - 0.5 * g_r) + g_r * 0.5 * (U[b] + old)) / (1.0 + 0.5 * g_r)   # trapezoidal: A-stable, 2nd order
                if bt[b] == 1:
                    out[t] += (U[b] - old) / dt
            elif bt[b] == 3:
                dP = P[l] - P[r]
                if ga > delta:
                    ke = 2.0 * (ga / Ae) * (1.0 - ga / Ae)
                    K = 0.5 * RHO * ((1.0 - ke) / (ga * ga) - 1.0 / (As * As))
                    Rvf = 12.0 * MU * T * L * L / (ga * ga * ga)
                    Lf = RHO * T / ga + Lb[b]
                    Uf = _orifice(Uf, dP, Lf, Rvf + Rb[b], max(K, 0.0), dt)
                else:
                    Uf = 0.0
                ac = ach[t]
                if ac > 1e-7:
                    ke = 2.0 * (ac / Ae) * (1.0 - ac / Ae)
                    K = 0.5 * RHO * ((1.0 - ke) / (ac * ac) - 1.0 / (As * As))
                    Rvc = 12.0 * MU * 0.3 * 0.3 * 0.3 / (ac * ac * ac)
                    Lc = RHO * 0.3 / ac + Lb[b]
                    Uc = _orifice(Uc, dP, Lc, Rvc + Rb[b], max(K, 0.0), dt)
                else:
                    Uc = 0.0
                U[b] = Uf + Uc
            else:
                k1b = Lb[b] / dt + Rb[b] / 2.0
                k0b = Lb[b] / dt - Rb[b] / 2.0
                # Stage B: Borda-Carnot expansion loss (jet exit of a constriction), backward Euler in |U|
                au = A[l] if U[b] >= 0.0 else A[r]; ad = A[r] if U[b] >= 0.0 else A[l]
                if bt[b] == 2:                       # velopharyngeal port: the jet leaves the port itself
                    au = Ab[b]
                if ad > au and au < KIN_A:
                    k1b += KIN_LOSS * min(1.0, (KIN_A - au) / (KIN_A - KIN_A0)) * 0.5 * RHO * abs(U[b]) * (1.0 / au - 1.0 / ad) ** 2
                dP = P[l] - P[r]
                if dcfix > 0.0:
                    dP -= min(max(Rd[b] - Rb[b], -Lb[b] / dt), Lb[b] / dt) * Ul[b]
                if hffix > 0.0:
                    h0 = Hs[4 * b]; h1 = Hs[4 * b + 1]; h2 = Hs[4 * b + 2]; h3 = Hs[4 * b + 3]
                    dP -= min(Rb[b], 0.2 * Lb[b] / dt) * ((HF_MULT[0] - 1.0) * (h1 - h0) + (HF_MULT[1] - 1.0) * (h2 - h1) + (HF_MULT[2] - 1.0) * (h3 - h2) + (HF_MULT[3] - 1.0) * (U[b] - h3))
                U[b] = (U[b] * k0b + dP) / k1b
                Ul[b] += alp * (U[b] - Ul[b])
                Hs[4 * b] += ah0 * (U[b] - Hs[4 * b]); Hs[4 * b + 1] += ah1 * (U[b] - Hs[4 * b + 1]); Hs[4 * b + 2] += ah2 * (U[b] - Hs[4 * b + 2]); Hs[4 * b + 3] += ah3 * (U[b] - Hs[4 * b + 3])
        # folds: Titze 2002 forces from the current sub/supraglottal pressures, RK4 over one step
        if tri >= 5.0:
            y[:] = _lc_step(y, P[gsub], P[gsup], pr, Ae, colk, dyn, dt)
            _g, al1, al2 = _lc_area(y, pr[13], pr[14], L)
        elif tri >= 4.0:
            y[:6 * NSLICE] = _ms_step(y[:6 * NSLICE].copy(), P[gsub], P[gsup], pr, Ae, colk, dyn, dt)
            _g, al1, al2 = _ms_area(y, pr[13], pr[14], L)
        if dyn > 0.0 and tri < 4.0:
            # dynamic strain: a fold displaced sideways in its first string mode (half-sine along its
            # length) is longer by pi^2 w^2 / (4 L): eps_dyn = pi^2/4 (w/L)^2, for the cover (nodal-point
            # displacement) and the body. The published stress-strain curves then give the tension of the
            # stretched tissue and the string stiffness terms of eqs. (44), (45), (49) are recomputed.
            aa = pr[21]
            wc = (1 - aa) * y[0] + aa * y[1]
            ec = pr[15] + dyn * 2.4674 * (wc / L) ** 2
            eb = pr[15] + dyn * 2.4674 * (y[2] / L) ** 2
            sgc, _ = _fibre_stress(ec, pr[18], pr[16], pr[17])
            _, sgb = _fibre_stress(eb, pr[18], pr[16], pr[17])
            pr = pr.copy()
            kk = pr[19] + 9.8696 * sgc * (pr[16] / L) * T
            pr[3] = kk * aa; pr[4] = kk * (1 - aa)
            pr[5] = pr[20] + 9.8696 * sgb * pr[17] * T / L
        if tri >= 3.0 and tri < 4.0:
            xdl = 0.5 * pr[13]; xdu = 0.5 * pr[14]
            Fu_p, Fl_p, _am = _tb_pressure(0.5 * pr[14] + y[1], 0.5 * pr[13] + y[0], xdu, xdl, L, T - zn, zn, P[gsub], P[gsup])
            y6 = y[:6].copy()
            k1v = dt * _tb_deriv(y6, Fu_p, Fl_p, pr, xdu, xdl)
            k2v = dt * _tb_deriv(y6 + 0.5 * k1v, Fu_p, Fl_p, pr, xdu, xdl)
            k3v = dt * _tb_deriv(y6 + 0.5 * k2v, Fu_p, Fl_p, pr, xdu, xdl)
            k4v = dt * _tb_deriv(y6 + k3v, Fu_p, Fl_p, pr, xdu, xdl)
            y[:6] = y6 + (k1v + 2 * k2v + 2 * k3v + k4v) / 6.0
            al1 = min(1.0, max(0.0, -(0.5 * pr[13] + y[0]) / max(xdl, 1e-9))) if xdl > 1e-9 else (1.0 if 0.5 * pr[13] + y[0] < 0 else 0.0)
            al2 = min(1.0, max(0.0, -(0.5 * pr[14] + y[1]) / max(xdu, 1e-9))) if xdu > 1e-9 else (1.0 if 0.5 * pr[14] + y[1] < 0 else 0.0)
        if tri < 3.0:
            if tri >= 2.0:
                # slice forces with the current pressures (dynamic-strain stiffness already in pr)
                f1, f2, ga_s, al1, al2 = _slices(P[gsub], P[gsup], y[0], y[1], pr[13], pr[14], L, T, zn, Ae, pr[3], pr[4], colk)
            else:
                f1, f2, a1, a2 = _titze_forces(P[gsub], P[gsup], xi1, xi2, Ae, zn, L, T, delta)
            # collision (Ishizaka & Flanagan 1972 convention, also used by Birkholz 2011): when a cover mass
            # crosses the midline an extra spring of 3 k_i pushes back, and its damping ratio rises by 1.0
            cz1 = 0.0; cz2 = 0.0
            if tri >= 2.0:
                cz1 = al1; cz2 = al2
            elif colk > 0.0:
                if tri > 0.0:
                    f1 += colk * 3.0 * pr[3] * pn1; cz1 = al1
                    f2 += colk * 3.0 * pr[4] * pn2; cz2 = al2
                else:
                    if xi1 < 0.0:
                        f1 += -colk * 3.0 * pr[3] * xi1; cz1 = 1.0
                    if xi2 < 0.0:
                        f2 += -colk * 3.0 * pr[4] * xi2; cz2 = 1.0
            if cz1 > 0.0 or cz2 > 0.0:
                pr = pr.copy()
                pr[7] += cz1 * 2.0 * np.sqrt(pr[0] * pr[3]); pr[8] += cz2 * 2.0 * np.sqrt(pr[1] * pr[4])
            y6 = y[:6].copy()
            k1v = dt * _eom(y6, f1, f2, pr)
            k2v = dt * _eom(y6 + 0.5 * k1v, f1, f2, pr)
            k3v = dt * _eom(y6 + 0.5 * k2v, f1, f2, pr)
            k4v = dt * _eom(y6 + k3v, f1, f2, pr)
            y[:6] = y6 + (k1v + 2 * k2v + 2 * k3v + k4v) / 6.0
        for s in range(ns):
            if wall[s]:
                k1w = Lw[s] / dt + Rw[s] / 2.0
                k0w = Lw[s] / dt - Rw[s] / 2.0
                Uw[s] = (Uw[s] * k0w + P[s] - Xw[s]) / k1w
                Xw[s] += dt * Uw[s] / Cw[s]
        net = -Uw.copy()
        for b in range(nb):
            net[bl[b]] -= U[b]
            if br[b] >= 0:
                net[br[b]] += U[b]
        if hffix > 0.0:
            # thermal (heat-conduction) loss also grows with sqrt(f): same bands on each section's pressure
            for s in range(ns):
                j = hp0 + 4 * s
                q0 = Hs[j]; q1 = Hs[j + 1]; q2 = Hs[j + 2]; q3 = Hs[j + 3]
                net[s] -= min(Gt[s], 0.2 * Cs[s] / dt) * ((HF_MULT[0] - 1.0) * (q1 - q0) + (HF_MULT[1] - 1.0) * (q2 - q1) + (HF_MULT[2] - 1.0) * (q3 - q2) + (HF_MULT[3] - 1.0) * (P[s] - q3))
        for s in range(ns):
            P[s] = (P[s] * (Cs[s] / dt - Gt[s] / 2.0) + net[s]) / (Cs[s] / dt + Gt[s] / 2.0)
        if hffix > 0.0:
            for s in range(ns):
                j = hp0 + 4 * s
                Hs[j] += ah0 * (P[s] - Hs[j]); Hs[j + 1] += ah1 * (P[s] - Hs[j + 1]); Hs[j + 2] += ah2 * (P[s] - Hs[j + 2]); Hs[j + 3] += ah3 * (P[s] - Hs[j + 3])
        if t % rec_every == 0:
            i = t // rec_every
            if i < nrec:
                Ugr[i] = U[gb]; Agr[i] = ga + ach[t]; Psr[i] = P[gsub]
                if tri >= 2.0:
                    x1r[i] = al1; x2r[i] = al2          # contact fractions (EGG-like contact)
                else:
                    x1r[i] = xi1; x2r[i] = xi2
    return out, Ugr, Agr, Psr, x1r, x2r


@njit(cache=True)
def simulate_bcm_chunk(A, dx, wall, S, wm, wr, wk, bl, br, bt, bA, blen, n, gb, Pl, prm, cdec, ach, colk, dyn, tri,
                       P, U, Uw, Xw, ULr, y, sc, nf=np.zeros(1), rec_c=1200.0, A_end=np.zeros(1), Ulp=np.zeros(1), dcfix=1.0, hfst=np.zeros(1), hffix=1.0,
                       dV0=np.zeros(1), dV1=np.zeros(1), S_end=np.zeros(1), bA_end=np.zeros(1), dx_end=np.zeros(1),
                       dxv0=np.zeros(1), dxv1=np.zeros(1), nfs=np.zeros(1), tmask=np.zeros(1), kturb=0.0, wrad=0.0, wradm=np.zeros(1),
                       mem=np.zeros((1, 5)), memst=np.zeros(1), memrec=np.zeros((1, 2)), memsup=0.0, jetc=np.zeros(2),
                       gap0=np.zeros(1), gap1=np.zeros(1), ctst=np.zeros(1), dbg=np.zeros((1, 1)),
                       rt0=np.zeros(1), rrate=np.zeros(1), rcap=np.zeros(1), hfx=np.zeros(1),
                       A_sub=np.zeros((1, 1)), M_sub=np.zeros((1, 1)), tshut=0.0, bpc=np.zeros(1), bpb=-1):
    """A_sub, M_sub, tshut (C3, iteration 1, 2026-11-05): optional per-sample tract areas. A_sub (m+1, ns) = the cell areas at
    m+1 evenly spaced instants across the chunk (the 1 ms geometry frames, ends included), M_sub their slopes (cm^2/s,
    monotone-limited by the caller); every sample takes the cubic Hermite area between its two frames and the wall
    flow from its exact derivative (dV/dt = dx dA/dt), so areas, volumes and inertances move together per sample from
    one geometry (no 10 ms path, no separate contact gap). tshut > 0: a boundary next to a cell at or below tshut is at
    contact (no flow), and the Borda-Carnot jet loss is solved implicitly on every boundary. A_sub empty = off.
    gap0, gap1, ctst (M14 contact element, 2026-11-04): optional TRUE open area of each section at the chunk start / end
    (cm^2; 0 = tissue contact; >= 1e8 = no constraint), linear across the chunk. A section's VOLUME keeps the floored area A
    (solver stability); the FLOW through it sees G = min(A, gap): each boundary adds the extra series inertance
    rho dx / 2 (1/G - 1/A) of each neighbouring half-section, Poiseuille friction 8 pi mu dx / 2 (1/G^2 - 1/A^2) (circular
    duct; backward Euler) and the Bernoulli exit loss rho / 2 (1/Gmin^2 - 1/Amin^2) |U| (full separation at the gap, like
    the Borda-Carnot term). The extra inertance is integrated in momentum form d(Lx U)/dt (state ctst = Lx U / dt per
    boundary), so as G -> 0 the flow goes to 0 continuously and at contact it is exactly 0 (no leak, no acoustic flow):
    the fold-contact idea applied to tongue / lip closures. No new number. gap0 empty = off (identical to before).
    mem (velum, 2026-11-03): optional membranes joining two sections, rows [section a, section b, L, R, C] (cgs, volume-velocity
    form: L dyn s^2/cm^5, R dyn s/cm^5, C cm^5/dyn); state memst = [U_0..U_k-1, Q_0..Q_k-1] (flow, displaced volume), left updated.
    The element is a mass-spring-damper whose own volume flow U = A v moves air from a to b (Dang et al. 2016: the velum as a
    drum head: tissue vibration carries the voice bar into the nose). No row = no membrane (identical to before).
    jetc (2026-11-03, option B): [alpha_dipole, alpha_quadrupole]; > 0 replaces the Flanagan-Cherry stand-in by a source from the jet
    state: obstacle jets (tmask >= 0.5) p = alpha_d rho v^2 (v/c) (dipole at the obstacle, p ~ v^3), free jets (0 < tmask < 0.5)
    p = alpha_q rho v^2 (v/c)^2 (quadrupole, p ~ v^4); v = mean jet speed (Ul / A at the exit), noise = nfs (unit rms),
    switched on smoothly above the critical Reynolds number, capped at the mean jet dynamic pressure.
    wrad (slice 1, 2026-11-03): wall radiation. The yielding walls move tissue whose outer skin (neck, cheeks,
    chest) moves the outside air by the same volume at low frequencies, so their volume velocity radiates like the
    lips' (far field ~ dU/dt, summed). 1 = that physics, 0 = off (the S1 network had no wall radiation: a closed tract
    was silent, where a real voiced closure keeps a low "voice bar").
    Same as simulate_bcm, but the network and fold state (P, U, Uw, Xw, ULr, y, sc=[Uf, Uc]) is passed in and
    left updated, so a render can run in chunks with a controller between them (rec_every = 1).
    S1 network + three-mass body-cover folds. prm: control-rate rows from ts_rules (row t // cdec).
    Returns out, Ug, Ag, Psub, x1, x2 (absolute half-widths, cm)."""
    dt = 1.0 / FS_INT
    ns = A.shape[0]; nb = bl.shape[0]
    rec_every = 1
    Cs = A * dx / (RHO * C * C)
    Rv = S * dx / (A * A) * np.sqrt(2 * np.pi * VISC_EFF * RHO * MU / 2.0)
    if SLIT_R: Rv = Rv + 12.0 * MU * dx * (0.5 * S) ** 2 / (A * A * A)
    Gt = S * dx * (GAMMA - 1.0) / (RHO * C * C) * np.sqrt(2 * np.pi * VISC_EFF * KAPPA / 2.0)
    Sw = S * np.minimum(1.0, A / A_WALL)   # Stage B: wall coupling shrinks with the area near closure (A_WALL)
    Lw = wm / (Sw * dx); Rw = wr / (Sw * dx); Cw = Sw * dx / wk
    Lb = np.zeros(nb); Rb = np.zeros(nb); Rr = np.zeros(nb); Lr = np.zeros(nb)
    Ab = bA.copy()                                   # Stage B: current port areas (Borda-Carnot loss)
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
            Rb[b] = 0.5 * (Rv[l] + Rv[r]) + Sp * blen[b] / (a * a) * np.sqrt(2 * np.pi * VISC_EFF * RHO * MU / 2.0)
        else:
            Lb[b] = RHO * 0.5 * (dx[l] / A[l] + dx[r] / A[r]); Rb[b] = 0.5 * (Rv[l] + Rv[r])
    moving = A_end.shape[0] > 1
    sub = A_sub.shape[0] > 1 and A_sub.shape[1] == ns
    nsub = A_sub.shape[0] - 1
    if sub:
        moving = True
    impl = IMPLICIT_BC or (sub and tshut > 0.0)
    A0 = A.copy(); S0 = S.copy()
    # S2z: wall-flow ramp (dV0 -> dV1, per section, cm^3/s) and perimeter ramp (S0 -> S_end) across the chunk;
    # without them the wall flow is constant per chunk and steps at every chunk edge (a 100 Hz buzz while the
    # tract moves) and the wall losses step with the perimeter
    ramp_v = dV0.shape[0] > 1; ramp_s = S_end.shape[0] > 1
    ramp_p = bA_end.shape[0] > 1; bA0 = bA.copy()          # Stage B: port areas (velum) ramp across the chunk
    # Stage B (Routine 1 fix): section lengths ramp across the chunk too (each frame's own tract length: larynx
    # height, lip protrusion); a section that lengthens takes in air A * d(dx)/dt (continuity, like the wall term)
    turb = nfs.shape[0] > 1 and tmask.shape[0] == nb and (kturb > 0.0 or jetc[0] > 0.0)
    ramp_x = dx_end.shape[0] > 1; dx0 = dx.copy(); dx1 = dx_end if ramp_x else dx0
    # the length path is a cubic Hermite through the chunk-edge lengths with the edge rates d(dx)/dt (dxv0, dxv1) as
    # slopes, so the inflow A d(dx)/dt is continuous across chunk edges (a linear path stepped it every chunk: the
    # S2z-b wall-flow lesson)
    herm_x = ramp_x and dxv0.shape[0] > 1
    ddx = np.zeros(A.shape[0])
    dVdt = np.zeros(A.shape[0])
    if moving:
        dVdt = (A_end - A0) * dx / (n * dt)            # moving walls displace air (Maeda 1982 continuity term)
    gsub = bl[gb]; gsup = br[gb]
    As = A[gsub]; Ae = A[gsup]
    nrec = n // rec_every
    out = np.zeros(n); Ugr = np.zeros(nrec); Agr = np.zeros(nrec); Psr = np.zeros(nrec)
    x1r = np.zeros(nrec); x2r = np.zeros(nrec)
    Uf = sc[0]; Uc = sc[1]
    delta = 1e-7
    ulp_ok = Ulp.shape[0] == nb
    Ul = Ulp if ulp_ok else np.zeros(nb)
    Rd = np.zeros(nb)
    alp = 1.0 - np.exp(-2.0 * np.pi * DC_FC * dt)
    hf_ok = hfst.shape[0] == 4 * nb + 4 * ns
    # test 1 (2026-11-04): the sqrt(f) friction / thermal law continued above 8 kHz: bands 8-16 / 16-32 / > 32 kHz with
    # HF_MULT = sqrt(f_centre / 500 Hz) at 11.3 / 22.6 / 45.3 kHz (4.757 as before, 6.723, 9.514); state hfx = 2 per branch
    # + 2 per section (low-passes at 16 and 32 kHz). hfx empty = off (identical to before).
    hx_ok = hf_ok and hfx.shape[0] == 2 * nb + 2 * ns
    ax4 = 1.0 - np.exp(-2.0 * np.pi * 16000.0 * dt); ax5 = 1.0 - np.exp(-2.0 * np.pi * 32000.0 * dt)
    M4x = 6.723; M5x = 9.514; xp0 = 2 * nb
    Hs = hfst if hf_ok else np.zeros(4 * nb + 4 * ns)
    hp0 = 4 * nb                                     # pressure band states start here
    ah0 = 1.0 - np.exp(-2.0 * np.pi * HF_FC[0] * dt); ah1 = 1.0 - np.exp(-2.0 * np.pi * HF_FC[1] * dt)
    ah2 = 1.0 - np.exp(-2.0 * np.pi * HF_FC[2] * dt); ah3 = 1.0 - np.exp(-2.0 * np.pi * HF_FC[3] * dt)
    nm = mem.shape[0] if mem.shape[1] == 5 and mem[0, 2] > 0.0 else 0
    # M14 contact element: sections with a constraint, and the boundaries touching them
    cton = gap0.shape[0] == ns and gap1.shape[0] == ns and ctst.shape[0] == nb
    G = A.copy()
    cs_ = np.zeros(ns, np.bool_); cb_ = np.zeros(nb, np.bool_)
    if cton:
        for s in range(ns):
            cs_[s] = min(gap0[s], gap1[s]) < 1e8
        for b in range(nb):
            if bt[b] == 0 or bt[b] == 1:
                cb_[b] = cs_[bl[b]] or (br[b] >= 0 and cs_[br[b]])
            if not cb_[b]:
                ctst[b] = 0.0
    vfac = 8.0 * np.pi * MU
    relon = cton and rrate.shape[0] == ns and rt0.shape[0] == ns and rcap.shape[0] == ns
    for t in range(n):
        if moving:
            fr = (t + 1.0) / n
            if ramp_x:
                if herm_x:
                    ux = (t + 0.5) / n; Tx = n * dt
                    dx = ((2 * ux ** 3 - 3 * ux ** 2 + 1) * dx0 + (ux ** 3 - 2 * ux ** 2 + ux) * Tx * dxv0
                          + (-2 * ux ** 3 + 3 * ux ** 2) * dx1 + (ux ** 3 - ux ** 2) * Tx * dxv1)
                    ddx = ((6 * ux ** 2 - 6 * ux) * dx0 / Tx + (3 * ux ** 2 - 4 * ux + 1) * dxv0
                           + (-6 * ux ** 2 + 6 * ux) * dx1 / Tx + (3 * ux ** 2 - 2 * ux) * dxv1)
                else:
                    dx = dx0 + (dx1 - dx0) * fr; ddx = (dx1 - dx0) / (n * dt)
            if sub:
                us = (t + 0.5) / n * nsub; ks = min(int(us), nsub - 1); w = us - ks; hs = n * dt / nsub
                w2 = w * w; w3 = w2 * w
                A = ((2 * w3 - 3 * w2 + 1) * A_sub[ks] + (w3 - 2 * w2 + w) * hs * M_sub[ks]
                     + (-2 * w3 + 3 * w2) * A_sub[ks + 1] + (w3 - w2) * hs * M_sub[ks + 1])
                A = np.minimum(np.maximum(A, np.minimum(A_sub[ks], A_sub[ks + 1])), np.maximum(A_sub[ks], A_sub[ks + 1]))
                dVdt = ((6 * w2 - 6 * w) * A_sub[ks] / hs + (3 * w2 - 4 * w + 1) * M_sub[ks]
                        + (-6 * w2 + 6 * w) * A_sub[ks + 1] / hs + (3 * w2 - 2 * w) * M_sub[ks + 1]) * dx
            elif ramp_v:
                # S2z-c: cubic Hermite area path through the chunk-edge areas with the edge wall velocities as
                # slopes (dA/dt = dV/dt / dx), and the wall flow its exact derivative: area and its speed both
                # continuous across chunk edges (the linear path kinked the area every chunk)
                u = (t + 0.5) / n; Tc = n * dt
                m0 = dV0 / dx0; m1 = dV1 / dx1
                A = ((2 * u ** 3 - 3 * u ** 2 + 1) * A0 + (u ** 3 - 2 * u ** 2 + u) * Tc * m0
                     + (-2 * u ** 3 + 3 * u ** 2) * A_end + (u ** 3 - u ** 2) * Tc * m1)
                dVdt = ((6 * u ** 2 - 6 * u) * A0 / Tc + (3 * u ** 2 - 4 * u + 1) * m0
                        + (-6 * u ** 2 + 6 * u) * A_end / Tc + (3 * u ** 2 - 2 * u) * m1) * dx
                # Stage B: the edge slopes are monotone (singer: Fritsch-Butland), so the path stays within the
                # chunk-edge areas; this clip only guards rounding
                A = np.minimum(np.maximum(A, np.minimum(A0, A_end)), np.maximum(A0, A_end))
            else:
                A = A0 + (A_end - A0) * fr
            if ramp_x:
                dVdt = (dVdt if (ramp_v or sub) else (A_end - A0) * dx / (n * dt)) + A * ddx
            if ramp_s:
                S = S0 + (S_end - S0) * fr
            As = A[gsub]; Ae = A[gsup]                  # S2z: glottal entry/exit areas follow the moving tract
            Cs = A * dx / (RHO * C * C)
            Rv = S * dx / (A * A) * np.sqrt(2 * np.pi * VISC_EFF * RHO * MU / 2.0)
            if SLIT_R: Rv = Rv + 12.0 * MU * dx * (0.5 * S) ** 2 / (A * A * A)
            Sw = S * np.minimum(1.0, A / A_WALL); Lw = wm / (Sw * dx); Rw = wr / (Sw * dx); Cw = Sw * dx / wk
            Gt = S * dx * (GAMMA - 1.0) / (RHO * C * C) * np.sqrt(2 * np.pi * VISC_EFF * KAPPA / 2.0)
            for b in range(nb):
                l = bl[b]; r = br[b]
                if bt[b] == 1 or bt[b] == 4:
                    Lb[b] = RHO * 0.5 * dx[l] / A[l]; Rb[b] = 0.5 * Rv[l]
                    Rr[b] = 128.0 * RHO * C / (9.0 * np.pi * np.pi * A[l])
                    Lr[b] = 8.0 * RHO / (3.0 * np.pi * np.sqrt(np.pi * A[l]))
                elif bt[b] == 2:
                    if bpc.shape[0] == n and b == bpb:            # R35b: velum port area per sample (no chunk-edge corner)
                        a_ = max(bpc[t], 1e-6)
                    else:
                        a_ = max(bA0[b] + (bA_end[b] - bA0[b]) * fr, 1e-6) if ramp_p else bA[b]
                    Ab[b] = a_
                    Lb[b] = RHO * (0.5 * dx[l] / A[l] + blen[b] / a_ + 0.5 * dx[r] / A[r])
                    Sp = 2.0 * np.sqrt(np.pi * a_)
                    Rb[b] = 0.5 * (Rv[l] + Rv[r]) + Sp * blen[b] / (a_ * a_) * np.sqrt(2 * np.pi * VISC_EFF * RHO * MU / 2.0)
                else:
                    Lb[b] = RHO * 0.5 * (dx[l] / A[l] + dx[r] / A[r]); Rb[b] = 0.5 * (Rv[l] + Rv[r])
        pr = prm[min(t // cdec, prm.shape[0] - 1)]
        L = pr[10]; T = pr[11]; zn = pr[12]
        if tri >= 5.0:
            ga_s, al1, al2 = _lc_area(y, pr[13], pr[14], L)
            xi1 = ga_s / (2 * L); xi2 = xi1; pn1 = 0.0; pn2 = 0.0
        elif tri >= 4.0:
            ga_s, al1, al2 = _ms_area(y, pr[13], pr[14], L)
            xi1 = ga_s / (2 * L); xi2 = xi1; pn1 = 0.0; pn2 = 0.0
        elif tri >= 3.0:
            xdl = 0.5 * pr[13]; xdu = 0.5 * pr[14]
            _fu, _fl, ga_s = _tb_pressure(0.5 * pr[14] + y[1], 0.5 * pr[13] + y[0], xdu, xdl, L, T - zn, zn, P[gsub], P[gsup])
            xi1 = ga_s / (2 * L); xi2 = xi1; al1 = 0.0; al2 = 0.0; pn1 = 0.0; pn2 = 0.0
        elif tri >= 2.0:
            sF1, sF2, ga_s, sal1, sal2 = _slices(P[gsub], P[gsup], y[0], y[1], pr[13], pr[14], L, T, zn, Ae, pr[3], pr[4], colk)
            xi1 = ga_s / (2 * L); xi2 = xi1; al1 = sal1; al2 = sal2; pn1 = 0.0; pn2 = 0.0
        elif tri > 0.0:
            # triangular glottis (Birkholz 2011; TBCM of Galindo 2017 / Alzamendi 2022 eqs. 7a-b): the rest
            # half-width is x0 at the vocal process and 0 at the anterior commissure, so closure zips
            # from the front; areas, contact fractions and mean penetration from _fold_geom
            ar1, al1, pn1 = _fold_geom(y[0], pr[13], L)
            ar2, al2, pn2 = _fold_geom(y[1], pr[14], L)
            xi1 = ar1 / (2 * L); xi2 = ar2 / (2 * L)               # area-equivalent half-widths
            if ar1 <= 0.0:
                xi1 = -pn1
            if ar2 <= 0.0:
                xi2 = -pn2
        else:
            xi1 = pr[13] + y[0]; xi2 = pr[14] + y[1]
            al1 = 0.0; al2 = 0.0; pn1 = 0.0; pn2 = 0.0
        ga = max(0.0, min(2 * L * xi1, 2 * L * xi2))
        if cton:
            fg = (t + 0.5) / n
            for s in range(ns):
                if cs_[s]:
                    if relon and rrate[s] > 0.0:
                        # stage "consonant releases" part 2b: a releasing closure opens from its own release time (rt0, s from
                        # the chunk start) at the published rate (Massey 1994 from Fujimura), up to the post-release opening
                        G[s] = min(A[s], min(rcap[s], max(gap0[s], rrate[s] * ((t + 0.5) * dt - rt0[s]))))   # from its opening at the chunk start (0 at contact)
                    else:
                        G[s] = min(A[s], gap0[s] + (gap1[s] - gap0[s]) * fg)
        if dcfix > 0.0 and t % 32 == 0:
            for b in range(nb):
                l = bl[b]; r = br[b]
                if bt[b] == 1 or bt[b] == 4:
                    Rd[b] = 0.5 * _rdc(A[l], dx[l], Ul[b])
                elif bt[b] == 0:
                    Rd[b] = 0.5 * (_rdc(A[l], dx[l], Ul[b]) + _rdc(A[r], dx[r], Ul[b]))
                else:
                    Rd[b] = Rb[b]
                if SLIT_R and Rb[b] > Rd[b]: Rd[b] = Rb[b]      # R17: the slit term is a steady resistance itself
        jsum = 0.0; cmax = 0.0
        for b in range(nb):
            l = bl[b]; r = br[b]
            # M14 contact element terms for this boundary (zero when it touches no constrained section)
            cx_shut = False; cx_L = 0.0; cx_R = 0.0; cx_K = 0.0
            if cton and cb_[b]:
                gl_ = G[l]; al_ = A[l]
                gm_ = gl_; am_ = al_
                if gl_ <= 1e-9:
                    cx_shut = True
                else:
                    cx_L = 0.5 * dx[l] * (1.0 / gl_ - 1.0 / al_)
                    cx_R = 0.5 * dx[l] * (1.0 / (gl_ * gl_) - 1.0 / (al_ * al_))
                if r >= 0 and bt[b] == 0:
                    gr_ = G[r]; ar_ = A[r]
                    if gr_ <= 1e-9:
                        cx_shut = True
                    else:
                        cx_L += 0.5 * dx[r] * (1.0 / gr_ - 1.0 / ar_)
                        cx_R += 0.5 * dx[r] * (1.0 / (gr_ * gr_) - 1.0 / (ar_ * ar_))
                    gm_ = min(gl_, gr_); am_ = min(al_, ar_)
                if not cx_shut:
                    cx_L *= RHO / dt; cx_R *= vfac
                    cx_K = 0.5 * RHO * max(0.0, 1.0 / (gm_ * gm_) - 1.0 / (am_ * am_))
            if bt[b] == 1 or bt[b] == 4:
                old = U[b]
                drive = P[l] - (Pl[t] if bt[b] == 4 else 0.0)
                if dcfix > 0.0:
                    drive -= min(max(Rd[b] - Rb[b], -Lb[b] / dt), Lb[b] / dt) * Ul[b]
                if hffix > 0.0:
                    h0 = Hs[4 * b]; h1 = Hs[4 * b + 1]; h2 = Hs[4 * b + 2]; h3 = Hs[4 * b + 3]
                    drive -= min(Rb[b], 0.2 * Lb[b] / dt) * ((HF_MULT[0] - 1.0) * (h1 - h0) + (HF_MULT[1] - 1.0) * (h2 - h1) + (HF_MULT[2] - 1.0) * (h3 - h2) + ((HF_MULT[3] - 1.0) * (hfx[2 * b] - h3) + (M4x - 1.0) * (hfx[2 * b + 1] - hfx[2 * b]) + (M5x - 1.0) * (old - hfx[2 * b + 1]) if hx_ok else (HF_MULT[3] - 1.0) * (old - h3)))
                if turb and jetc[1] > 0.0 and bt[b] == 1 and tmask[b] > 0.0:
                    # option B: a jet leaving at the lip opening itself (/f/ /v/: the constriction is the last tube section, its
                    # exit is the free field): free-jet (quadrupole) source, same rule and gating as the internal exits
                    au_ = G[l] if (cton and cs_[l]) else A[l]      # consonant-release stage: the jet leaves the TRUE opening
                    if au_ < KIN_A and au_ > A_SHUT:
                        wj_ = min(1.0, (KIN_A - au_) / (KIN_A - KIN_A0))
                        vj_ = min((abs(jetc[3 + b]) if jetc.shape[0] > 3 else abs(Ul[b])) / au_, np.sqrt(2.0 * max(Pl[t], 0.0) / RHO))
                        Re_ = vj_ * np.sqrt(4.0 * au_ / np.pi) * RHO / MU
                        if Re_ > TURB_REC:
                            gate_ = np.sqrt(max(0.0, 1.0 - (TURB_REC / Re_) ** 2))
                            ps_ = jetc[1] * RHO * vj_ * vj_ * (vj_ / C) ** 2 * nfs[t] * gate_
                            if JET_SQA > 0.0: ps_ *= np.sqrt(au_ / JET_SQA)
                            q_ = 0.5 * RHO * vj_ * vj_
                            drive += wj_ * max(-q_, min(q_, ps_))
                            jsum += wj_ * max(-q_, min(q_, ps_))
                k1b = Lb[b] / dt + Rb[b] / 2.0 + Rr[b] / 2.0
                k0b = Lb[b] / dt - Rb[b] / 2.0 - Rr[b] / 2.0
                if cx_shut:
                    U[b] = 0.0; ctst[b] = 0.0                  # M14: lips in contact, no flow
                elif cton and cb_[b]:
                    U[b] = _orifice_c(old * k0b + ctst[b] + drive + Rr[b] * ULr[b], k1b + cx_L + cx_R, cx_K)
                    ctst[b] = cx_L * U[b]
                elif LIP_EXIT and bt[b] == 1 and A[l] < KIN_A:
                    kx_ = KIN_LOSS * min(1.0, (KIN_A - A[l]) / (KIN_A - KIN_A0)) * 0.5 * RHO / (A[l] * A[l])
                    U[b] = _orifice_c(old * k0b + drive + Rr[b] * ULr[b], k1b, kx_)
                else:
                    U[b] = (old * k0b + drive + Rr[b] * ULr[b]) / k1b
                Ul[b] += alp * (U[b] - Ul[b])
                if jetc.shape[0] > 3:
                    jetc[3 + b] += jetc[2] * (U[b] - jetc[3 + b])      # 2026-11-04: faster jet-speed state (release transients)
                Hs[4 * b] += ah0 * (U[b] - Hs[4 * b]); Hs[4 * b + 1] += ah1 * (U[b] - Hs[4 * b + 1]); Hs[4 * b + 2] += ah2 * (U[b] - Hs[4 * b + 2]); Hs[4 * b + 3] += ah3 * (U[b] - Hs[4 * b + 3])
                if hx_ok:
                    hfx[2 * b] += ax4 * (U[b] - hfx[2 * b]); hfx[2 * b + 1] += ax5 * (U[b] - hfx[2 * b + 1])
                # Stage B: radiation-mass flow updated implicitly (trapezoidal): the explicit step went unstable for
                # lip / nostril openings below ~0.05 cm^2 (dt Rr / Lr > 2), i.e. at a lip closure
                g_r = dt * Rr[b] / Lr[b]
                ULr[b] = (ULr[b] * (1.0 - 0.5 * g_r) + g_r * 0.5 * (U[b] + old)) / (1.0 + 0.5 * g_r)   # trapezoidal: A-stable, 2nd order
                if bt[b] == 1:
                    out[t] += (U[b] - old) / dt
            elif bt[b] == 3:
                dP = P[l] - P[r]
                if ga > delta:
                    ke = 2.0 * (ga / Ae) * (1.0 - ga / Ae)
                    K = 0.5 * RHO * ((1.0 - ke) / (ga * ga) - 1.0 / (As * As))
                    Rvf = 12.0 * MU * T * L * L / (ga * ga * ga)
                    Lf = RHO * T / ga + Lb[b]
                    Uf = _orifice(Uf, dP, Lf, Rvf + Rb[b], max(K, 0.0), dt)
                else:
                    Uf = 0.0
                ac = ach[t]
                if ac > 1e-7:
                    ke = 2.0 * (ac / Ae) * (1.0 - ac / Ae)
                    K = 0.5 * RHO * ((1.0 - ke) / (ac * ac) - 1.0 / (As * As))
                    Rvc = 12.0 * MU * 0.3 * 0.3 * 0.3 / (ac * ac * ac)
                    Lc = RHO * 0.3 / ac + Lb[b]
                    Uc = _orifice(Uc, dP, Lc, Rvc + Rb[b], max(K, 0.0), dt)
                else:
                    Uc = 0.0
                U[b] = Uf + Uc
                if nf.shape[0] > 1:
                    # aspiration (turbulence) noise as a flow source at the glottis (Story's LeTalker model):
                    # Re = U rho / (mu L) on the glottal width; above Re_c = 1200 a band-limited noise
                    # flow (Re^2 - Re_c^2) * nf(t) is added; nf is uniform white noise, passband 300-3000 Hz
                    Re = abs(Uf) * RHO / (MU * L)
                    if Re > rec_c:
                        U[b] += (Re * Re - rec_c * rec_c) * nf[t]
            else:
                k1b = Lb[b] / dt + Rb[b] / 2.0
                k0b = Lb[b] / dt - Rb[b] / 2.0
                # Stage B: Borda-Carnot expansion loss (jet exit of a constriction), backward Euler in |U|
                au = A[l] if U[b] >= 0.0 else A[r]; ad = A[r] if U[b] >= 0.0 else A[l]
                if bt[b] == 2:                       # velopharyngeal port: the jet leaves the port itself
                    au = Ab[b]
                kbc = 0.0
                if ad > au and au < KIN_A:
                    kbc = KIN_LOSS * min(1.0, (KIN_A - au) / (KIN_A - KIN_A0)) * 0.5 * RHO * (1.0 / au - 1.0 / ad) ** 2
                    if not (cton and cb_[b]) and not impl:
                        k1b += kbc * abs(U[b])
                dP = P[l] - P[r]
                if dcfix > 0.0:
                    dP -= min(max(Rd[b] - Rb[b], -Lb[b] / dt), Lb[b] / dt) * Ul[b]
                if hffix > 0.0:
                    h0 = Hs[4 * b]; h1 = Hs[4 * b + 1]; h2 = Hs[4 * b + 2]; h3 = Hs[4 * b + 3]
                    dP -= min(Rb[b], 0.2 * Lb[b] / dt) * ((HF_MULT[0] - 1.0) * (h1 - h0) + (HF_MULT[1] - 1.0) * (h2 - h1) + (HF_MULT[2] - 1.0) * (h3 - h2) + ((HF_MULT[3] - 1.0) * (hfx[2 * b] - h3) + (M4x - 1.0) * (hfx[2 * b + 1] - hfx[2 * b]) + (M5x - 1.0) * (U[b] - hfx[2 * b + 1]) if hx_ok else (HF_MULT[3] - 1.0) * (U[b] - h3)))
                if turb and tmask[b] > 0.0:
                    # Stage B TEMPORARY turbulence source (replaced in Stage C): a series pressure source at the exit of
                    # each narrow section, Stevens (1971, 1998) p_s ~ U^3 A^-2.5, switched on smoothly above the
                    # critical Reynolds number (Re on the section's equivalent diameter)
                    au_ = A[l] if U[b] >= 0.0 else A[r]
                    ad_ = A[r] if U[b] >= 0.0 else A[l]
                    if cton:                                   # consonant-release stage: jets see the TRUE openings
                        if U[b] >= 0.0:
                            if cs_[l]: au_ = G[l]
                            if cs_[r]: ad_ = G[r]
                        else:
                            if cs_[r]: au_ = G[r]
                            if cs_[l]: ad_ = G[l]
                    # slice 1: noise only where a jet forms - at the exit of a narrow constriction into a wider section,
                    # the same rule and range as the jet loss (KIN_A0 full .. KIN_A none); with every section < TURB_A
                    # making noise, the singer-calibrated source filled the vowels with hiss up to 8 kHz
                    wj_ = min(1.0, (KIN_A - au_) / (KIN_A - KIN_A0)) if (ad_ > au_ and au_ < KIN_A and au_ > A_SHUT) else 0.0
                    if au_ < TURB_A and wj_ > 0.0:
                        # slice 1: the source follows the MEAN jet (Ul, the < 5 Hz part of the flow). With the instantaneous
                        # flow (voicing pulses, formant oscillation) the noise was chopped at the glottal rate: heard as
                        # static / "tuning a TV antenna" (user, 2026-11-03 18:26); a voiceless jet is steady
                        uu_ = abs(jetc[3 + b]) if (jetc.shape[0] > 3 and jetc[0] > 0.0) else abs(Ul[b]); Re_ = uu_ / au_ * np.sqrt(4.0 * au_ / np.pi) * RHO / MU
                        if jetc[0] > 0.0 and Re_ > TURB_REC:
                            vj_ = min(uu_ / au_, np.sqrt(2.0 * max(Pl[t], 0.0) / RHO))     # no jet is faster than the lung-pressure Bernoulli speed (the mean flow lags at closures)
                            gate_ = np.sqrt(max(0.0, 1.0 - (TURB_REC / Re_) ** 2))
                            wd_ = tmask[b] if tmask[b] > 0.01 else 0.0          # dipole share (obstacle presence 0..1); free jets ~ TURB_FREE: pure quadrupole
                            ps_ = (wd_ * jetc[0] * (vj_ / C) + (1.0 - wd_) * jetc[1] * (vj_ / C) ** 2) * RHO * vj_ * vj_ * nfs[t] * gate_
                            if JET_SQA > 0.0: ps_ *= np.sqrt(au_ / JET_SQA)
                            q_ = 0.5 * RHO * vj_ * vj_
                            dP += wj_ * max(-q_, min(q_, ps_))
                            jsum += wj_ * max(-q_, min(q_, ps_))
                        elif jetc[0] > 0.0:
                            pass
                        elif Re_ > TURB_REC:
                            # slice 1: Flanagan & Cherry (1969) noise source, p_n ~ (Re^2 - Re_c^2) (as Sondhi & Schroeter
                            # 1987, Birkholz's VocalTractLab): ~U^2 / A, where U^3 A^-2.5 exploded at tiny openings
                            # (crackle at every r and stop release once loud enough for an audible /s/)
                            ps_ = kturb * tmask[b] * nfs[t] * (Re_ * Re_ - TURB_REC * TURB_REC)
                            # slice 1: a turbulent pressure source cannot exceed the mean jet's dynamic pressure
                            # 0.5 rho v^2 (at the singer-calibrated K an unbounded source ran the solver away)
                            q_ = 0.5 * RHO * (Ul[b] / au_) ** 2       # of the mean jet (Ul: < 5 Hz part of the flow;
                                                                       # the instantaneous flow fed back and ran away)
                            dP += wj_ * max(-q_, min(q_, ps_))
                if cx_shut:
                    U[b] = 0.0; ctst[b] = 0.0                  # M14: walls in contact, no flow
                elif cton and cb_[b]:
                    # M14: the |U|U losses (Borda-Carnot of the floored area + the gap's exit loss) solved implicitly (exact
                    # root of the quadratic, as _orifice): lagged in |U| they rang at the Nyquist rate once the built-up
                    # pressure drove large flows through the opening (first contact render, every release)
                    U[b] = _orifice_c(U[b] * k0b + ctst[b] + dP, k1b + cx_L + cx_R, kbc + cx_K)
                    ctst[b] = cx_L * U[b]
                elif sub and tshut > 0.0 and (A[l] <= tshut or (r >= 0 and A[r] <= tshut)):
                    U[b] = 0.0                                  # C3: walls at contact (true area), no flow
                elif impl:
                    # consonant-release stage: Borda-Carnot loss solved implicitly on every boundary (lagged in |U| it rang at
                    # ~20 kHz at the velum port when a sealed oral closure pushed the nasal flow through the closing port)
                    U[b] = _orifice_c(U[b] * k0b + dP, k1b, kbc)
                else:
                    U[b] = (U[b] * k0b + dP) / k1b
                Ul[b] += alp * (U[b] - Ul[b])
                if jetc.shape[0] > 3:
                    jetc[3 + b] += jetc[2] * (U[b] - jetc[3 + b])      # 2026-11-04: faster jet-speed state (release transients)
                Hs[4 * b] += ah0 * (U[b] - Hs[4 * b]); Hs[4 * b + 1] += ah1 * (U[b] - Hs[4 * b + 1]); Hs[4 * b + 2] += ah2 * (U[b] - Hs[4 * b + 2]); Hs[4 * b + 3] += ah3 * (U[b] - Hs[4 * b + 3])
                if hx_ok:
                    hfx[2 * b] += ax4 * (U[b] - hfx[2 * b]); hfx[2 * b + 1] += ax5 * (U[b] - hfx[2 * b + 1])
        if dbg.shape[0] == n:                                  # diagnostics (M14): per-sample record
            for b in range(nb):
                if cton and cb_[b] and abs(U[b]) > cmax:
                    cmax = abs(U[b])
            dbg[t, 0] = out[t]; dbg[t, 1] = jsum; dbg[t, 2] = cmax; dbg[t, 3] = 1.0 if cton else 0.0
            for b in range(nb):
                if bt[b] == 1 and dbg.shape[1] > 4:
                    dbg[t, 4] += U[b]
            if dbg.shape[1] > 7:
                bm = 0; dm = 0.0
                for b in range(nb):
                    dd = abs(U[b] - Hs[4 * b + 3])          # deviation from its own > ~band-3 smoothed value (fast swing)
                    if dd > dm:
                        dm = dd; bm = b
                dbg[t, 5] = bm; dbg[t, 6] = dm
                dbg[t, 7] = memst[0] if nm > 0 else 0.0
            if dbg.shape[1] > 11:
                # radiating outlets separately: col 8 = first bt==1 boundary flow (lips? order as built), col 9 = second, col 10 = min G
                # over constrained cells, col 11 = U at the boundary downstream of the narrowest constrained cell
                kk = 0
                for b in range(nb):
                    if bt[b] == 1 and kk < 2:
                        dbg[t, 8 + kk] = U[b]; kk += 1
                gmin = 1e9; smin = -1
                for s2 in range(ns):
                    if cton and cs_[s2] and G[s2] < gmin:
                        gmin = G[s2]; smin = s2
                dbg[t, 10] = gmin if smin >= 0 else -1.0
                dbg[t, 11] = 0.0
                if smin >= 0:
                    for b in range(nb):
                        if bl[b] == smin and (bt[b] == 0 or bt[b] == 1):
                            dbg[t, 11] = U[b]
            if dbg.shape[1] >= 12 + nb + ns:                   # R33 probe: every boundary flow and section pressure
                for b in range(nb):
                    dbg[t, 12 + b] = U[b]
                for s2 in range(ns):
                    dbg[t, 12 + nb + s2] = P[s2]
        for k in range(nm):
            ma = int(mem[k, 0]); mb = int(mem[k, 1]); mL = mem[k, 2]; mR = mem[k, 3]; mC = mem[k, 4]
            dPm = P[ma] - P[mb] - memst[nm + k] / mC
            memst[k] = (memst[k] * (mL / dt - mR / 2.0) + dPm) / (mL / dt + mR / 2.0)
            memst[nm + k] += dt * memst[k]
            if memsup > 0.0 and memst[nm + k] > 0.0:
                # C6 (R10): a raised velum is pressed on the posterior pharyngeal wall: it cannot move further toward the
                # nose (contact, inelastic); toward the mouth it is free. memsup = 1 while the port is closed.
                memst[nm + k] = 0.0
                if memst[k] > 0.0: memst[k] = 0.0
        if nm > 0 and memrec.shape[0] == n:                  # optional record: pressure each side of membrane 0 (validation)
            memrec[t, 0] = P[int(mem[0, 0])]; memrec[t, 1] = P[int(mem[0, 1])]
        # folds: Titze 2002 forces from the current sub/supraglottal pressures, RK4 over one step
        if tri >= 5.0:
            y[:] = _lc_step(y, P[gsub], P[gsup], pr, Ae, colk, dyn, dt)
            _g, al1, al2 = _lc_area(y, pr[13], pr[14], L)
        elif tri >= 4.0:
            y[:6 * NSLICE] = _ms_step(y[:6 * NSLICE].copy(), P[gsub], P[gsup], pr, Ae, colk, dyn, dt)
            _g, al1, al2 = _ms_area(y, pr[13], pr[14], L)
        if dyn > 0.0 and tri < 4.0:
            # dynamic strain: a fold displaced sideways in its first string mode (half-sine along its
            # length) is longer by pi^2 w^2 / (4 L): eps_dyn = pi^2/4 (w/L)^2, for the cover (nodal-point
            # displacement) and the body. The published stress-strain curves then give the tension of the
            # stretched tissue and the string stiffness terms of eqs. (44), (45), (49) are recomputed.
            aa = pr[21]
            wc = (1 - aa) * y[0] + aa * y[1]
            ec = pr[15] + dyn * 2.4674 * (wc / L) ** 2
            eb = pr[15] + dyn * 2.4674 * (y[2] / L) ** 2
            sgc, _ = _fibre_stress(ec, pr[18], pr[16], pr[17])
            _, sgb = _fibre_stress(eb, pr[18], pr[16], pr[17])
            pr = pr.copy()
            kk = pr[19] + 9.8696 * sgc * (pr[16] / L) * T
            pr[3] = kk * aa; pr[4] = kk * (1 - aa)
            pr[5] = pr[20] + 9.8696 * sgb * pr[17] * T / L
        if tri >= 3.0 and tri < 4.0:
            xdl = 0.5 * pr[13]; xdu = 0.5 * pr[14]
            Fu_p, Fl_p, _am = _tb_pressure(0.5 * pr[14] + y[1], 0.5 * pr[13] + y[0], xdu, xdl, L, T - zn, zn, P[gsub], P[gsup])
            y6 = y[:6].copy()
            k1v = dt * _tb_deriv(y6, Fu_p, Fl_p, pr, xdu, xdl)
            k2v = dt * _tb_deriv(y6 + 0.5 * k1v, Fu_p, Fl_p, pr, xdu, xdl)
            k3v = dt * _tb_deriv(y6 + 0.5 * k2v, Fu_p, Fl_p, pr, xdu, xdl)
            k4v = dt * _tb_deriv(y6 + k3v, Fu_p, Fl_p, pr, xdu, xdl)
            y[:6] = y6 + (k1v + 2 * k2v + 2 * k3v + k4v) / 6.0
            al1 = min(1.0, max(0.0, -(0.5 * pr[13] + y[0]) / max(xdl, 1e-9))) if xdl > 1e-9 else (1.0 if 0.5 * pr[13] + y[0] < 0 else 0.0)
            al2 = min(1.0, max(0.0, -(0.5 * pr[14] + y[1]) / max(xdu, 1e-9))) if xdu > 1e-9 else (1.0 if 0.5 * pr[14] + y[1] < 0 else 0.0)
        if tri < 3.0:
            if tri >= 2.0:
                # slice forces with the current pressures (dynamic-strain stiffness already in pr)
                f1, f2, ga_s, al1, al2 = _slices(P[gsub], P[gsup], y[0], y[1], pr[13], pr[14], L, T, zn, Ae, pr[3], pr[4], colk)
            else:
                f1, f2, a1, a2 = _titze_forces(P[gsub], P[gsup], xi1, xi2, Ae, zn, L, T, delta)
            # collision (Ishizaka & Flanagan 1972 convention, also used by Birkholz 2011): when a cover mass
            # crosses the midline an extra spring of 3 k_i pushes back, and its damping ratio rises by 1.0
            cz1 = 0.0; cz2 = 0.0
            if tri >= 2.0:
                cz1 = al1; cz2 = al2
            elif colk > 0.0:
                if tri > 0.0:
                    f1 += colk * 3.0 * pr[3] * pn1; cz1 = al1
                    f2 += colk * 3.0 * pr[4] * pn2; cz2 = al2
                else:
                    if xi1 < 0.0:
                        f1 += -colk * 3.0 * pr[3] * xi1; cz1 = 1.0
                    if xi2 < 0.0:
                        f2 += -colk * 3.0 * pr[4] * xi2; cz2 = 1.0
            if cz1 > 0.0 or cz2 > 0.0:
                pr = pr.copy()
                pr[7] += cz1 * 2.0 * np.sqrt(pr[0] * pr[3]); pr[8] += cz2 * 2.0 * np.sqrt(pr[1] * pr[4])
            y6 = y[:6].copy()
            k1v = dt * _eom(y6, f1, f2, pr)
            k2v = dt * _eom(y6 + 0.5 * k1v, f1, f2, pr)
            k3v = dt * _eom(y6 + 0.5 * k2v, f1, f2, pr)
            k4v = dt * _eom(y6 + k3v, f1, f2, pr)
            y[:6] = y6 + (k1v + 2 * k2v + 2 * k3v + k4v) / 6.0
        for s in range(ns):
            if wall[s]:
                k1w = Lw[s] / dt + Rw[s] / 2.0
                k0w = Lw[s] / dt - Rw[s] / 2.0
                uw_old = Uw[s]
                Uw[s] = (Uw[s] * k0w + P[s] - Xw[s]) / k1w
                Xw[s] += dt * Uw[s] / Cw[s]
                if wrad > 0.0 and (wradm.shape[0] != ns or wradm[s] > 0.0):
                    # C5 (R9): wradm = which walls radiate (Birkholz & Zhang 2025: the vocal-tract walls, through the
                    # mouth radiation); shape (1,) = all walls (the 11-03 trial, subglottis included)
                    out[t] += wrad * (Uw[s] - uw_old) / dt
        net = -Uw.copy()
        for k in range(nm):
            net[int(mem[k, 0])] -= memst[k]; net[int(mem[k, 1])] += memst[k]
        if moving:
            net -= dVdt
        for b in range(nb):
            net[bl[b]] -= U[b]
            if br[b] >= 0:
                net[br[b]] += U[b]
        if hffix > 0.0:
            # thermal (heat-conduction) loss also grows with sqrt(f): same bands on each section's pressure
            for s in range(ns):
                j = hp0 + 4 * s
                q0 = Hs[j]; q1 = Hs[j + 1]; q2 = Hs[j + 2]; q3 = Hs[j + 3]
                net[s] -= min(Gt[s], 0.2 * Cs[s] / dt) * ((HF_MULT[0] - 1.0) * (q1 - q0) + (HF_MULT[1] - 1.0) * (q2 - q1) + (HF_MULT[2] - 1.0) * (q3 - q2) + ((HF_MULT[3] - 1.0) * (hfx[xp0 + 2 * s] - q3) + (M4x - 1.0) * (hfx[xp0 + 2 * s + 1] - hfx[xp0 + 2 * s]) + (M5x - 1.0) * (P[s] - hfx[xp0 + 2 * s + 1]) if hx_ok else (HF_MULT[3] - 1.0) * (P[s] - q3)))
        for s in range(ns):
            P[s] = (P[s] * (Cs[s] / dt - Gt[s] / 2.0) + net[s]) / (Cs[s] / dt + Gt[s] / 2.0)
        if hffix > 0.0:
            for s in range(ns):
                j = hp0 + 4 * s
                Hs[j] += ah0 * (P[s] - Hs[j]); Hs[j + 1] += ah1 * (P[s] - Hs[j + 1]); Hs[j + 2] += ah2 * (P[s] - Hs[j + 2]); Hs[j + 3] += ah3 * (P[s] - Hs[j + 3])
                if hx_ok:
                    hfx[xp0 + 2 * s] += ax4 * (P[s] - hfx[xp0 + 2 * s]); hfx[xp0 + 2 * s + 1] += ax5 * (P[s] - hfx[xp0 + 2 * s + 1])
        if t % rec_every == 0:
            i = t // rec_every
            if i < nrec:
                Ugr[i] = U[gb]; Agr[i] = ga + ach[t]; Psr[i] = P[gsub]
                if tri >= 2.0:
                    x1r[i] = al1; x2r[i] = al2          # contact fractions (EGG-like contact)
                else:
                    x1r[i] = xi1; x2r[i] = xi2
    sc[0] = Uf; sc[1] = Uc
    return out, Ugr, Agr, Psr, x1r, x2r


def run_bcm(arr, keys, dur, Pl, act=0.2, ata=0.2, alc=0.5, ata_shape=None, x0=None, ach=0.0, cdec=16, colk=1.0, dyn=1.0, tri=0.0, rec_every=1, dcfix=1.0, hffix=1.0):
    n = int(dur * FS_INT); nc = n // cdec + 1
    f = lambda v, m: np.broadcast_to(np.asarray(v, float), (m,)).copy() if np.ndim(v) == 0 else np.asarray(v, float)
    def ctl(v):                       # scalars, per-sample arrays, or arrays already at the control rate
        if np.ndim(v) == 0:
            return f(v, nc)
        v = np.asarray(v, float)
        return v[:nc] if len(v) <= nc + 1 else v[::cdec][:nc]
    prm = ts_rules(ctl(act), ctl(ata), ctl(alc), x0, ata_shape=None if ata_shape is None else ctl(ata_shape))
    return simulate_bcm(arr['A'], arr['dx'], arr['wall'], arr['S'], arr['wm'], arr['wr'], arr['wk'],
                        arr['bl'], arr['br'], arr['bt'], arr['bA'], arr['blen'], n, keys['glottis_b'],
                        f(Pl, n), prm, cdec, f(ach, n), colk, dyn, tri, rec_every, dcfix, hffix)


def aspiration_source(n, seed=0, fs=FS_INT):
    """uniform white noise with LeTalker's level (variance (4e-6)^2/12 at 44.1 kHz, scaled to keep the same
    spectral density at fs), then 2nd-order Butterworth band-pass 300-3000 Hz"""
    from scipy.signal import butter, lfilter
    rng = np.random.default_rng(seed)
    w = rng.uniform(-2e-6, 2e-6, n) * np.sqrt(fs / 44100.0)
    b, a = butter(2, [300.0, 3000.0], btype='bandpass', fs=fs)
    return lfilter(b, a, w)
