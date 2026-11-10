"""Laryngeal posture from the five intrinsic muscles (Titze & Hunter 2007, JASA 121:2254; Titze 2006 ch. 3;
as used by Alzamendi et al. 2022, JASA 151:17, arXiv 2108.01115).

Arytenoid on the cricoarytenoid joint (CAJ): x/y translation and rotation (T&H 2007 eqs. 6-8);
cricothyroid joint (CTJ): rotational and translational vocal fold strain (eqs. 9-10); tissue forces from the
modified Kelvin model (eqs. 11-12; Hunter et al. 2004 eqs. 15-22); vocal process position and adductory
strain (eqs. 14-17; Alzamendi eqs. 3-5); posterior glottal opening (Titze 2006 pp. 210-211).

Numbers (SI units):
  direction cosines and moment arms: T&H 2007 Table 1 (canine CAJ, Cox 1999 / Mineck 2000);
  geometry, masses, joint time constants: Alzamendi et al. Table I;
  nonlinear joint stiffnesses: Titze 2006 eqs. 3.14-3.19 (CAJ) and 3.47-3.53 (CTJ);
  muscle lengths, cross-sections and Kelvin/tissue constants: the 'Titze 2006' parameter set.
The last two are taken from the transcription of Titze (2006) in the Zañartu lab's published MATLAB code
(MuscleControlModel and IntrinsicMuscles classes, Alzamendi 2020, in the Membrane-beam-VF-model
repository of Serry et al. 2026). Only the numbers were taken; no code.
Choices that are ours:
  - Joint damping in the published form k (x + t dx/dt), with T&H's time constants. The MATLAB code
    uses different ad hoc factors.
  - Arytenoid collision as a stiff penalty when the vocal process crosses the midline.
  - The strain-rate factor g of the active stress is omitted (static postures).
"""
import numpy as np

# tissues: L0 (m), A (m^2), alpha, beta, gamma (m), ti, tp, ts (s), sigma0, sigma2 (Pa), eps1, eps2, B,
# sigma_m (Pa), eps_m, b
T = {
    'LCA': (14.4e-3, 21.2e-6, -0.198, 0.886, 3.915e-3, 0.010, 0.100, 0.060, 3.0e3, 59.0e3, -0.5, 0.05, 4.0, 100e3, 0.4, 2.37),
    'IA':  (9.3e-3, 12.2e-6, -0.697, -0.644, -3.30e-3, 0.010, 0.100, 0.060, 2.0e3, 30.0e3, -0.5, 0.0, 3.5, 100e3, 0.4, 1.25),
    'PCA': (15.0e-3, 34.4e-6, -0.1, -0.8, -5.49e-3, 0.010, 0.100, 0.060, 5.0e3, 55.0e3, -0.5, 0.1, 5.3, 100e3, 0.4, 1.86),
    'CT':  (13.8e-3, 73.8e-6, 0.0, 0.0, 0.0, 0.010, 0.100, 0.080, 2.2e3, 5.0e3, -0.5, -0.06, 7.0, 90e3, 0.0, 2.4),
    'TA':  (17.3e-3, 40.9e-6, 0.015, 0.990, 0.8e-3, 0.010, 0.100, 0.060, 1.0e3, 1.5e3, -0.5, -0.05, 6.5, 105e3, 0.4, 1.07),
    'LIG': (17.3e-3, 6.1e-6, 0.0, 0.0, 0.0, 0.010, 0.100, 0.080, 1.0e3, 1.4e3, -0.5, 0.0, 17.0, 0.0, 0.0, 0.0),
    'MUC': (17.3e-3, 5.0e-6, 0.0, 0.0, 0.0, 0.010, 0.100, 0.060, 1.0e3, 9.0e3, -0.5, -0.35, 4.4, 0.0, 0.0, 0.0),
}
# PCA beta: T&H 2007 Table 1 gives -0.8 (the MATLAB set uses -0.95); the paper value is used.
# LIG and MUC: T&H include them in the CAJ sums (i = 6, 7) but give no direction cosines; the Titze 2006
# transcription sets them to 0 (they act on the CTJ only). Kept at 0.
NAMES = list(T)

MA, IA_ = 1.4e-3, 1.6e-6                      # arytenoid mass, moment of inertia (Alzamendi Table I)
X_CAJ, Y_CAJ, X0BAR = 10.1e-3, -10.1e-3, 4.0e-3
T_AX = T_AY = T_AR = 0.02                     # CAJ time constants
MT, IR = 1e-2, 1e-5                           # CTJ translation mass, rotation inertia
H_TA, W_CT, COS_PHI = 16.1e-3, 11.1e-3, 0.76  # moment arms; cos(phi) as printed (see note in Table I)
T_T = T_R = 0.04                              # CTJ time constants
LG0 = 16e-3                                   # cadaveric vocal fold length (Table I)
XP2, YP = 3.2e-3, -2.5e-3                     # posterior wall half-width and position


def passive(eps, s0, s2, e1, e2, B):
    s = -s0 / e1 * (eps - e1)
    d = eps - e2
    return s + (s2 * (np.exp(B * d) - 1 - B * d) if d > 0 else 0.0)


def k_cax(xi):
    m = 3e-3
    return 60 * (1 + 2e5 * xi ** 2 + (2e13 * (abs(xi) - m) ** 4 if abs(xi) > m else 0.0))


def k_cay(psi):
    m = 3e-3
    return 200 * (1 + 2e5 * psi ** 2 + (2e13 * (abs(psi) - m) ** 4 if abs(psi) > m else 0.0))


def kappa_ca(th):
    return 0.005 * (1 + 10 * th ** 2 + (1e4 * (abs(th) - 0.3) ** 4 if abs(th) > 0.3 else 0.0))


def k_ctt(dt, dr):
    m = 1.5e-3
    return 500 * (1 + 30 / (np.pi * H_TA) * abs(dr)) * (1 + 1e6 * dt ** 2 + (2e14 * (abs(dt) - m) ** 4 if abs(dt) > m else 0.0))


def k_ctr(dt, dr):
    th = dr / H_TA
    return 0.05 * (1 + 1500 * abs(dt)) * (1 + 40 * th ** 2 + (2e5 * (abs(th) - 0.2) ** 4 if abs(th) > 0.2 else 0.0))


class Larynx:
    def __init__(self, fs=10000.0):
        self.fs = fs; self.dt = 1.0 / fs
        self.s = np.zeros(10)        # xi, dxi, psi, dpsi, th, dth, eps_t, deps_t, eps_r, deps_r
        self.sig_i = np.zeros(7)     # internal active stress
        self.sig_T = np.zeros(7)     # total stress
        self.eps_prev = None

    # geometry
    def vp(self):
        xi, _, psi, _, th, _, et, _, er, _ = self.s
        x02 = X_CAJ - (X_CAJ - X0BAR) * np.cos(th) + Y_CAJ * np.sin(th) + xi
        ea = -(Y_CAJ * (1 - np.cos(th)) - (X_CAJ - X0BAR) * np.sin(th) + psi) / LG0
        return x02, ea, ea + et + er

    def strains(self):
        th, et, er = self.s[4], self.s[6], self.s[8]
        _, _, eps_vf = self.vp()
        eps_ct = -LG0 / T['CT'][0] * (et / COS_PHI + W_CT / H_TA * er)
        e = {}
        for m in ('LCA', 'IA', 'PCA'):
            e[m] = -(T[m][4] / T[m][0]) * th
        e['CT'] = eps_ct
        for m in ('TA', 'LIG', 'MUC'):
            e[m] = eps_vf
        return np.array([e[m] for m in NAMES])

    def pgo_area(self):
        x02, _, _ = self.vp()
        xi, psi = self.s[0], self.s[2]
        psi02 = Y_CAJ * (1 - np.cos(self.s[4])) - (X_CAJ - X0BAR) * np.sin(self.s[4]) + psi - LG0 * (self.s[6] + self.s[8])
        xpnt = max(0.0, XP2 + xi)
        return max(0.0, (max(x02, 0.0) + xpnt) * (psi02 - YP))

    def step(self, act):
        """act: dict muscle -> activation 0..1"""
        dt = self.dt
        eps = self.strains()
        deps = np.zeros(7) if self.eps_prev is None else (eps - self.eps_prev) / dt
        self.eps_prev = eps
        F = np.zeros(7)
        for i, m in enumerate(NAMES):
            L0, A, al, be, ga, ti, tp, ts, s0, s2, e1, e2, B, sm, em, b = T[m]
            a = act.get(m, 0.0)
            sa = a * sm * max(0.0, 1 - b * (eps[i] - em) ** 2)
            self.sig_i[i] += dt * (sa - self.sig_i[i]) / ti                       # eq. 21
            sp = passive(eps[i], s0, s2, e1, e2, B)
            h = 1e-5; E = (passive(eps[i] + h, s0, s2, e1, e2, B) - passive(eps[i] - h, s0, s2, e1, e2, B)) / (2 * h)
            self.sig_T[i] += dt * (sp + E * tp * deps[i] + self.sig_i[i] - self.sig_T[i]) / ts   # eq. 22
            F[i] = A * self.sig_T[i]
        xi, dxi, psi, dpsi, th, dth, et, det, er, der = self.s
        al = np.array([T[m][2] for m in NAMES]); be = np.array([T[m][3] for m in NAMES]); ga = np.array([T[m][4] for m in NAMES])
        x02, _, _ = self.vp()
        # arytenoid collision at the midline (our penalty, see module notes)
        fcol = 1e4 * (-x02) if x02 < 0 else 0.0
        kx = k_cax(xi); ky = k_cay(psi); ka = kappa_ca(th)
        ddxi = (np.dot(al, F) - kx * (xi + T_AX * dxi) + fcol) / MA
        ddpsi = (np.dot(be, F) - ky * (psi + T_AY * dpsi)) / MA
        fv = F.copy(); fv[NAMES.index('CT')] = 0.0
        ddth = (np.dot(ga, fv) - ka * (th + T_AR * dth) - fcol * (X_CAJ - X0BAR)) / IA_
        Fct = F[NAMES.index('CT')]; Fvf = F[NAMES.index('TA')] + F[NAMES.index('LIG')] + F[NAMES.index('MUC')]
        dtt, drr = LG0 * et, LG0 * er
        kt = k_ctt(dtt, drr); kr = k_ctr(dtt, drr)
        dder = H_TA / (IR * LG0) * (W_CT * Fct - H_TA * Fvf - kr * LG0 / H_TA * (er + T_R * der))   # eq. 9
        ddet = (Fct * COS_PHI - Fvf - kt * LG0 * (et + T_T * det)) / (MT * LG0)                  # eq. 10
        d = np.array([dxi, ddxi, dpsi, ddpsi, dth, ddth, det, ddet, der, dder])
        # semi-implicit (symplectic) Euler
        v = self.s[1::2] + dt * d[1::2]
        self.s[1::2] = v
        self.s[0::2] += dt * v
        return F

    def settle(self, act, dur=0.6, log=False):
        tr = []
        for k in range(int(dur * self.fs)):
            self.step(act)
            if log:
                x02, ea, e = self.vp(); tr.append((k / self.fs, x02, e, self.pgo_area()))
        x02, ea, e = self.vp()
        return dict(x02_mm=x02 * 1e3, strain=e, adductory_strain=ea, pgo_mm2=self.pgo_area() * 1e6,
                    angle_deg=2 * np.degrees(np.arctan2(max(x02, 0), LG0 * (1 + e))), trace=np.array(tr) if log else None)


def posture(act, dur=0.6):
    return Larynx().settle(act, dur)
