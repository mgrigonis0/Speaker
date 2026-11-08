"""Physical voice engine, stage S1: branched transmission-line acoustic core.

A general acoustic network of short tube sections (lumped transmission line, Maeda 1982 / Birkholz 2004
style), solved in the time domain on a staggered grid:
  - pressure P in every section, volume velocity U on every boundary between two sections;
  - air inertance and resistance on boundaries, air compliance in sections;
  - yielding walls on every section: mass m_w, resistance r_w, stiffness k_w per unit wall area;
  - viscous boundary-layer resistance (fixed reference frequency; small vs wall/radiation/glottal losses);
  - radiation load at open ends (lips, nostrils): piston-in-baffle R || L set by the current opening area;
  - ports (velopharyngeal opening, sinus ostia) as short tubes of their own area;
  - the glottis as a boundary between the subglottal and supraglottal tracts (S1: closed, or open with a
    linearised kinetic resistance + glottal inertance; S2 replaces it with the fold model and nonlinear flow).

Units: cgs (cm, g, s; pressure in dyn/cm^2, volume velocity in cm^3/s).
Physical constants and anatomical numbers carry their source; see research/notes/engine-architecture.md.
"""
import numpy as np
from numba import njit

RHO = 0.00114          # g/cm^3, warm humid air
C = 35000.0            # cm/s
MU = 1.86e-4           # poise, air viscosity
FS_INT = 176400        # internal rate (4 x 44.1 kHz): Courant c*dt = 0.198 cm, sections must be >= that

# Yielding walls, per unit wall area. m_w and r_w are derived from the measured closed-tract resonance
# (150-200 Hz, bandwidth 75-100 Hz, Fant 1972) for a male tract (~50 cm^3, ~105 cm^2 wall):
#   omega_w^2 = A_wall*rho*c^2/(m_w*V)  ->  m_w ~ 2 g/cm^2 ;  B_w ~ r_w/(2 pi m_w)  ->  r_w ~ 1100 dyn s/cm^3.
# k_w from the in-vacuo wall resonance ~20-30 Hz (Hanna et al. 2016; Ishizaka et al. 1975 30-70 Hz).
# Stage A (2026-11-02): calibrated together with BL_LOSS on in-vivo data with frequency-correct friction
# (sa_loss_calib.py): closed-lips resonance 150-200 Hz / BW 75-100 (Fant 1972) and closed-glottis B1-B3 (Hanna
# et al. 2016): m_w x 1.5, r_w x 1.25 of the first estimate -> 175 Hz / 78 Hz, B1 50, B2 44, B3 75 Hz (medians).
WALL_M = 3.0
WALL_R = 1375.0
WALL_K = WALL_M * (2 * np.pi * 30.0) ** 2
VISC_F = 500.0         # reference frequency of the base boundary-layer resistance (Stage A: was 1 kHz)
# Stage A: boundary-layer (viscous + thermal) loss of the wet, non-smooth tract re a smooth dry rigid wall.
# Hanna, Smith & Wolfe 2016 needed ~5x the rigid-cylinder attenuation to fit their in-vivo bandwidths; the
# value here is calibrated on their closed-glottis bandwidths (sa_loss_calib.py), see engine-architecture Stage A.
BL_LOSS = 1.25
VISC_EFF = VISC_F * BL_LOSS ** 2   # the sqrt(f) law makes a loss factor k equivalent to a reference k^2 x higher

def perimeter(A, width=2.5):
    """Wetted perimeter of a vocal-tract cross-section. Wide sections are near-round; narrow ones are slits
    between tongue and palate/pharynx wall whose lateral width stays ~2.5 cm (MRI cross-sections), so the
    perimeter cannot fall below ~2x that width as the area closes. Smooth max of circle and slit."""
    A = np.asarray(A, float)
    circ = 2.0 * np.sqrt(np.pi * A)
    h = A / width
    slit = 2.0 * width + 2.0 * h
    return np.sqrt(circ ** 2 + (slit * np.exp(-A / 1.5)) ** 2)


EPI_LEN = 3.2      # cm, epilaryngeal tube (narrow first ~3 cm of the MRI /a/)
EPI_WIDTH = 1.0    # cm: the epilarynx is a near-elliptical tube ~1 cm wide, not a 2.5 cm tongue-palate slit;
                   # an ellipse of 0.3 cm^2 with aspect ~3 has a perimeter ~2.4 cm (circle 1.9, 2.5 cm slit 5+)


def perimeter_tract(areas, dxs):
    """slit-aware perimeter, with the epilaryngeal tube's own width"""
    areas = np.asarray(areas, float); x = np.cumsum(np.broadcast_to(dxs, areas.shape)) - 0.5 * np.broadcast_to(dxs, areas.shape)
    return np.where(x < EPI_LEN, perimeter(areas, EPI_WIDTH), perimeter(areas))


# thermal conduction (shunt) constants: gamma, thermal diffusivity of air (cm^2/s)
GAMMA = 1.4
KAPPA = 0.22

# boundary types
B_INTERNAL, B_RADIATION, B_PORT, B_GLOTTIS = 0, 1, 2, 3


class Network:
    """Build a branched tube network. Sections are appended tube by tube; boundaries connect them."""

    def __init__(self):
        self.A, self.dx, self.wall, self.tube, self.S = [], [], [], [], []
        self.wm, self.wr, self.wk = [], [], []
        self.bl, self.br, self.bt, self.bA, self.bl_len = [], [], [], [], []
        self.tubes = {}

    def add_tube(self, name, areas, dxs, wall=True, perim=None, wall_m=WALL_M, wall_r=WALL_R, wall_k=WALL_K):
        """perim: wetted perimeter per section (cm); default = slit-aware cross-section (perimeter())"""
        areas = np.atleast_1d(np.asarray(areas, float)); dxs = np.broadcast_to(np.asarray(dxs, float), areas.shape)
        perim = perimeter(areas) if perim is None else np.broadcast_to(np.asarray(perim, float), areas.shape)
        i0 = len(self.A)
        for a, d, sp in zip(areas, dxs, perim):
            assert d >= C / FS_INT * 0.999, f'{name}: section {d} cm shorter than the Courant limit'
            self.A.append(a); self.dx.append(d); self.wall.append(wall); self.tube.append(name); self.S.append(sp)
            self.wm.append(wall_m); self.wr.append(wall_r); self.wk.append(wall_k)
        idx = np.arange(i0, i0 + len(areas))
        for k in range(len(idx) - 1):
            self._b(idx[k], idx[k + 1], B_INTERNAL)
        self.tubes[name] = idx
        return idx

    def _b(self, l, r, t, area=0.0, length=0.0):
        self.bl.append(l); self.br.append(r); self.bt.append(t); self.bA.append(area); self.bl_len.append(length)
        return len(self.bl) - 1

    def join(self, l, r):
        return self._b(l, r, B_INTERNAL)

    def port(self, l, r, area, length):
        """a constriction of its own area/length between two sections (velopharyngeal port, sinus ostium)"""
        return self._b(l, r, B_PORT, area, length)

    def radiate(self, l):
        return self._b(l, -1, B_RADIATION)

    def glottis(self, sub_top, supra_bottom):
        return self._b(sub_top, supra_bottom, B_GLOTTIS)

    def arrays(self):
        f = lambda x, dt: np.asarray(x, dt)
        return dict(A=f(self.A, float), dx=f(self.dx, float), wall=f(self.wall, np.bool_), S=f(self.S, float),
                    wm=f(self.wm, float), wr=f(self.wr, float), wk=f(self.wk, float),
                    bl=f(self.bl, np.int64), br=f(self.br, np.int64), bt=f(self.bt, np.int64),
                    bA=f(self.bA, float), blen=f(self.bl_len, float))


# ---------------------------------------------------------------- steady-flow (DC) wall friction
# The S1 boundary-layer resistance Rv is evaluated at VISC_F = 1 kHz, which sets the formant bandwidths
# (validated in S1). Applied to the mean airflow it is far too large: in the 0.2 cm^2 epilarynx about 9x
# the Poiseuille value, in the wide oral tract ~250x, so a breathy flow of ~570 cm^3/s held ~4 cmH2O above
# the glottis (real open vowels: ~0) and starved the folds of transglottal pressure (S3g). Each tube
# branch's flow is split with a one-pole low-pass (DC_FC): the fast part keeps Rv, the slow (mean) part gets
# steady pipe friction - Poiseuille 8 pi mu dx / A^2, or the Blasius turbulent law (Darcy f = 0.316 Re^-0.25)
# when that is larger.
DC_FC = 5.0         # Hz; quasi-steady below this (the mean flow follows breath and posture, > 50 ms)
# Boundary-layer friction grows with sqrt(frequency). The base value is taken at VISC_F; above HF_FC[0] each
# branch's flow is split into bands by one-pole low-passes at HF_FC and band b gets the friction of its own
# (geometric) centre frequency, HF_MULT = sqrt(f_b / VISC_F). S2l: a fixed value left 4-13 kHz resonances too
# sharp. Stage A: four bands and a lower base (were 1.5 / 4 / 8 kHz with a 1 kHz base) so F1 (300-700 Hz) and
# F2 get their own friction: base 500 Hz below 0.8 kHz, bands 0.8-2 (1.26), 2-4 (2.83), 4-8 (5.66), > 8 kHz (11.3);
# above 4 kHz the same as before (x BL_LOSS). A 3-band layout (> 5 kHz lumped at 10 kHz) over-damped 5-8 kHz.
# Stage B: the band corrections are explicit; at a near-closure (resistance >> inertance) their scale is capped at
# 0.2 x the implicit inertive / capacitive term (band multipliers up to ~3.8 -> < 1), which leaves open sections
# unchanged (R / (L / dt) < 1e-3 there) and keeps closures stable.
HF_FC = (800.0, 2000.0, 4000.0, 8000.0)
HF_MULT = (1.591, 2.378, 3.364, 4.757)


@njit(cache=True)
def _rdc(A, dx, U):
    """steady-flow resistance (dyn s/cm^5) of one tube section of area A, length dx, at flow U"""
    rp = 8.0 * np.pi * MU * dx / (A * A)
    v = abs(U) / A
    D = 2.0 * np.sqrt(A / np.pi)
    re = v * D * RHO / MU
    if re > 2300.0:
        f = 0.316 * re ** -0.25
        rt = f * (dx / D) * 0.5 * RHO * v / A
        if rt > rp:
            return rt
    return rp


@njit(cache=True)
def simulate(A, dx, wall, S, wm, wr, wk, bl, br, bt, bA, blen, n, src_sec, src, Ag, Ps, rec_sec, rec_b,
             visc_f=VISC_EFF, fs=FS_INT, dcfix=1.0, hffix=1.0):
    """Run n steps. src: volume-velocity samples injected into section src_sec (for transfer functions).
    Ag (cm^2, per step) and Ps (dyn/cm^2, constant) set the linearised glottis (Ag 0 = closed).
    Returns radiated far-field pressure (sum over openings, /r omitted), pressure in rec_sec, flow at rec_b."""
    dt = 1.0 / fs
    ns = A.shape[0]; nb = bl.shape[0]
    P = np.zeros(ns); U = np.zeros(nb); Uw = np.zeros(ns); Xw = np.zeros(ns); ULr = np.zeros(nb)
    # section constants
    Cs = A * dx / (RHO * C * C)
    Rv = S * dx / (A * A) * np.sqrt(2 * np.pi * visc_f * RHO * MU / 2.0)
    Gt = S * dx * (GAMMA - 1.0) / (RHO * C * C) * np.sqrt(2 * np.pi * visc_f * KAPPA / 2.0)   # heat conduction
    Sw = S * np.minimum(1.0, A / A_WALL)   # Stage B: wall coupling shrinks with the area near closure (A_WALL)
    Lw = wm / (Sw * dx); Rw = wr / (Sw * dx); Cw = Sw * dx / wk
    # boundary constants
    Lb = np.zeros(nb); Rb = np.zeros(nb); Rr = np.zeros(nb); Lr = np.zeros(nb)
    for b in range(nb):
        l = bl[b]; r = br[b]
        if bt[b] == 0:
            Lb[b] = RHO * 0.5 * (dx[l] / A[l] + dx[r] / A[r]); Rb[b] = 0.5 * (Rv[l] + Rv[r])
        elif bt[b] == 1:
            Lb[b] = RHO * 0.5 * dx[l] / A[l]; Rb[b] = 0.5 * Rv[l]
            Rr[b] = 128.0 * RHO * C / (9.0 * np.pi * np.pi * A[l])
            Lr[b] = 8.0 * RHO / (3.0 * np.pi * np.sqrt(np.pi * A[l]))
        elif bt[b] == 2:
            a = bA[b]
            Lb[b] = RHO * (0.5 * dx[l] / A[l] + blen[b] / a + 0.5 * dx[r] / A[r])
            Sp = 2.0 * np.sqrt(np.pi * a)
            Rb[b] = 0.5 * (Rv[l] + Rv[r]) + Sp * blen[b] / (a * a) * np.sqrt(2 * np.pi * visc_f * RHO * MU / 2.0)
        else:
            Lb[b] = RHO * 0.5 * (dx[l] / A[l] + dx[r] / A[r]); Rb[b] = 0.5 * (Rv[l] + Rv[r])
    out = np.zeros(n); prec = np.zeros(n); urec = np.zeros(n)
    vg = np.sqrt(2.0 * Ps / RHO) if Ps > 0 else 0.0
    # steady-flow friction (DC_FC split) and sqrt(f) wall-loss bands (HF_FC / HF_MULT), as in the voice simulators
    Ul = np.zeros(nb); Rd = np.zeros(nb); Hs = np.zeros(4 * nb + 4 * ns); hp0 = 4 * nb
    alp = 1.0 - np.exp(-2.0 * np.pi * DC_FC * dt)
    ah0 = 1.0 - np.exp(-2.0 * np.pi * HF_FC[0] * dt); ah1 = 1.0 - np.exp(-2.0 * np.pi * HF_FC[1] * dt)
    ah2 = 1.0 - np.exp(-2.0 * np.pi * HF_FC[2] * dt); ah3 = 1.0 - np.exp(-2.0 * np.pi * HF_FC[3] * dt)
    m0 = HF_MULT[0] - 1.0; m1 = HF_MULT[1] - 1.0; m2 = HF_MULT[2] - 1.0; m3 = HF_MULT[3] - 1.0
    for t in range(n):
        if dcfix > 0.0 and t % 32 == 0:
            for b in range(nb):
                l = bl[b]; r = br[b]
                if bt[b] == 1:
                    Rd[b] = 0.5 * _rdc(A[l], dx[l], Ul[b])
                elif bt[b] == 0:
                    Rd[b] = 0.5 * (_rdc(A[l], dx[l], Ul[b]) + _rdc(A[r], dx[r], Ul[b]))
                else:
                    Rd[b] = Rb[b]
        # ---- flows on boundaries (half step)
        for b in range(nb):
            l = bl[b]; r = br[b]
            if bt[b] == 1:
                old = U[b]
                drive = P[l]
                if dcfix > 0.0:
                    drive -= min(max(Rd[b] - Rb[b], -Lb[b] / dt), Lb[b] / dt) * Ul[b]
                if hffix > 0.0:
                    h0 = Hs[4 * b]; h1 = Hs[4 * b + 1]; h2 = Hs[4 * b + 2]; h3 = Hs[4 * b + 3]
                    drive -= min(Rb[b], 0.2 * Lb[b] / dt) * (m0 * (h1 - h0) + m1 * (h2 - h1) + m2 * (h3 - h2) + m3 * (old - h3))
                k1 = Lb[b] / dt + Rb[b] / 2.0 + Rr[b] / 2.0
                k0 = Lb[b] / dt - Rb[b] / 2.0 - Rr[b] / 2.0
                U[b] = (old * k0 + drive + Rr[b] * ULr[b]) / k1
                Ul[b] += alp * (U[b] - Ul[b])
                Hs[4 * b] += ah0 * (U[b] - Hs[4 * b]); Hs[4 * b + 1] += ah1 * (U[b] - Hs[4 * b + 1]); Hs[4 * b + 2] += ah2 * (U[b] - Hs[4 * b + 2]); Hs[4 * b + 3] += ah3 * (U[b] - Hs[4 * b + 3])
                # Stage B: radiation-mass flow updated implicitly (trapezoidal): the explicit step went unstable for
                # lip / nostril openings below ~0.05 cm^2 (dt Rr / Lr > 2), i.e. at a lip closure
                g_r = dt * Rr[b] / Lr[b]
                ULr[b] = (ULr[b] * (1.0 - 0.5 * g_r) + g_r * 0.5 * (U[b] + old)) / (1.0 + 0.5 * g_r)   # trapezoidal: A-stable, 2nd order
                out[t] += (U[b] - old) / dt                              # far field ~ dU/dt at the opening
            elif bt[b] == 3:
                ag = Ag[t]
                if ag <= 0.0:
                    U[b] = 0.0
                else:
                    # linearised glottis: kinetic resistance rho*v/Ag (dP/dU of Bernoulli flow) + inertance
                    # kinetic (rho*v/Ag) + viscous (van den Berg: 12 mu d lg^2 / Ag^3) resistance,
                    # glottal length lg 1.4 cm, depth d 0.3 cm (male); glottal air inertance rho*d/Ag
                    Rg = RHO * vg / ag + 12.0 * MU * 0.3 * 1.4 * 1.4 / (ag * ag * ag)
                    Lg = RHO * 0.3 / ag + Lb[b]
                    k1 = Lg / dt + (Rb[b] + Rg) / 2.0
                    k0 = Lg / dt - (Rb[b] + Rg) / 2.0
                    U[b] = (U[b] * k0 + P[l] - P[r]) / k1
            else:
                k1 = Lb[b] / dt + Rb[b] / 2.0
                k0 = Lb[b] / dt - Rb[b] / 2.0
                dP = P[l] - P[r]
                if dcfix > 0.0:
                    dP -= min(max(Rd[b] - Rb[b], -Lb[b] / dt), Lb[b] / dt) * Ul[b]
                if hffix > 0.0:
                    h0 = Hs[4 * b]; h1 = Hs[4 * b + 1]; h2 = Hs[4 * b + 2]; h3 = Hs[4 * b + 3]
                    dP -= min(Rb[b], 0.2 * Lb[b] / dt) * (m0 * (h1 - h0) + m1 * (h2 - h1) + m2 * (h3 - h2) + m3 * (U[b] - h3))
                U[b] = (U[b] * k0 + dP) / k1
                Ul[b] += alp * (U[b] - Ul[b])
                Hs[4 * b] += ah0 * (U[b] - Hs[4 * b]); Hs[4 * b + 1] += ah1 * (U[b] - Hs[4 * b + 1]); Hs[4 * b + 2] += ah2 * (U[b] - Hs[4 * b + 2]); Hs[4 * b + 3] += ah3 * (U[b] - Hs[4 * b + 3])
        # ---- walls (half step)
        for s in range(ns):
            if wall[s]:
                k1 = Lw[s] / dt + Rw[s] / 2.0
                k0 = Lw[s] / dt - Rw[s] / 2.0
                Uw[s] = (Uw[s] * k0 + P[s] - Xw[s]) / k1
                Xw[s] += dt * Uw[s] / Cw[s]
        # ---- pressures (full step): continuity
        net = -Uw.copy()
        for b in range(nb):
            net[bl[b]] -= U[b]
            if br[b] >= 0:
                net[br[b]] += U[b]
        net[src_sec] += src[t]
        if hffix > 0.0:
            for s in range(ns):
                j = hp0 + 4 * s
                net[s] -= min(Gt[s], 0.2 * Cs[s] / dt) * (m0 * (Hs[j + 1] - Hs[j]) + m1 * (Hs[j + 2] - Hs[j + 1]) + m2 * (Hs[j + 3] - Hs[j + 2]) + m3 * (P[s] - Hs[j + 3]))
        for s in range(ns):
            # C dP/dt + G P = net  (semi-implicit in G)
            P[s] = (P[s] * (Cs[s] / dt - Gt[s] / 2.0) + net[s]) / (Cs[s] / dt + Gt[s] / 2.0)
        if hffix > 0.0:
            for s in range(ns):
                j = hp0 + 4 * s
                Hs[j] += ah0 * (P[s] - Hs[j]); Hs[j + 1] += ah1 * (P[s] - Hs[j + 1]); Hs[j + 2] += ah2 * (P[s] - Hs[j + 2]); Hs[j + 3] += ah3 * (P[s] - Hs[j + 3])
        prec[t] = P[rec_sec]
        urec[t] = U[rec_b] if rec_b >= 0 else 0.0
    return out, prec, urec


# ------------------------------------------------------------------ anatomy builders
def resample_area(areas, length_cm, dx_target=0.4):
    """area function given on equal spacing over length_cm -> sections of ~dx_target (>= Courant)"""
    n = max(2, int(round(length_cm / dx_target)))
    x0 = np.linspace(0, 1, len(areas)); x1 = (np.arange(n) + 0.5) / n
    return np.interp(x1, x0, areas), np.full(n, length_cm / n)


# Weibel (1963) symmetric airway model A: generation z, diameter d (cm), length l (cm) of one branch.
WEIBEL = [(0, 1.80, 12.0), (1, 1.22, 4.76), (2, 0.83, 1.90), (3, 0.56, 0.76), (4, 0.45, 1.27), (5, 0.35, 1.07),
          (6, 0.28, 0.90), (7, 0.23, 0.76), (8, 0.186, 0.64), (9, 0.154, 0.54), (10, 0.130, 0.46),
          (11, 0.109, 0.39), (12, 0.095, 0.33), (13, 0.082, 0.27), (14, 0.074, 0.23), (15, 0.066, 0.20)]


# Wall of the cartilaginous airways (trachea, bronchi: Weibel generations 0-3). Measured subglottal resonances
# sit well above a rigid-tube estimate because these walls are non-rigid (Hanna et al. 2018; Ishizaka et al.
# 1976 inertive wall; Lulich & Arsikere). Like Hanna et al., we identify the wall from measured resonances:
# SG_WALL_M is fitted to the MALE Sg1-3 of Lulich et al. (2012) by fit_subglottal_wall() and then tested,
# unchanged, on the FEMALE values. Deeper airways use the soft-tissue wall.
SG_WALL_M = 0.43       # g/cm^2 from fit_subglottal_wall(): male Sg 576/1252/1914; female (validation) 635/1424/2191;
                       # total tracheal wall inertance ~630 kg/m^4, inside the 500-2000 fitted by Hanna et al. 2018
SG_WALL_R_RATIO = WALL_R / WALL_M


def subglottal(net, sex='male', sg_wall_m=None):
    """Tracheo-bronchial tree: one tube with the total cross-section of each Weibel (1963) generation and the
    summed wetted perimeter of its branches (2^z * pi * d). Female scaled by 0.87 (trachea ~10.5 cm).
    Absorbing far end (lung parenchyma)."""
    mw = SG_WALL_M if sg_wall_m is None else sg_wall_m
    k = 1.0 if sex == 'male' else 0.87
    secs = []
    for z, d, l in WEIBEL:
        d *= k; l *= k
        n = max(1, int(round(l / 0.4)))
        a = (2 ** z) * np.pi * d * d / 4.0
        pz = (2 ** z) * np.pi * d
        for _ in range(n):
            secs.append((a, max(l / n, C / FS_INT), pz, z))
    secs = secs[::-1]                                         # lungs -> glottis; last section = trachea top
    idx = []
    for a, d, pz, z in secs:
        m = mw if z <= 3 else WALL_M
        idx.append(net.add_tube('subglottal', [a], d, wall=True, perim=[pz], wall_m=m,
                                wall_r=m * SG_WALL_R_RATIO, wall_k=m * (2 * np.pi * 30.0) ** 2)[0])
    for i in range(len(idx) - 1):
        net.join(idx[i], idx[i + 1])
    net.tubes['subglottal'] = np.array(idx)
    net.radiate(idx[0])
    return np.array(idx)


def subglottal_resonances(sex='male', sg_wall_m=None, n=1 << 16):
    net = Network(); idx = subglottal(net, sex, sg_wall_m); arr = net.arrays()
    src = np.zeros(n); src[0] = FS_INT
    out, prec, urec = simulate(arr['A'], arr['dx'], arr['wall'], arr['S'], arr['wm'], arr['wr'], arr['wk'],
                               arr['bl'], arr['br'], arr['bt'], arr['bA'], arr['blen'], n, idx[-1], src,
                               np.zeros(n), 0.0, idx[-1], -1)
    Z = 20 * np.log10(np.abs(np.fft.rfft(prec)) + 1e-20); f = np.fft.rfftfreq(n, 1 / FS_INT)
    return peaks(f, Z, 200, 3000, 4)


def fit_subglottal_wall(target=(554, 1327, 2179)):
    best = None
    for m in np.geomspace(0.02, 2.0, 40):
        pk = [p[0] for p in subglottal_resonances('male', m)][:3]
        if len(pk) < 3:
            continue
        err = float(np.sum(np.log(np.array(pk) / np.array(target)) ** 2))
        if best is None or err < best[0]:
            best = (err, m, pk)
    return best


KIN_LOSS = float(__import__('os').environ.get('SPEAKER_KINLOSS', '1.0'))  # R33: measurement switch (0 = off); Stage B: Borda-Carnot loss at a sudden expansion (dP = KIN_LOSS rho/2 U^2 (1/A_up - 1/A_down)^2),
                     # the jet exit of a constriction (Birkholz / Maeda tube models); it keeps flow through a closing
                     # constriction from storing and releasing energy as a click
KIN_A = 0.3          # cm^2: the loss acts only downstream of constrictions narrower than this (a jet separates only
                     # after a narrow constriction; applied at every vowel junction it modulated the voice during vowel
                     # changes: gate VC 100 Hz excess 0.2 -> 7.8 dB). Full loss below KIN_A0, fading out linearly to KIN_A
KIN_A0 = 0.1         # (Stage B fricatives: the old linear fade from 0 to 0.1 cm^2 gave /S T/ (0.05) half the loss and
                     # /f/ (0.101) none: 778 cm^3/s through a 0.1 cm^2 gap whose Bernoulli limit is ~316)
A_WALL = 0.2         # cm^2: below this a section's yielding-wall coupling scales with its area (Stage B: at a
                     # closure the touching walls stop feeding a vanishing volume; keeps the wall-volume
                     # resonance bounded, which otherwise went above Nyquist and unstable)
_VEL = 0.55          # velopharyngeal port position as a fraction of the tract (glottis -> lips)
VP_CLOSED = 1e-6     # cm^2: a shut velopharyngeal port (inertance ~5e5 x a 1 cm^2 port: no flow)


def nasal(net, velum_sec, vp_area, sex='male'):
    """nasal tract ~11 cm, ~23 cm^3, narrowest at the nostrils 1-2 cm^2 (Stevens); paranasal sinuses as
    Helmholtz resonators (Dang & Honda 1995) with zeros ~400-500 Hz (maxillary), ~1 kHz (frontal),
    ~1.5 kHz (sphenoidal) (Takeuchi et al. via Dang & Honda)."""
    s = 1.0 if sex == 'male' else 0.9
    prof = np.array([2.5, 2.8, 2.4, 1.8, 1.6, 1.8, 2.2, 2.4, 2.0, 1.6, 1.4])   # nasopharynx -> nostrils, cm^2
    a, d = resample_area(prof * s * s, 11.0 * s)
    # two passages with turbinates: wetted perimeter far above a round tube's. Nasal mucosal surface
    # ~150-200 cm^2 over ~11 cm (both sides) -> ~15 cm mid-passage, ~6 cm at the nasopharynx and nostrils
    xp = np.linspace(0, 1, len(a))
    per = 6.0 + 9.0 * np.sin(np.pi * np.clip((xp - 0.1) / 0.75, 0, 1))
    idx = net.add_tube('nasal', a, d, wall=True, perim=per * s)
    # Stage B: the velopharyngeal port always exists (area VP_CLOSED when shut) so it can open and close in time
    net.port(velum_sec, idx[0], max(vp_area, VP_CLOSED), 0.5)
    net.radiate(idx[-1])
    # sinus resonators: (attach fraction along the nasal tract, neck area, neck length, cavity volume)
    # cavity volumes chosen so f = c/(2 pi) sqrt(a/(l V)) lands in the published zero ranges
    # Stage B: the maxillary and frontal sinuses are paired (left, right), each with its own ostium; one of each had
    # left the nasal murmur N1 high (/n/ 335, /N/ 328 Hz vs 250-300); pairs: 308 / 303, /m/ 285 (sb_nasal_scan.py)
    for name, pos, a_n, l_n, f_target, nside in (('maxillary', 0.55, 0.05, 0.5, 450.0, 2),
                                                 ('frontal', 0.75, 0.04, 1.0, 1000.0, 2),
                                                 ('sphenoidal', 0.25, 0.06, 0.4, 1500.0, 1)):
        V = a_n / l_n * (C / (2 * np.pi * f_target)) ** 2
        a_c = V / 1.0                                                     # 1 cm long cavity
        for k in range(nside):
            cav = net.add_tube(f'sinus_{name}{k}', [a_c, a_c, a_c, a_c, a_c], 0.2, wall=False)
            net.port(idx[int(pos * (len(idx) - 1))], cav[0], a_n, l_n)
    return idx


# S1b: piriform fossae (left, right): depth (cm), area (cm^2). Dang & Honda 1996/1997 MRI, three men, /a/: depth
# 1.6-1.9 cm (mean 1.75), volume 1.11-1.48 cm^3 (mean 1.30), no significant left-right asymmetry -> 1.75 cm x
# 0.74 cm^2 each. Their measured zeros: 4.10-4.36 kHz in replica models (/a/), ~4.3 kHz in natural speech. The
# old sizes (1.98 x 0.8, 1.59 x 0.6) put the zeros at 3.57 / 4.49 kHz, below the measured range.
PIRIFORM = ((1.75, 0.74), (1.75, 0.74))


def side_tube(net, name, attach_sec, length, area, port_area=None):
    """closed side branch (piriform sinus, laryngeal ventricle); first section joined to attach_sec"""
    n = max(1, int(round(length / 0.4)))
    d = max(length / n, C / FS_INT)
    idx = net.add_tube(name, np.full(n, area), d, wall=True)
    if port_area:
        net.port(attach_sec, idx[0], port_area, 0.2)
    else:
        net.join(attach_sec, idx[0])
    return idx


def build_voice(tract_areas, tract_len, sex='male', glottis=True, vp_area=0.0, lips_open=True,
                piriform=True, ventricle=False, nose=True, sub=True):
    """tract_areas: glottis -> lips (any resolution). Returns (network arrays, dict of key indices)."""
    net = Network()
    keys = {}
    if sub:
        sidx = subglottal(net, sex)
        keys['sub_top'] = sidx[-1]
    a, d = resample_area(tract_areas, tract_len)
    t = net.add_tube('tract', a, d, wall=True, perim=perimeter_tract(a, d))
    keys['tract'] = t
    if sub and glottis:
        keys['glottis_b'] = net.glottis(keys['sub_top'], t[0])
    if piriform:                     # attached at the epilarynx top (~2 cm; Dang & Honda 1997)
        e = t[min(len(t) - 1, int(round(2.0 / d[0])))]
        for nm, (l, a_) in zip(('piriform_L', 'piriform_R'), PIRIFORM):
            side_tube(net, nm, e, l, a_)
    # laryngeal ventricle / vestibule: part of the main-tract larynx geometry (S3), not a side tube
    if nose:
        vel = t[int(_VEL * (len(t) - 1))]                                  # velum ~ mid tract
        keys['nasal'] = nasal(net, vel, vp_area, sex)
    if lips_open:
        keys['lip_b'] = net.radiate(t[-1])
    return net.arrays(), keys


# ------------------------------------------------------------------ analysis
def transfer(arr, keys, n=1 << 16, Ag=0.0, Ps=8 * 980.0, rec='out', walls=True, src_sec=None):
    src = np.zeros(n); src[0] = 1.0 / (1.0 / FS_INT)                       # unit volume impulse
    agv = np.full(n, Ag)
    s = keys['tract'][0] if src_sec is None else src_sec
    wall = arr['wall'] if walls else np.zeros_like(arr['wall'])
    out, prec, urec = simulate(arr['A'], arr['dx'], wall, arr['S'], arr['wm'], arr['wr'], arr['wk'], arr['bl'], arr['br'], arr['bt'], arr['bA'],
                               arr['blen'], n, s, src, agv, Ps, keys['tract'][len(keys['tract']) // 2],
                               keys.get('lip_b', -1))
    x = {'out': out, 'p': prec, 'u': urec}[rec]
    H = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / FS_INT)
    return f, 20 * np.log10(np.abs(H) + 1e-20)


def peaks(f, H, fmin=60, fmax=5000, n=5):
    idx = np.nonzero((f > fmin) & (f < fmax))[0]
    pk = [i for i in idx[1:-1] if H[i] > H[i - 1] and H[i] > H[i + 1] and H[i] > np.max(H[idx]) - 45]
    res = []
    for i in pk:
        lev = H[i] - 3; l = i; r = i
        while l > 0 and H[l] > lev: l -= 1
        while r < len(H) - 1 and H[r] > lev: r += 1
        res.append((round(float(f[i])), round(float(f[r] - f[l])), round(float(H[i]), 1)))
    return res[:n]


def dips(f, H, fmin, fmax):
    idx = np.nonzero((f > fmin) & (f < fmax))[0]
    return [round(float(f[i])) for i in idx[1:-1] if H[i] < H[i - 1] and H[i] < H[i + 1] and
            H[i] < 0.5 * (H[max(i - 40, 0)] + H[min(i + 40, len(H) - 1)]) - 6]
