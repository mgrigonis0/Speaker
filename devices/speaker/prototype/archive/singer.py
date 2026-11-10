"""The singer's ear: pitch targets and the audio-vocal feedback loop on top of the physical voice.

1. Pitch map: the engine's own F0 as a function of CT activation, measured by simulation at the
   working TA/LCA/pressure, so a note starts at the CT level that sings its target (feed-forward).
2. Pitch-shift reflex (audio-vocal feedback): the singer hears F0 and corrects the CT command.
   Latency ~100-150 ms (Burnett et al. 1998; Hain et al. 2001; Larson et al. 2000; ~130 ms in Bauer et al.
   2006); after a step the voice settles in ~500 ms (Larson et al. 2001). Model: integral correction on
   the delayed error, delay 0.13 s, integral time 0.2 s (settles within ~0.5 s). Errors > 150 cents
   (note changes) are left to the feed-forward, as the reflex compensates small errors only.
Perceived F0: period between successive rising crossings of the glottal area through its mean, median
over the last 40 ms (the radiated sound has the same period; the area gives a clean cycle marker).
Aspiration noise: Story's Reynolds-number turbulence source at the glottis (phys_glottis).
Motor-unit ripple: computed per muscle at the note's nominal level and applied as a ratio to the
commanded activation (the pool ripple changes little with level: CT CV 1.6-1.8 % over 0.1-0.5).
"""
import os, sys, json, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import phys_glottis as G
import mu_pool as M

FS = G.FS_INT; CD = 16; FC = FS // CD
# control chunks ~10 ms, a whole number of control rows (S2z-c: FS // 100 = 1764 = 110.25 rows slipped every 4th
# chunk's fold rows by one row: a 25 Hz glitch pattern, strongest when the controls move fast)
CH = (FS // int(os.environ.get('SPEAKER_CPS', '100'))) // CD * CD; CPS = FS / CH                      # 1760 samples, 100.23 chunks per second
X0 = (0.04, 0.03); ATA = 0.2; ALC = 0.5
# posture mode (default): vocal-process gap, strain and posterior opening from the five-muscle posture model
# (posture.py), glottis in slices with the fold's half-sine mode (phys_glottis._slices). Adduction setting
# modal (LCA/IA .5, TA .2): source slope ~ -12 dB/oct (Fant) and closure transients inside the VocalSet range
# (high-band 2 ms crest p99/median 3.75 vs 2.3-5.2). Chest (LCA/IA .6, TA .4; contact quotient 0.43, M1-like)
# fits the static spectral envelope best but its closures are too impulsive (crest 6.0) and it destabilises
# in performance - open problem: long contact without snap (see engine-architecture S3b).
# S2x: LCA = IA 0.45 (was 0.5): vocal-process gap ~0.3 mm instead of 0.1 mm; the 0.5 posture closed the folds all
# at once like a pressed voice (NAQ 0.08 at 5.7 cmH2O vs singers' 0.10-0.15, kazoo brightening 0.96 vs VocalSet 0.26)
POSTURE = dict(LCA=0.45, IA=0.45, PCA=0.0, TA=0.2)
# S2h: fold firmness follows breath pressure. Real voices hold mean glottal flow near-constant, ~100-200 mL/s
# (Zhang 2015, JASA 137:898, target 160 mL/s; Holmberg et al. 1988; Isshiki 1964), by tightening approximation
# and stiffening as subglottal pressure rises. A fixed TA 0.2 gave 378 mL/s at 7 cmH2O; a fixed firm TA 0.4
# does not phonate at soft pressures and the singer fell through it in phrases. Schedule from the
# s2_suite calibration grid (LCA/IA 0.6, CT 0.05/0.3/0.55, out/cal_*.json): the TA holding the mask-filtered
# mean flow in 120-200 mL/s without leaving the oscillating range (at 10 cmH2O ~230 mL/s, inside the
# 60-340 normal range; more needs lengthwise stiffening, Zhang 2015). LCA/IA 0.6: LCA 0.5 has dead pockets.
TA_SCHED_P = (3.5, 7.0, 10.0); TA_SCHED = (0.12, 0.27, 0.27)
# S2s: capped at 0.27. With the layered cover, TA 0.33 at low CT alternates cycle to cycle by 20-32 % (period
# doubling, fry-like: firm folds with a slack CT) and gave the glitches at swell peaks; TA 0.2-0.27 stays
# regular. Cost: mean flow at 10 cmH2O rises toward ~250-300 mL/s (normal range 60-340).
# S2k: back to LCA/IA 0.5. At 0.6 the posterior gap closed (chink 0.0071 -> 0.0006 cm^2), every closure became
# a total shut-off and the radiated 4-13 kHz rose ~10 dB (user: "kazoo" at 5.2-6.6 and ~12 kHz; VocalSet
# male /a/: 17-26 dB less there). LCA 0.5 had dead pockets only with the old hard collision; with COLK it
# oscillates over CT 0-0.7, TA 0.12-0.3, P 3.5-10 (out of s2_suite grid, S2k). Schedule re-fitted for
# mean flow ~100-200 mL/s at 7 cmH2O.
# S2j: collision stiffness scaled to measured contact pressure. The IF72 / Story & Titze collision spring
# 3k (pen + 500 pen^3) gave peak mid-fold contact pressure 8-26 x Psub (3-25 kPa); excised human larynges
# give 0.51-0.88 x Psub (Mehta et al., as cited by Lebacq et al.), live humans ~0.4-3.2 kPa (Hess et al. 1998;
# Verdolini et al. 1999). COLK 0.03 gives 0.16 / 0.79 / 1.40 x Psub at 4 / 7 / 10 cmH2O (CT 0, TA 0.2).
# The hard contact had raised the pitch floor ~35 % (bounce), shortened contact (CQ 0.22) and forced the
# S2i firmness schedule; with it, TA 0.2 already gives human flows at 7 cmH2O (mean 151-216, AC 450-594,
# CQ ~0.4), so the schedule above only adds stiffening for loud voice (Zhang 2015) and relaxes soft voice.
COLK = 0.03
# S2l: sectioned fold (phys_glottis tri = 4): sections along the fold length with their own masses, coupled by
# the fold tension, so contact is local and closure spreads along the fold (the one-shape fold, tri = 2,
# could not pass contact pressure and the 4-13 kHz levels together). Same first-mode frequency as tri = 2.
TRI = 5.0
TA_GRID = (0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5)


def ta_of(P_cm):
    return np.interp(P_cm, TA_SCHED_P, TA_SCHED)
USE_POSTURE = True
DELAY = 0.13; TI = 0.2; GATE = 150.0
# legato re-articulation: breath pressure dips only slightly between slurred notes (was 0.3, an unsourced
# test choice that pushed every note boundary to the phonation threshold)
DIP = 0.85
# loudness ear (loudness-shift reflex): latency ~157 ms (Bauer, Mittal, Larson & Hain 2006); same integral
# structure as the pitch loop. Acts on lung pressure in the dB domain: P x 2^(c / SPL_PER_DOUBLING),
# with the engine's own SPL slope (11.7 dB per doubling of P_sub, measured in S2e).
L_DELAY = 0.157; L_TI = 0.25; L_GATE = 12.0; SPL_PER_DOUBLING = 11.7
L_MAX = 4.0       # dB: limit of the loudness loop's correction (anti-windup, Stage B: in running text the quiet
                  # vowels / consonants wound it to +9 dB and the next open vowel came out loud and ~130 cents sharp)
# pitch-pressure compensation (feed-forward internal model, as in DIVA-type motor control): the singer
# expects F0 to move by the engine's measured 2.0 Hz/cmH2O and offsets CT in advance
DF0_DP = 2.0
CT_MARGIN = 0.03
# phrase onset/release: breath-pressure ramps. A 60 ms ramp gave a 23 ms voice rise (-30 -> -6 dB),
# a hard attack heard as a click; ten VocalSet male singers rise in 51/119/260/524 ms (p10/25/50/75).
ONSET = 0.45; RELEASE = 0.25
# S3g: adduction leads the breath (prephonatory adduction, ~100-150 ms), then pressure rises through the
# phonation threshold, so the level grows with the pressure through the soft range (~44 dB from threshold to
# 7 cmH2O at the modal posture). Adducting and pressurising together kept the glottis too wide to phonate
# until the pressure was already near full, and voicing snapped on in ~30 ms.
ADD_ONSET = 0.12
# breathing posture the folds adduct from at a phrase onset (and return to at release): vocal processes
# ~4.8 mm apart in the posture model. Adduction for phonation takes ~100-300 ms; it runs with the
# pressure ramp, so voicing starts breathy and becomes modal (soft onset) instead of a hard attack.
BREATH = dict(LCA=0.1, IA=0.1, PCA=0.2, TA=0.2)
VOWEL_DB_MIN = -6.0   # intrinsic vowel intensity: close vowels ~4-6 dB below /a/ (Lehiste & Peterson 1959)
C_MAX = 0.08      # limit of the reflex's CT correction (anti-windup)
# note-to-note transitions (pressure, CT, posture): trained singers execute pitch intervals in ~60-70 ms
# (Titze-lab twitch/pitch-rise data, Alipour-Haghighi et al. 1987 discussion)
TRANS = 0.07
# engine revision in the pitch-map cache key (a physics change makes old maps stale): S3g steady-flow friction
ENGINE_TAG = '_dcfric_colk0.03_lca.45_tri5_hf_ta27_pir175_sa2'


def _fade(k, n=5):
    """1 -> 0 smoothstep over n control chunks (10 ms each)"""
    u = min(max(k / float(n), 0.0), 1.0)
    return 1.0 - u * u * (3.0 - 2.0 * u)


def smooth_steps(x, width):
    """raised-cosine smoothing of a stepped control signal (width in samples of x)"""
    k = max(1, int(width))
    w = np.hanning(2 * k + 1); w /= w.sum()
    return np.convolve(np.pad(x, k, mode='edge'), w, 'same')[k:-k]
arr, keys = G.build(G.STORY96_AA, G.STORY96_LEN)
NS, NB = len(arr['A']), len(arr['bl'])
TRACT_ID = 'story96_aa'


def set_tract(A, L, tract_id):
    """use another area function (glottis -> lips, cm^2) of length L (cm)"""
    global arr, keys, NS, NB, TRACT_ID
    import hashlib
    arr, keys = G.build(A, L); NS, NB = len(arr['A']), len(arr['bl'])
    # caches (pitch map) are keyed by the shape itself, not only its name
    TRACT_ID = tract_id + '_' + hashlib.md5(np.round(np.r_[np.asarray(A, float), L], 5).tobytes()).hexdigest()[:8]


def f0_of(ug, fs=FS):
    u = ug - ug.mean()
    z = np.nonzero((u[:-1] < 0) & (u[1:] >= 0))[0]
    if len(z) < 3:
        return np.nan
    return fs / np.median(np.diff(z))


_PT = {}


def posture_table(cts=np.linspace(0.0, 1.0, 21), ta=None):
    """strain, vocal-process gap (cm) and posterior opening (cm^2) vs CT at the fixed POSTURE (TA = ta if given)"""
    post = POSTURE if ta is None else dict(POSTURE, TA=float(ta))
    key = tuple(sorted(post.items()))
    if key not in _PT:
        import glottis_posture as GP
        rows = [GP.fold_setting(dict(post, CT=float(c))) for c in cts]
        _PT[key] = (cts, np.array([r['eps'] for r in rows]), np.array([r['x0'][0] for r in rows]),
                    np.array([r['x0'][1] for r in rows]), np.array([r['ach'] for r in rows]))
    return _PT[key]


def _posture_at(a, ta_post):
    """x01, x02, chink per row, interpolated in CT (a) and in TA between the TA_GRID posture tables"""
    tg = np.asarray(TA_GRID); t = np.clip(np.broadcast_to(np.asarray(ta_post, float), np.shape(a)), tg[0], tg[-1])
    vals = []
    for g in tg:
        c, e, x1, x2, ac = posture_table(ta=g)
        vals.append((np.interp(a, c, x1), np.interp(a, c, x2), np.interp(a, c, ac)))
    vals = np.array(vals)                                   # (ngrid, 3, nrow)
    j = np.clip(np.searchsorted(tg, t) - 1, 0, len(tg) - 2); w = (t - tg[j]) / (tg[j + 1] - tg[j])
    r = np.arange(len(t))
    out = vals[j, :, r] * (1 - w)[:, None] + vals[j + 1, :, r] * w[:, None]
    return out[:, 0], out[:, 1], out[:, 2]


def rules(act_ct, ata, alc, add=None, ta_post=None):
    """ts_rules rows; in posture mode the strain, x0 and chink come from the posture table.
    add (0..1, per row): adduction from the breathing posture (BREATH) to the phonation POSTURE.
    ta_post: TA level of the posture (per row or scalar; the slow muscle bulk, without motor-unit ripple);
    None = POSTURE['TA']."""
    global POSTURE
    if not USE_POSTURE:
        return G.ts_rules(act_ct, ata, alc, X0), np.zeros(len(np.atleast_1d(act_ct)))
    if ta_post is not None:
        a = np.clip(act_ct, 0.0, 1.0)
        px1, px2, pach = _posture_at(a, ta_post)
        prm = G.ts_rules(act_ct, ata, alc, (0.0, 0.0))
        if add is not None and np.min(add) < 1.0:
            keep = POSTURE; POSTURE = BREATH
            try:
                c, _, ox1, ox2, oach = posture_table()
            finally:
                POSTURE = keep
            u = np.clip(add, 0.0, 1.0)
            prm[:, 13] = u * px1 + (1 - u) * np.interp(a, c, ox1)
            prm[:, 14] = u * px2 + (1 - u) * np.interp(a, c, ox2)
            return prm, u * pach + (1 - u) * np.interp(a, c, oach)
        prm[:, 13] = px1; prm[:, 14] = px2
        return prm, pach
    c, e, x01, x02, ach = posture_table()
    a = np.clip(act_ct, c[0], c[-1])
    if add is not None and np.min(add) < 1.0:
        keep = POSTURE; POSTURE = BREATH
        try:
            _, _, ox1, ox2, oach = posture_table()
        finally:
            POSTURE = keep
        u = np.clip(add, 0.0, 1.0)
        prm = G.ts_rules(act_ct, ata, alc, (0.0, 0.0))
        prm[:, 13] = u * np.interp(a, c, posture_table()[2]) + (1 - u) * np.interp(a, c, ox1)
        prm[:, 14] = u * np.interp(a, c, posture_table()[3]) + (1 - u) * np.interp(a, c, ox2)
        return prm, u * np.interp(a, c, ach) + (1 - u) * np.interp(a, c, oach)
    # fold strain from the Titze & Story (2002) elongation rule (eq. 55), which keeps the ~2-octave F0 control
    # these fold models were built for; the posture model's CTJ limits cap strain at ~0.18 and F0 near 180 Hz
    # (S3c). Adduction (vocal-process gap) and the posterior opening still come from the posture model.
    prm = G.ts_rules(act_ct, ata, alc, (0.0, 0.0))
    prm[:, 13] = np.interp(a, c, x01); prm[:, 14] = np.interp(a, c, x02)
    return prm, np.interp(a, c, ach)


def pitch_map(P_cm=7.0, acts=np.linspace(0.0, 0.85, 18), cache=os.path.join(HERE, 'out', 'pitch_map.json')):
    key = f'{TRACT_ID}_{P_cm}_{ATA}_{ALC}_{X0}' + (f'_posture{sorted(POSTURE.items())}_slices_TSstrain' if USE_POSTURE else '') + ENGINE_TAG + f'_ta{TA_SCHED_P}{TA_SCHED}'
    data = json.load(open(cache)) if os.path.exists(cache) else {}
    if key in data:
        a, f = np.array(data[key]['act']), np.array(data[key]['f0'])
        return a, f
    n = int(0.5 * FS); f0 = []
    for a in acts:
        nc = n // CD + 1
        prm, ach = rules(np.full(nc, a), np.full(nc, ta_of(P_cm)), np.full(nc, ALC), ta_post=ta_of(P_cm))
        out, Ug, Ag, Ps, x1, x2 = G.simulate_bcm(arr['A'], arr['dx'], arr['wall'], arr['S'], arr['wm'], arr['wr'], arr['wk'],
                                                 arr['bl'], arr['br'], arr['bt'], arr['bA'], arr['blen'], n, keys['glottis_b'],
                                                 P_cm * G.CMH2O * np.minimum(1, np.arange(n) / 5000), prm, CD, np.full(n, float(np.median(ach))),
                                                 COLK, 1.0, TRI if USE_POSTURE else 1.0)
        f0.append(f0_of(Ag[n // 2:]))
    data[key] = dict(act=list(map(float, acts)), f0=list(map(float, f0)))
    json.dump(data, open(cache, 'w'), indent=1)
    return np.array(acts), np.array(f0)


def act_for(f, amap, fmap):
    ok = np.isfinite(fmap); a, fm = amap[ok], fmap[ok]
    keep = np.concatenate([[True], np.diff(fm) > 0])          # monotonic part
    return float(np.interp(f, fm[keep], a[keep]))


def midi_hz(m):
    return 440.0 * 2 ** ((m - 69) / 12.0)


def level_at(a_ct, P_cm, dur=0.4):
    n = int(dur * FS); nc = n // CD + 1
    prm, ach = rules(np.full(nc, a_ct), np.full(nc, ta_of(P_cm)), np.full(nc, ALC), ta_post=ta_of(P_cm))
    out = G.simulate_bcm(arr['A'], arr['dx'], arr['wall'], arr['S'], arr['wm'], arr['wr'], arr['wk'], arr['bl'], arr['br'],
                         arr['bt'], arr['bA'], arr['blen'], n, keys['glottis_b'],
                         P_cm * G.CMH2O * np.minimum(1, np.arange(n) / 5000), prm, CD, np.full(n, float(np.median(ach))), COLK, 1.0,
                         TRI if USE_POSTURE else 1.0)[0]
    return 20 * np.log10(np.sqrt(np.mean(out[n // 2:] ** 2)) + 1e-12)


def f0_at(a_ct, P_cm, dur=0.4):
    n = int(dur * FS); nc = n // CD + 1
    prm, ach = rules(np.full(nc, a_ct), np.full(nc, ta_of(P_cm)), np.full(nc, ALC), ta_post=ta_of(P_cm))
    Ag = G.simulate_bcm(arr['A'], arr['dx'], arr['wall'], arr['S'], arr['wm'], arr['wr'], arr['wk'], arr['bl'], arr['br'],
                        arr['bt'], arr['bA'], arr['blen'], n, keys['glottis_b'],
                        P_cm * G.CMH2O * np.minimum(1, np.arange(n) / 5000), prm, CD, np.full(n, float(np.median(ach))), COLK, 1.0,
                        TRI if USE_POSTURE else 1.0)[2]
    return f0_of(Ag[n // 2:])


def act_at_pressure(f_target, P_cm, amap, fmap, iters=3):
    """CT level that sings f_target at pressure P_cm: start from the pitch map (made at P0), then secant
    steps on short simulations (the singer's learned map for this note and effort)"""
    a0 = act_for(f_target, amap, fmap); f_a = f0_at(a0, P_cm)
    a1 = a0 - 0.03 if f_a > f_target else a0 + 0.03; f_b = f0_at(a1, P_cm)
    for _ in range(iters):
        if not (np.isfinite(f_a) and np.isfinite(f_b)) or abs(f_b - f_a) < 1e-6:
            break
        a2 = a1 + (f_target - f_b) * (a1 - a0) / (f_b - f_a)
        a0, f_a, a1 = a1, f_b, float(np.clip(a2, 0.0, 0.8)); f_b = f0_at(a1, P_cm)
        if abs(1200 * np.log2(f_b / f_target)) < 3:
            break
    return a1


SUNG_KW = {}         # vt_model.sung options (larynx_drop, hypo_widen); default = Mainka 2015 averages
VOWEL_TRANS = 0.12   # s, vowel-to-vowel movement (CV transitions 25-48 ms are faster; vowel glides ~100-150 ms)


TURB_TEETH = 1.1  # cm behind the lip opening: jets leaving behind this point meet the teeth (obstacle source); the
                  # teeth sit at Story's dental place (section 42, ~1.0 cm on our grid): a dental /T/ jet leaves at them
TURB_FREE = 0.0052  # source factor of a jet with no obstacle in front: /f/ 18 dB below /s/ (Wilde 1995's strident /
                    # non-strident difference) at the old constant; at 6.5e-7 /f/ is ~2 dB below /s/ (too loud: flagged, slice 3)
TURB_K = 0.0         # OFF (2026-11-03 evening, organism principle in CONVENTIONS): the supraglottal "frication" is a
                     # random-noise STAND-IN, not the body's physics (user heard it as static). It stays off until the jet ->
                     # turbulence -> sound step is derived from the body's own state (HANDOFF "Next step"). Last stand-in
                     # value 1.0e-4 (notes below kept as the record of what was tried).
# Jet source, option B (2026-11-03; physics note research/notes/physics-hiss-burst-2026-11-03.md section 7): turbulence at a jet exit from the
# body's own jet state. Obstacle jet (dipole, teeth in front: p ~ v^3) p = JET_AD rho v^2 (v/c); free jet (quadrupole: p ~ v^4)
# p = JET_AQ rho v^2 (v/c)^2, v = Q / A_c of the mean flow. JET_AD, JET_AQ: dimensionless efficiencies, the ONLY calibration constants
# (one per source class), fitted once on the men's /s/ (obstacle) and /f/ (free) of NUS-48E (M4) and checked on held-out women and the
# other fricatives (sh, th, z); 0 = off. Set by environment (SPEAKER_JET_AD / SPEAKER_JET_AQ) so gate workers see it. Exponents 3 and 4:
# published scaling (Shadle's measured ~2.5 for the obstacle, Zhang 2002 confined jet) - not fitted. Re_c = TURB_REC (published, primary
# not read). The noise is nfs: unit-rms band-passed Gaussian noise, statistical as in the real jet; its band (200 Hz-10 kHz) is a
# measurement-free structural choice, the spectrum is shaped by the front cavity of the tract itself.
# OBS_RAMP: distance behind the incisors (cm) at which a jet is fully an obstacle jet; below it the dipole share falls linearly to the free-jet
# (quadrupole) source, so a dental jet (leaving at the teeth) is a free jet. HAND-PICKED (flagged: no data gives it; replace when /T D/ vs
# /s/ places are measured); TEETH_REACH 2.0 cm is the earlier hand-picked reach.
OBS_RAMP = 0.4
JET_FC = float(os.environ.get('SPEAKER_JETFC', '500'))   # R8 (C4, 2026-11-05): default 500 Hz (Birkholz 2014)   # Hz; 0 = jet speed from the < 5 Hz mean flow (old); > 0 = faster state (release bursts)
JET_AD = float(os.environ.get('SPEAKER_JET_AD', '0.19'))   # 2026-11-04: default ON (calibration c1, M7); 0 = off
JET_AQ = float(os.environ.get('SPEAKER_JET_AQ', '0.1'))
TURB_K_LAST = 1.0e-4 # TEMPORARY noise source constant (cgs): Flanagan & Cherry (1969) p_n = K (Re^2 - Re_c^2) at jet exits
                     # (constrictions < KIN_A into a wider section; none at the closure floor), capped at the mean jet's dynamic
                     # pressure; 0 = off. Slice 1 (2026-11-03): set by two measured limits from the VocalSet men's row line:
                     # /s/ 4-8 kHz re the vowels' 0.3-1 kHz band (singers -13.3, range -23.9 .. -3.5; ours -21.6) and the
                     # line's peak / vowel rms (singers 5.9, range 3.4 .. 12.2; ours 9.5; at 3.8e-4 it was 14.8: crackle).
                     # /f/ ~18 dB below /s/ (Wilde 1995). The earlier fits read the returning voice, not the noise.
PT_VPC = 1e-6     # = phys_tract.VP_CLOSED (closed velum port for planning frames)
FF_ART = True     # Stage B: pitch feed-forward over the articulated vowels (False: each note's first vowel only)
TEETH_REACH = 2.0  # cm: a jet leaving this far or less behind the incisors meets them (slice 1, hand-picked: flagged)
WALL_RAD = float(os.environ.get('SPEAKER_WALLRAD', '0'))    # C5 (R9): 1 = supraglottal walls radiate (B&Z 2025); slice 1: wall radiation (phys_glottis wrad) OFF: radiating the inner-wall volume velocity unattenuated made
                  # vowels 4 dB darker and raised snap 4.4 -> 16.8 (subglottal closure pulses). Real wall radiation passes
                  # thick tissue (neck, cheeks, chest): needs measured skin-vibration data before it is used (to research)
A_CLOSED = 0.01   # cm^2: full closures in the 1D network (the solver needs A > 0; 1e-3 made lip radiation unstable)
# M13 (2026-11-04): a 0.01 cm^2 floor is a 1.1 mm hole: the probe showed 50-120 cm^3/s flowing THROUGH every "closed" stop
# (pressure behind it never built, the leak itself hissed, the release was a bare tick). Interior sections now floor at
# A_SEAL; only the last (radiating) section keeps A_CLOSED, which the lip radiation needs. SPEAKER_SEAL=0 restores the old.
A_SEAL = float(os.environ.get('SPEAKER_SEAL_A', '1e-4')) if os.environ.get('SPEAKER_SEAL', '0') == '1' else A_CLOSED   # default OFF: 1e-4 floor tested 2026-11-04, unstable (304 cmH2O spikes, clicks 7 -> 10)


# M14 (2026-11-04) contact element: tongue / lip closures are tissue CONTACT, not a small hole. The score's true open area
# (score.frame_open: 0 where the walls touch) goes to the network, whose boundary flows see min(floored area, open area)
# and are exactly 0 at contact (phys_glottis.simulate_bcm_chunk gap0 / gap1). Cells keep the floored area for their volume.
# SPEAKER_CONTACT=1 = on. Default OFF (2026-11-04, M14): it seals (0 flow, pressure near lung) but the releases became
# bursts ~20 dB too strong with no hiss after them, because the jet source's speed (5 Hz mean flow) starts from 0 after a
# sealed closure; clicks 7 -> 24. Waiting on the jet-speed decision (research/notes/m14-contact-element-2026-11-04.md).
CONTACT = os.environ.get('SPEAKER_CONTACT', '0') == '1'
HF_EXT = os.environ.get('SPEAKER_HFX', '0') == '1'      # test 1 (2026-11-04): sqrt(f) wall losses continued above 8 kHz
REL_TIME = os.environ.get('SPEAKER_RELTIME', '1') == '1'   # consonant-release stage part 2b (only acts with CONTACT)
# C3 (iteration 1, R5 / R6, 2026-11-05): closures as TRUE areas moving per sample. The score is also built at TSUB x the chunk
# rate (1 ms frames, same score); each chunk hands the solver its TSUB + 1 frames of the true open area (score.frame_open:
# 0 at contact) floored at A_TRUE inside (numerical) and A_CLOSED at the lips (their radiation), with monotone slopes, and
# the solver moves areas, volumes and inertances together per sample; a cell at <= 1.1 A_TRUE is contact (no flow).
# Replaces the 0.01 cm^2 leak floor and the separate contact gap for the tract. SPEAKER_TRUE=1 = on. No new physical number
# (TSUB = 10: 1 ms frames, a resolution choice; A_TRUE 1e-4: numerical floor tested stable on the bench, R5).
TRUE_AREA = os.environ.get('SPEAKER_TRUE', '0') == '1'
TSUB = 10; A_TRUE = 1e-4


def _floor(a):
    a = np.maximum(np.asarray(a, float), A_SEAL)
    a[..., -1] = np.maximum(a[..., -1], A_CLOSED)
    return a
# Velum as a vibrating membrane (2026-11-03; Dang, Wei, Honda & Nakai 2016, JASA 139:441, "A study on transvelar coupling for
# non-nasalized sounds": the nostril-radiated sound of a voice bar goes through velar VIBRATION, the velum a two-layer drum head).
# All numbers PUBLISHED (read in the paper, Sec. IV A and Table I / II; three men, MRI): velar area A = 8.77 cm^2 (mean of Table I),
# thickness 0.634 cm, density 1.06 g/cm^3 (Birch & Srodon 2009) -> total mass 5.894 g (two layers of 2.95 g); stiffness per layer
# Km = E' Ac / L = 2.38e4 dyn/cm (E' = 25370 dyn/cm^2, Birch & Srodon 2009, Cheng et al. 2011; Table II); damping per layer
# Rm = 61.96 dyn s/cm (from E'' = 9070 dyn/cm^2 and relaxation time 0.01145 s, Kim et al. 1999; Table II). Our simplification (declared):
# the two layers move together (their coupling Km0, Rm0 was fitted by the authors and not given in mechanical form), i.e. one mass
# 5.894 g on springs 2 Km and dampers 2 Rm; in volume-velocity form L = M / A^2, R = R_m / A^2, C = A^2 / K. NOT used: the authors'
# fitted electrical Table III (its La is printed 10x off m/A, its Ca0 exponent contradicts the text). Male only (no sex scaling yet).
VEL_SUP = os.environ.get('SPEAKER_VELSUP', '0') == '1'   # C6 (R10): raised velum supported by the pharyngeal wall (one-sided)
VEL_MEM = os.environ.get('SPEAKER_VEL', '1') == '1'   # 2026-11-04: default ON (user: include everything); SPEAKER_VEL=0 = off; the gate's worker processes read the environment
MEM_REC = None    # diagnostics: a list -> one (CH, 2) array per chunk of the pressure on each side of the membrane
VEL_A, VEL_M, VEL_K, VEL_R = 8.77, 5.894, 2 * 2.38e4, 2 * 61.96


def velum_membrane():
    """rows [section a, section b, L, R, C] joining the velum section (oral side) to the first nasal section"""
    t = keys['tract']; va = int(t[int(G.PT._VEL * (len(t) - 1))]); vb = int(keys['nasal'][0])
    return np.array([[va, vb, VEL_M / VEL_A ** 2, VEL_R / VEL_A ** 2, VEL_A ** 2 / VEL_K]])


VP_SMOOTH = os.environ.get('SPEAKER_VPS', '0') == '1'   # R35b: velum port area per sample (PCHIP through the chunk values)
DBG_WIN = None    # R33: (t0, t1) s: inside it DBG records every boundary flow and section pressure
DBG = None        # diagnostics (M14): a list -> one (CH, 5) per-sample record per chunk (out, jet source, max contact-boundary
                  # flow, contact on, radiated flow)
PROBE = None      # diagnostics only (step 2 physics, 2026-11-03): set to a list and every chunk appends a copy of the network
                  # state (section pressures, boundary flows, mean branch flows, areas, glottis); None = off, no effect on audio


def sing(notes, P0=5.7, feedback=True, ripple=True, seed=3, glide=0.04, aspiration=True, loudness=True, compensate=True,
         vib_rate=0.0, vib_cents=0.0, vib_delay=0.3, vib_rise=0.4, art=None, plan_only=False):
    """notes: list of (midi, seconds) or (midi, seconds, vowel). With vowels, the tract follows the vowel
    sequence (vt_model, singer's lower tract), moving between vowels over VOWEL_TRANS.
    Vibrato (vib_rate Hz, vib_cents = extent, +-): a feed-forward modulation of the CT command, as vibrato is
    produced by CT activity modulation; each note's vibrato starts vib_delay s after the note and grows over
    vib_rise s. The pitch reflex expects it (the error is taken against target + planned vibrato).
    art: an articulate.build() result (Stage B): the tract follows its per-chunk areas, the velum its port area and
    the adduction its /h/ dips; notes come from it. Returns 44.1 kHz audio and a log dict."""
    if art is not None:
        notes = [(m, d, 'aa') for m, d in art['notes']]
    vowels = [n[2] if len(n) > 2 else None for n in notes]
    notes = [(n[0], n[1]) for n in notes]
    tract_areas = None; note_L = None
    if any(v is not None for v in vowels):
        import vt_model as V
        shapes = {v: V.sung(v, **SUNG_KW) for v in set(vowels) if v is not None}
        # one simulation grid per phrase: the vowels' mean length (per-vowel length - lip protrusion,
        # larynx height - needs a moving grid; it comes with the articulator controls)
        Lsing = float(np.mean([shapes[v][1] for v in vowels if v is not None]))
        set_tract(shapes[vowels[0]][0], Lsing, 'singer_' + vowels[0])
        tract_areas = [shapes[v][0] for v in vowels]
        note_L = None
        if art is not None:                    # Stage B: per-note vowel shapes and the phrase grid from the articulator
            Lsing = float(art['L']); tract_areas = list(art['note_areas']); vowels_art = list(art['note_vowels'])
            note_L = list(art['note_lens'])    # Routine 1 fix: each note's vowel planned at its own length
            set_tract(tract_areas[0], Lsing, 'art_' + art['note_vowels'][0])
    amap, fmap = pitch_map(P0)
    # feed-forward loudness: the pressure each note needs for the same level as the first note
    # loudness plan. Target level of note k = reference (first note) + the vowel's intrinsic level difference
    # (measured at a common CT and P0, at most VOWEL_DB_MIN below; close vowels are quieter, Lehiste &
    # Peterson 1959). Each note's feed-forward pressure reaches its target on its own vowel, within
    # [0.6, 1.6] x P0 and capped so the pitch stays reachable (voice range profile).
    Pn = [P0] * len(notes); Ltgt = [0.0] * len(notes)
    if loudness:
        set_tract(tract_areas[0], Lsing, 'singer_' + vowels[0]) if tract_areas is not None else None
        ref_ct = act_for(midi_hz(notes[0][0]), amap, fmap)
        l_ref = level_at(ref_ct, P0)
        for k, (m, d) in enumerate(notes):
            if tract_areas is not None:
                set_tract(tract_areas[k], Lsing if note_L is None else note_L[k], 'singer_' + vowels[k])
            vd = max(level_at(ref_ct, P0) - l_ref, VOWEL_DB_MIN) if tract_areas is not None else 0.0
            ct_k = act_at_pressure(midi_hz(m), P0, amap, fmap)
            l_k = level_at(ct_k, P0)
            p = P0 * 2 ** ((l_ref + vd - l_k) / SPL_PER_DOUBLING)
            p = float(np.clip(p, 0.6 * P0, 1.6 * P0))
            while p > 3.0 and f0_at(CT_MARGIN, p * 1.25) > midi_hz(m):
                p *= 0.9
            Pn[k] = p
            Ltgt[k] = vd + min(0.0, SPL_PER_DOUBLING * np.log2(p / (P0 * 2 ** ((l_ref + vd - l_k) / SPL_PER_DOUBLING))))
    alpha = np.log(0.5) / np.log(0.7)
    Pl, tgt, lplan, pnom = [], [], [], []
    for k, (m, d) in enumerate(notes):
        n = int(d * FS); u = np.arange(n) / n
        shape = 0.85 + 0.30 * np.sin(np.pi * u ** alpha) ** 2
        p = shape.copy()
        r = int(0.06 * FS); w = 0.5 - 0.5 * np.cos(np.pi * np.arange(r) / r)
        p[:r] *= (DIP + (1 - DIP) * w) if k else 1.0
        p[-r:] *= (DIP + (1 - DIP) * w[::-1]) if k < len(notes) - 1 else 1.0
        if k == 0:                   # phrase onset: breath pressure builds over ONSET s
            ro = min(int(ONSET * FS), n // 2); p[:ro] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(ro) / ro)
        if k == len(notes) - 1:      # phrase release
            ro = min(int(RELEASE * FS), n // 2); p[-ro:] *= 0.5 + 0.5 * np.cos(np.pi * np.arange(ro) / ro)
        Pl.append(p); tgt.append(np.full(n, midi_hz(m))); lplan.append(SPL_PER_DOUBLING * np.log2(shape)); pnom.append(np.full(n, Pn[k]))
    Pl = np.concatenate(Pl); tgt = np.concatenate(tgt); N = len(Pl)
    addu = np.ones(N); ro = min(int(ADD_ONSET * FS), N // 2); addu[:ro] = 0.5 - 0.5 * np.cos(np.pi * np.arange(ro) / ro)
    ro = min(int(RELEASE * FS), N // 2); addu[-ro:] = 0.5 + 0.5 * np.cos(np.pi * np.arange(ro) / ro)
    if art is not None:                        # /h/: glottal abduction dips from the articulator
        addu = addu * np.interp(np.arange(N) / FS, np.arange(len(art['addu'])) / CPS, art['addu'])
    lplan = np.concatenate(lplan)
    pnom = smooth_steps(np.concatenate(pnom), (VOWEL_TRANS if tract_areas is not None else TRANS) * FS)
    Pl = Pl * pnom * G.CMH2O                     # note pressures cross-faded, swell shape on top
    nchunk = N // CH
    tgt_c = tgt[::CH][:nchunk]
    if loudness:
        note_act = []; dfdp = []; dadf = []
        for k, (m, d) in enumerate(notes):
            if tract_areas is not None:
                set_tract(tract_areas[k], Lsing if note_L is None else note_L[k], 'singer_' + vowels[k])
            note_act.append(act_at_pressure(midi_hz(m), Pn[k], amap, fmap))
            # this note's own breath->pitch slope (Hz per cmH2O) and pitch->CT slope, for the compensation
            fa = f0_at(note_act[-1], Pn[k] * 0.85); fb = f0_at(note_act[-1], Pn[k] * 1.15)
            # Stage A: CT-per-Hz from a symmetric difference around the note's own CT (was (CT + 0.03) against the
            # target pitch, which mixed in the feed-forward's residual pitch error and spread the gain 15x across notes)
            fc = f0_at(note_act[-1] + 0.03, Pn[k]); fd = f0_at(note_act[-1] - 0.03, Pn[k])
            dfdp.append((fb - fa) / (0.30 * Pn[k]) if np.isfinite(fa) and np.isfinite(fb) else DF0_DP)
            dadf.append(0.06 / (fc - fd) if np.isfinite(fc) and np.isfinite(fd) and fc - fd > 1.0 else 0.0)
        if tract_areas is not None:
            set_tract(tract_areas[0], Lsing, 'singer_' + vowels[0])
        bounds = np.cumsum([0] + [int(d * FS) for m, d in notes])[:-1] // CH
        ff = np.zeros(nchunk)
        for k in range(len(notes)):
            ff[bounds[k]:] = note_act[k]
        # with vowel changes, CT follows the same trajectory as the tract (the vowel sets how much CT a pitch
        # needs, so a timing mismatch between the two gives pitch and loudness surges)
        ff = smooth_steps(ff, (VOWEL_TRANS if tract_areas is not None else TRANS) * CPS)
        if art is not None and FF_ART:
            # Stage B: feed-forward over the articulated vowels. Each vowel target inside a note gets its own planned
            # CT for the note's pitch (the tract shape changes how much CT a pitch needs: source-tract interaction),
            # blended with the same minimum-jerk weights as the shape; only the note's first vowel was planned before,
            # and glides swung the pitch up to 130 cents while the reflex (130 ms delay) lagged behind
            vw = np.asarray(art['vw']); ia = np.minimum(np.arange(nchunk), len(vw) - 1); vw = vw[ia]
            names = [v for _, v in art['vowel_targets']]
            kidx = np.zeros(nchunk, int)
            for k in range(len(notes)):
                kidx[bounds[k]:] = k
            num = np.zeros(nchunk); den = np.zeros(nchunk); ff_pairs = {}
            for k, (m, d) in enumerate(notes):
                rows = np.nonzero(kidx == k)[0]
                if not rows.size:
                    continue
                for j in np.nonzero(vw[rows].max(0) > 0.02)[0]:
                    v = names[j]
                    if v == vowels_art[k]:
                        dct = 0.0
                    else:
                        if (k, v) not in ff_pairs:
                            Av, Lv = art['vowel_shapes'][v]; set_tract(Av, Lv, 'singer_' + v)
                            ff_pairs[(k, v)] = act_at_pressure(midi_hz(m), Pn[k], amap, fmap) - note_act[k]
                        dct = ff_pairs[(k, v)]
                    num[rows] += vw[rows, j] * dct; den[rows] += vw[rows, j]
            dv = np.where(den > 0, num / np.maximum(den, 1e-9), 0.0)
            # Stage B: voiced sonorant consonants (nasals, liquids, glides) are sung on pitch too: each gets its own
            # planned CT at its held shape (with its velum port), blended in by its constriction envelope
            pb_ = None
            hit_ = np.nonzero((arr['bt'] == 2) & (arr['br'] == keys['nasal'][0]))[0] if 'nasal' in keys else []
            for ph, kind, env_, ic in art.get('sonorants', []):
                e_ = np.asarray(env_)[ia]; ic = min(ic, nchunk - 1); k = int(kidx[ic])
                set_tract(_floor(art['areas'][min(ic, len(art['areas']) - 1)]), float(art['lens'][min(ic, len(art['lens']) - 1)]), 'son_' + ph)
                hit_ = np.nonzero((arr['bt'] == 2) & (arr['br'] == keys['nasal'][0]))[0]
                if len(hit_):
                    arr['bA'][int(hit_[0])] = max(float(art['vp'][min(ic, len(art['vp']) - 1)]), PT_VPC)
                m_k = notes[k][0]
                dct = act_at_pressure(midi_hz(m_k), Pn[k], amap, fmap) - note_act[k]
                dv = dv * (1 - e_) + dct * e_
            ff_vow = smooth_steps(dv, 0.5 * VOWEL_TRANS * CPS)
            ff = ff + ff_vow
            set_tract(tract_areas[0], Lsing, 'singer_' + vowels[0])
    else:
        ff = smooth_steps(np.array([act_for(f, amap, fmap) for f in tgt_c]), TRANS * CPS)
    if plan_only:                              # diagnostics: the feed-forward plan only, no simulation
        return None, dict(Pn=Pn, ff=ff, note_act=(note_act if loudness else None), dfdp=(dfdp if loudness else None),
                          dadf=(dadf if loudness else None), Lsing=Lsing, notes=notes, bounds=(bounds if loudness else None),
                          amap=amap, fmap=fmap, pnom=pnom, Pl=Pl, tgt_c=tgt_c, nchunk=nchunk)
    # ripple ratios at control rate (FC), per muscle
    nC = N // CD + 1
    if ripple:
        ta0 = float(ta_of(P0))
        rr = M.activations(dict(CT=np.full(nC, max(0.05, float(np.median(ff)))), TA=np.full(nC, ta0), LCA=np.full(nC, ALC)), FC, seed)
        ratio = dict(CT=rr['CT'] / max(0.05, float(np.median(ff))), TA=rr['TA'] / ta0, LCA=rr['LCA'] / ALC)
    else:
        ratio = {m: np.ones(nC) for m in ('CT', 'TA', 'LCA')}
    st = [np.zeros(NS), np.zeros(NB), np.zeros(NS), np.zeros(NS), np.zeros(NB), np.zeros(2 * G.NSLICE * (G.NV + 1)), np.zeros(2)]
    from phys_tract import FS_INT as _FSI
    JETC = np.zeros(3 + 256); JETC[0] = JET_AD; JETC[1] = JET_AQ; JETC[2] = 1.0 - np.exp(-2.0 * np.pi * JET_FC / _FSI)
    if JET_FC <= 0.0: JETC = JETC[:2].copy()
    MEM = velum_membrane() if VEL_MEM else np.zeros((1, 5)); MEMST = np.zeros(2 * MEM.shape[0] if VEL_MEM else 1)
    MEMREC = np.zeros((CH, 2)) if (VEL_MEM and MEM_REC is not None) else np.zeros((1, 2))
    ulp = np.zeros(NB)                       # slow (mean) branch flows for the steady-flow friction
    hfs = np.zeros(4 * NB + 4 * NS)          # band states of the sqrt(f) wall losses
    HFX = np.zeros(2 * NB + 2 * NS) if HF_EXT else None   # test 1: sqrt(f) losses continued above 8 kHz
    CTST = np.zeros(NB)                      # M14 contact element: momentum state of the extra gap inertance per boundary
    out = np.zeros(N); ug_hist = np.zeros(N)
    nf = G.aspiration_source(N, seed + 11) if aspiration else None
    # Stage B: frication noise (unit RMS, 2nd-order band-pass 200 Hz - 10 kHz) and the tract junctions that may carry
    # it (inside the tract, above the epilarynx: the laryngeal jet has the glottal aspiration source)
    nfs = None; tmask = None
    if (TURB_K > 0.0 or JET_AD > 0.0) and art is not None:
        from scipy.signal import butter, lfilter
        w_ = np.random.default_rng(seed + 23).standard_normal(N)
        bz, az = butter(2, [200.0, 10000.0], btype='bandpass', fs=FS); nfs = lfilter(bz, az, w_); nfs /= np.std(nfs)
        ts_ = list(keys['tract']); pos = {nd: j for j, nd in enumerate(ts_)}; ep = int(np.ceil(3.2 / (Lsing / len(ts_))))
        # obstacle (Stevens 1998; Shadle 1985): a jet leaving more than TURB_TEETH cm behind the lips meets the teeth
        # (strident /s S/), one leaving in front of them does not (/f T/); the free jet's source is TURB_FREE weaker
        dxs = Lsing / len(ts_)
        # slice 1: the geometric articulators give the teeth from the anatomy (the incisors sit where the lip tube
        # starts: lip thickness + protrusion behind the opening; the phrase mean is used, it varies by < 0.3 cm)
        teeth = float(np.mean(art['teeth'])) if 'teeth' in art else TURB_TEETH
        def _tm(b):
            if not ((arr['bt'][b] == 0 and arr['bl'][b] in pos and arr['br'][b] in pos and pos[arr['bl'][b]] >= ep) or (JET_AQ > 0.0 and arr['bt'][b] == 1 and arr['bl'][b] in pos and pos[arr['bl'][b]] >= ep)):
                return 0.0
            return 1.0 if Lsing - (pos[arr['bl'][b]] + 0.5) * dxs > teeth else TURB_FREE
        tmask = np.array([_tm(b) for b in range(NB)])
        # slice 1 fix: per chunk, each frame's own teeth and length (the phrase mean put the /s/ of "the stream", lips
        # not protruded, in front of the mean teeth: a free jet, 30-40 dB weak). frac = junction position / tract.
        tm_chunks = None
        if 'teeth' in art:
            inn = np.array([_tm(b) > 0 for b in range(NB)])
            frac = np.array([(pos[arr['bl'][b]] + 0.5) / len(ts_) if inn[b] else 0.0 for b in range(NB)])
            te = np.asarray(art['teeth']); le = np.asarray(art['lens'])
            # a jet meets the teeth only if it leaves within TEETH_REACH behind them (/s/ ~0.5 cm, /S/ ~1.5 cm by our
            # anatomy); a palatal jet (/i/, 3+ cm back) spreads before it gets there: free (it had filled /i/ with hiss)
            def _obs(d, tv):
                if JET_AD > 0.0:      # option B: the obstacle effect grows with the distance behind the teeth (a jet leaving AT the teeth, /T D/,
                    return 1.0 if False else (TURB_FREE + (1.0 - TURB_FREE) * min(1.0, (d - tv) / OBS_RAMP) if tv < d < tv + TEETH_REACH else TURB_FREE)
                return 1.0 if tv < d < tv + TEETH_REACH else TURB_FREE
            tm_chunks = [np.where(inn, [_obs(le[min(i, len(le) - 1)] * (1 - fr_), te[min(i, len(te) - 1)]) for fr_ in frac], 0.0)
                         for i in range(nchunk)]
    heard = np.full(nchunk, np.nan); corr = np.zeros(nchunk); cmd = np.zeros(nchunk)
    cl_log = np.zeros(nchunk); tgt_log = np.full(nchunk, np.nan)   # loudness loop: correction (dB) and target
    ugm = np.zeros(nchunk); tal = np.zeros(nchunk)                  # mean glottal flow, posture TA per chunk
    dslope = np.gradient(amap) / np.gradient(1200 * np.log2(np.maximum(fmap, 1) / 100.0))     # act per cent
    dly = int(DELAY * CPS); c = 0.0
    # Stage B: the ear's windows (level and pitch: the last 40 ms) must be consonant-free as a whole, plus 20 ms for the
    # voice to settle: a window still holding the end of a consonant hears the note too quiet, and the loudness loop
    # wound up to its +4 dB limit ("ga-" ... "ri-": +3-4 dB that did not raise the level, and the extra breath pushed
    # the pitch up to +45 cents)
    free_w = None
    if art is not None:
        fr_ = np.asarray(art['free'], bool); nw = int(round(0.06 * CPS))
        free_w = np.array([bool(fr_[max(0, j - nw + 1):j + 1].all()) for j in range(len(fr_))])
    ldly = int(L_DELAY * CPS); cl = 0.0; lev = np.full(nchunk, np.nan); Lref = None
    lplan_c = lplan[::CH][:nchunk]; pnom_c = pnom[::CH][:nchunk]
    starts = set((np.cumsum([0] + [int(d * FS) for m, d in notes])[:-1] // CH).tolist())
    # S2y: the per-note compensation gain (Hz per cmH2O x CT per Hz) glides across note changes with the CT
    # trajectory; switching it in one 10 ms chunk stepped the CT command (~0.01) at every note start
    kgain = None
    if loudness and compensate:
        kst = np.zeros(nchunk); b_ = sorted(starts)
        for k, b0 in enumerate(b_):
            kst[b0:] = dfdp[k] * dadf[k]
        kgain = smooth_steps(kst, (VOWEL_TRANS if tract_areas is not None else TRANS) * CPS)
    c_off = 0.0; c_t0 = 0; cl_off = 0.0; ta_prev = None; a_prev = None; pm_prev = None; sl_prev = None
    open_all = None; op_ = None
    if tract_areas is not None:
        idx = np.zeros(nchunk, int); b = sorted(starts)
        for k, b0 in enumerate(b):
            idx[b0:] = k
        traj = np.array([tract_areas[k] for k in idx])                     # (nchunk, nsec) stepped
        traj = np.stack([smooth_steps(traj[:, j], VOWEL_TRANS * CPS) for j in range(traj.shape[1])], 1)
        vp_c = np.zeros(nchunk); pb = -1; hold_c = np.zeros(nchunk, bool)
        if art is not None:                    # Stage B: the articulator's tract and velum trajectories
            na = len(art['areas']); ix = np.minimum(np.arange(nchunk), na - 1)
            traj = _floor(np.asarray(art['areas'])[ix]); vp_c = np.asarray(art['vp'])[ix]
            # C6 (R10): chunks inside an oral stop hold (the velum is pressed on the pharyngeal wall by the oral pressure)
            tc_ = (np.arange(nchunk) + 0.5) / CPS
            hold_c = np.zeros(nchunk, bool)
            for e_ in art['events']:
                if e_[0] == 'stop': hold_c |= (tc_ >= e_[2]) & (tc_ <= e_[3])
            if TRUE_AREA:
                import score as _SC
                artf = _SC.build(art['_sylls'], CPS * TSUB, n_grid=art['n_grid'], P0=art.get('_P0', P0))
                af = np.asarray(artf['aopen'], float); need = nchunk * TSUB + 1
                if len(af) < need:
                    af = np.vstack([af, np.repeat(af[-1:], need - len(af), 0)])
                af = np.maximum(af[:need], A_TRUE); af[:, -1] = np.maximum(af[:, -1], A_CLOSED)
                hsub = 1.0 / (CPS * TSUB); dd_ = np.diff(af, axis=0) / hsub; m_af = np.zeros_like(af)
                d0_, d1_ = dd_[:-1], dd_[1:]; mc_ = 0.5 * (d0_ + d1_); lim_ = 3.0 * np.minimum(np.abs(d0_), np.abs(d1_))
                m_af[1:-1] = np.where(d0_ * d1_ > 0, np.sign(mc_) * np.minimum(np.abs(mc_), lim_), 0.0)
                traj = af[::TSUB][:nchunk].copy()                       # chunk-edge areas = the fine frames at the edges
            if CONTACT and 'aopen' in art and not TRUE_AREA:
                # M14: a cell is constrained only where its true opening is below the network floor (A_CLOSED); elsewhere
                # it is left free (1e9), so vowels and open consonants are unchanged bit for bit
                op_ = np.asarray(art['aopen'])[ix]
                open_all = np.where(op_ < A_CLOSED, op_, 1e9)
            hit = np.nonzero((arr['bt'] == 2) & (arr['br'] == keys['nasal'][0]))[0]
            pb = int(hit[0]) if len(hit) else -1
        import phys_tract as PT
        tract_sec = keys['tract']
        # C5 (R9): the radiating walls are the vocal tract's and the nose's (Birkholz & Zhang 2025); the trachea's walls
        # radiate through the chest, not the mouth (radiating them made subglottal closure pulses, 11-03)
        WRADM = np.zeros(len(arr['A'])); WRADM[list(tract_sec)] = 1.0
        if 'nasal' in keys: WRADM[list(keys['nasal'])] = 1.0
        # S2z: tract areas per chunk edge and the wall velocity there (central difference), so the moving-wall
        # flow ramps continuously across chunks instead of stepping at every chunk edge
        if art is not None:
            # Routine 1 fix: the articulator's frames are already on the simulation grid (closures kept); each
            # chunk's own tract length sets the section lengths (ramped across the chunk by the simulator)
            assert traj.shape[1] == len(tract_sec), (traj.shape, len(tract_sec))
            a_all = traj.copy()
            dx_all = np.asarray(art['lens'])[ix][:, None] / len(tract_sec) * np.ones((1, len(tract_sec)))
        else:
            a_all = np.array([PT.resample_area(traj[i], Lsing)[0] for i in range(nchunk)])
            dx_all = np.tile(arr['dx'][tract_sec], (nchunk, 1))
        dxt = dx_all
        # section-length rates at the chunk edges (central difference; the lengths follow minimum-jerk paths, so no
        # limiter is needed), for the simulator's Hermite length path
        x_edge = np.zeros_like(dx_all)
        x_edge[1:-1] = (dx_all[2:] - dx_all[:-2]) / (2 * CH / FS)
        v_edge = np.zeros_like(a_all)
        # Stage B: central-difference edge slopes, limited for monotonicity (Fritsch-Carlson): zero at a local
        # extremum, at most 3x the smaller neighbouring chunk slope; the Hermite area path then never leaves the
        # chunk-edge areas (closures overshot below the closure area, and clipping that stepped the wall flow at
        # the chunk edges: one-sample clicks). Smooth glides keep the plain central slope.
        dch = np.diff(a_all, axis=0) / (CH / FS)
        d0 = dch[:-1]; d1 = dch[1:]; mc = 0.5 * (d0 + d1)
        lim = 3.0 * np.minimum(np.abs(d0), np.abs(d1))
        v_edge[1:-1] = np.where(d0 * d1 > 0, np.sign(mc) * np.minimum(np.abs(mc), lim), 0.0) * dxt[1:-1]
    # planned vibrato (cents) at control-row resolution, phase continuous across the phrase
    nrow = N // CD + 2
    vib_row = np.zeros(nrow)
    if vib_rate > 0 and vib_cents > 0:
        tr = np.arange(nrow) * CD / FS
        env = np.zeros(nrow); b0 = 0.0
        for m, d in notes:
            u = np.clip((tr - b0 - vib_delay) / vib_rise, 0.0, 1.0); u = u * u * (3 - 2 * u)
            inside = (tr >= b0) & (tr < b0 + d)
            env[inside] = u[inside]; b0 += d
        env = smooth_steps(env, 0.05 * FS / CD)
        vib_row = vib_cents * env * np.sin(2 * np.pi * vib_rate * tr)
    vib_c = vib_row[(np.arange(nchunk) * CH) // CD]
    for i in range(nchunk):
        if i in starts:
            # each note starts from its own learned CT setting; the reflex corrects within it. S2y: the old
            # correction fades out (smoothstep over 50 ms) instead of being dropped in one chunk
            if art is not None:
                # Stage B: in running lyrics the loudness correction also starts afresh at each note (fading out over
                # 50 ms, like the pitch reflex): carried across notes it wound up on the quiet /u/ of "moon's" and kept
                # pushing the next notes' breath (+3-4 dB, "o-" 5 dB louder than planned, pitch +45 cents)
                cl_off = cl + cl_off * _fade(i - c_t0); cl = 0.0
            c_off = c + c_off * _fade(i - c_t0); c_t0 = i; c = 0.0
        # loudness ear: target = reference level (first settled note) + the planned swell
        jl = i - ldly
        # the loudness loop works toward a note's capped target, not past it
        if i in starts:
            kn = sorted(starts).index(i)
            Lcap = Ltgt[kn] if loudness else 0.0
        if loudness and jl >= 0 and np.isfinite(lev[jl]):
            # Stage A: the reference level is taken after the phrase onset has settled (ONSET + 0.1 s, at most 80 %
            # of the first note); at 0.25 s the 0.45 s breath onset was still rising, so the reference sat ~15 dB
            # low, the loop was mostly gated off, and where the error dipped under L_GATE it drove the pressure down
            # by up to 22 dB (loud phrase, /o/ -> /u/: the voice nearly stopped and the pitch reflex hunted)
            if Lref is None and jl * CH > min(ONSET + 0.1, 0.8 * notes[0][1]) * FS:
                Lref = lev[jl] - lplan_c[jl]
            if Lref is not None:
                el = lev[jl] - (Lref + lplan_c[jl] + Lcap); tgt_log[i] = Lref + lplan_c[jl] + Lcap
                # Stage B: the ear integrates only over consonant-free stretches of the articulated phrase
                ok = art is None or bool(free_w[min(jl, len(free_w) - 1)])
                if abs(el) < L_GATE and ok:
                    cl -= (0.01 / L_TI) * el
                    cl = float(np.clip(cl, -L_MAX, L_MAX))   # anti-windup (Stage B)
        cl_eff = cl + (cl_off * _fade(i - c_t0) if art is not None else 0.0)
        pmul = 2 ** (cl_eff / SPL_PER_DOUBLING); cl_log[i] = cl_eff
        s0 = i * CH
        # S2z-c (gate step detector): the loudness multiplier and the CT command ramp across each chunk from the
        # previous chunk's value instead of stepping at the chunk edge
        Pchunk = Pl[s0:s0 + CH] * np.linspace(pmul if pm_prev is None else pm_prev, pmul, CH); pm_prev = pmul
        # pitch-pressure compensation: CT offset for the expected F0 shift of the current pressure
        dP = float(np.mean(Pchunk)) / G.CMH2O - pnom_c[i]
        comp = 0.0
        if compensate:
            if loudness:
                comp = -kgain[i] * dP
            else:
                dact_dhz = float(np.interp(tgt_c[i], fmap[np.isfinite(fmap)], np.gradient(amap)[np.isfinite(fmap)] / np.gradient(fmap)[np.isfinite(fmap)]))
                comp = -DF0_DP * dP * dact_dhz
        j = i - dly
        # the reflex is held during the phrase-onset breath ramp: the voice starts flat at low pressure (an
        # onset scoop, expected by the singer), and integrating that error wound the correction up and left
        # the first note ~40 cents sharp (S3g, 0.45 s onset)
        # Stage B: like the loudness ear, the pitch reflex integrates only over consonant-free stretches: a voiced
        # constriction lowers F0 by itself (~-130 cents in /D/; an intrinsic consonant perturbation that singers do
        # not correct), and integrating it overshot the next short vowel by +60-70 cents ("the")
        art_ok = art is None or bool(free_w[min(j, len(free_w) - 1)]) if j >= 0 else False
        if feedback and j >= 0 and np.isfinite(heard[j]) and j * CH >= ONSET * FS and art_ok:
            e = 1200 * np.log2(heard[j] / tgt_c[j]) - vib_c[j]
            since = i - max(b0 for b0 in starts if b0 <= i)
            # large errors are left to the feed-forward only right after a note change; afterwards the singer
            # corrects them too (voluntary response, 250-600 ms; Hain et al. 2000), at the capped error rate
            if abs(e) >= GATE and since > int(0.25 * CPS):
                e = float(np.clip(e, -GATE, GATE))
            if abs(e) <= GATE:
                c -= (0.01 / TI) * e * float(np.interp(tgt_c[i], fmap[np.isfinite(fmap)], dslope[np.isfinite(fmap)]))
                c = float(np.clip(c, -C_MAX, C_MAX))          # anti-windup
        a_cmd = max(0.0, ff[i] + c + c_off * _fade(i - c_t0) + comp); cmd[i] = a_cmd; corr[i] = c
        r0 = i * CH // CD; r1 = r0 + CH // CD + 1
        ta_now = float(ta_of(float(np.mean(Pchunk)) / G.CMH2O))        # firmness follows the breath pressure
        # S2z: firmness (and with it the posture's rest gaps) ramps across the chunk from the previous chunk's
        # value; one value per chunk stepped the folds' rest position by up to 0.03 mm every 10 ms when the
        # breath moved fast (note changes), and each step kicked one cycle into a pop
        ta_rows = np.linspace(ta_now if ta_prev is None else ta_prev, ta_now, r1 - r0); ta_prev = ta_now
        slope_now = float(np.interp(tgt_c[i], fmap[np.isfinite(fmap)], dslope[np.isfinite(fmap)]))   # act per cent
        a_rows = np.linspace(a_cmd if a_prev is None else a_prev, a_cmd, r1 - r0); a_prev = a_cmd
        sl_rows = np.linspace(slope_now if sl_prev is None else sl_prev, slope_now, r1 - r0); sl_prev = slope_now
        ct_rows = np.maximum(0.0, a_rows + vib_row[r0:r1] * sl_rows) * ratio['CT'][r0:r1]
        prm, ach = rules(ct_rows, ta_rows * ratio['TA'][r0:r1], ALC * ratio['LCA'][r0:r1],
                         addu[np.minimum(np.arange(r0, r1) * CD, N - 1)], ta_post=ta_rows)
        A_end = None; mv = {}; ct = {}
        _full = DBG_WIN is not None and DBG_WIN[0] <= i * CH / FS <= DBG_WIN[1]      # R33 probe window (seconds)
        _dbg = (np.zeros((CH, 12 + len(arr['bl']) + len(arr['A']))) if _full else np.zeros((CH, 12))) if DBG is not None else None
        if open_all is not None:
            g0_ = open_all[i]; g1_ = open_all[min(i + 1, nchunk - 1)]
            if np.any(g0_ < 1e8) or np.any(g1_ < 1e8):
                # a cell constrained at one chunk edge carries its true opening at the other edge too (the linear path
                # inside the chunk then starts / ends at the real value, not at the 'free' marker)
                both = (g0_ < 1e8) | (g1_ < 1e8)
                op0 = op_[i]; op1 = op_[min(i + 1, nchunk - 1)]
                gap0 = np.full(NS, 1e9); gap1 = np.full(NS, 1e9)
                gap0[tract_sec] = np.where(both, op0, 1e9); gap1[tract_sec] = np.where(both, op1, 1e9)
                ct = dict(gap0=gap0, gap1=gap1, ctst=CTST)
                if REL_TIME and art.get('rels'):
                    # part 2b: releases inside this chunk (or still opening) open per sample from their own time and rate
                    tc0 = i * CH / FS; tc1 = (i + 1) * CH / FS
                    rt0 = np.zeros(NS); rr = np.zeros(NS); rc = np.zeros(NS)
                    for t_off, rate, cells, cap in art['rels']:
                        if t_off >= tc1:
                            continue
                        for j in np.nonzero(cells)[0]:
                            if rate * (tc0 - t_off) >= cap[j]:
                                continue                      # already fully open
                            sj = tract_sec[j]
                            if gap0[sj] >= 1e8:               # make sure the cell is constrained in this chunk
                                gap0[sj] = op0[j]; gap1[sj] = op1[j]
                            rt0[sj] = t_off - tc0; rr[sj] = rate; rc[sj] = max(cap[j], gap0[sj])
                    if np.any(rr > 0):
                        ct.update(rt0=rt0, rrate=rr, rcap=rc)
            else:
                CTST[:] = 0.0
        if tract_areas is not None:
            a_now = a_all[i]; a_next = a_all[min(i + 1, nchunk - 1)]
            x_now = dx_all[i]; x_next = dx_all[min(i + 1, nchunk - 1)]
            arr['A'][tract_sec] = a_now; arr['dx'][tract_sec] = x_now
            arr['S'][tract_sec] = PT.perimeter_tract(a_now, float(x_now[0]))
            vp_now = vp_c[i]; vp_next = vp_c[min(i + 1, nchunk - 1)]
            if pb >= 0:
                arr['bA'][pb] = max(vp_now, PT.VP_CLOSED)
            if np.max(np.abs(a_next - a_now)) > 1e-6 or np.any(v_edge[i]) or np.any(v_edge[min(i + 1, nchunk - 1)]) or vp_now != vp_next \
                    or np.max(np.abs(x_next - x_now)) > 1e-9 or np.any(x_edge[i]) or np.any(x_edge[min(i + 1, nchunk - 1)]):
                A_end = arr['A'].copy(); A_end[tract_sec] = a_next      # move smoothly across the chunk
                mv = dict(dV0=np.zeros(NS), dV1=np.zeros(NS), S_end=arr['S'].copy())
                mv['dV0'][tract_sec] = v_edge[i]; mv['dV1'][tract_sec] = v_edge[min(i + 1, nchunk - 1)]
                mv['S_end'][tract_sec] = PT.perimeter_tract(a_next, float(x_next[0]))
                if np.max(np.abs(x_next - x_now)) > 1e-9 or np.any(x_edge[i]) or np.any(x_edge[min(i + 1, nchunk - 1)]):
                    mv['dx_end'] = arr['dx'].copy(); mv['dx_end'][tract_sec] = x_next
                    mv['dxv0'] = np.zeros(NS); mv['dxv1'] = np.zeros(NS)
                    mv['dxv0'][tract_sec] = x_edge[i]; mv['dxv1'][tract_sec] = x_edge[min(i + 1, nchunk - 1)]
                if pb >= 0:
                    mv['bA_end'] = arr['bA'].copy(); mv['bA_end'][pb] = max(vp_next, PT.VP_CLOSED)
        tkw = {}
        if TRUE_AREA and tract_areas is not None and art is not None:
            arr['A'][tract_sec] = af[i * TSUB]
            As_ = np.tile(arr['A'], (TSUB + 1, 1)); Ms_ = np.zeros_like(As_)
            As_[:, tract_sec] = af[i * TSUB:(i + 1) * TSUB + 1]; Ms_[:, tract_sec] = m_af[i * TSUB:(i + 1) * TSUB + 1]
            tkw = dict(A_sub=As_, M_sub=Ms_, tshut=1.1 * A_TRUE)
            if A_end is not None:                                       # the fine frames carry the areas: drop the chunk path
                A_end = None
                mv = {k: v for k, v in mv.items() if k not in ('dV0', 'dV1')}
                tkw.update(mv)
        if VP_SMOOTH and pb >= 0:                                   # R35b: port area per sample, monotone cubic through the chunk values
            if i == 0 or _vpcurve is None:
                from scipy.interpolate import PchipInterpolator
                _vpcurve = np.maximum(PchipInterpolator(np.arange(nchunk), vp_c)((np.arange(nchunk * CH) + 1.0) / CH), PT.VP_CLOSED)      # solver frac = (t + 1) / n
            tkw = dict(tkw, bpc=_vpcurve[i * CH:(i + 1) * CH].copy(), bpb=pb)
        o = G.simulate_bcm_chunk(arr['A'], arr['dx'], arr['wall'], arr['S'], arr['wm'], arr['wr'], arr['wk'],
                                 arr['bl'], arr['br'], arr['bt'], arr['bA'], arr['blen'], CH, keys['glottis_b'],
                                 Pchunk.copy(), prm, CD, np.interp(np.arange(CH) / CD, np.arange(len(ach)), ach), COLK, 1.0, TRI if USE_POSTURE else 1.0, *st,
                                 *(() if nf is None else (nf[s0:s0 + CH].copy(),)),
                                 Ulp=ulp, hfst=hfs, **({} if A_end is None else dict(A_end=A_end, **mv)), **tkw,
                                 **({} if nfs is None else dict(nfs=nfs[s0:s0 + CH].copy(), tmask=(tmask if tm_chunks is None else tm_chunks[i]), kturb=TURB_K)), wrad=WALL_RAD, wradm=WRADM, mem=MEM, memst=MEMST, memrec=MEMREC, memsup=(1.0 if (VEL_SUP and vp_c[i] < A_CLOSED and hold_c[i]) else 0.0), jetc=JETC, **ct, **({} if HFX is None else dict(hfx=HFX)), **({} if DBG is None else dict(dbg=_dbg)))
        if DBG is not None:
            DBG.append(_dbg)
        if MEM_REC is not None and VEL_MEM:
            MEM_REC.append(MEMREC.copy())
        out[s0:s0 + CH] = o[0]; ug_hist[s0:s0 + CH] = o[2]
        ugm[i] = float(np.mean(o[1])); tal[i] = ta_now
        if PROBE is not None:
            PROBE.append(dict(i=i, P=st[0].copy(), U=st[1].copy(), ulp=ulp.copy(), A=arr['A'].copy(), dx=arr['dx'].copy(),
                              bl=arr['bl'].copy(), br=arr['br'].copy(), bt=arr['bt'].copy(), gb=int(keys['glottis_b']),
                              tract=list(keys['tract']), ug=float(np.mean(o[1])), ag=float(np.mean(o[2])),
                              ps=float(np.mean(o[3]))))
        w0 = max(0, s0 + CH - int(0.04 * FS))
        heard[i] = f0_of(ug_hist[w0:s0 + CH])
        lev[i] = 20 * np.log10(np.sqrt(np.mean(out[w0:s0 + CH] ** 2)) + 1e-12)
    y = G.to44(out[:nchunk * CH])
    return y / np.max(np.abs(y)) * 0.8, dict(heard=heard, target=tgt_c, cmd=cmd, corr=corr, level=lev, Pn=Pn, ug=ugm, ta=tal, loud_corr=cl_log, loud_target=tgt_log, Ltgt=Ltgt,
                                     ff=ff, dfdp=(dfdp if loudness else None), dadf=(dadf if loudness else None), note_act=(note_act if loudness else None))


def save(y, name):
    w = wave.open(os.path.join(HERE, '..', 'renders', name), 'wb')
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100)
    w.writeframes((y * 32767).astype('<i2').tobytes()); w.close()


SCORE = [(50, 1.6), (52, 1.6), (48, 2.4)]        # D3, E3, C3


if __name__ == '__main__':
    y, log = sing([(50, 1.6, 'aa'), (52, 1.6, 'aa'), (48, 2.4, 'aa')])
    save(y, 's3f_aa.wav'); print('note pressures', [round(p, 2) for p in log['Pn']])
    y, log = sing([(50, 1.0, 'aa'), (52, 1.0, 'ey'), (53, 1.0, 'ii'), (52, 1.0, 'oo'), (50, 1.6, 'uu')])
    save(y, 's3f_vowels.wav'); print('note pressures', [round(p, 2) for p in log['Pn']])
    print('ok')
