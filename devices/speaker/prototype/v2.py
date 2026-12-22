"""R36 (2026-11-08) engine v2: the whole physics layer rebuilt in one consistent per-sample design.

Written from the papers on the map (Birkholz 2004 lumped transmission line; Maeda 1982 moving walls; Ishizaka & Flanagan
1972 two-mass folds; Flanagan piston radiation; Stevens 1998 / Birkholz 2014 jet law). VocalTractLab (GPL) was read for
methods only (notes/web-search-2026-11-08.md); no code copied. Reads the plan from score.build (the old engine is untouched).

Network: pressures live in cells (lumped tube sections), volume flows on edges between them. Every time-varying quantity
(tract areas and length, velum port, rest glottis, pitch factor, lung pressure) moves per sample: monotone cubic through the
plan's 10 ms frames. Air mass is tracked per cell, so the air pushed by a moving articulator enters continuity (Maeda).

Switches (env, for the cause search of R36 check 3; all on = the design):
  V2_DISP   1  displacement flow of moving walls in continuity (0 = VTL-like, pressure kept when the volume changes)
  V2_SLIT   1  slit viscous rule in narrow sections (half-axis >= 0.6 cm), 0 = circular Poiseuille
  V2_KIN    1  kinetic loss wide -> narrow (none at branches), full loss leaving lips / nostrils; 0 = off
  V2_FLOOR  1e-4 cm^2 area floor (VTL's); the old engine used 1e-2
Usage: python3 v2.py tube | vowel | moon [tag]
"""
import cfg                                        # body.json -> environment, before any switch is read
import os, sys, time
import numpy as np
import numba as nb
from scipy.signal import resample_poly, butter, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
REN = os.path.join(HERE, '..', 'renders')

RHO = 0.00114; C = 35000.0; MU = 1.86e-4          # cgs (map 06)
FS = 176400; DT = 1.0 / FS
CPS = FS / 1760.0                                   # plan frames per second (1760 samples, the old engine's chunk: singer.CPS)
WALL_M, WALL_R = 3.0, 1375.0; WALL_K = WALL_M * (2 * np.pi * 30.0) ** 2      # Stage A (map 07)
# Walls batch (runs/wl, 2026-11-13, experiment): V2_WALL_M (g/cm^2) and V2_WALL_C (compliance per unit area, cm^3/dyn
# per cm^2) set the tract and nose walls; unset = Stage A above (m 3.0, C 0.94e-5). Ishizaka et al. 1975 (via Chen,
# map 07): m 1-2, C 1-3e-5, r 800-2000 (ours 1375 kept). The subglottal walls keep their own values.
if 'V2_WALL_M' in os.environ: WALL_M = float(os.environ['V2_WALL_M']); WALL_K = WALL_M * (2 * np.pi * 30.0) ** 2
if 'V2_WALL_C' in os.environ: WALL_K = 1.0 / float(os.environ['V2_WALL_C'])
# s10 (2026-11-13): SG_R was SG_M * WALL_R / WALL_M, so V2_WALL_M also moved the subglottal walls' resistance (197 -> 394 at
# 1.5) against the line above; it reads Stage A's wall mass (3.0) now. Identical at the default.
SG_M = 0.43; SG_R = SG_M * WALL_R / 3.0; SG_K = SG_M * (2 * np.pi * 30.0) ** 2
CMH2O = 980.665
DISP = os.environ.get('V2_DISP', '1') == '1'
SLIT = os.environ.get('V2_SLIT', '1') == '1'
KIN = os.environ.get('V2_KIN', '1') == '1'
FLOOR = float(os.environ.get('V2_FLOOR', '1e-4'))
BLL = float(os.environ.get('V2_BL', '1.25'))       # R37: boundary-layer loss factor (Stage A BL_LOSS, Hanna 2016); 0 = off
WRAD = os.environ.get('V2_WRAD', '1') == '1'       # R37: tract + nose walls radiate (Birkholz & Zhang 2025)
JETG = float(os.environ.get('V2_JET', '0.19'))     # jet noise gain (old engine's men's s / f calibration; not re-fitted in v2)
JAQ = float(os.environ.get('V2_JAQ', '0.10'))
NOISE_HI = float(os.environ.get('V2_NOISE_HI', '10000'))
# step 3 (fast mode, 2026-11-15): the free-jet gain for a jet leaving at the lip edge (f v; exit < 0.5 cm behind the lip
# opening), x JAQ. In our tube f's jet sat 18 dB under the men's f at the JAQ that sets th right. Default 1 = as before.
JLAB = float(os.environ.get('V2_JLAB', '1.0'))      # R38 free-jet (quadrupole) gain: old engine's men's /f/ calibration
EXPV = float(os.environ.get('V2_EXP', '8.0'))       # R39 active pharyngeal expansion in voiced obstruent holds, ml (Rothenberg 1968; 0 = off)
EXPT = 0.08                                          # its time constant, s (Rothenberg 1968: ~70-90 ms)
# plan revision 9, st4-b (runs/st4b): V2_EXPSEAL=1 starts each hold's expansion at the plan's own seal (the narrowest oral
# cell <= 0.01 cm^2; the label onset if it never seals) and rises through two one-pole stages of EXPT / 2: Rothenberg's
# expansion begins with the closure, and a step in its rate radiated through the open mouth (runs/s9). 0 = as before.
# V2_EXPSEAL=2 (st4-c, runs/st4c): the same rise started EXPT / 2 before the seal, so that its rate (two stages of tau
# peak at t = tau) is highest as the cavity seals: Westbury 1983, tongue root advancement begins before full closure.
# V2_EXPSEAL=3 (st4-d, runs/st4d): as 2, and the command also ends EXPT / 2 before the hold's end (the release), the
# same anticipation at both ends: with 2 the second stage is still filling ~80 ml / s when the closure opens (the tissue
# lags its command) and takes the burst's flow (b d g burst -8.7 -> -15 dB re the men at any amount). No new number.
EXPSEAL = int(os.environ.get('V2_EXPSEAL', '0'))
ASPG = float(os.environ.get('V2_ASP', '1.0'))      # aspiration level re Story's LeTalker source (1 = published; stage 1: now a flow source)
# plan revision 7, row 1 (2026-11-12; runs/s7): three faults outside the folds made the woman's renders diverge. Repairs,
# no new number; the old behaviour stays behind the switches (0 = as before revision 7).
#   V2_ASPLP  1  the breath noise's Reynolds number from the glottal flow low-passed at 500 Hz (the jet speed's own
#                smoothing, Birkholz 2014), not from the same sample's flow: read from the same sample, a negative noise
#                swing over ~half the flow raised the drop, the flow and Re^2 together (+12 % per sample; s7 fault 1)
#   V2_BRANCH 1  a side branch joined to a tract cell (the piriform fossae) takes that cell's half of its edge (inertance,
#                viscous and boundary-layer terms) from the cell's area now, as every tract edge does; built from the first
#                frame, a narrowing cell's resonance passed the explicit step's limit (s7 fault 2)
#   V2_NONFINITE_OK 0  a render that is not finite raises NonFinite (1 = return it, for probes that study the divergence)
ASPLP = os.environ.get('V2_ASPLP', '1') == '1'
BRANCH = os.environ.get('V2_BRANCH', '1') == '1'
NONFINITE_OK = os.environ.get('V2_NONFINITE_OK', '0') == '1'
# C2 (plan revision 12, 2026-11-17; runs/c2): the noise sources' gating. C1 (runs/clk) found 79 of 81 bench clicks made by
# the noise sources, 49 while a stop closes or opens. V2_GATE=1 (0 = as before):
#   - the jet speed from the OUTGOING flow (max(u, 0), low-passed at 500 Hz as before), not |u|; the same sample's
#     sign gate (u > 0) is removed (it switched the source on and off inside each voicing cycle)
#   - the upper area gate (full below 0.3 cm^2, none above 0.5) is a raised cosine instead of a line (same ends)
#   - VTL's onset limit (TdsModel.cpp, calcNoiseSample): each source's sqrt-amplitude may rise only with a 3 ms time
#     constant and falls at once (VTL: "prevents strong frication noise during the implosion"); the jet and the breath
#     noise each have one
#   V2_GATE=2: the onset limit acts only while the narrowest gap is closing (VTL's stated purpose, the implosion); a
#     release (the gap opening: a burst) keeps its sudden rise
#   - V2_GATE_LO (cm^2, 0 = off): VTL's lower taper, the jet's gain linear 0 -> 1 over 0 -> GATE_LO (VTL 0.15)
GATE = int(os.environ.get('V2_GATE', '0'))
GATE_LO = float(os.environ.get('V2_GATE_LO', '0'))
GATE_TAU = 0.003      # s, VTL's onset limit
GATE_LIM = int(os.environ.get('V2_GATE_LIM', '1'))   # D2: 0 = C2's onset limit off (the rest of C2's gating kept)
GATE_FALL = float(os.environ.get('V2_GATE_FALL', '0'))   # s: the jet envelope's fall time (0 = at once, as VTL); C3
# C3 (plan revision 12; runs/c3, design runs/st3b part 3): the jet source's spectrum. V2_SRC=1: white noise (high-pass
# 200 Hz) at the same spectral density as before below the corner, through a first-order low-pass per sample:
# lingual jets (teeth dipole, free jet) f_c = 0.15 v / d, d = sqrt(4 A_min / pi) (Birkholz 2014, after Stevens); the
# lip-edge jet (f v) 6 kHz (Birkholz 2014: labiodental). 0 = the old flat band 200 Hz - V2_NOISE_HI.
SRC = int(os.environ.get('V2_SRC', '0'))
SRC_LAB = 6000.0
NOSE_PER = float(os.environ.get('V2_NOSE_PER', '1'))   # D7 probe: the nose's wetted perimeter scale (its loss)
SINUS = os.environ.get('V2_SINUS', '1') in ('1', 'ms')   # D17 probe: 0 = the measured nose without its sinuses
# d51 (V2_SINUS=ms): only the maxillary and sphenoidal sinuses. VTL's four Helmholtz sinuses ring at ~1300 / 1680 / 550 /
# 740 Hz (neck / volume); cadaver measurements (Munich, epub 57307) find marked dips only from the maxillary (~530 Hz) and
# sphenoidal (~720 Hz), the frontal / ethmoidal negligible (narrow drainage, high impedance). The two small, wide-necked ones
# sat on our murmurs' 1-1.5 kHz hole (-15..-20 dB re the singers, vowel-normalised; runs/d51)
SINUS_MS = os.environ.get('V2_SINUS', '1') == 'ms'
SINWALL = os.environ.get('V2_SINWALL', '0') == '1'     # d48: the sinus cavities get VTL's sinus walls (off: rigid)
SIN_M, SIN_R, SIN_K = 1e-3, float(os.environ.get('V2_SIN_R', '6500')), 1.0e5      # VTL Tube.cpp (mass 0 -> 1e-3: the update divides by it)
# 2026-12-03 (the live preview's cost): the trachea's cells (a uniform 18 cm tube: 45 cells of 0.4 cm, a third of the
# network). V2_TRACH_N only for the preview's tables and checks; the render keeps 45.
TRACH_N = int(os.environ.get('V2_TRACH_N', '45'))
NOSE_DX = float(os.environ.get('V2_NOSE_DX', '0.4'))     # the nose's cell length (cm), likewise preview-only
NOSE = os.environ.get('V2_NOSE', 'map10')   # D8: 'dang' = the measured nose (Dang & Honda 1994 s1 via VTL; runs/d8)
DANG_A = np.array([1.63, 2.07, 2.72, 3.59, 4.24, 3.26, 3.04, 3.04, 2.72, 2.5, 2.39, 2.39, 1.85, 0.76, 1.41, 1.74, 1.30, 1.74, 0.76])
DANG_SIN = ((8, 0.185, 0.3, 11.3), (9, 0.185, 0.3, 6.8), (11, 0.145, 0.45, 33.0), (12, 0.11, 1.0, 6.2))
TRACE = 0          # D2 probe (2026-11-17): set to 1 to keep the jet-speed trace of the last synth in LAST_TRACE
LAST_TRACE = None


class NonFinite(RuntimeError):
    """a render that is not finite (plan revision 7: a loud failure). .t = first non-finite time (s)"""
    def __init__(self, t, what='sound'):
        super().__init__('v2: non-finite %s from %.3f s' % (what, t)); self.t = t

# IF72 two-mass constants (Ishizaka & Flanagan 1972), cgs
M1, M2 = 0.125, 0.025; K1, K2, KC = 80000.0, 8000.0, 25000.0; D1, D2 = 0.25, 0.05; LG = 1.4
# plan step 1b (2026-11-11): the body's size. V2_BODY=female scales by anatomy alone (no refit):
#   folds: membranous length x 1/1.6 (Titze 1989: male / female factor ~1.6; map 04: 17-21 mm men, 11-15 mm women) —
#     published; masses, stiffnesses and the rest gap area scale with the length (the same tissue per cm), thickness
#     D1 / D2 unchanged — hand-picked (no female fold mass / thickness data read yet).
#   airways below and beside the tract (trachea, piriform fossae, nose, sinuses): x 0.87 in length and diameter — the old
#     engine's female subglottal factor, validated on Lulich 2012's female Sg1-3 (phys_tract.subglottal); applied to the
#     nose and sinuses too — hand-picked (isometry; no female nasal data read).
#   tract: score / g_tract with Vorperian 2011's ratios (g_vowels.FEM, validated on VocalSet women).
BODY = os.environ.get('V2_BODY', 'male')
FOLD_L, AIR_K = (1.0 / 1.6, 0.87) if BODY == 'female' else (1.0, 1.0)
# d34 (runs/d34): a continuous voice between the two bodies. V2_VOICE = s (0 = the man, 1 = the woman as built; outside
# 0..1 extrapolates) scales every body ratio geometrically: folds (1 / 1.6)^s, airways 0.87^s, tract walls / lips /
# epilarynx g_vowels.FEM^s (score.body_kw), F0 at Q = 1 by (167.7 / 160.9)^s. Singers' voice types sit on this axis by
# their vocal fold lengths (Roers, Muerbe & Sundberg 2009, 132 singers: soprano 14.9, mezzo 16.0, alto 16.6, tenor 18.4,
# baritone 19.5, bass 20.9 mm; s = ln(L / 19.5) / ln(14.9 / 19.5): bass -0.26, baritone 0, tenor 0.22, alto 0.60,
# mezzo 0.74, soprano 1; voices.json). V2_VOICE_T / V2_VOICE_F set the tract's and the folds' s apart (a voice colour:
# formants vs pitch). Unset: V2_BODY as before.
VOICE = os.environ.get('V2_VOICE', '')
VOICE_F = float(os.environ.get('V2_VOICE_F', VOICE or ('1' if BODY == 'female' else '0')))
VOICE_T = float(os.environ.get('V2_VOICE_T', VOICE or ('1' if BODY == 'female' else '0')))
if os.environ.get('V2_BL_M'):
    # lr2 (2026-12-09): the man's resonances were too wide (vowel resonance contrast 3.5 vs the real men's 4.5 dB, Row);
    # his boundary-layer loss on its own, along the voice axis (hers stays V2_BL)
    BLL = (1.0 - VOICE_T) * float(os.environ['V2_BL_M']) + VOICE_T * BLL
if VOICE != '' or os.environ.get('V2_VOICE_F') or os.environ.get('V2_VOICE_T'):
    FOLD_L, AIR_K = (1.0 / 1.6) ** VOICE_F, 0.87 ** VOICE_T
ETA_K, ETA_H = 100.0, 500.0; Z1O, Z2O, Z1C, Z2C = 0.1, 0.6, 1.1, 1.9
# D11 (runs/d11): the fold as a parameter array for run: m1 m2 M k1 k2 K kc z1o z1c z2o z2c zB d1 d2 body
FOLD_IF72 = np.array([M1, M2, 1.0, K1, K2, 1.0, KC, Z1O, Z1C, Z2O, Z2C, 0.1, D1, D2, 0.0, 0.0])
# D13 (runs/d13): the kinetic loss on leaving at the lips / nostrils. Every contraction along the tract already charges
# 0.5 rho u^2 (1/A_b^2 - 1/A_a^2) (they telescope to 0.5 rho (U / A_exit)^2), so the radiation edge's own 0.5 rho (U / A)^2
# charged the exit jet a second time: oral pressure behind a lip constriction ~2x. 1 = as before (double), 0 = once.
RADKIN = int(os.environ.get('V2_RADKIN', '1'))
GPRESS = os.environ.get('V2_GPRESS', 'if72')   # D12: 'titze' = Titze 2002's intraglottal pressures
FOLD = os.environ.get('V2_FOLD', 'if72')     # 'bc' = Story & Titze 1995 body-cover with Titze & Story 2002 values
# The body-cover values: Titze & Story 2002's rules (archive/phys_glottis.ts_rules, the old engine's port) at a modal male
# posture a_CT 0.2, a_TA 0.2, a_LC 0.5: lower / upper cover and body masses, their springs, the cover coupling; damping
# ratios 0.1 / 0.6 / 0.1 (Story & Titze 1995), +1 while a mass is in contact (IF72's convention, as Z1C / Z2C);
# thicknesses = the nodal point's split zn = T (1 + a_TA) / 3 of T 0.30; length L 1.57 cm.
FOLD_BC = np.array([0.0599, 0.0899, 0.0899, 91187.0, 136780.0, 165564.0, 6149.0, 0.1, 1.1, 0.6, 1.6, 0.1, 0.12, 0.18, 1.0, 0.0])
LG_BC = 1.57
A_ABD = 0.40                     # rest glottal area fully abducted (cm^2; declared)
# m2 (2026-11-11): the rest area at full adduction is the singer's adduction (control, kind b): V2_AADD, default the
# IF72 "normal" 0.05 carried over in R40 (never checked against a flow measure); fitted in runs/m2
A_ADD = float(os.environ.get('V2_AADD', '0.05'))
H_ADD = 0.35                     # the plan's addu at full abduction (score.H_ADD)

# edge kinds
E_TRACT, E_STATIC, E_PORT, E_RAD, E_GLOT, E_SRC = 1, 0, 2, 3, 4, 5


def visc(A, l):
    """viscous resistance of a section (dyn s / cm^5): ellipse with half-axis >= 0.6 cm (slit rule) or circle"""
    a = np.sqrt(A / np.pi); b = a
    if SLIT and a < 0.6:
        a = 0.6; b = A / (np.pi * a)
    return 2.0 * MU * l * (a * a + b * b) / (np.pi * a ** 3 * b ** 3)


def resample(prof, L, dx=0.4):
    n = max(1, int(round(L / dx)))
    x = (np.arange(n) + 0.5) / n
    return np.interp(x, np.linspace(0, 1, len(prof)), prof), L / n


class Net:
    def __init__(self):
        self.cA, self.cl, self.cwall, self.cper, self.cwm = [], [], [], [], []
        self.e = []      # (kind, a, b, length/aux, area/aux, kinflag)

    def cells(self, areas, dx, wall=True, per=None, sg=False):
        i0 = len(self.cA)
        for k, A in enumerate(areas):
            self.cA.append(A); self.cl.append(dx); self.cwall.append(1 if wall else 0)
            self.cper.append(per[k] if per is not None else 2 * np.sqrt(np.pi * A)); self.cwm.append(int(sg) if sg else 0)
        return list(range(i0, i0 + len(areas)))

    def chain(self, idx, kind=E_STATIC, kin=1):
        for a, b in zip(idx[:-1], idx[1:]):
            self.e.append((kind, a, b, 0.0, 0.0, kin))

    def edge(self, kind, a, b, aux1=0.0, aux2=0.0, kin=0):
        self.e.append((kind, a, b, aux1, aux2, kin)); return len(self.e) - 1


# d50 (V2_VPFRAC): where the velopharyngeal port joins the tract, as a share of its length from the glottis. 0.55 was
# declared; our own anatomy (g_cons.port_s: the outer wall turns down onto the posterior pharyngeal wall 8.15 cm behind
# the incisor) puts it 8.6-9.3 cm above the glottis on our sung tracts (0.46-0.49; median 0.48). 1.4 cm too high made the
# pharynx-nose path long: murmur F2 960-985 Hz vs the singers' 1360-1510 (1240-1380 at our size; runs/d50)
VPFRAC = float(os.environ.get('V2_VPFRAC', '0.55'))

# d72 (V2_PIRIC, 2026-12-02; 0 = off): the piriform fossae join the tract at their anatomical height (PIRI_X cm above the
# glottis) at every sample, not at the cell the line's first frame rounded to. Each fossa keeps one edge; its tract end
# is a point between the two cells around that height (fi = PIRI_X / l now, l = L / ncell): it reads the pressure
# interpolated there, its cell half is the interpolated area's, and its flow is taken from the two cells in the same
# shares (no loop: two separate edges made a path cell k -> fossa -> cell k + 1 around the tract, 2 dB at a 5 % share).
# On a whole cell it is the old edge exactly. Before: int(round(2.0 / (L0 / ncell))) at build: one cell up or down with
# the line's first length and cell count (cell 5 vs 6 on a held oo: 1-4 kHz 3.9 dB, 4-10 kHz 6.8 dB; found by the live
# preview, 12-02). No new number: 2.0 cm as before.
PIRIC = os.environ.get('V2_PIRIC', '0') == '1'
PIRI_X = float(os.environ.get('V2_PIRI_X', '2.0'))   # cm above the glottis (the old rounding's 2.0; env for checks)
if os.environ.get('V2_PIRI_X_M'):
    # lr4 (2026-12-09): where the man's piriform fossae open decides his 2.2-3.5 kHz. With every posture of a 800-posture
    # codebook against 4 real men (VocalSet Row), the tube's floor and its 2.8-3.5 kHz hole: 2.0 cm 8.5 dB / +6.9 dB
    # (real over ours), 3.0 8.5 / -1.0, 3.5 8.0 / +2.2, 4.0 7.7 / +3.2. The fossae open at the aryepiglottic folds,
    # the top of the laryngeal tube (anatomy from memory; our epilarynx 2.4 cm): his own value, along the voice axis
    PIRI_X = (1.0 - VOICE_T) * float(os.environ['V2_PIRI_X_M']) + VOICE_T * PIRI_X


def pc_args(net, ne):
    """-> (pcx, pck, lo, hi) for run(): the continuous piriform's edges (None when V2_PIRIC is off)"""
    if not getattr(net, 'pc', None):
        return None, None, 0.0, 0.0
    pcx = np.zeros(ne); pck = np.zeros(ne)
    for j in net.pc:
        pcx[j] = PIRI_X
    return pcx, pck, 0.0, float(net.pc_hi)


def build(ncell, A0, L0, vp_frac=None, piri=True, npk=0, split=0, nlk=0, leak_at=0):
    if vp_frac is None: vp_frac = VPFRAC
    """-> Net and key indices. Tract cells first (dynamic), then the rest (static geometry from the map tables)."""
    net = Net()
    t = net.cells(A0, L0 / ncell)                              # tract, glottis -> lips
    net.chain(t, E_TRACT, 1)
    if npk:
        # d66 (V2_LATERAL): an l's supralingual pocket (Zhang & Espy-Wilson 2004): a dead-end branch off the tract where the
        # lateral channels split from the midline, closed at the tip's contact; its areas come with the frames (floor = shut)
        pk = net.cells(np.full(npk, FLOOR), L0 / ncell, wall=False)
        net.chain(pk, E_TRACT, 1)
        net.edge(E_TRACT, t[split], pk[0], 0.0, 0.0, 1)
    lk = None
    if nlk:
        # d71 (V2_LEAK): the s's second way out. The front of a sibilant (SPEAKER_FRONT: the Dresden man's measured incisor
        # spaces and lip cavity) is one 1-D path out through the lips; in a mouth the sound also leaves between the teeth
        # and through the buccal corridors at the lip corners. A short path off the cell behind the incisors, radiating on
        # its own; its areas come with the frames (FLOOR = shut, outside s / z)
        lk = net.cells(np.full(nlk, FLOOR), LEAK_L / nlk, wall=False)
        net.chain(lk, E_TRACT, 1)
        net.edge(E_TRACT, t[leak_at], lk[0], 0.0, 0.0, 1)
    tr = net.cells(np.full(TRACH_N, 2.5 * AIR_K ** 2), 18.0 * AIR_K / TRACH_N, sg=True)   # trachea (uniform, declared)
    net.chain(tr, E_STATIC, 0)
    net.edge(E_SRC, -1, tr[0])                                  # lungs -> trachea
    g = net.edge(E_GLOT, tr[-1], t[0])
    for l_, a_ in (((1.75, 0.74), (1.75, 0.74)) if piri else ()):   # piriform fossae (Dang & Honda; map 05)
        p = net.cells(np.full(4, a_ * AIR_K ** 2), l_ * AIR_K / 4)
        net.chain(p, E_STATIC, 0)
        j_ = net.edge(E_STATIC, t[min(ncell - 1, int(round(2.0 / (L0 / ncell))))], p[0], 0.0, 0.0, 0)
        if PIRIC:                                                # d72: its tract end moves with the length (run())
            net.pc = getattr(net, 'pc', []) + [j_]; net.pc_hi = ncell - 1
    if NOSE == 'dang':
        # D8 (runs/d8): the measured nose. Areas: Dang & Honda (1994) subject 1, 19 sections x 0.6 cm (11.4 cm), port end
        # first, as VTL's Tube.cpp carries them; wetted perimeter: Dang, Honda & Suzuki's mean circumferences (TR-H-0030:
        # posterior 3.9 cm 5.8, middle 4.4 cm 20.2, anterior 8.6 cm); sinuses: VTL's (section, neck area, neck length,
        # volume). Isometric for the female body (AIR_K) as before.
        na = DANG_A * AIR_K ** 2; ndx = 0.6 * AIR_K
        xn = (np.arange(len(na)) + 0.5) * 0.6
        per = np.where(xn < 3.9, 5.8, np.where(xn < 8.3, 20.2, 8.6)) * AIR_K * NOSE_PER
        nz = net.cells(na, ndx, per=per)
        net.chain(nz, E_STATIC, 1)
        vel = t[int(vp_frac * (ncell - 1))]
        port = net.edge(E_PORT, vel, nz[0], 0.5, 0.0, 0)
        for k, a_n, l_n, V in ((DANG_SIN[2:] if SINUS_MS else DANG_SIN) if SINUS else ()):
            if SINWALL:
                # d48 (V2_SINWALL): the sinus cavities' walls are mucosa, not rigid: VocalTractLab's sinus walls (Tube.cpp:
                # mass 0, resistance 6500, stiffness 100000 cgs; TdsModel: the surface of a sphere of the volume). Rigid,
                # their Helmholtz pairs rang undamped: our murmurs had -20..-30 dB dips at 1.1-1.6 kHz and +10 dB at
                # 0.5-1 kHz that the singers' (NUS + GTSinger, 1000+ tokens) do not show (runs/d48)
                Vs = V * AIR_K ** 3; Ss = 4 * np.pi * (3 * Vs / (4 * np.pi)) ** (2.0 / 3.0)
                cv = net.cells([Vs], 1.0, wall=True, per=[Ss], sg=2)
            else:
                cv = net.cells([V * AIR_K ** 3], 1.0, wall=False)
            net.edge(E_STATIC, nz[k], cv[0], l_n * AIR_K, a_n * AIR_K ** 2, 0)
    else:
        prof = np.array([2.5, 2.8, 2.4, 1.8, 1.6, 1.8, 2.2, 2.4, 2.0, 1.6, 1.4])
        na, ndx = resample(prof, 11.0 * AIR_K, NOSE_DX); na = na * AIR_K ** 2
        xp = np.linspace(0, 1, len(na)); per = (6.0 + 9.0 * np.sin(np.pi * np.clip((xp - 0.1) / 0.75, 0, 1))) * AIR_K * NOSE_PER
        nz = net.cells(na, ndx, per=per)                            # nose (map 10)
        net.chain(nz, E_STATIC, 1)
        vel = t[int(vp_frac * (ncell - 1))]
        port = net.edge(E_PORT, vel, nz[0], 0.5, 0.0, 0)
        for name, pos, a_n, l_n, f, ns in (('max', 0.55, 0.05, 0.5, 450.0, 2), ('fro', 0.75, 0.04, 1.0, 1000.0, 2),
                                             ('sph', 0.25, 0.06, 0.4, 1500.0, 1)):
            a_n, l_n, f = a_n * AIR_K ** 2, l_n * AIR_K, f / AIR_K       # isometric: a Helmholtz resonance goes as 1 / size
            V = a_n / l_n * (C / (2 * np.pi * f)) ** 2
            for k in range(ns):
                cv = net.cells([V], 1.0, wall=False)
                net.edge(E_STATIC, nz[int(pos * (len(nz) - 1))], cv[0], l_n, a_n, 0)     # neck: own length / area
    lip = net.edge(E_RAD, t[-1], -1)
    nos = net.edge(E_RAD, nz[-1], -1)
    leak = net.edge(E_RAD, lk[-1], -1) if lk is not None else -1
    return net, dict(t=t, tr=tr, nz=nz, glot=g, port=port, lip=lip, nos=nos, vel=vel, leak=leak)


def arrays(net):
    cA = np.array(net.cA, float); cl = np.array(net.cl, float)
    E = np.array([(k, a, b) for k, a, b, *_ in net.e], np.int64)
    eaux = np.array([(x1, x2, kf) for *_, x1, x2, kf in net.e], float)
    # static L, R, kinetic coefficients (forward a->b, backward)
    ne = len(E); eL = np.zeros(ne); eR = np.zeros(ne); kf = np.zeros(ne); kb = np.zeros(ne)
    for j, (k, a, b) in enumerate(E):
        if k == E_STATIC:
            if eaux[j, 0] > 0:     # neck with its own geometry
                l_n, a_n = eaux[j, 0], eaux[j, 1]
                eL[j] = RHO * (l_n / a_n + cl[a] / (2 * cA[a]) + cl[b] / (2 * cA[b])); eR[j] = visc(a_n, l_n)
            else:
                eL[j] = RHO * (cl[a] / (2 * cA[a]) + cl[b] / (2 * cA[b]))
                eR[j] = 0.5 * visc(cA[a], cl[a]) + 0.5 * visc(cA[b], cl[b])
                if eaux[j, 2] > 0 and KIN:
                    kf[j] = max(0.0, 1 / cA[b] ** 2 - 1 / cA[a] ** 2); kb[j] = max(0.0, 1 / cA[a] ** 2 - 1 / cA[b] ** 2)
        elif k == E_SRC:
            eL[j] = RHO * (cl[b] / (2 * cA[b])); eR[j] = 1.0
    # R37 boundary-layer coefficient per static edge: R(f) = kbl sqrt(f), R = S l / A^2 sqrt(pi f rho mu) x BL_LOSS
    per = np.array(net.cper, float); kbl = np.zeros(ne)
    for j, (k, a, b) in enumerate(E):
        if k == E_STATIC and eaux[j, 0] == 0:
            kbl[j] = BLL * np.sqrt(np.pi * RHO * MU) * 0.5 * (per[a] * cl[a] / cA[a] ** 2 + per[b] * cl[b] / cA[b] ** 2)
        elif k == E_STATIC:
            l_n, a_n = eaux[j, 0], eaux[j, 1]
            kbl[j] = BLL * np.sqrt(np.pi * RHO * MU) * 2 * np.sqrt(np.pi * a_n) * l_n / a_n ** 2
    wm = np.array(net.cwm, np.int64)
    Mw = np.where(wm == 1, SG_M, WALL_M); Bw = np.where(wm == 1, SG_R, WALL_R); Kw = np.where(wm == 1, SG_K, WALL_K)
    Mw = np.where(wm == 2, SIN_M, Mw); Bw = np.where(wm == 2, SIN_R, Bw); Kw = np.where(wm == 2, SIN_K, Kw)     # d48
    return cA, cl, np.array(net.cwall, np.int64), np.array(net.cper, float), Mw, Bw, Kw, E, eL, eR, kf, kb, eaux, kbl, wm


def pchip_slopes(Y):
    """Fritsch-Carlson monotone slopes along axis 0 (per frame), unit frame spacing"""
    d = np.diff(Y, axis=0); m = np.zeros_like(Y)
    m[1:-1] = np.where(d[:-1] * d[1:] > 0, 2 * d[:-1] * d[1:] / (d[:-1] + d[1:] + 1e-300), 0.0)
    m[0] = d[0]; m[-1] = d[-1]
    return m


@nb.njit(cache=True)
def tri_area(x, a0, LG):
    """R40: glottal area of one mass of a triangular glottis (Titze 1984 / Birkholz 2011): rest half-gap 0 at the
    anterior commissure growing to g0 at the back (a0 = LG g0); x = the mass's displacement (both folds symmetric).
    A negative a0 (abducted? no: a0 < 0 = pressed) falls back to the rectangular form."""
    if a0 <= 0:
        return a0 + 2 * LG * x
    g0 = a0 / LG
    if x >= 0:
        return 2 * LG * (x + 0.5 * g0)
    if x > -g0:
        return LG * (x + g0) ** 2 / g0
    return -1e-9 + 2 * LG * (x + g0)       # fully shut (negative: penetration along the whole length)


@nb.njit(cache=True)
def contact(x, a0, k, LG):
    """collision force of one mass (IF72: 3 k with the hardening term) on the closed part of the fold only"""
    g0 = a0 / LG if a0 > 0 else 0.0
    if x >= 0 or (g0 > 0 and x >= 0) :
        return 0.0
    if a0 <= 0:
        A = a0 + 2 * LG * x
        if A >= 0:
            return 0.0
        dd = -A / (2 * LG)
        return 3 * k * dd * (1 + ETA_H * dd * dd)
    frac = min(1.0, -x / g0)                 # closed share of the fold length
    dd = -x - 0.5 * g0 * frac                # mean penetration over the closed part
    if dd <= 0:
        return 0.0
    return 3 * k * frac * dd * (1 + ETA_H * dd * dd)


@nb.njit(cache=True)
def visc_nb(A, l, slit):
    """visc() inside run (revision 7 (b)): the same slit / circle rule"""
    a = np.sqrt(A / np.pi); b = a
    if slit and a < 0.6:
        a = 0.6; b = A / (np.pi * a)
    return 2.0 * MU * l * (a * a + b * b) / (np.pi * a ** 3 * b ** 3)


@nb.njit(cache=True)
def blcorr(hs, j, u, k, Rv, L, fb):
    """explicit boundary-layer correction (pressure) for edge j: each band of the flow gets R = k sqrt(f_band) where that
    exceeds the steady friction Rv (already implicit); the slow (< 5 Hz) part keeps Rv only. Capped at 0.2 L / dt
    (as the old engine's Stage B) so near-closures stay stable."""
    c = (hs[j, 1] - hs[j, 0], hs[j, 2] - hs[j, 1], hs[j, 3] - hs[j, 2], hs[j, 4] - hs[j, 3], u - hs[j, 4])
    cap = 0.2 * L / DT; d = 0.0
    for q in range(5):
        r = k * fb[q] - Rv
        if r > 0:
            d += min(r, cap) * c[q]
    return d


@nb.njit(cache=True)
def titze_forces(psg, pe, a1, a2, Ae, zn, L, T):
    """D12: Titze (2002) intraglottal pressures on the lower / upper cover masses (his appendix A14-A38, as the old
    engine's archive/phys_glottis._titze_forces), from the two areas and the epilarynx area only: the convergent /
    divergent split with the separation point at 1.2 x the entrance area, and the exit pressure recovery
    ke = 2 ad / Ae (1 - ad / Ae). Lengths: thicknesses zn (lower) and T - zn (upper), fold length L. -> forces f1, f2"""
    delta = 1e-9
    xi1 = a1 / (2 * L); xi2 = a2 / (2 * L)
    znot = zn / T
    xin = (1 - znot) * xi1 + znot * xi2
    tangent = (xi1 - xi2) / T
    if abs(tangent) < 1e-12:
        tangent = 1e-12
    zd = min(T, max(0.0, -0.2 * xi1 / tangent))
    zc = min(T, max(0.0, zn + xin / tangent))
    a1 = max(delta, a1); a2 = max(delta, a2); an = max(delta, 2 * L * xin)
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
    return f1, f2


@nb.njit(cache=True, fastmath=False)
def run(N, spf, ncell, Af, Am, Lf, Lm, vpf, vpm, a0s, qs, pls, noise, anoise, teeth, jad, jaq, jlab, vexp, cexp,
        cA, cl, cwall, cper, Mw, Bw, Kw, E, eL, eR, kf, kb, eaux, kglot, klip, knos, disp, kin, floor, slit, kbl, wm, bll, wrad,
        LG0, fsz, rrk, asplp, branch, gate=0, glo=0.0, src=0, gfall=0.0, trace=0, glim=1, fp=None, radkin=1, rel_idx=None, rel_lo=None, rel_hi=None, rel_rate=None, rel_n0=None, rel_cap=None, wallg=0.0, walld=1.0, gjet=0.0, labfc=0, jfrom=4, jtol=0.0, pgs=None, tst=None, tlq0=0.0, tdlq=1.0, jlabs=None, npk=0, kleak=-1, pcx=None, pck=None, pclo=0.0, pchi=0.0):
    nc = len(cA); ne = len(E)
    pk0 = np.zeros(ne, np.int64); pfr = np.zeros(ne)         # d72: each continuous joint's cell and share now
    tsm1 = 0.0; tsm2 = 0.0; tsM = 0.0; tsk1 = 0.0; tsk2 = 0.0; tsK = 0.0; tskc = 0.0
    gph = 0.0; gpt = 0.0; gjit = 1.0; gcyc = 0.0; gon = 0.0; gam = 0.0; gshm = 1.0
    if fp[28] > 0.0: np.random.seed(7)
    d1_ = fp[12]; d2_ = fp[13]; body = fp[14] > 0.5        # D11: the fold's parameters (an argument: numba caches globals)
    ae = 1.0 - np.exp(-DT / GATE_TAU); ej = 0.0; ea = 0.0
    ngl = 0.0; ngw = 0.0; ege = 0.0; ng3 = 0.0
    nl1 = 0.0; nl2 = 0.0; al2 = np.exp(-2 * np.pi * SRC_LAB * DT)      # C3: the source spectrum's filter states
    nl3 = 0.0      # d42: V2_OPOLE's second pole
    nl4 = 0.0      # d49: V2_JET2's lip-jet noise state (the lip path's own SRC_LAB pole)
    nl5 = 0.0      # d51: V2_LABPOLE2's state
    am_last = 1.0      # C2: the onset limiters' sqrt-amplitude states
    af_ = 1.0 - np.exp(-DT / gfall) if gfall > 0.0 else 1.0     # (an argument: numba freezes globals in its cache)
    A = cA.copy(); l = cl.copy(); V = A * l
    mu = np.zeros(nc); p = np.zeros(nc); wy = np.zeros(nc); wv = np.zeros(nc); uw = np.zeros(nc)
    u = np.zeros(ne); urad = np.zeros(ne)
    x1 = 0.0; x2 = 0.0; v1 = 0.0; v2 = 0.0; xb = 0.0; vb = 0.0
    out = np.zeros(N); ug_o = np.zeros(N); a1_o = np.zeros(N)
    tr = np.zeros((N if trace else 1, 11))      # D2 probe (+ d35: Ps, Pt, glottal flow): amin, v used, U/A, Bernoulli speed of the drop across the constriction, the drop, ucon
    psl = 0.0; ptl = 0.0; adg = np.exp(-2 * np.pi * 20.0 * DT)
    vj = 0.0; aj = np.exp(-2 * np.pi * 500.0 * DT); ugl = 0.0        # ugl: |glottal flow| low-passed at 500 Hz (rev. 7)
    # R37 band split of every edge flow: states = low-passes at 5 Hz, 0.8, 2, 4, 8 kHz
    hs = np.zeros((ne, 5)); fcs = np.array([5.0, 800.0, 2000.0, 4000.0, 8000.0]); ah = 1.0 - np.exp(-2 * np.pi * fcs * DT)
    fb = np.sqrt(np.array([500.0, 1265.0, 2828.0, 5657.0, 11314.0]))      # band centres: base 500 Hz below 0.8 kHz (Stage A)
    spm = np.sqrt(np.pi * RHO * MU)
    for n in range(N):
        # ---- controls (monotone cubic between frames) ----
        fr = n / spf; i0 = int(fr);
        if i0 >= Af.shape[0] - 1:
            i0 = Af.shape[0] - 2
        s = fr - i0
        if s > 1.0:
            s = 1.0
        h00 = 2 * s ** 3 - 3 * s ** 2 + 1; h10 = s ** 3 - 2 * s ** 2 + s; h01 = -2 * s ** 3 + 3 * s ** 2; h11 = s ** 3 - s ** 2
        Ltot = h00 * Lf[i0] + h10 * Lm[i0] + h01 * Lf[i0 + 1] + h11 * Lm[i0 + 1]
        for c in range(ncell + npk):       # d66: + the lateral's supralingual pocket (dynamic, after the tract cells)
            a = h00 * Af[i0, c] + h10 * Am[i0, c] + h01 * Af[i0 + 1, c] + h11 * Am[i0 + 1, c]
            if a < floor:
                a = floor
            ri = rel_idx[n]
            if ri >= 0 and rel_lo[ri] <= c <= rel_hi[ri]:
                # D24 (runs/d24): a stop's release opens at the measured rate (Poort 1995; Stevens & Bickley), not the plan's
                ra = abs(rel_rate[ri]) * (n - rel_n0[ri])
                if ra > rel_cap[ri, c] and not (fp[57] > 0.0 and rel_rate[ri] > 0.0):
                    ra = rel_cap[ri, c]     # d68: not for a followed release: its cap (the plan 0.30 s on) can be the NEXT
                                            # closure, which held the vowel shut ("time" -24 dB, "a dragon" -42 dB; user 18:57)
                if fp[57] > 0.0 and rel_rate[ri] > 0.0:
                    # d68 (V2_RELFOLLOW): the contact opens at the measured rate whatever the plan does: with the tip on the
                    # ridge the plan's opening jumped 0.15 -> 0.28 cm^2 in 2 ms after a t (a click; runs/d68). Until the
                    # measured opening reaches the plan's area it is the area; then the plan takes over.
                    if ra < a and (n - rel_n0[ri]) >= 0:
                        a = ra if ra > floor else floor
                elif ra > a:
                    a = ra
            A[c] = a; l[c] = Ltot / ncell if c < ncell else cl[c]     # d71: extra cells (pocket, leak) keep their built length
            ce_ = cexp[c] if c < ncell else 0.0
            Vn = a * l[c] + ce_ * vexp[n]            # R39: active expansion adds volume to the pharynx cells
            dV_exp = ce_ * (vexp[n] - (vexp[n - 1] if n > 0 else 0.0))
            if disp:
                mu[c] -= RHO * (Vn - V[c])
            else:
                mu[c] -= RHO * dV_exp                      # the expansion's own displacement always counts
            V[c] = Vn
        tth = teeth[min(i0, teeth.shape[0] - 1)]
        if fp[49] > 0.0 and i0 + 1 < teeth.shape[0]:
            # d43 (V2_TEETHI): the incisors / the obstacle are an articulator like the rest: their position moves between
            # the plan's frames (linearly; the areas are interpolated too). Held per frame, a 10 ms step of the obstacle
            # behind an s's jet exit stepped the dipole's share w (s -> f of "its fleece": -15 dB in one sample,
            # a click; runs/d43)
            tth = (1.0 - s) * teeth[i0] + s * teeth[i0 + 1]
        kteeth = ncell - 1 - int(tth / (Ltot / ncell))
        # C3 (V2_SRC=1): the obstacle source's position is continuous: split between the two cell boundaries around it
        # (Birkholz / VTL), linear in distance; the boundary after the last cell is the lip radiation edge
        ef_ = ncell - 1 - tth / (Ltot / ncell)
        kt0 = int(np.floor(ef_)); fr_ = ef_ - kt0
        if kt0 > ncell - 1: kt0 = ncell - 1; fr_ = 0.0
        if kt0 < 4: kt0 = 4; fr_ = 0.0
        kt1 = kt0 + 1; wt0 = 1.0 - fr_; wt1 = fr_
        vp = h00 * vpf[i0] + h10 * vpm[i0] + h01 * vpf[i0 + 1] + h11 * vpm[i0 + 1]
        if vp < floor:
            vp = floor
        a0 = a0s[n]; Q = qs[n]
        # d34 (V2_QL, V2_QT): the fold lengthens and thins with the pitch (Titze & Story 2002 rules, CT 0 -> 1: L ~ f^0.27,
        # T ~ f^-0.22, archive/phys_glottis.ts_rules); 0 = fixed geometry (as before)
        LG = LG0 * Q ** fp[21]; d1_ = fp[12] * Q ** -fp[22]; d2_ = fp[13] * Q ** -fp[22]
        if tst is not None:
            # d36 (V2_FOLD=ts): the fold's mechanics from muscle activations (Titze & Story 2002 rules, ts_table): Q indexes
            # the cricothyroid posture by the cover's natural frequency; masses, springs, length and the two masses'
            # thicknesses follow it per sample (log-Q grid, linear interpolation; masses / springs geometric)
            u_ = (np.log(max(Q, 1e-3)) - tlq0) / tdlq
            if u_ < 0.0: u_ = 0.0
            if u_ > tst.shape[0] - 1.001: u_ = tst.shape[0] - 1.001
            j_ = int(u_); w_ = u_ - j_
            tsm1 = np.exp((1 - w_) * tst[j_, 0] + w_ * tst[j_ + 1, 0]); tsm2 = np.exp((1 - w_) * tst[j_, 1] + w_ * tst[j_ + 1, 1])
            tsM = np.exp((1 - w_) * tst[j_, 2] + w_ * tst[j_ + 1, 2]); tsk1 = np.exp((1 - w_) * tst[j_, 3] + w_ * tst[j_ + 1, 3])
            tsk2 = np.exp((1 - w_) * tst[j_, 4] + w_ * tst[j_ + 1, 4]); tsK = np.exp((1 - w_) * tst[j_, 5] + w_ * tst[j_ + 1, 5])
            tskc = np.exp((1 - w_) * tst[j_, 6] + w_ * tst[j_ + 1, 6])
            LG = LG0 * ((1 - w_) * tst[j_, 7] + w_ * tst[j_ + 1, 7])
            d1_ = (1 - w_) * tst[j_, 8] + w_ * tst[j_ + 1, 8]; d2_ = (1 - w_) * tst[j_, 9] + w_ * tst[j_ + 1, 9]
        # ---- folds geometry (R40 triangular glottis: rest half-gap 0 at the front, g0 at the back) ----
        if fp[25] > 0.0 and a0 <= 0.0:
            # d35 (V2_ZIP, cm): the folds' free edges are not straight: closure runs along the length (a zipper) while the
            # mid-fold displacement crosses a range ZIP, instead of the whole edge at once. Same open area once the edge
            # is apart (x >= ZIP / 2); the curved triangle's area and partial contact in between (tri_area / contact).
            zo_ = a0 / (2.0 * LG) - 0.5 * fp[25]
            A1 = tri_area(x1 + zo_, LG * fp[25], LG); A2 = tri_area(x2 + zo_, LG * fp[25], LG)
        else:
            A1 = tri_area(x1, a0, LG); A2 = tri_area(x2, a0, LG)
        if fp[28] > 0.0:
            # d36 (V2_GLOTTIS=geo): the geometric vocal fold model of VocalTractLab (Birkholz, Drechsel & Stone 2019,
            # after Titze 1984): the folds' lower / upper edges move by a prescribed shape at the commanded F0; the flow,
            # the tract and the subglottis stay physical (the areas drive the network: level-1 source-tract interaction
            # kept), but F0 is not a mechanical eigenmode, so the tract cannot pull it (d36 parts 3-6).
            #   L = L0 sqrt(f0 / f_nat) (clamped 0.6-1.6 L0), T = T0 L0 / L; x_max = c x_rel sqrt(Ptrans L0 / L),
            #   1 mm at 800 Pa; phases a1 = 2 pi int f0, a2 = a1 - phi; skew s (piecewise linear warp, knots at
            #   0.5 / 1.5 / 2.5 / 3.5 pi); double pulsing d on every second cycle; edges x_i(y) = x_rest_i (1 - y / L) +
            #   x_max sin(pi y / L) sin(b_i); area 2 int max(x, 0) dy (+ chink 2 x_rest1 0.4 cm).
            # x_rest_i = the published prephonatory gap + our abduction (a0 / L: consonants, breath). F0 gets Klatt &
            # Klatt 1990 flutter (FL) and a per-cycle jitter (sd fp[41]).
            f0g = Q * fp[29]
            if fp[40] > 0.0:
                tg_ = n / FS
                f0g += (fp[40] / 50.0) * (f0g / 100.0) * (np.sin(2 * np.pi * 12.7 * tg_) + np.sin(2 * np.pi * 7.1 * tg_) + np.sin(2 * np.pi * 4.7 * tg_))
            f0g *= gjit
            gph += 2 * np.pi * f0g / FS
            if gph >= 4 * np.pi:
                gph -= 4 * np.pi
            if gph - gcyc >= 2 * np.pi or gph < gcyc:            # a new cycle: draw its period's jitter
                gcyc = gph - (gph % (2 * np.pi))
                gjit = 1.0 + fp[41] * np.random.randn()
                if fp[60] > 0.0:                    # d110: shimmer, the swing's own per-cycle spread (sd, ratio)
                    gshm = max(0.5, 1.0 + fp[60] * np.random.randn())
            rat = f0g / fp[31]
            if rat < 0.36: rat = 0.36
            if rat > 2.56: rat = 2.56
            Lg_ = fp[30] * np.sqrt(rat); Tg_ = fp[32] * fp[30] / Lg_
            LG = Lg_; d1_ = 0.5 * Tg_; d2_ = 0.5 * Tg_
            ptr = p[E[kglot, 1]] - p[E[kglot, 2]]
            gpt += (ptr - gpt) * (2 * np.pi * 30.0 / FS)          # the amplitude follows the slow transglottal pressure
            ab_ = max(a0, 0.0) / Lg_
            # phonation threshold (Titze 1988: rises with the prephonatory gap): Pth = PTH0 + PTHX x half-gap; the
            # amplitude grows as sqrt(P - Pth) and is 1 mm at 800 Pa when adducted. An abducted glottis (voiceless
            # consonants, a breath) stops swinging. Values hand-picked (PTH0 2 cmH2O, 1.6 cmH2O per 0.1 mm).
            pth = 980.0 * (fp[43] + fp[44] * ab_ * 10.0)
            # onset needs more than keeping it going (hysteresis; Titze 1992's onset threshold pressure
            # 0.14 + 0.06 (f0 / f_nat)^2 kPa, published, plus the same gap term): no vowel before a phrase's first consonant
            pon = 10.0 * 980.0 * (0.14 + 0.06 * (f0g / fp[31]) ** 2) + 980.0 * fp[44] * ab_ * 10.0
            if fp[45] > 0.0:
                if gon == 0.0 and gpt > pon: gon = 1.0
                if gon == 1.0 and gpt < pth: gon = 0.0
            else:
                gon = 1.0
            xm = gon * 0.1 * fp[39] * np.sqrt(max(gpt - pth, 0.0) / max(8000.0 - 980.0 * fp[43], 1.0) * fp[30] / Lg_)
            if fp[47] > 0.0:
                # d37 (V2_GEO_ONSET = tau s): an oscillation past its threshold grows over cycles (a Hopf onset), it does not
                # start at full swing; it dies fast. The swing's envelope rises with tau, falls with 5 ms. Real sung notes'
                # first 100 ms sit 8 dB under their middle (NUS men -8.4; ours -0.5: d36_dyn.py)
                if xm > gam:
                    # d110 (fp[61] = V2_GEO_ONSET_MID, s; 0 = off): the slow Hopf growth is for a start from rest; folds
                    # still swinging (gam above 30 % of the target swing, e.g. a voiced stop's pressure dip) regain their swing
                    # with this shorter time. Numba kernel only for now.
                    tau_ = fp[61] if (fp[61] > 0.0 and gam > 0.3 * xm) else fp[47]
                    gam += (xm - gam) / (tau_ * FS)
                else: gam += (xm - gam) / (0.005 * FS)
                xm = gam
            if fp[42] > 0.0 and f0g > fp[31]:
                xm *= (fp[31] / f0g) ** fp[42]                     # d36: stiffer folds swing less (hand-picked AK)
            xm *= gshm
            Ag = 0.0; Ag2 = 0.0
            for ie in range(2):
                al = gph - (fp[35] if ie == 1 else 0.0)
                while al < 0.0: al += 4 * np.pi
                while al >= 4 * np.pi: al -= 4 * np.pi
                sk = fp[36]
                if fp[62] != 0.0:                   # d112: the skew grows toward low pitches (fp[62] per octave below fp[63] Hz)
                    sk = min(0.9, max(0.0, sk + fp[62] * np.log2(fp[63] / max(f0g, 1.0))))
                k1 = (0.5 + 0.5 * sk) * np.pi; k2 = (1.5 - 0.5 * sk) * np.pi; k3 = (2.5 + 0.5 * sk) * np.pi; k4 = (3.5 - 0.5 * sk) * np.pi
                if al < k1: be = al / k1 * 0.5 * np.pi
                elif al < k2: be = 0.5 * np.pi + (al - k1) / (k2 - k1) * np.pi
                elif al < 2 * np.pi: be = 1.5 * np.pi + (al - k2) / (2 * np.pi - k2) * 0.5 * np.pi
                elif al < k3: be = 2 * np.pi + (al - 2 * np.pi) / (k3 - 2 * np.pi) * 0.5 * np.pi
                elif al < k4: be = 2.5 * np.pi + (al - k3) / (k4 - k3) * np.pi
                else: be = 3.5 * np.pi + (al - k4) / (4 * np.pi - k4) * 0.5 * np.pi
                if be > 1.5 * np.pi and be < 3.5 * np.pi:
                    sb = (1 - 0.5 * fp[37]) * (np.sin(be) + 1) - 1
                else:
                    sb = np.sin(be)
                xr = (fp[33] if ie == 0 else fp[34]) + ab_
                acc = 0.0
                for iy in range(16):
                    yy = (iy + 0.5) / 16.0
                    xv = xr * (1 - yy) + xm * np.sin(np.pi * yy) * sb
                    if xv > 0: acc += xv
                ar = 2 * acc * Lg_ / 16.0
                if ie == 0: Ag = ar
                else: Ag2 = ar
            ch_ = 2 * fp[33] * 0.4 * fp[38]
            A1 = Ag + ch_; A2 = Ag2 + ch_
            if A1 <= 0.0: A1 = -1e-9
            if A2 <= 0.0: A2 = -1e-9
        Amin = min(A1, A2)
        # d34 (V2_PGAP): a posterior (cartilaginous) gap beside the vibrating membranous folds (LeTalker; Soedersten &
        # Lindestad 1990): it carries air in parallel; the membranous folds keep colliding. Total open areas for the flow.
        pg = pgs[n] if pgs is not None else 0.0
        if pg > 0.0:
            A1 = max(A1, 0.0) + pg; A2 = max(A2, 0.0) + pg; Amin = min(A1, A2)
            A1m = A1 - pg; A2m = A2 - pg
        else:
            A1m = A1; A2m = A2
        # ---- jet noise source: narrowest tract cell beyond the larynx ----
        kmin = jfrom; amin = A[jfrom]
        for c in range(jfrom + 1, ncell):
            if A[c] < amin:
                amin = A[c]; kmin = c
        if jtol > 0.0:
            # d29 (V2_JTOL): of near-equal constrictions (within 1 + jtol of the narrowest) the jet is the one nearest the
            # lips: a rounded s (protruded lips, longer tract) resampled its channel 0.071 -> 0.08 cm^2 and a palatal
            # cell at 0.074 took the jet 6 cm back, out of the teeth's reach (the s fell 35 dB; runs/d28)
            for c in range(ncell - 1, kmin, -1):
                if A[c] <= amin * (1.0 + jtol):
                    kmin = c; amin = A[c]
                    break
        if fp[46] > 0.0 and rel_idx[n] >= 0:
            # d37 (V2_RELJET): for REL_D after a stop's release the jet is the release's own gap, not the tract's narrowest
            # cell: before a close vowel the vowel's constriction behind it is narrower (tea: the palate 0.056 cm^2 vs the
            # opening ridge), and the noise was made there, far from the teeth (t before i -36 dB re the vowel in 2-8 kHz;
            # the library men's sung t +0.6, d37_burst.py). The burst is the gap that opens (Stevens 1993).
            ri_ = rel_idx[n]; kmin = rel_lo[ri_]; amin = A[kmin]
            for c in range(max(rel_lo[ri_] - 1, jfrom), min(rel_hi[ri_] + 2, ncell)):
                if A[c] < amin:
                    amin = A[c]; kmin = c
        # ---- jet noise (stage 1, 2026-11-10: computed once per sample; R38's law unchanged) ----
        # dipole where the jet meets the teeth (leaves 0.4-2 cm behind them, ramped), quadrupole (free jet) otherwise.
        # The free-jet term acts on the first edge downstream of the constriction; when the constriction is the last
        # cells (lips, lip-teeth: f v, closing b p m) that edge is the lip radiation edge. Before stage 1 such a jet
        # had no edge to act on, so f and v had no noise source at all, and its speed was read from a trachea edge.
        sq = 0.0; sd = 0.0; eq = -1; sql = 0.0; sw = 0.0; ew = -1
        ucon = u[kmin] if kmin <= ncell - 2 else u[klip]          # flow leaving the constriction cell
        amp_ = am_last; am_last = amin
        if trace:
            # the constriction: contiguous cells with A < amin + 0.2 (Birkholz); the drop from the cell before it to the
            # cell after it (dyn/cm^2)
            ku = kmin
            while ku > 4 and A[ku - 1] < amin + 0.2:
                ku -= 1
            kd = kmin
            while kd < ncell - 1 and A[kd + 1] < amin + 0.2:
                kd += 1
            pu = p[ku - 1] if ku > 0 else 0.0
            pd = p[kd + 1] if kd < ncell - 1 else 0.0
            tr[n, 0] = amin; tr[n, 2] = abs(ucon) / amin; tr[n, 3] = np.sqrt(2 * abs(pu - pd) / RHO); tr[n, 4] = pu - pd
            tr[n, 5] = ucon; tr[n, 9] = kmin
            tr[n, 1] = min(vj, np.sqrt(2 * max(pls[n], 0.0) / RHO))
        if gate == 0:
            on_ = amin < 0.5 and ucon > 0
        else:
            on_ = amin < 0.5 or ej > 0.0
        if on_:
            v_ = min(vj, np.sqrt(2 * max(pls[n], 0.0) / RHO))     # no jet faster than the lungs' Bernoulli speed (map 03)
            if gate == 0:
                g_ = 1.0 if amin < 0.3 else (0.5 - amin) / 0.2
            else:
                g_ = 1.0 if amin < 0.3 else (0.0 if amin > 0.5 else 0.5 + 0.5 * np.cos(np.pi * (amin - 0.3) / 0.2))
                if glo > 0.0 and amin < glo:
                    g_ *= amin / glo
                # onset limit on the amplitude envelope (all of base except the noise sample)
                tgt = np.sqrt(g_ * RHO * v_ * v_ * np.sqrt(amin / 0.07) * (v_ / C))
                if glim == 0:
                    ej = tgt
                elif tgt > ej and fp[56] > 0.0 and rel_idx[n] >= 0 and amin >= amp_:
                    # d57 (V2_RELTAU = s): VTL's 3 ms onset limit is for the implosion; at a stop's release (REL_D after it,
                    # the gap opening) the jet's noise rises at its own time constant. With 3 ms our t / k burst (0-5 ms)
                    # sat 18-20 dB under the sung men's and their noise came 6-10 ms after the release: a bare tick
                    # (crest 4.6-5.3 vs 3.2-3.8; runs/d57)
                    ej += (1.0 - np.exp(-DT / fp[56])) * (tgt - ej)
                elif tgt > ej and (gate == 1 or amin <= amp_):      # gate 2: the limit only while the gap is closing
                    ej += ae * (tgt - ej)
                elif gfall > 0.0 and src != 0:
                    # C3: the fall follows the gesture, not each glottal pulse: falling at once (VTL) let voicing chop
                    # the voiced fricatives' noise to nothing (z 4-8 kHz -61 dB re the vowel, men -20; runs/c3)
                    ej += af_ * (tgt - ej)
                else:
                    ej = tgt
                full = g_ * RHO * v_ * v_ * np.sqrt(amin / 0.07) * (v_ / C)
                g_ = g_ * (ej * ej / full) if full > 0.0 else 0.0
            dexit = (ncell - (kmin + 1)) * l[0]                   # jet exit, cm behind the lip opening
            rel = dexit - tth
            w = 0.0
            if 0.0 < rel < (4.5 if (src != 0 and tth < 1.0) else 2.0):
                # C3: with a measured front (s z sh zh: the plan moves the obstacle into the lip cavity, tth < 1 cm) the
                # window is measured to that source point: sh's constriction ends 3.9 cm behind the lip opening (Dresden
                # man), so 4.5 cm (Birkholz's 2 cm was to the incisor edge). Elsewhere 2 cm as before (with 4.5 for every
                # sound the /n/ closure of "sun" ran away: a dipole in a sealed front cavity). Declared.
                w = min(1.0, rel / 0.4)
            elif fp[20] > 0.0 and -fp[20] < rel <= 0.0:
                # d34 (V2_DIPLO, cm): a jet leaving at or just in front of the upper incisors' line still meets an obstacle
                # (the lower incisors and lower lip sit there): a t / d / n release whose gap is at the teeth ("take":
                # exit 0.03 cm in front) had no dipole at all
                w = 1.0
            if src == 0:
                nz1 = noise[n]; nz2 = noise[n]
            else:
                dj_ = np.sqrt(4.0 * amin / np.pi)
                if fp[58] > 0.0 and rel_idx[n] >= 0:
                    # d92 (V2_RELSLIT = cm): at a stop's release the gap is a slit across the tongue tip / back (or the lips),
                    # fp[58] wide and amin / fp[58] thin; a jet's Strouhal corner is set by its thickness (2h, a slit's
                    # hydraulic diameter), not by the diameter of a round hole of the same area: our d release, as a round
                    # hole, put its corner near 1-1.5 kHz, the women's d release is strongest at 3.5-7 kHz (runs/d91)
                    dj_ = min(dj_, 2.0 * amin / fp[58])
                if fp[64] > 0.0 and tth < 1.0 and rel > 2.0:
                    # wd1 (V2_PALSLIT = cm): behind the ridge the sibilant channel (sh zh) is a wide shallow slit, not the narrow
                    # groove of s, whose hole is near round; its corner is set by its thickness (hydraulic diameter 2 A / width),
                    # faded in over 2.0-2.3 cm from the jet's exit to its obstacle (s 1.5-2.0, sh 2.3-2.7 in our bodies)
                    dj_ += min(1.0, (rel - 2.0) / 0.3) * (min(dj_, 2.0 * amin / fp[64]) - dj_)
                fc_ = 0.15 * v_ / dj_
                a1_ = np.exp(-2 * np.pi * min(max(fc_, 50.0), 10000.0) * DT)
                nl1 = a1_ * nl1 + (1.0 - a1_) * noise[n]; nl2 = al2 * nl2 + (1.0 - al2) * noise[n]
                nz1 = nl1; nz2 = nl2
                if fp[54] > 0.0:
                    # d51 (V2_LABPOLE2 = Hz): the lip-edge jet's noise falls more steeply well above its 6 kHz corner, as
                    # every jet's (d42's second pole): our f rose at 16-20 kHz (+1.1 dB re its 2-6 kHz; singers -2.9 / -15.3)
                    al5 = np.exp(-2 * np.pi * min(fp[54], 20000.0) * DT)
                    nl5 = al5 * nl5 + (1.0 - al5) * nl2; nz2 = nl5 * np.sqrt(1.0 + (SRC_LAB / fp[54]) ** 2)
                if fp[48] > 0.0:
                    # d42 (V2_OPOLE = k): the oral jet's turbulence spectrum falls more steeply well above the Strouhal
                    # corner (Shadle 1985 obstacle spectra; Stevens 1998 ch. 3: the source falls with frequency once the
                    # eddies are much smaller than the jet): a second pole at k x fc. With the radiation's +6 dB/oct a
                    # single pole left our s / sh flat to 16 kHz (sh 11-16 kHz +12 dB re the NUS singers, runs/d42)
                    ao_ = np.exp(-2 * np.pi * min(fp[48] * max(fc_, 50.0), 20000.0) * DT)
                    nl3 = ao_ * nl3 + (1.0 - ao_) * nl1
                    nz1 = nl3 * np.sqrt(1.0 + 1.0 / (fp[48] * fp[48]))
            base = g_ * RHO * v_ * v_ * np.sqrt(amin / 0.07)
            sq = (1.0 - w) * jaq * (v_ / C) ** 2 * base * nz1
            sd = w * jad * (v_ / C) * base * nz1
            if fp[59] != 1.0 and rel_idx[n] >= 0:
                # d92 (V2_RELG): the release's transient is more than a steady jet's turbulence at the same speed (the
                # pressure behind the gap is released at once: Stevens 1998 ch. 7); a declared calibration on the women's
                # d / t releases (VocalSet, 3.5-7 kHz re the vowel), held-out women and the man checked
                sq *= fp[59]; sd *= fp[59]
            eq = kmin + 1 if kmin + 1 <= ncell - 2 else -2        # -2: the lip radiation edge
            # D24 (V2_WALL): the share of the jet that does not reach the teeth meets the palate's wall downstream of the
            # constriction (Stevens 1998 ch. 8: a velar burst's source is the jet on the hard palate, exciting the front
            # cavity; Shadle 1985: a wall source). A dipole like the teeth's, walld cm past the exit, x wallg.
            if wallg > 0.0 and rel > 0.0:
                sw = (1.0 - w) * wallg * jad * (v_ / C) * base * nz1
                ew = kmin + 1 + int(walld / l[0])
                if ew > ncell - 2:
                    ew = -1; sw = 0.0
            # step 3 (fast mode): a jet leaving at the lip edge (f v) has its own gain, x JAQ. Its share rl rises smoothly
            # from 0 (the lip opening 1.5 x the narrowest cell or wider) to 1 (the lip opening is the narrowest), and the
            # free-jet source is split between the edge after the constriction and the lip edge by that share (a switch
            # between the two clicked). The lip-edge part is sql.
            jl_ = jlab if jlabs is None else jlabs[n]
            if jl_ != 1.0:
                rl = (1.5 * amin - A[ncell - 1]) / (0.45 * amin)
                rl = 0.0 if rl < 0.0 else (1.0 if rl > 1.0 else rl)
                sql = rl * (1.0 - w) * jaq * jl_ * (v_ / C) ** 2 * base * (nz1 if labfc != 0 else nz2)
                sq *= (1.0 - rl)
        # d49 (V2_JET2): a second jet at the lips. With two constrictions in series (the tongue's s still narrow while the
        # lips close for f: "its fleece") each makes its own turbulence from its own speed (Shadle 1985 / 1991); one jet at
        # the narrowest cell left the lips silent until they became the narrowest, and the hiss fell 25-30 dB for ~25 ms
        # at the s -> f join (singers: continuous, GTSinger men 16 joins; runs/d49). The lip-edge free jet (as sql: its gain,
        # its SRC_LAB noise) from the flow leaving the lips over the lip area, for the share the rl split above did not give it.
        sql2 = 0.0
        nl4 = al2 * nl4 + (1.0 - al2) * noise[n]
        if fp[50] > 0.0 and kmin < ncell - 1:
            al_ = A[ncell - 1]
            if al_ < 0.5:
                vl_ = min(abs(u[klip]) / max(al_, 1e-4), np.sqrt(2 * max(pls[n], 0.0) / RHO))
                gl_ = 1.0 if al_ < 0.3 else 0.5 + 0.5 * np.cos(np.pi * (al_ - 0.3) / 0.2)
                jl2 = jlab if jlabs is None else jlabs[n]
                rl2 = 0.0
                if on_:
                    rl2 = (1.5 * amin - al_) / (0.45 * amin)
                    rl2 = 0.0 if rl2 < 0.0 else (1.0 if rl2 > 1.0 else rl2)
                sql2 = (1.0 - rl2) * gl_ * jaq * jl2 * (vl_ / C) ** 2 * RHO * vl_ * vl_ * np.sqrt(al_ / 0.07) * nl4
        uasp = 0.0
        # ---- edges ----
        for j in range(ne):
            k = E[j, 0]; a = E[j, 1]; b = E[j, 2]
            uo = u[j]
            if k == 1:     # tract interior
                Lj = RHO * (l[a] / (2 * A[a]) + l[b] / (2 * A[b]))
                Rj = 0.0
                for cc in (a, b):
                    aa = np.sqrt(A[cc] / np.pi); bb = aa
                    if slit and aa < 0.6:
                        aa = 0.6; bb = A[cc] / (np.pi * aa)
                    Rj += 0.5 * 2.0 * MU * l[cc] * (aa * aa + bb * bb) / (np.pi * aa ** 3 * bb ** 3)
                rk = 0.0
                if kin:
                    if uo > 0:
                        d = 1 / A[b] ** 2 - 1 / A[a] ** 2
                    else:
                        d = 1 / A[a] ** 2 - 1 / A[b] ** 2
                    if d > 0:
                        rk = 0.5 * RHO * abs(uo) * d
                dp = p[a] - p[b]
                if a == eq:
                    dp += sq
                if a == ew:
                    dp += sw
                if src == 0:
                    if a == kteeth:
                        dp += sd
                else:
                    if a == kt0:
                        dp += sd * wt0
                    elif a == kt1:
                        dp += sd * wt1
                if bll > 0:
                    sl = 0.0
                    for cc in (a, b):
                        aa = np.sqrt(A[cc] / np.pi); bb = aa
                        if slit and aa < 0.6:
                            aa = 0.6; bb = A[cc] / (np.pi * aa)
                        pe = np.pi * (3 * (aa + bb) - np.sqrt((3 * aa + bb) * (aa + 3 * bb)))
                        sl += 0.5 * pe * l[cc] / (A[cc] * A[cc])
                    dp -= blcorr(hs, j, uo, bll * spm * sl, Rj, Lj, fb)
                u[j] = (uo + DT / Lj * dp) / (1 + DT * (Rj + rk) / Lj)
            elif k == 0:
                rk = 0.0
                if kin:
                    rk = 0.5 * RHO * abs(uo) * (kf[j] if uo > 0 else kb[j])
                dp = p[a] - p[b]
                Lj = eL[j]; Rj = eR[j]; kj = kbl[j]
                if branch and a >= 0 and a < ncell and eaux[j, 0] == 0:
                    # revision 7 (b): a branch off a tract cell (piriform fossae): the cell's half of the edge from its
                    # area now (inertance, viscous with the slit rule, boundary layer), the branch's half as built
                    Lj = RHO * (l[a] / (2 * A[a]) + cl[b] / (2 * cA[b]))
                    Rj = eR[j] + 0.5 * (visc_nb(A[a], l[a], slit) - visc_nb(cA[a], cl[a], slit))     # now - as built
                    if kj > 0:
                        s0 = cper[a] * cl[a] / cA[a] ** 2 + cper[b] * cl[b] / cA[b] ** 2
                        kj = kj * (2 * np.sqrt(np.pi * A[a]) * l[a] / A[a] ** 2 + cper[b] * cl[b] / cA[b] ** 2) / s0
                if pcx is not None and pcx[j] > 0.0:
                    # d72 (V2_PIRIC): the fossa's tract end between cells k0, k0 + 1 at its height now
                    fi = pcx[j] / l[0]
                    if fi < pclo: fi = pclo
                    if fi > pchi: fi = pchi
                    k0 = int(fi)
                    if k0 > ncell - 2: k0 = ncell - 2
                    fr = fi - k0
                    pk0[j] = k0; pfr[j] = fr
                    Ae = (1.0 - fr) * A[k0] + fr * A[k0 + 1]
                    dp = (1.0 - fr) * p[k0] + fr * p[k0 + 1] - p[b]
                    Lj = RHO * (l[k0] / (2 * Ae) + cl[b] / (2 * cA[b]))
                    Rj = eR[j] + 0.5 * (visc_nb(Ae, l[k0], slit) - visc_nb(cA[a], cl[a], slit))
                    kj = kbl[j]
                    if kj > 0:
                        s0 = cper[a] * cl[a] / cA[a] ** 2 + cper[b] * cl[b] / cA[b] ** 2
                        kj = kj * (2 * np.sqrt(np.pi * Ae) * l[k0] / Ae ** 2 + cper[b] * cl[b] / cA[b] ** 2) / s0
                if bll > 0 and kj > 0:
                    dp -= blcorr(hs, j, uo, kj, Rj, Lj, fb)
                u[j] = (uo + DT / Lj * dp) / (1 + DT * (Rj + rk) / Lj)
            elif k == 2:   # velum port (branch: no kinetic term)
                lp = eaux[j, 0]
                Lj = RHO * (lp / vp + l[a] / (2 * A[a]) + l[b] / (2 * A[b]))
                aa = np.sqrt(vp / np.pi); bb = aa
                if slit and aa < 0.6:
                    aa = 0.6; bb = vp / (np.pi * aa)
                Rj = 2.0 * MU * lp * (aa * aa + bb * bb) / (np.pi * aa ** 3 * bb ** 3)
                u[j] = (uo + DT / Lj * (p[a] - p[b])) / (1 + DT * Rj / Lj)
            elif k == 3:   # radiation (piston R-L parallel) with full kinetic loss on leaving
                Ar = A[a]
                RR = rrk * 128 * RHO * C / (9 * np.pi ** 2 * Ar); LR = 8 * RHO / (3 * np.pi * np.sqrt(np.pi * Ar))
                Lj = RHO * l[a] / (2 * Ar)
                rk = 0.5 * RHO * abs(uo) / (Ar * Ar) if (kin and radkin) else 0.0     # D13: radkin 0 = no second charge
                g = DT * RR / LR                  # inductor branch solved implicitly with the flow (stiff when the lips shut)
                Re_ = RR / (1 + g)
                ps = (sq if (eq == -2 and j == klip) else 0.0) + (sql + sql2 if j == klip else 0.0)
                if src != 0 and j == klip:
                    if kt0 == ncell - 1:
                        ps += sd * wt0
                    elif kt1 == ncell - 1:
                        ps += sd * wt1
                u[j] = (uo + DT / Lj * (p[a] + ps + Re_ * urad[j])) / (1 + DT * (Re_ + rk) / Lj)
                urad[j] = (urad[j] + g * u[j]) / (1 + g)
            elif k == 4:   # glottis
                if Amin <= 1e-6:
                    u[j] = 0.0
                else:
                    A1c = max(A1, 1e-4); A2c = max(A2, 1e-4)
                    Lj = RHO * (d1_ / A1c + d2_ / A2c + l[a] / (2 * A[a]) + l[b] / (2 * A[b]))
                    Rj = 12 * MU * LG * LG * (d1_ / A1c ** 3 + d2_ / A2c ** 3)
                    rk = 0.5 * RHO * abs(uo) * 1.37 / (Amin * Amin)
                    # aspiration: a noise FLOW beside the glottal flow, (Re^2 - Re_c^2) x band-limited noise (Story's LeTalker
                    # source, as the old engine applied it; map 11). R36-R43 added the same number as a pressure
                    # (dyn/cm^2) in the edge: wrong unit, ~no effect (stage 1 diagnosis: hh unchanged with it off).
                    Re = RHO * (ugl if asplp else abs(uo)) / (MU * LG)      # revision 7 (a): smoothed flow
                    uasp = max(Re * Re - 1200.0 * 1200.0, 0.0)
                    if gate != 0 and glim != 0:     # C2: the breath noise's onset limit (VTL applies it to every source)
                        sa = np.sqrt(uasp)
                        if sa > ea:
                            ea += ae * (sa - ea)
                        else:
                            ea = sa
                        uasp = ea * ea
                    uasp *= anoise[n]
                    sg = 0.0
                    if gjet > 0.0:
                        # D25 (V2_GJET): the glottal jet as a turbulence source by the same law as every supraglottal jet
                        # (Stevens 1998 ch. 2.3, 8: p_s ~ rho v^3 / c x sqrt(A), at the jet's first obstacle, the epilarynx
                        # walls), with the fricatives' gain x gjet, and no Reynolds threshold; replaces the LeTalker flow source
                        uasp = 0.0
                        vg = min((ugl if asplp else abs(uo)) / Amin, np.sqrt(2 * abs(pls[n]) / RHO))   # d37: |P|: an inhale's jet sounds too
                        if src != 0:     # the same source spectrum as the oral jet: white below fc = 0.15 v / d (C3)
                            fcg = 0.15 * vg / np.sqrt(4.0 * Amin / np.pi)
                            ag_ = np.exp(-2 * np.pi * min(max(fcg, 50.0), 10000.0) * DT)
                            ngl = ag_ * ngl + (1.0 - ag_) * noise[(n + N // 2) % N]
                        else:
                            ngl = noise[(n + N // 2) % N]
                        if fp[26] > 0.0:
                            # d35 (V2_GWALL = k): the glottal jet's sound is a WALL source (the jet along the epilarynx /
                            # ventricular walls), not an obstacle like the teeth: its spectrum falls more steeply above the
                            # corner (Stevens 1998 ch. 3: wall sources ~ -6 dB/oct more than obstacle sources). A second pole
                            # at k x fc. Our h in "home" / "he" put 30-36 % of its energy above 4 kHz (centroid ~3150 Hz;
                            # the men's h 1600-2100)
                            aw_ = np.exp(-2 * np.pi * min(max(fp[26] * fcg if src != 0 else 2000.0, 50.0), 10000.0) * DT)
                            ngw = aw_ * ngw + (1.0 - aw_) * ngl
                            ngl_s = ngw * np.sqrt(1.0 + 1.0 / (fp[26] * fp[26]))     # keep the band-low level
                            if fp[53] > 0.0:
                                # d51 (V2_GPOLE3 = k): a third pole at k x fc. Our h was +4..+6 dB over the singers above 4
                                # kHz (sung a-h-a, d42_fricfit) and our vowels' 16-20 kHz +12..+16 dB, both the glottal noise
                                # (runs/d50): its spectrum falls too slowly; fitted on the h's band shape
                                a3_ = np.exp(-2 * np.pi * min(max(fp[53] * fcg if src != 0 else 4000.0, 50.0), 15000.0) * DT)
                                ng3 = a3_ * ng3 + (1.0 - a3_) * ngw
                                ngl_s = ng3 * np.sqrt(1.0 + 1.0 / (fp[26] * fp[26])) * np.sqrt(1.0 + 1.0 / (fp[53] * fp[53]))
                        else:
                            ngl_s = ngl
                        # d35 (V2_PGAPQ): a leak that is a thin slit (Re = v h / nu ~ 450 for 0.055 cm^2 along the folds) is
                        # laminar and radiates no broadband sound: only the vibrating (membranous) opening's jet is a source
                        aq_ = max(min(A1m, A2m), 0.0) if fp[24] > 0.0 else Amin
                        amp_g = gjet * jad * (vg / C) * RHO * vg * vg * np.sqrt(aq_ / 0.07)
                        if fp[52] > 0.0:
                            # d51 (V2_GJGATE = Re_c): a jet is turbulent only above a critical Reynolds number (LeTalker / Story:
                            # Re = rho U / (mu L_g), 1200). Without it the closing glottis' thin, fast jet made a bright burst at
                            # every closure (its corner fc ~ v / d ran to the 10 kHz cap): the vowels' 16-20 kHz layer (runs/d50)
                            Reg = RHO * (ugl if asplp else abs(uo)) / (MU * LG)
                            # d56 (V2_GJSUB = share): a jet at Re 300-1200 is transitional, not laminar (free jets go unstable at
                            # far lower Re): below Re_c the noise keeps a share of its law instead of none. Fully gated, the bare
                            # release bursts of t / k stood out as clicks (12 vs 2) and the floor still sat 2 dB over the singer's
                            amp_g = amp_g * max(fp[55], 1.0 - (fp[52] / max(Reg, 1e-6)) ** 2)
                        if fp[51] > 0.0:
                            # d51 (V2_GJENV = Hz): turbulence cannot follow the jet's speed faster than its eddies turn over;
                            # the noise's amplitude, switched per sample with v^3 sqrt(A) inside every cycle, spread the glottal
                            # noise to 20 kHz (vowels' 16-20 kHz +12..+16 dB over the singers; runs/d50 s1)
                            ege = ege + (1.0 - np.exp(-2 * np.pi * fp[51] * DT)) * (amp_g - ege); amp_g = ege
                        sg = amp_g * ngl_s
                        if fp[17] > 0.0:
                            # d34 (V2_GJRE, V2_GJT): D25's gain was set on vowels, whose glottal jets are sub-critical (the
                            # jet's own Re = speed x slit width / nu stays under ~900 at our flows); a jet above the critical
                            # Reynolds number (Story's LeTalker 1200) is fully turbulent and radiates far more broadband
                            # sound: h and the breath after p t k (open glottis, Re ~2000-3000) were 20-50 dB under the
                            # men's. The turbulent excess: x (1 + GJT (1 - (Re_c / Re)^2)) above Re_c, none below.
                            rc_ = fp[17] / max(RHO * vg * aq_ / (MU * LG), 1e-9)
                            if fp[23] > 0.0:
                                # d35 (V2_GJTF 1): LeTalker's growth (Story; the excess ~ Re^2 - Re_c^2, here / Re_c^2): it
                                # starts gently above the threshold (a vowel's peak, Re ~1500: 0.56) and is large for an
                                # open glottis (h, Re ~2500: 3.3); the old 1 - (Re_c/Re)^2 jumped to 0.36 / 0.77
                                sg *= 1.0 + fp[18] * max(0.0, 1.0 / (rc_ * rc_) - 1.0)
                            else:
                                sg *= 1.0 + fp[18] * max(0.0, 1.0 - rc_ * rc_)
                    u[j] = (uo + DT / Lj * (p[a] - p[b] + sg)) / (1 + DT * (Rj + rk) / Lj)
            else:          # lungs
                u[j] = (uo + DT / eL[j] * (pls[n] - p[b])) / (1 + DT * eR[j] / eL[j])
        for j in range(ne):
            for q in range(5):
                hs[j, q] += ah[q] * (u[j] - hs[j, q])
        # jet speed at the narrowest cell, low-passed at 500 Hz (Birkholz 2014)
        ucon = u[kmin] if kmin <= ncell - 2 else u[klip]
        vj = aj * vj + (1 - aj) * (abs(ucon) if gate == 0 else max(ucon, 0.0)) / amin
        ugl = aj * ugl + (1 - aj) * abs(u[kglot])
        # ---- continuity ----
        net = np.zeros(nc)
        for j in range(ne):
            a = E[j, 1]; b = E[j, 2]
            if pcx is not None and pcx[j] > 0.0:              # d72: the joint's flow from its two cells in its shares
                net[pk0[j]] -= (1.0 - pfr[j]) * u[j]; net[pk0[j] + 1] -= pfr[j] * u[j]
            elif a >= 0:
                net[a] -= u[j]
            if b >= 0:
                net[b] += u[j]
        net[E[kglot, 1]] -= uasp; net[E[kglot, 2]] += uasp
        for c in range(nc):
            uth = 0.0
            if bll > 0 and cwall[c] == 1:      # R37 heat conduction at the walls (Flanagan shunt, at 781 Hz like Stage A)
                pe = cper[c] if c >= ncell else 2 * np.sqrt(np.pi * A[c])
                uth = bll * pe * l[c] * (1.4 - 1.0) / (RHO * C * C) * np.sqrt(np.pi * 781.0 * 0.22) * p[c]
            mu[c] += DT * RHO * (net[c] - uw[c] - uth)
            p[c] = C * C * mu[c] / V[c]
        # ---- walls (per unit area; surface = perimeter x length; tract perimeter of a circle of the current area) ----
        for c in range(nc):
            if cwall[c] == 1:
                per = cper[c] if c >= ncell else 2 * np.sqrt(np.pi * A[c])
                S = per * l[c]
                wv[c] = (wv[c] + DT / Mw[c] * (p[c] - Kw[c] * wy[c])) / (1 + DT * Bw[c] / Mw[c])
                wy[c] += DT * wv[c]
                uw[c] = S * wv[c]
        # ---- folds (IF72) ----
        ug = u[kglot]; Ps = p[E[kglot, 1]]; Pt = p[E[kglot, 2]]
        if trace:
            tr[n, 6] = Ps; tr[n, 7] = Pt; tr[n, 8] = ug
        if fp[19] > 0.0:     # DIAG: the folds feel only the slow pressures (no acoustic feedback on their forces)
            psl = adg * psl + (1 - adg) * Ps; ptl = adg * ptl + (1 - adg) * Pt
            if fp[19] == 1.0 or fp[19] == 3.0: Ps = psl
            if fp[19] == 2.0 or fp[19] == 3.0: Pt = ptl
            if fp[19] == 4.0 and A1m <= 0: Pt = ptl          # d36 diag: slow Pt only while the lower mass is shut
            if fp[19] == 5.0 and A1m > 0: Pt = ptl           # d36 diag: slow Pt only while the glottis is open
        if A1m > 0 and A2m > 0:
            # IF72 pressure drops along the glottis, scaled so that together they equal the actual transglottal drop
            # (quasi-steady split; keeps the mass pressures between Ps and Pt when the area is tiny)
            dA = 1.37 * 0.5 * RHO * (ug / A1) ** 2 + 0.5 * 12 * MU * LG * LG * d1_ * abs(ug) / A1 ** 3
            dB = 0.5 * 12 * MU * LG * LG * abs(ug) * (d1_ / A1 ** 3 + d2_ / A2 ** 3) + 0.5 * RHO * ug * ug * (1 / A2 ** 2 - 1 / A1 ** 2)
            dC = 0.5 * 12 * MU * LG * LG * d2_ * abs(ug) / A2 ** 3
            tot = dA + dB + dC
            if fp[27] > 0.0:
                # d36 (V2_GPQS): IF72's own mass pressures (Ishizaka & Flanagan 1972, eqs. 6-8): from Ps and the glottal
                # flow only; the supraglottal pressure acts through the flow (the glottis' air inertance in the network),
                # not instantaneously. Bounded below by -Ps under the lower Pt (a vanishing area with inertial flow)
                lo_ = min(Pt, 0.0) - abs(Ps)
                P1 = max(Ps - dA, lo_); P2 = max(P1 - dB, lo_)
            elif tot > 1e-9:
                sc = (Ps - Pt) / tot
                P1 = Ps - dA * sc; P2 = P1 - dB * sc
            else:
                P1 = Ps; P2 = Ps
        elif A1m <= 0:
            P1 = Ps; P2 = Pt
        else:
            P1 = Ps; P2 = Ps
        F1 = P1 * LG * d1_; F2 = P2 * LG * d2_
        if fp[15] > 0.5:     # D12: Titze 2002's pressures from the geometry (the epilarynx = the tract's first cell)
            F1, F2 = titze_forces(Ps, Pt, A1, A2, A[E[kglot, 2]], d1_, LG, d1_ + d2_)
        qm = Q ** -fp[16]; qk = Q ** (2.0 - fp[16])
        m1 = fsz * fp[0] * qm; m2 = fsz * fp[1] * qm; k1 = fsz * fp[3] * qk; k2 = fsz * fp[4] * qk; kc = fsz * fp[6] * qk
        if tst is not None:
            m1 = fsz * tsm1; m2 = fsz * tsm2; k1 = fsz * tsk1; k2 = fsz * tsk2; kc = fsz * tskc
        z1 = fp[8] if A1m <= 0 else fp[7]; z2 = fp[10] if A2m <= 0 else fp[9]
        r1 = 2 * z1 * np.sqrt(m1 * k1); r2 = 2 * z2 * np.sqrt(m2 * k2)
        e1 = x1 - xb; e2 = x2 - xb
        s1 = k1 * e1 * (1 + ETA_K * e1 * e1); s2 = k2 * e2 * (1 + ETA_K * e2 * e2)
        f1 = F1 - r1 * (v1 - vb) - s1 - kc * (x1 - x2)
        f2 = F2 - r2 * (v2 - vb) - s2 - kc * (x2 - x1)
        if fp[25] > 0.0 and a0 <= 0.0:
            f1 += contact(x1 + zo_, LG * fp[25], k1, LG); f2 += contact(x2 + zo_, LG * fp[25], k2, LG)
        else:
            f1 += contact(x1, a0, k1, LG); f2 += contact(x2, a0, k2, LG)
        if body:     # D11: Story & Titze 1995 body mass under the cover (Titze & Story 2002 values)
            mb = fsz * fp[2] * qm; kb_ = fsz * fp[5] * qk
            if tst is not None:
                mb = fsz * tsM; kb_ = fsz * tsK
            rb = 2 * fp[11] * np.sqrt(mb * kb_)
            fbody = s1 + s2 + r1 * (v1 - vb) + r2 * (v2 - vb) - kb_ * xb - rb * vb
            vb += DT * fbody / mb; xb += DT * vb
        v1 += DT * f1 / m1; v2 += DT * f2 / m2
        x1 += DT * v1; x2 += DT * v2
        o_ = u[klip] + u[knos]
        if kleak >= 0:
            o_ += u[kleak]          # d71: the leak's own radiation
        if wrad:
            for c in range(nc):
                if cwall[c] == 1 and wm[c] == 0:
                    o_ += uw[c]
        out[n] = o_; ug_o[n] = ug; a1_o[n] = Amin
        if trace:
            tr[n, 10] = Amin     # d60: the glottal area (the folds' narrowest)
    return out, ug_o, a1_o, tr


LABFC = int(os.environ.get('V2_LABFC', '0'))        # D27: the lip-edge jet's noise shaped by its own Strouhal fc (as every jet)
JTOL = float(os.environ.get('V2_JTOL', '0'))         # d29: jet from the front-most of near-equal constrictions (0 = off)
JFROM = int(os.environ.get('V2_JFROM', '4'))        # D27: first cell searched for a supraglottal jet (4 = as before: the epilarynx counts)
GJET = float(os.environ.get('V2_GJET', '0'))       # D25: glottal jet source (x the fricatives' gain); 0 = LeTalker's, as before


def xr_m(wb):
    """sp3 (2026-12-08): the man's folds never meet (least glottal area 0.015 cm2 in a held vowel, closed 0 % of the
    cycle; d114 stage B: the leak drains his 1-2.8 kHz, where his ring is missing). V2_GEO_XRS_M scales his rest gaps
    (both edges) only, along the voice axis (1 = as before, 0 = the folds rest touching)"""
    return 1.0 + (1.0 - wb) * (float(os.environ.get('V2_GEO_XRS_M', '1')) - 1.0)


def jlab_xm():
    """sp4 (2026-12-08): the man's f is 11 dB weak and dull (2-8 kHz re the vowel -37 vs the real men's -26 dB, centroid
    2.1 vs 5.2 kHz; Row, VocalSet). A labiodental f's noise is the free jet's (quadrupole) term: the obstacle term needs
    the teeth downstream, so the jet gain V2_JET never reached it. V2_JLAB_XM scales his free-jet gain at the lips only,
    along the voice axis (1 = as before); hers is already 6 dB over the real women's"""
    return 1.0 + (1.0 - float(np.clip(VOICE_T, 0.0, 1.0))) * (float(os.environ.get('V2_JLAB_XM', '1')) - 1.0)


def jet_xm():
    """sp4 (2026-12-08): the man's f is 11 dB weak and dull (2-8 kHz re the vowel -37 vs the real men's -26 dB, centroid
    2.3 vs 5.2 kHz; Row, VocalSet) and his d's release 9 dB duller than theirs. V2_JET_XM scales his supraglottal jets
    (the fricatives' and releases' noise) only, along the voice axis (1 = as before); the glottal jet, which the kernel
    also multiplies by this gain, is divided back so his breath (V2_GJET_XM) stays as chosen"""
    return 1.0 + (1.0 - float(np.clip(VOICE_T, 0.0, 1.0))) * (float(os.environ.get('V2_JET_XM', '1')) - 1.0)


def gjet_xm():
    """sp2 (2026-12-08): the man's vowels are 5 dB cleaner than the real men's (WORLD aperiodicity, Row, 11 singers;
    real men are breathier than real women, ours the other way round). V2_GJET_XM scales his glottal jet (breath) noise
    only, along the voice axis (1 = as before)"""
    return 1.0 + (1.0 - float(np.clip(VOICE_T, 0.0, 1.0))) * (float(os.environ.get('V2_GJET_XM', '1')) - 1.0)
WALLG = float(os.environ.get('V2_WALL', '0'))      # D24: palate-wall source gain re the teeth dipole (0 = off, as before)
WALLD = float(os.environ.get('V2_WALLD', '1.0'))   # D24: its distance past the constriction's exit, cm
REL = os.environ.get('V2_REL', '0') == '1'
RELSPAN = float(os.environ.get('V2_RELSPAN', '0'))   # d57: the release's span, cells under this area (cm^2; 0 = shut cells only)
REL_D = 0.040          # s: after this the plan's own opening rules (continuity: the cap is the plan's area at t_rel + REL_D)
# D24: initial rates of the constriction's area after a stop's release (cm²/s). Labial 35-50 and alveolar 20-30 measured
# (Poort 1995, MIT thesis, articulator data, first 10 ms); velar not measured there: Stevens & Bickley's synthesis range
# for g (10-50) and the slower tongue body (Hanson & Stevens 2000): 15, flagged
REL_RATE = dict(p=42.0, b=42.0, t=25.0, d=25.0, k=float(os.environ.get('V2_REL_K', '15')), g=float(os.environ.get('V2_REL_K', '15')))


# d37 (V2_LABDENT=1): the lip-edge jet's extra gain (JLAB, fitted to the men's f) belongs to the labiodentals: f / v put the
# lower lip under the upper teeth, so the jet leaving the lips strikes them. A bilabial release (p b m) is a free jet; with
# JLAB everywhere, the 20-60 ms after our p's release sat +5 dB re the vowel in 2-8 kHz (the library men -10; t / k under
# theirs; d37_burst.py). The plan's f / v spans (+-20 ms) carry JLAB, elsewhere 1. LAB_SPANS is set by the caller.
LABDENT = os.environ.get('V2_LABDENT', '0') == '1'
LAB_SPANS = []
# d66 (V2_LATERAL=1): the l as a lateral. The tip seals at the ridge; the air runs through two channels beside the tongue
# from where they split behind the contact to past its front; the space over the tongue between that split and the seal is
# a dead-end side cavity (Fant 1960; Stevens 1998 ch. 9; Zhang & Espy-Wilson 2004: lateral channels + a 3.1 cm
# supralingual branch, a zero near 2.8 kHz; Narayanan, Alwan & Haker 1997, MRI: channels 0.1-0.5 cm^2 a side, running
# back 4-5.7 cm from the lips). In the l's spans (voice.py sets LAT_SPANS) the tract's cells from the split to the
# contact's front carry the channels' combined area LAT_A; the cells' own areas (the space over the tongue) move to the
# pocket, which the build hangs off the split cell. LAT_LP: the pocket's length (cm). A 0.5 / LP 4.0 fitted within those
# ranges to the tenor's sung onset l (n 286; bands 1-5 kHz 6.4 -> 4.5 dB from the reals, F 389 / 1336 / 2584 vs 411 / 1335 / 2664;
# d66_lfit.py).
LATERAL = os.environ.get('V2_LATERAL', '0') == '1'
LAT_A = float(os.environ.get('V2_LAT_A', '0.5')); LAT_LP = float(os.environ.get('V2_LAT_LP', '4.0')); LAT_RAMP = 0.02
LAT_SPANS = []
# d71 (V2_LEAK=1): the leak path in s / z (see build). LEAK_A: its area (cm^2) at full; LEAK_L: its length (cm); LEAK_AT: where
# it leaves the tract, cm behind the lip opening (behind the incisors); LEAK_SPANS: (start, end) of s / z (voice.py)
LEAK = os.environ.get('V2_LEAK', '0') == '1'
LEAK_A = float(os.environ.get('V2_LEAK_A', '0.6')); LEAK_L = float(os.environ.get('V2_LEAK_L', '0.7'))   # fitted, d71_leakfit
LEAK_AT = float(os.environ.get('V2_LEAK_AT', '1.0')); LEAK_N = 3
LEAK_SPANS = []


def lateral_frames(areas, lens, cps, spans):
    """-> (tract areas with the channels, pocket areas (nf, K), split cell, K) or None"""
    nf, ncell = areas.shape; tf = np.arange(nf) / cps
    w = np.zeros(nf)
    for a_, b_ in spans:
        w = np.maximum(w, np.clip(np.minimum((tf - a_ + LAT_RAMP) / LAT_RAMP, (b_ + LAT_RAMP - tf) / LAT_RAMP), 0.0, 1.0))
    if not np.any(w > 0): return None
    # the contact: the narrowest cell in the front 30 % at each span's middle; its back / front edges (area < 0.5 cm^2)
    sp = []
    for a_, b_ in spans:
        i = min(nf - 1, int(round(0.5 * (a_ + b_) * cps))); ar = areas[i]; lo0 = int(0.7 * ncell)
        c = lo0 + int(np.argmin(ar[lo0:])); cb = c; cfr = c
        while cb > lo0 and ar[cb - 1] < 0.5: cb -= 1
        while cfr < ncell - 1 and ar[cfr + 1] < 0.5: cfr += 1
        sp.append((cb, cfr))
    dx = float(np.median(lens)) / ncell; K = max(2, int(round(LAT_LP / dx)))
    cb = int(np.median([q[0] for q in sp])); cfr = int(np.median([q[1] for q in sp])); split = cb - K
    out = areas.copy(); pk = np.full((nf, K), FLOOR)
    for f in np.nonzero(w > 0)[0]:
        seg = areas[f, split + 1:cb + 1]
        pk[f] = np.maximum(FLOOR, w[f] * seg + (1 - w[f]) * FLOOR)
        out[f, split + 1:cfr + 1] = (1 - w[f]) * areas[f, split + 1:cfr + 1] + w[f] * LAT_A
    return out, pk, split, K


def _jlabs(N):
    if not LABDENT: return None
    j = np.ones(N)
    for a, b in LAB_SPANS:
        j[max(0, int((a - 0.02) * FS)):min(N, int((b + 0.02) * FS))] = JLAB
    return j


def release_arrays(releases, Af, Am, spf, N, ncell):
    """releases: [(t_hold_end, phone)] -> per-sample release index and per-release cell range / rate / start / cap"""
    idx = -np.ones(N, np.int64)
    if not releases or Af is None:
        return idx, np.zeros(1, np.int64), np.zeros(1, np.int64), np.zeros(1), np.zeros(1, np.int64), np.zeros((1, ncell))
    def at(n):
        fr = n / spf; i0 = min(int(fr), Af.shape[0] - 2); s_ = min(fr - i0, 1.0)
        h00 = 2 * s_ ** 3 - 3 * s_ ** 2 + 1; h10 = s_ ** 3 - 2 * s_ ** 2 + s_; h01 = -2 * s_ ** 3 + 3 * s_ ** 2; h11 = s_ ** 3 - s_ ** 2
        return np.maximum(h00 * Af[i0] + h10 * Am[i0] + h01 * Af[i0 + 1] + h11 * Am[i0 + 1], FLOOR)
    io = int(0.55 * (ncell - 1)) + 1; lo_, hi_, rr, n0s, caps = [], [], [], [], []
    D = int(REL_D * FS); step = int(FS / 4000)
    if float(os.environ.get('V2_RELFOLLOW', '0')) > 0:
        # d68: a release that follows the measured rate must run until it has reached the plan's opening (a d into w:
        # 25 cm^2/s x 40 ms = 1 cm^2 while the plan was at ~2-3; the window's end jumped there, a x14-27 click)
        D = int(float(os.environ.get('V2_RELFOLLOW_D', '0.30')) * FS)   # long enough for k (15 cm^2/s) to reach an open vowel; min(rate, plan) never holds a closure open
    for t_off, ph in releases:
        if ph not in REL_RATE: continue
        n0 = None
        for n in range(max(0, int((t_off - 0.03) * FS)), min(N - D - 1, int((t_off + 0.06) * FS)), step):
            if at(n)[io:].min() > 2 * FLOOR: n0 = n; break
        if n0 is None: continue
        prev = at(max(0, n0 - step))[io:]; shut = np.where(prev <= 2 * FLOOR)[0]
        if not len(shut): continue
        lo, hi = shut.min(), shut.max()
        if RELSPAN > 0.0:
            # d57 (V2_RELSPAN = cm^2): the contact opens at the measured rate as a whole. The plan's closure is several
            # cells, and only the fully shut ones took the rate: the cells beside them (k: 0.0078 cm^2, t: 0.0245) kept the
            # plan's slow opening, so they became the narrowest gap and set the burst (k's gap 0.008 cm^2 5 ms after its
            # release, the flow 1/6 of Bernoulli's; k burst 20 dB under the sung men's; runs/d57). The span is the
            # contiguous cells under RELSPAN (Birkholz's constriction: within 0.2 cm^2 of the narrowest)
            while lo > 0 and prev[lo - 1] < RELSPAN: lo -= 1
            while hi < len(prev) - 1 and prev[hi + 1] < RELSPAN: hi += 1
        # d68: the follow (fp[57]) only for the phones in V2_RELFOLLOW_SET (default t d: their plan outran the measured rate
        # once the tip moved to the ridge; a p into iy followed at 42 cm^2/s clicked, x8.4): others keep max(plan, rate) via
        # a negative rate code
        fset = os.environ.get('V2_RELFOLLOW_SET', 't,d').split(',')
        sgn = 1.0 if (float(os.environ.get('V2_RELFOLLOW', '0')) > 0 and ph in fset) else -1.0
        k = len(rr); lo_.append(io + lo); hi_.append(io + hi); rr.append(sgn * REL_RATE[ph] / FS)
        n0s.append(max(0, n0 - step)); caps.append(at(n0s[-1] + D))
        idx[n0s[-1]:n0s[-1] + D] = k
    if not rr:
        return idx, np.zeros(1, np.int64), np.zeros(1, np.int64), np.zeros(1), np.zeros(1, np.int64), np.zeros((1, ncell))
    return idx, np.array(lo_, np.int64), np.array(hi_, np.int64), np.array(rr), np.array(n0s, np.int64), np.array(caps)


# d34 (runs/d34): how the fold's mass and stiffness follow the pitch command Q. IF72's Q (Ishizaka & Flanagan 1972) divides
# the masses by Q and multiplies the springs by Q, so at 4x the pitch the folds weigh a quarter: the acoustic load of the
# tract then drives them and they lock under the vowel's F1 (d34: every voice, every vowel; both bodies a fixed ~560-680
# Hz tone above ~380 Hz). Titze & Story 2002's muscle rules (archive/phys_glottis.ts_rules, CT 0 -> 1 at TA 0 / 0.1 /
# 0.2) keep the cover's mass constant (d ln m / d ln f = -0.01: the fold lengthens as it thins) and raise its stiffness as
# f^2 (1.99): pitch is tension. V2_QB = the mass exponent: m ~ Q^-QB, k ~ Q^(2-QB); 1 = IF72 (as before), 0 = Titze-Story.
QB = float(os.environ.get('V2_QB', '1'))
CTV = float(os.environ.get('V2_CTV', '0'))     # d35: cricothyroid boost with a voiceless abduction (0 = off)
PGAP_F = float(os.environ.get('V2_PGAP_F', '0'))   # d35: the woman's posterior chink, cm^2 (0 = off)
PGAPH = os.environ.get('V2_PGAPH', '0') == '1'   # d35: the posterior gap closes in voiced obstruent holds
PGAP = float(os.environ.get('V2_PGAP', '0'))   # d34: the posterior glottal gap's largest area, cm^2 (0 = off)
GJRE = float(os.environ.get('V2_GJRE', '0'))   # d34: the glottal jet's critical Reynolds number (0 = no turbulent excess, as before)
GJT = float(os.environ.get('V2_GJT', '0'))     # d34: the fully turbulent jet's excess gain above it


# d36 (runs/d36, V2_FOLD=ts): the fold's mechanics from muscle activations instead of IF72's single Q. Titze & Story 2002's
# rules (archive/phys_glottis.ts_rules: strain from cricothyroid CT, thyroarytenoid TA, lateral cricoarytenoid LC; length,
# thickness, nodal point, body / cover depths, fibre stresses -> the three masses, springs, coupling) along a CT sweep
# 0 -> 1 with TA falling from TS_TA0 at CT 0 to TS_TA1 at CT 1 (register: chest TA high at low pitch, head TA low at
# high pitch; the line is hand-picked, the rules are published). Q = the cover's natural frequency sqrt((k1+k2)/(m1+m2))
# re the posture at CT 0.2 (the body-cover default's), so the pitch map and the ear keep commanding Q (now = CT).
TS_TA0 = float(os.environ.get('V2_TS_TA0', '0.3')); TS_TA1 = float(os.environ.get('V2_TS_TA1', '0.1'))
TS_LC = float(os.environ.get('V2_TS_LC', '0.5')); TS_CTMAX = float(os.environ.get('V2_TS_CTMAX', '1.0'))
_TS = {}


def ts_table(n=160):
    """-> (table (n, 10): ln m1, ln m2, ln M, ln k1, ln k2, ln K, ln kc, L / L_ref, d1, d2 on a uniform ln Q grid; ln Q0;
    d ln Q; L_ref cm)"""
    key = (TS_TA0, TS_TA1, TS_LC, TS_CTMAX)
    if key in _TS: return _TS[key]
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'archive'))
    import phys_glottis as PG
    act = np.linspace(0.0, TS_CTMAX, 801); ata = TS_TA0 + (TS_TA1 - TS_TA0) * act / max(TS_CTMAX, 1e-9)
    P = PG.ts_rules(act, ata, np.full_like(act, TS_LC))
    m1, m2, M, k1, k2, K, kc, L, T, zn = (P[:, i] for i in (0, 1, 2, 3, 4, 5, 6, 10, 11, 12))
    fc = np.sqrt((k1 + k2) / (m1 + m2)); r = int(np.argmin(np.abs(act - 0.2)))
    lq = np.log(fc / fc[r])
    keep = np.r_[True, np.diff(lq) > 0]               # monotone in Q
    lq, cols = lq[keep], [np.log(m1), np.log(m2), np.log(M), np.log(k1), np.log(k2), np.log(K), np.log(np.maximum(kc, 1.0)), L / L[r], zn, T - zn]
    g = np.linspace(lq[0], lq[-1], n)
    tab = np.stack([np.interp(g, lq, c[keep]) for c in cols], 1)
    _TS[key] = (np.ascontiguousarray(tab), float(g[0]), float(g[1] - g[0]), float(L[r]))
    return _TS[key]


def ts_args():
    if FOLD != 'ts': return (None, 0.0, 1.0)
    tab, lq0, dlq, _ = ts_table(); return (tab, lq0, dlq)


GLOTTIS = os.environ.get('V2_GLOTTIS', 'mass')


def geo_params():
    """d36: the geometric fold's settings (Birkholz et al. 2019, perceptually optimal male / female; published), scaled
    to the voice's fold length: L0 (cm), f_nat (Hz, ~1 / L), T0 (cm), x_rest lower / upper (cm), phase lag (rad), skew,
    double pulsing, chink on, x_rel, flutter FL (Klatt), per-cycle jitter sd. A voice between the two (fold length
    between 1.2 and 1.6 cm) interpolates."""
    L0 = fold_lg() * FOLD_L
    w = float(np.clip((1.6 - L0) / 0.4, 0.0, 1.0))         # 0 = male, 1 = female
    g = lambda m, f: (1 - w) * m + w * f
    e = lambda k, v: float(os.environ.get(k, v))
    # published male (Birkholz 2019: rest gaps 0.3 / 0.6 mm, chink, phase 70 deg, skew 0) matches the library men's sung
    # /a/ (d36: H1-H2 +0.2 / -2.4, H1-A1 -3.9 / -4.5, A1-A3 21.6 / 21.5 dB at G3 / C4; reals ~+3, -4, 24-25). The
    # published female (0.6 / 0.6 mm and its chink) is whisper-noisy in our tract (HNR ~1 dB): fitted to the library
    # women instead — rest gaps 0.3 / 0.5 mm, 0.3 x the chink (HNR 21-28 dB, H1-H2 -2.5..-7.4). Double pulsing off (the
    # sung pitch is misread an octave down), amplitude ~ f0^-0.5 above f_nat (AK, hand-picked: closure and flow stay
    # in range up the scale). Settings fitted / hand-picked as labelled.
    # d79: the female end of the rest gaps, chink, phase lag and skew is the body's own setting (V2_GEO_*_F, fitted to
    # VocalSet's women's voice quality and chosen by ear: "B Is better", 2026-12-05); V2_GEO_* without _F still sets both
    # the new female values enter with the body's place on the voice axis (VOICE_T: 0 man .. 1 woman), so the man (whose
    # default folds, 1.4 cm, already sit halfway on the length scale) keeps exactly his old settings
    wb = float(np.clip(VOICE_T, 0.0, 1.0))
    f = lambda k, v: v + wb * (float(os.environ.get(k + '_F', v)) - v)
    return [L0, e('V2_GEO_FNAT', g(120.0, 200.0) * (g(1.6, 1.2) / L0)), e('V2_GEO_T0', g(0.45, 0.40)),
            e('V2_GEO_XR1', g(0.03, f('V2_GEO_XR1', 0.03))) * xr_m(wb), e('V2_GEO_XR2', g(0.06, f('V2_GEO_XR2', 0.05))) * xr_m(wb),
            np.radians(e('V2_GEO_PHI', g(70.0, f('V2_GEO_PHI', 50.0)))),
            # d107: V2_GEO_SKEW_M = the man's own skew at the man's end of the voice axis (default: as before)
            e('V2_GEO_SKEW', (1 - wb) * float(os.environ.get('V2_GEO_SKEW_M', g(0.0, 0.2))) + wb * g(0.0, f('V2_GEO_SKEW', 0.2))), e('V2_GEO_DP', 0.0), e('V2_GEO_CHINK', g(0.5, f('V2_GEO_CHINK', 0.3))), e('V2_GEO_XREL', 1.0),
            e('V2_GEO_FL', 12.0), e('V2_GEO_JIT', 0.0015), e('V2_GEO_AK', 0.5), e('V2_GEO_PTH0', 1.0), e('V2_GEO_PTHX', 8.0), e('V2_GEO_HYST', 1.0),
            float(os.environ.get('V2_RELJET', '0')), float(os.environ.get('V2_GEO_ONSET', '0')),
            float(os.environ.get('V2_OPOLE', '0')),      # d42: fp[48], the oral jets' second source pole (k x fc; 0 = off)
            float(os.environ.get('V2_TEETHI', '0')),     # d43: fp[49], 1 = the obstacle's position moves between frames
            float(os.environ.get('V2_JET2', '0')),       # d49: fp[50], 1 = a second (lip) jet beside the narrowest
            float(os.environ.get('V2_GJENV', '0')),      # d51: fp[51], the glottal noise's envelope bandwidth (Hz; 0 = off)
            float(os.environ.get('V2_GJGATE', '0')),     # d51: fp[52], the glottal noise's laminar gate, Re_c (0 = off)
            float(os.environ.get('V2_GPOLE3', '0')),     # d51: fp[53], the glottal noise's third pole, x fc (0 = off)
            float(os.environ.get('V2_LABPOLE2', '0')),   # d51: fp[54], the lip jet's second pole (Hz; 0 = off)
            float(os.environ.get('V2_GJSUB', '0')),      # d56: fp[55], the glottal jet's sub-critical turbulence share (0 = off)
            float(os.environ.get('V2_RELTAU', '0')),     # d57: fp[56], the jet noise's onset time at a release (s; 0 = GATE_TAU)
            float(os.environ.get('V2_RELFOLLOW', '0')),  # d68: fp[57], 1 = a release opens at the measured rate, faster or slower than the plan
            float(os.environ.get('V2_RELSLIT', '0')),    # d92: fp[58], a release's gap is a slit this wide (cm): the source corner from its thickness (0 = off)
            float(os.environ.get('V2_RELG', '1')),       # d92: fp[59], the jet source's gain during a release window (a calibration; 1 = as before)
            # d110: fp[60], per-cycle swing spread of the geometric folds (shimmer, sd; 0 = off); V2_GEO_SHIM sets both voices,
            # V2_GEO_SHIM_M / _F each end of the voice axis. Numba kernel only (the C++ core does not read fp[60] yet).
            float(os.environ.get('V2_GEO_SHIM', (1 - float(np.clip(VOICE_T, 0.0, 1.0))) * float(os.environ.get('V2_GEO_SHIM_M', '0')) + float(np.clip(VOICE_T, 0.0, 1.0)) * float(os.environ.get('V2_GEO_SHIM_F', '0')))),
            float(os.environ.get('V2_GEO_ONSET_MID', '0')),   # d110: fp[61], the swing's regrowth time when the folds never stopped (s; 0 = off)
            # d112: fp[62] the skew's growth per octave below fp[63] Hz (V2_GEO_SKEW_OCT sets both voices; _M / _F each end; 0 = off)
            float(os.environ.get('V2_GEO_SKEW_OCT', (1 - float(np.clip(VOICE_T, 0.0, 1.0))) * float(os.environ.get('V2_GEO_SKEW_OCT_M', '0')) + float(np.clip(VOICE_T, 0.0, 1.0)) * float(os.environ.get('V2_GEO_SKEW_OCT_F', '0')))),
            float(os.environ.get('V2_GEO_SKEW_REF', '196')),
            float(os.environ.get('V2_PALSLIT', '0'))]      # wd1: fp[64], the sh / zh channel's width (cm; 0 = a round hole, as before)


def _shut(f):
    """the impulse response is the tract's with the glottis shut: the mass folds held closed (a0 = -1), never the
    geometric glottis (its rest gaps are open)"""
    f = f.copy(); f[28] = 0.0
    return f


def fold_arr():
    f = np.append((FOLD_BC if FOLD in ('bc', 'ts') else FOLD_IF72).copy(), [QB, GJRE, GJT, float(os.environ.get('V2_DIAG', '0')), float(os.environ.get('V2_DIPLO', '0')), float(os.environ.get('V2_QL', '0')), float(os.environ.get('V2_QT', '0')), float(os.environ.get('V2_GJTF', '0')), float(os.environ.get('V2_PGAPQ', '0')), float(os.environ.get('V2_ZIP', '0')), float(os.environ.get('V2_GWALL', '0')), float(os.environ.get('V2_GPQS', '0')),
                  1.0 if GLOTTIS == 'geo' else 0.0, F0_Q1, *geo_params()])
    f[15] = 1.0 if GPRESS == 'titze' else 0.0
    if os.environ.get('V2_Z1O'): f[7] = float(os.environ['V2_Z1O'])          # d36 probe: open-phase damping ratios
    if os.environ.get('V2_Z2O'): f[9] = float(os.environ['V2_Z2O'])
    if FOLD == 'ts' and os.environ.get('V2_TS_BODY', '1') == '0': f[14] = 0.0     # d36: cover only (rigid body)
    return f


def fold_lg():
    if FOLD == 'ts': return ts_table()[3]
    return LG_BC if FOLD == 'bc' else LG


def mono_frames(Y):
    Y = np.asarray(Y, float); return Y, pchip_slopes(Y)


def _seal(areas, cps, a, b):
    """st4-b: the first moment in [a, b] (s) at which the narrowest oral cell (cells 1.., the glottis cell excluded) is at
    or under the network's contact area (score.A_CONTACT 0.01 cm^2), linear between frames; a if the hold never seals"""
    i0, i1 = max(0, int(a * cps)), min(areas.shape[0] - 1, int(np.ceil(b * cps)))
    m = areas[i0:i1 + 1, 1:].min(1); t = np.arange(i0, i1 + 1) / cps
    k = np.nonzero(m <= 0.01)[0]
    if not len(k): return a
    k = k[0]
    if k == 0: return max(a, t[0])
    f = (m[k - 1] - 0.01) / max(m[k - 1] - m[k], 1e-12)
    return min(b, max(a, t[k - 1] + f / cps))


# d42 (V2_RADDIR = k; 0 = off): what a listener hears is not the on-axis point-source pressure d/dt U at every
# frequency. A piston of radius a (the lip opening) radiates power W = U^2 Re Z_rad, Re Z_rad = rho c / A (1 -
# J1(2ka) / ka): +6 dB/oct while ka << 1, flat once ka >> 1 (Morse 1948; Flanagan 1972 ch. 3: the mouth as a piston in
# a sphere). Sung voices are strongly directional above ~4 kHz (Marshall & Meyer 1985; Monson, Hunter & Story 2012), so
# a microphone off the mouth's axis, or a room, hears about the power response: d/dt U through a first-order low-pass at
# f_d = k sqrt(2) c / (2 pi a) (|H|^2 = 1 / (1 + (f / f_d)^2), the power response's small / large ka limits), a from the
# lip opening, sample by sample. k (the listener's angle / room, one number) fitted to the NUS singers' vowel bands
# 4-16 kHz (runs/d42). The nose's flow passes the same filter (a nasal's lips are shut: f_d is then very high).
RADDIR = float(os.environ.get('V2_RADDIR', '0'))


@nb.njit(cache=True)
def _raddir_run(y, alip, k, fs):
    out = np.empty_like(y); z = 0.0
    for n in range(len(y)):
        a = np.sqrt(max(alip[n], 1e-4) / np.pi)
        fd = min(k * 1.41421356 * C / (2.0 * np.pi * a), 0.45 * fs)
        g = np.exp(-2.0 * np.pi * fd / fs)
        z = g * z + (1.0 - g) * y[n]; out[n] = z
    return out


def raddir(y, alip):
    return _raddir_run(np.ascontiguousarray(y, float), np.ascontiguousarray(alip, float), RADDIR, float(FS))


# 2026-12-02 (the render's speed; user: "go"): the physics of a line in C++ (source/core/v2core.h + v2run.h, built as
# libspkcore next to this file): the same kernel, line for line, checked against run() sample by sample (tools/core/
# cpp_check.py). run_any uses it when the library is there and takes the configuration; otherwise run() (numba).
# SPEAKER_CORE=numba forces run(); SPEAKER_CORE=cpp makes a refusal an error (tests).
import ctypes as _ct
_CORE = [None, False]                  # the library, tried
CORE_MODE = os.environ.get('SPEAKER_CORE', 'auto')
CORE_LAST = ['']                      # which kernel ran the last line ('cpp' / 'numba: <why>')


class _SpkNet(_ct.Structure):
    _fields_ = [(n, _ct.c_int) for n in ('ncell', 'nc', 'ne', 'npk', 'kleak', 'kglot', 'klip', 'knos')] + \
        [(n, _ct.c_void_p) for n in ('cA', 'cl', 'cper', 'Mw', 'Bw', 'Kw', 'eL', 'eR', 'kf', 'kb', 'kbl', 'eaux')] + \
        [('eaux_cols', _ct.c_int)] + [(n, _ct.c_void_p) for n in ('cwall', 'wm', 'E', 'fp')] + [('nfp', _ct.c_int)] + \
        [('pcx', _ct.c_void_p), ('pclo', _ct.c_double), ('pchi', _ct.c_double), ('cexp', _ct.c_void_p)] + \
        [(n, _ct.c_double) for n in ('jad', 'jaq', 'jlab', 'floor_', 'bll', 'LG0', 'rrk', 'glo', 'wallg', 'walld', 'gjet', 'jtol', 'gfall')] + \
        [(n, _ct.c_int) for n in ('kin', 'slit', 'wrad', 'asplp', 'branch', 'gate', 'src', 'glim', 'radkin', 'labfc', 'jfrom', 'disp')]


class _LineIn(_ct.Structure):
    _fields_ = [('N', _ct.c_int), ('spf', _ct.c_double), ('nf', _ct.c_int), ('ncol', _ct.c_int)] + \
        [(n, _ct.c_void_p) for n in ('Af', 'Am', 'Lf', 'Lm', 'vpf', 'vpm')] + [('nteeth', _ct.c_int), ('teeth', _ct.c_void_p)] + \
        [(n, _ct.c_void_p) for n in ('a0s', 'qs', 'pls', 'noise', 'anoise', 'pgs', 'vexp', 'jlabs', 'rel_idx')] + \
        [('nrel', _ct.c_int), ('relcols', _ct.c_int)] + [(n, _ct.c_void_p) for n in ('rel_lo', 'rel_hi', 'rel_n0', 'rel_rate', 'rel_cap')]


def _core_lib():
    if not _CORE[1]:
        _CORE[1] = True
        here = os.path.dirname(os.path.abspath(__file__))
        for nm in ([os.environ['SPEAKER_CORE_LIB']] if os.environ.get('SPEAKER_CORE_LIB') else []) + \
                [os.path.join(here, 'libspkcore.dylib'), os.path.join(here, 'libspkcore.so')]:
            if os.path.exists(nm):
                try:
                    lib = _ct.CDLL(nm)
                    lib.spk_run_line.restype = _ct.c_int
                    lib.spk_run_line.argtypes = [_ct.POINTER(_SpkNet), _ct.POINTER(_LineIn), _ct.c_void_p, _ct.c_void_p, _ct.c_void_p]
                    lib.spk_error.restype = _ct.c_char_p
                    _CORE[0] = lib
                    break
                except OSError:
                    pass
    return _CORE[0]


_RUN_ARGS = run.py_func.__code__.co_varnames[:run.py_func.__code__.co_argcount]   # (tools may wrap run later)


def run_any(*a):
    """run(*a) (the same arguments), in C++ when it can: -> (out, ug, ag, trace)"""
    d = dict(zip(_RUN_ARGS, a))
    why = None
    lib = _core_lib() if CORE_MODE != 'numba' else None
    if CORE_MODE == 'numba': why = 'SPEAKER_CORE=numba'
    elif lib is None: why = 'no libspkcore'
    elif d.get('trace'): why = 'trace'
    elif d.get('tst') is not None: why = 'V2_FOLD=ts'
    if why is None:
        keep = []
        def f64(x):
            x = np.ascontiguousarray(np.asarray(x, np.float64)); keep.append(x); return x.ctypes.data
        def i64(x):
            x = np.ascontiguousarray(np.asarray(x, np.int64)); keep.append(x); return x.ctypes.data
        nc = len(d['cA']); ne = len(d['E']); N = int(d['N'])
        eaux = np.ascontiguousarray(np.asarray(d['eaux'], np.float64)); keep.append(eaux)
        fp = np.ascontiguousarray(np.asarray(d['fp'], np.float64)); keep.append(fp)
        net = _SpkNet(ncell=int(d['ncell']), nc=nc, ne=ne, npk=int(d.get('npk') or 0), kleak=int(d.get('kleak', -1)),
                      kglot=int(d['kglot']), klip=int(d['klip']), knos=int(d['knos']),
                      cA=f64(d['cA']), cl=f64(d['cl']), cper=f64(d['cper']), Mw=f64(d['Mw']), Bw=f64(d['Bw']), Kw=f64(d['Kw']),
                      eL=f64(d['eL']), eR=f64(d['eR']), kf=f64(d['kf']), kb=f64(d['kb']), kbl=f64(d['kbl']),
                      eaux=eaux.ctypes.data, eaux_cols=eaux.shape[1] if eaux.ndim == 2 else 1,
                      cwall=i64(d['cwall']), wm=i64(d['wm']), E=i64(d['E']), fp=fp.ctypes.data, nfp=len(fp),
                      pcx=f64(d['pcx']) if d.get('pcx') is not None else None, pclo=float(d.get('pclo') or 0.0),
                      pchi=float(d.get('pchi') or 0.0), cexp=f64(d['cexp']),
                      jad=float(d['jad']), jaq=float(d['jaq']), jlab=float(d['jlab']), floor_=float(d['floor']), bll=float(d['bll']),
                      LG0=float(d['LG0']), rrk=float(d['rrk']), glo=float(d['glo']), wallg=float(d['wallg']), walld=float(d['walld']),
                      gjet=float(d['gjet']), jtol=float(d['jtol']), gfall=float(d['gfall']),
                      kin=int(d['kin']), slit=int(d['slit']), wrad=int(d['wrad']), asplp=int(d['asplp']), branch=int(d['branch']),
                      gate=int(d['gate']), src=int(d['src']), glim=int(d['glim']), radkin=int(d['radkin']), labfc=int(d['labfc']),
                      jfrom=int(d['jfrom']), disp=int(d['disp']))
        Af = np.ascontiguousarray(d['Af'], np.float64); keep.append(Af)
        rc = np.ascontiguousarray(np.atleast_2d(np.asarray(d['rel_cap'], np.float64))); keep.append(rc)
        vexp = d['vexp']
        li = _LineIn(N=N, spf=float(d['spf']), nf=Af.shape[0], ncol=Af.shape[1], Af=Af.ctypes.data, Am=f64(d['Am']),
                     Lf=f64(d['Lf']), Lm=f64(d['Lm']), vpf=f64(d['vpf']), vpm=f64(d['vpm']), nteeth=len(d['teeth']),
                     teeth=f64(d['teeth']), a0s=f64(d['a0s']), qs=f64(d['qs']), pls=f64(d['pls']), noise=f64(d['noise']),
                     anoise=f64(d['anoise']), pgs=f64(d['pgs']) if d.get('pgs') is not None else None,
                     vexp=f64(vexp) if (vexp is not None and np.any(vexp)) else None,
                     jlabs=f64(d['jlabs']) if d.get('jlabs') is not None else None,
                     rel_idx=i64(d['rel_idx']), nrel=rc.shape[0], relcols=rc.shape[1], rel_lo=i64(d['rel_lo']),
                     rel_hi=i64(d['rel_hi']), rel_n0=i64(d['rel_n0']), rel_rate=f64(d['rel_rate']), rel_cap=rc.ctypes.data)
        out = np.zeros(N); ug = np.zeros(N); ag = np.zeros(N)
        if lib.spk_run_line(_ct.byref(net), _ct.byref(li), out.ctypes.data, ug.ctypes.data, ag.ctypes.data) == 0:
            CORE_LAST[0] = 'cpp'
            return out, ug, ag, np.zeros((1, 11))
        why = lib.spk_error().decode()
    if CORE_MODE == 'cpp':
        raise RuntimeError('SPEAKER_CORE=cpp but the C++ core did not run: ' + why)
    CORE_LAST[0] = 'numba: ' + why
    return run(*a)


def synth(areas, lens, vp, addu, f0_frames, Pl, cps=None, ncell=None, teeth=None, holds=None, releases=None):
    """frames at cps (default CPS, the rate every plan is built at): areas (nf, ncell) glottis->lips, lens (nf), vp (nf),
    addu (nf), f0 target (nf, Hz), Pl per sample. -> (sound at 44.1 kHz, glottal flow at FS, min glottal area at FS)"""
    # plan revision 9 (2026-11-13, runs/s9): the default was 100 while every caller builds its plan at CPS = 100.227
    # (1760 samples): since R36 the sound ran 0.227 % behind its own plan and the singer's labels (3.6 ms at the median
    # stop of the bench, 15.7 at most). No new number.
    cps = CPS if cps is None else cps
    areas = np.maximum(np.asarray(areas, float), FLOOR); nf, ncell = areas.shape
    spf = FS / cps; N = len(Pl)
    LF = lateral_frames(areas, np.asarray(lens, float), cps, LAT_SPANS) if (LATERAL and LAT_SPANS) else None
    npk, split = 0, 0
    if LF is not None:
        areas, pkf, split, npk = LF
    nlk, leak_at, lkf = 0, 0, None
    if LEAK and LEAK_SPANS:
        tf_ = np.arange(nf) / cps; wl = np.zeros(nf)
        for a_, b_ in LEAK_SPANS:
            wl = np.maximum(wl, np.clip(np.minimum((tf_ - a_ + LAT_RAMP) / LAT_RAMP, (b_ + LAT_RAMP - tf_) / LAT_RAMP), 0.0, 1.0))
        if np.any(wl > 0):
            nlk = LEAK_N; dx_ = float(np.median(lens)) / ncell
            leak_at = max(0, ncell - 1 - int(round(LEAK_AT / dx_)))
            lkf = np.maximum(FLOOR, np.outer(wl, np.full(nlk, LEAK_A)))
    net, key = build(ncell, areas[0], float(lens[0]), npk=npk, split=split, nlk=nlk, leak_at=leak_at)
    cA, cl, cwall, cper, Mw, Bw, Kw, E, eL, eR, kf, kb, eaux, kbl, wm = arrays(net)
    extra = [m_ for m_ in ((pkf if npk else None), lkf) if m_ is not None]
    Af, Am = mono_frames(np.hstack([areas] + extra) if extra else areas); Lf, Lm = mono_frames(lens); vpf, vpm = mono_frames(np.maximum(vp, FLOOR))
    t = np.arange(N) / FS; tf = np.arange(nf) / cps
    ad = np.interp(t, tf, addu); a0s = (A_ADD + (1 - ad) / (1 - H_ADD) * (A_ABD - A_ADD)) * FOLD_L
    # d34 (V2_PGAP, cm^2 at the man's size): an abduction first opens the posterior (cartilaginous) gap up to PGAP, the
    # membranous rest gap takes the rest; 0 = all membranous (as before)
    pgs = np.minimum(np.maximum(a0s, 0.0), PGAP * FOLD_L); a0s = a0s - pgs
    if PGAP_F > 0 and VOICE_F > 0:
        # d35 (V2_PGAP_F, cm^2 at the woman's size): the posterior (cartilaginous) chink is normal mainly in women
        # (Soedersten & Lindestad 1990; 86 % of young women, Thieme 2018); men and trained singers close it. Open at
        # rest and while voicing, x the voice's fold share s (0 the man .. 1 the woman); closes in voiced holds (PGAPH).
        pgs = np.maximum(pgs, PGAP_F * min(VOICE_F, 1.0))
    if PGAPH and holds:
        # d35 (V2_PGAPH): in a voiced obstruent's hold the arytenoids close the cartilaginous gap (less inflow keeps the
        # transglottal drop, and the voicing, alive; with the leak open our b d g went 70-80 % voiceless). Smoothed over
        # ~10 ms, on the same hold spans as the pharynx expansion (R39).
        hm = np.zeros(N)
        for a_, b_ in holds: hm[int(a_ * FS):max(int(a_ * FS), int(b_ * FS))] = 1.0
        from scipy.signal import lfilter
        al_ = 1 - np.exp(-1 / (0.010 * FS)); hm = lfilter([al_], [1, -(1 - al_)], hm)
        pgs = pgs * (1.0 - np.clip(hm, 0.0, 1.0))
    qs = np.interp(t, tf, f0_frames) / F0_Q1
    if CTV > 0:
        # d35 (V2_CTV): the cricothyroid contracts with the abduction of a voiceless consonant (Loefqvist, Baer, McGarr &
        # Story 1989): the folds stiffen as they part, so voicing does not die on a falling pitch (ours fell 2-3 st in
        # the last 40 ms before a voiceless consonant; the men's sung median -13 cents) and restarts a little high.
        # Tension x (1 + CTV x the abduction's share, 0 at full adduction .. 1 at a voiceless consonant's H_ADD).
        qs = qs * (1.0 + CTV * np.clip((1.0 - ad) / (1.0 - H_ADD), 0.0, 1.0))
    rng = np.random.default_rng(23)
    # step 3 (fast mode, 2026-11-15): the jet noise's upper band edge. At 10 kHz (as built) our s and f put ~80 % of their
    # energy above 12 kHz (radiation adds +6 dB / oct over the skirt); measured obstacle / jet sources fall above a few kHz
    # (Shadle 1985; Stevens 1998 ch. 3). V2_NOISE_HI scans it; default 10000 = as before.
    sos = butter(2, [200, NOISE_HI], 'band', fs=FS, output='sos')
    noise = sosfilt(sos, rng.standard_normal(N)); noise /= noise.std()
    if SRC:   # C3: white above 200 Hz at the old band's spectral density (the corner filter then works per sample)
        noise = sosfilt(butter(2, 200, 'highpass', fs=FS, output='sos'), np.random.default_rng(23).standard_normal(N))
        noise *= np.sqrt((FS / 2) / (NOISE_HI - 200.0)) / noise.std()
    # LeTalker's level: uniform noise of +-2e-6 at 44.1 kHz (same spectral density at FS), then the 300-3000 Hz band-pass
    anoise = sosfilt(butter(2, [300, 3000], 'band', fs=FS, output='sos'), rng.uniform(-2e-6, 2e-6, N) * np.sqrt(FS / 44100.0)) * ASPG
    tt_ = np.full(nf, 1.9) if teeth is None else np.asarray(teeth, float)
    # R39 active expansion: first-order (EXPT) toward EXPV during voiced obstruent holds, spread over the pharynx 2.4-8 cm
    ve = np.zeros(N); cexp = np.zeros(ncell)
    # d91: her own give-way volume (V2_EXP_F, ml; unset = the man's), along the voice axis
    EXPV_ = EXPV + float(np.clip(VOICE_T, 0.0, 1.0)) * (float(os.environ.get('V2_EXP_F', EXPV)) - EXPV)
    if holds and EXPV_ > 0:
        tgt = np.zeros(N)
        # "is the breath up" is read from the breath's onset / release envelope (lung's shape, every caller's), not from
        # the pressure against the phrase's highest: with a breath that follows the notes the old test left every voiced
        # hold below the top note without its expansion (plan revision 5, decision 4; runs/s2b). Identical at constant
        # pressure (Pl = P0 x lung's shape), so the gate's sound print does not move.
        env = lung(N, 1.0, onset=float(os.environ.get('SPEAKER_BREATH_RISE', '0.45'))); emax = float(env.max())  # the planner's rise
        for a_, b_ in holds:
            # expansion serves ongoing voicing: no expansion before the breath is up (a sealed cavity enlarged with no
            # inflow sucks: the line-initial g of "Give" made a +37 dB implosive release)
            if env[min(int(a_ * FS), N - 1)] >= 0.9 * emax:
                s_ = (_seal(areas, cps, a_, b_) - (0.5 * EXPT if EXPSEAL >= 2 else 0.0)) if EXPSEAL else a_
                e_ = b_ - (0.5 * EXPT if EXPSEAL == 3 else 0.0)
                tgt[int(s_ * FS):max(int(s_ * FS), int(e_ * FS))] = EXPV_
        from scipy.signal import lfilter
        if EXPSEAL:       # plan revision 9, st4-b: two one-pole stages of EXPT / 2 (no step in the expansion's rate)
            al = 1 - np.exp(-1 / (0.5 * EXPT * FS))
            ve = lfilter([al], [1, -(1 - al)], lfilter([al], [1, -(1 - al)], tgt))
        else:
            al = 1 - np.exp(-1 / (EXPT * FS)); ve = lfilter([al], [1, -(1 - al)], tgt)
        x_ = (np.arange(ncell) + 0.5) * float(np.mean(lens)) / ncell
        m_ = (x_ > 2.4) & (x_ < 8.0); cexp[m_] = 1.0 / m_.sum()
    rel_idx, rel_lo, rel_hi, rel_rate, rel_n0, rel_cap = release_arrays(releases if REL else None, Af[:, :ncell], Am[:, :ncell], spf, N, ncell)
    o, ug, ag, _tr = run_any(N, spf, ncell, Af, Am, Lf, Lm, vpf, vpm, a0s, qs, np.asarray(Pl, float), noise, anoise, tt_, JETG * jet_xm(), JAQ, JLAB * jlab_xm(), ve, cexp,
                    cA, cl, cwall, cper, Mw, Bw, Kw, E, eL, eR, kf, kb, eaux,
                    key['glot'], key['lip'], key['nos'], DISP, KIN, FLOOR, SLIT, kbl, wm, BLL, WRAD, fold_lg() * FOLD_L, FOLD_L * float(os.environ.get('V2_FSZX', '1')), 1.0, ASPLP, BRANCH, GATE, GATE_LO, SRC, GATE_FALL, TRACE, GATE_LIM, fold_arr(), RADKIN, rel_idx, rel_lo, rel_hi, rel_rate, rel_n0, rel_cap, WALLG, WALLD, GJET * gjet_xm() / jet_xm(), LABFC, JFROM, JTOL, pgs, *ts_args(), _jlabs(N), npk + nlk, key['leak'], *pc_args(net, len(E)))
    global LAST_TRACE
    LAST_TRACE = _tr if TRACE else None
    if not NONFINITE_OK:            # revision 7 (d): a render that is not finite is a loud failure, never silence
        bad = np.nonzero(~(np.isfinite(o) & np.isfinite(ug)))[0]
        if len(bad):
            raise NonFinite(bad[0] / FS)
    y = np.diff(o, prepend=0.0) * FS            # radiated pressure ~ d/dt of the outflow
    if RADDIR > 0.0:
        y = raddir(y, np.interp(t, tf, areas[:, -1]))
    y = resample_poly(y, 1, 4)
    return y, ug, ag


F0_Q1 = float(os.environ.get('V2_F0Q1', '0') or 0) or 136.5     # F0 at Q = 1 (measured R36, held /u/ of "moon", P0 5.7) (calibrated by `python3 v2.py vowel`)
# plan step 1b (2026-11-11): the female body's F0 at Q = 1 is the male calibration times the measured ratio of the two bodies
# on the same held /u/ of "moon" (gate procedure, command 130 Hz at Q = 1): female 167.7 / male 160.9 Hz (the shorter
# tract loads the folds less). Measured on the model, not fitted to women's recordings.
F0_Q1_MAN = F0_Q1                  # the man's (plan revision 7: the breath's reference note reads the ratio)
if VOICE != '' or os.environ.get('V2_VOICE_F') or os.environ.get('V2_VOICE_T'): F0_Q1 *= (167.7 / 160.9) ** VOICE_F
elif BODY == 'female': F0_Q1 *= 167.7 / 160.9


def lung(N, P0, onset=0.45, release=0.25, start=0.0):
    t = np.arange(N) / FS; T = N / FS
    r = np.clip((t - start) / onset, 0, 1); f = np.clip((T - t) / release, 0, 1)
    return P0 * CMH2O * np.sin(0.5 * np.pi * r) ** 2 * np.sin(0.5 * np.pi * f) ** 2


def save(y, name):
    import wave, subprocess
    y = np.asarray(y, float)
    if not np.all(np.isfinite(y)):      # revision 7 (d): never written as silence or noise
        raise NonFinite(float(np.argmax(~np.isfinite(y))) / 44100.0, 'sound to save')
    y = y / (np.max(np.abs(y)) + 1e-12) * 0.89
    out = os.path.join(REN, name)
    with wave.open(out + '.wav', 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100); w.writeframes((y * 32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', out + '.wav', '-b:a', '160k', out + '.mp3'])
    return out + '.wav'


def f0_of(x, fs, lo=60, hi=400):
    x = x - x.mean(); r = np.correlate(x, x, 'full')[len(x) - 1:]
    a, b = int(fs / hi), int(fs / lo); k = a + np.argmax(r[a:b]); return fs / k


def impulse(areas, L, walls=True, bll=None, piri=True, dur=0.4, rad=True):
    """closed-glottis impulse response of a fixed tube (glottis shut after a short puff): lip + nostril outflow at FS.
    rad=False makes the lip / nostril radiation lossless (resistance x 1e6: an open end with its mass only), as in
    Hanna 2016's measurement with the lips sealed on the impedance head (m2, 2026-11-11; measurement only)"""
    n = len(areas)
    net, key = build(n, np.asarray(areas, float), L, piri=piri)
    cA, cl, cwall, cper, Mw, Bw, Kw, E, eL, eR, kf, kb, eaux, kbl, wm = arrays(net)
    if not walls:
        cwall[:] = 0
    N = int(dur * FS)
    Af = np.vstack([areas, areas]).astype(float); Am = np.zeros_like(Af); Lf = np.full(2, L); Lm = np.zeros(2)
    vpf = np.full(2, FLOOR); vpm = np.zeros(2)
    # Excitation (stage 0, 2026-11-10): the glottis stays shut and the first tract cell's wall steps in by 1e-3 cm^3 over
    # 4 samples (the R39 volume path), i.e. a short flow pulse just above the folds. The earlier puff from the lungs through a
    # glottis opened for 8 samples only passed because the rectangular collision force threw the folds open; with the
    # triangular glottis (R40) nothing came through and `tube` / `bw` printed no resonances (found by gate.py).
    a0s = np.full(N, -1.0)
    pls = np.zeros(N)
    z = np.zeros(N); qs = np.ones(N)
    vex = np.zeros(N); vex[8:12] = -1e-3 * np.arange(1, 5) / 4.0; vex[12:] = -1e-3
    cex = np.zeros(n); cex[0] = 1.0
    o, ug, ag, _tr = run(N, FS / 100.0, n, Af, Am, Lf, Lm, vpf, vpm, a0s, qs, pls, z, z, np.full(2, 1.9), 0.0, 0.0, 1.0, vex, cex,
                    cA, cl, cwall, cper, Mw, Bw, Kw, E, eL, eR, kf, kb, eaux, key['glot'], key['lip'], key['nos'],
                    False, KIN, FLOOR, SLIT, kbl, wm, BLL if bll is None else bll, False, fold_lg() * FOLD_L, FOLD_L, 1.0 if rad else 1e6, ASPLP, BRANCH, 0, 0.0, 0, 0.0, 0, 1, _shut(fold_arr()), 1, *release_arrays(None, None, None, 1.0, N, n),
                    **dict(zip(('pcx', 'pck', 'pclo', 'pchi'), pc_args(net, len(E)))))
    return o


def peaks_bw(o, fmax=4000):
    """resonance frequencies and -3 dB bandwidths of the outflow's spectrum"""
    import numpy.fft as F
    x = o[16:]; nf = 1 << 20
    H = np.abs(F.rfft(x, nf)); f = F.rfftfreq(nf, DT); H2 = H ** 2
    out = []
    for i in range(2, len(H) - 2):
        if f[i] > fmax:
            break
        if f[i] > 150 and H[i] > H[i - 1] and H[i] >= H[i + 1] and H[i] > 0.01 * H.max():
            h = H2[i] / 2; lo = i; hi = i
            while lo > 0 and H2[lo] > h: lo -= 1
            while hi < len(H2) - 1 and H2[hi] > h: hi += 1
            out.append((round(f[i]), round(f[hi] - f[lo], 1)))
    return out


def plan(line='moon', P0=5.7):
    import lines as LN, lyrics as LY, score as SC
    text, notes = LN.LINES[line]
    art = SC.build(LY.parse(text, notes), CPS)
    nf = len(art['lens']); cps = CPS
    f0 = np.zeros(nf); t = 0.0
    tn = []
    for m, d in art['notes']:
        tn.append((t, 440.0 * 2 ** ((m - 69) / 12))); t += d
    tt = np.arange(nf) / cps
    for (t0, f) in tn:
        f0[tt >= t0] = f
    areas = np.asarray(art['aopen'], float)
    return art, areas, np.asarray(art['lens']), np.asarray(art['vp']), np.asarray(art['addu']), f0, cps


if __name__ == '__main__':
    what = sys.argv[1]
    if what == 'tube':
        o = impulse(np.full(44, 3.0), 17.5, walls=False, bll=0.0, piri=False)
        print('uniform 17.5 cm rigid tube, no friction (expect 477 / 1432 / 2387 / 3342 with end correction):', peaks_bw(o))
    elif what == 'bw':
        art, areas, lens, vp, addu, f0, cps = plan()
        k = int(np.argmax(np.min(areas[:, 5:], 1)))              # the most open frame of the moon line
        print('frame %.2f s, min area %.2f cm2' % (k / cps, areas[k, 5:].min()))
        for bl_ in (0.0, BLL):
            print('BL_LOSS %.2f:' % bl_, peaks_bw(impulse(areas[k], lens[k], bll=bl_)))
        print('Hanna 2016 men, closed glottis: B1 45 +- 5, B2 60 +- 15, B3 65 +- 20 Hz')
    elif what == 'vowel':
        art, areas, lens, vp, addu, f0, cps = plan()
        k = int(1.2 * cps)                    # inside "moon"
        nf = 60; A = np.repeat(areas[k:k + 1], nf, 0); L = np.full(nf, lens[k]); z = np.zeros(nf); one = np.ones(nf)
        N = int(nf / cps * FS)
        F0_Q1 = 130.0
        y, ug, ag = synth(A, L, z, one, np.full(nf, 130.0), lung(N, 5.7))
        f = f0_of(y[int(0.3 * 44100):int(0.55 * 44100)], 44100)
        print('Q=1 F0 %.1f Hz; glottal flow mean %.0f cm3/s, AC %.0f' % (f, ug[N // 2:].mean(), ug[N // 2:].max() - ug[N // 2:].min()))
        save(y, 'v2_vowel')
    else:
        tag = sys.argv[2] if len(sys.argv) > 2 else 'base'
        art, areas, lens, vp, addu, f0, cps = plan(what)
        N = int(len(lens) / cps * FS)
        t0 = time.time()
        hv = [(a, b) for k, ph, a, b, p in art['events'] if b > a and ph in ('b', 'd', 'g', 'v', 'dh', 'z', 'zh', 'jh')]
        y, ug, ag = synth(areas, lens, vp, addu, f0, lung(N, 5.7), teeth=art['teeth'], holds=hv)
        print('rendered %.2f s in %.0f s' % (N / FS, time.time() - t0))
        np.save(os.path.join(REN, 'v2_%s_%s_ug.npy' % (what, tag)), ug[::4])
        print('wrote', save(y, 'v2_%s_%s' % (what, tag)))
