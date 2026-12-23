"""Slice 1, control layer: one score on one clock for the whole body (plan-slice1-2026-11-03, step 2).

Input: syllables (midi, seconds, onset phones, nucleus phones, coda phones) as lyrics.parse gives them.
Output: the same dict as articulate.build (the singer's interface), but every tract frame comes from the geometric
articulators (g_tract + g_tongue + lips: 9 numbers per frame) instead of Story's area-function model.

Tiers:
- vowels: articulator targets (g_vowels.json: VocalSet-fitted a e i o u; g_vowels_more.json: mapped ih ey ae ah aw uh);
  minimum-jerk moves between them (VV_TRANS, not measured: flagged). Diphthongs are two targets, including OW (o -> uh)
  and EY (ey -> ih), which the old controller held as one vowel ("row" heard as "rah").
- consonants: g_cons.target(cons, context) laid over the vowel tier with an envelope; the target is recomputed every
  chunk from the current vowel context (coarticulation: /k/ moves with the dorsum, lips stay rounded in /r/ of "row").
- larynx: abduction for /h/ and voiceless obstruents (H_ADD, hand-picked: flagged), velum port for nasals (Story's a_np;
  VP_LEAD not measured: flagged).
Timing (Phase M, renders/control_measurements.json; men): holds per class from NUS-48E; r from the singers' acoustics
(half-depth 0.118 s, entry 0.153 s, exit 0.104 s); onset consonants end on the note change (row: b release at +0 ms,
closure middle -20 ms); stop / fricative / nasal transitions 35 ms (published 25-48 ms, cited not read: flagged)."""
import cfg                                        # body.json -> environment, before any switch is read
import os, json
import numpy as np
import g_tract as GTR, g_vowels as GV, g_cons as GC, story_vt as SV
import articulate as AR
import lyrics as LY_                                # d34: lexical stress of the last parse (flapping)

HERE = os.path.dirname(os.path.abspath(__file__))
REN = os.path.join(HERE, '..', 'renders')
HARM_AREA = os.environ.get('SPEAKER_AREA', 'harm') == 'harm'   # 2026-11-04 default ON (SPEAKER_AREA=old = off): continuous cell areas (click fix), see frame_areas
CV_TRANS = float(os.environ.get('SPEAKER_CVT', '0.035'))
# M8 stop organs (2026-11-04), each behind its own switch, default ON since 2026-11-04 (=0 turns it off) (research/notes/m8-stop-organs-2026-11-04.md):
# SPEAKER_GLOT=1  folds at voiceless stops: open from the oral closure, widest GL_PEAK before the release, re-adduct over
#                 GL_READD after it (published: peak 0-10 ms (Ridouane et al.) / 10-30 ms (Lofqvist) before release,
#                 re-adduction from the release). GL_PEAK = 0.010 s (edge shared by both published ranges: hand-picked
#                 within published). GL_READD: FITTED to the NUS men's sung /t/ VOT 47 ms (M8); /p/ 24, /k/ 39 held out.
# SPEAKER_REL=1   release opening rate: after a stop release the constriction area grows at REL_RATE (Massey 1994 from
#                 Fujimura: ~100 cm^2/s labial / alveolar, ~25 velar; published) until the post-release shape is reached.
# SPEAKER_VELSHUT=1  the velum is shut during an oral stop closure (an oral stop needs the pressure; no number).
GLOT_TIMING = os.environ.get('SPEAKER_GLOT', '1') == '1'
GL_PEAK = float(os.environ.get('SPEAKER_GL_PEAK', '0.010'))
GL_READD = float(os.environ.get('SPEAKER_GL_READD', '0.05'))   # fitted (M9): /t/ VOT 46.9 ms = men's median
SONVOICE = os.environ.get('SPEAKER_SONVOICE', '0') == '1'     # d45: sonorants after voiceless consonants voiced (see build())
FR_READD = float(os.environ.get('SPEAKER_FR_READD', '0.015'))  # d45: fricative's re-adduction past its end, s (fitted)
FRONT = os.environ.get('SPEAKER_FRONT', '0') == '1'
# d28 (runs/d28): the sibilant front's weight is the s gesture's share left after the later gestures take over, as in the
# tongue plan (each later gesture on a chunk pulls toward its own target by its own weight). Before, the front followed
# the s envelope alone: its ~120 ms opening tail kept the incisor channel (0.1-0.2 cm^2, 1.8 cm behind the lips) through
# the w of "sweet" while the tongue had left (an l shape behind rounded lips: "sleet"). 0 = C3's envelope weight.
FRONT_SHARE = os.environ.get('SPEAKER_FRONT_SHARE', '0') == '1'
# d28: look-ahead lip rounding for w (Henke 1966; Daniloff & Moll 1968: rounding starts through the consonants before a
# rounded sound that do not use the lips). The men's s before w (library, spoken n 52) starts 540 Hz lower than before
# an unrounded vowel and falls 1060 Hz to its end (before a vowel 460); ours fell 100-360. With the switch the w's lip
# opening starts moving at the onset of the first consonant of its cluster that does not use the lips (s of "sweet")
# and reaches the w's lips at the w's hold, as before. 0 = the lips start with the w's own gesture (79 ms).
LIPAHEAD = int(os.environ.get('SPEAKER_LIPAHEAD', '0'))   # 1 the opening; 2 (d29) opening and protrusion (needs V2_JTOL); 3 (d30) protrusion only
# d29 (runs/d29): the w's tongue anticipates its vowel. Men (LibriSpeech, n 1072): F2 at the w = 0.25 F2(vowel) + 496
# (before iy 998 Hz, before ao 668; after s the same 0.254). Ours was one w for every vowel (w_lib3, F2 802; 520-750 in
# "sweet"). The w's tongue (body, blade, tip) moves by WCOART x (the next vowel's tongue - the mean vowel tongue);
# 0.2 makes the engine's w F2 vs the men's per-vowel medians slope 1.03 (rms 108 Hz, the fixed w 124; d29_wlocus).
# Scaled down per w until the tract is nowhere narrower than the fixed w's (back vowels pinched the pharynx to 0.05).
# 0 = the fixed w.
WCOART = float(os.environ.get('SPEAKER_WCOART', '0'))
_WC = {}


def _w_coart(v_target):
    """the w target for a following vowel target (9 params)"""
    T = targets(); key = tuple(np.round(v_target[:7], 4))
    if key in _WC: return _WC[key]
    VS = ['ii', 'ih', 'ey', 'eh', 'ae', 'ah', 'aa', 'oo', 'ow0', 'uh', 'uu', 'ax']
    mean = np.mean([T[v][0:7] for v in VS], 0)
    def amin(y):                                    # the narrowest tract cell behind the lips (static formant model)
        return float(GV.formants(T['A'], y, T['R'])[1][:-3].min())
    base = amin(T['w']); y = T['w'].copy(); sc = 1.0
    while sc > 0.05:
        y = T['w'].copy(); y[0:7] = y[0:7] + sc * WCOART * (np.asarray(v_target[:7]) - mean)
        if amin(y) >= base - 1e-3: break
        sc *= 0.8
    else:
        y = T['w'].copy()
    _WC[key] = y; return y
# phone -> (his sound, cm of his front used: from just behind his constriction's end to the lip opening)
FRONT_PH = {'s': ('11-bass-s', 2.0), 'z': ('11-bass-s', 2.0), 'sh': ('12-schoen-sh', 4.5), 'zh': ('12-schoen-sh', 4.5)}
FRONT_SRC = 0.4      # cm behind the lip opening: the obstacle source (runs/c3 step 1: 0.3-0.5 matches his replica)
FRONT_KSH = float(os.environ.get('SPEAKER_FRONT_KSH', '1'))   # wd1: x the sh / zh front's length (1 = the Dresden man's spoken German 'schoen', lips rounded)
_FRONT = {}


def _front_profile(snd):
    """the Dresden man's sound: (cm behind the lip opening ascending, area cm^2)"""
    if snd not in _FRONT:
        r = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'research', 'runs', 'c3',
                                        'dvtd_s1_%s.json' % snd)))
        xs = np.array(r['x_cm']); A = np.array(r['A_cm2']); back = r['length_cm'] - xs
        o = np.argsort(back); _FRONT[snd] = (back[o], A[o])
    return _FRONT[snd]

REL_FAST = os.environ.get('SPEAKER_REL', '1') == '1'
REL_SMOOTH = os.environ.get('SPEAKER_RELSMOOTH', '1') == '1'   # R27: release decelerates (no corner)
REL_RATE = {'P': 100.0, 'B': 100.0, 'T': 100.0, 'D': 100.0, 'K': 25.0, 'G': 25.0}
VEL_SHUT = os.environ.get('SPEAKER_VELSHUT', '1') == '1'
LEAD = os.environ.get('SPEAKER_LEAD', '1') == '1'
VLEAD = os.environ.get('SPEAKER_VLEAD', '0') == '1'
SCLUST = os.environ.get('SPEAKER_SCLUST', '0') == '1'
FLAP = os.environ.get('SPEAKER_FLAP', '0') == '1'     # d34: American flapping of t / d (0 = off)
FLAPX = os.environ.get('SPEAKER_FLAPX', '0') == '1'   # d108: the flap across a word boundary (needs FLAP; 0 = off)
FLAP_HOLD = 0.025          # s, Zue & Laferriere 1979 (flap durations ~25-30 ms)   # d34: s + voiceless stop share one glottal opening (unaspirated stop)   # d34: a phrase-initial vowel starts with the voice (0 = off)
CLUSTER = os.environ.get('SPEAKER_CLUSTER', '0') == '1'   # R26: same-articulator clusters hand over sequentially
HOLDWIN = os.environ.get('SPEAKER_HOLDWIN', '0') == '1'   # R21: a later consonant on the same articulator takes over
_ART = {**{p: 'lips' for p in ('p', 'b', 'm', 'f', 'v', 'w')},
        **{p: 'tip' for p in ('t', 'd', 'n', 's', 'z', 'th', 'dh', 'sh', 'zh', 'ch', 'jh', 'l', 'r')},
        **{p: 'body' for p in ('k', 'g', 'ng', 'y', 'j')}}   # R7: the first onset before the first vowel (0 = iteration 0's timing)
# M11 (2026-11-04): consonant gesture times MEASURED on rtMRI (USC 75-speaker, 3 men, all VCV lists, surface of tongue /
# lips at fixed columns): movements into a full constriction take 96 ms 10-90 % [48-447] (closing), 120 ms [48-312]
# (opening), peak speed 23 / 19 cm/s. A minimum-jerk path covers 10-90 % in 0.507 of its time, so the whole gesture is
# 0.096 / 0.507 = 0.189 s closing, 0.120 / 0.507 = 0.237 s opening (was CV_TRANS 0.035 s both ways, hand-picked).
# Read speech, not singing (declared). SPEAKER_KIN=0 restores CV_TRANS.
ONSET = float(os.environ.get('SPEAKER_BREATH_RISE', '0.45'))  # s, the breath's rise at a phrase onset (the old engine's
# singer.ONSET; v2.lung's default). 2026-12-05 the user: "the breath Is usually before you sing, not as you start singing"
KIN_MRI = os.environ.get('SPEAKER_KIN', '1') == '1'
KIN_CLOSE, KIN_OPEN = 0.096 / 0.507, 0.120 / 0.507
# Step 4 (st4-a, 2026-11-12; runs/st4): people's lips and tongue are near their PEAK speed at the instant of closure and
# keep moving into the contact (tissue compression; Löfqvist & Gracco 1997 lips, 2002 tongue tip / body): the virtual
# target lies well beyond the wall. Ours for p t d b sat just past it (contact at gesture share 0.95-0.985), so the
# min-jerk path eased into the wall and the gap spent 8-14 ms at 0.01-0.1 cm² (closing rate at contact 0.17 of its peak;
# st4_probe.py plan). SPEAKER_VTGT=1 moves a stop's target out along its own direction so that contact falls at share
# 0.5, the min-jerk path's peak speed (no new number); contact stays anchored on the singer's closure. Default 0.
# Plan revision 9 (runs/s9): the body stops at its target (the posture past the wall was inaudible: vowels -0.001 dB),
# and the gesture time is stretched so that the 10-90 % of the path the body does travel takes the measured (EMA) time
# (min-jerk arithmetic, no new number). st4-a's first form (the posture travelling twice as far, the approach ~2x the
# measured speed) is retired.
STOP_VT = os.environ.get('SPEAKER_VTGT', '0') == '1'
# R25 (2026-11-08): connected-speech gesture times (MOCHA-TIMIT msak0 EMA, M26 / R24): 10-90 % medians close / open,
# lips 40 / 50 ms, tongue tip 50 / 60, tongue body 40 / 60 (M11's slow read VCV: 96 / 120). SPEAKER_KINSRC=ema.
KIN_SRC = os.environ.get('SPEAKER_KINSRC', 'ema')   # R25: default since the ear kept it (11-08)
KIN_EMA = {'lips': (0.040 / 0.507, 0.050 / 0.507), 'tip': (0.050 / 0.507, 0.060 / 0.507), 'body': (0.040 / 0.507, 0.060 / 0.507)}
A_CONTACT = 0.01   # cm^2: the network's closed area (phys A_CLOSED), used to find the moment of contact
VV_TRANS = AR.VV_TRANS
TAIL = AR.TAIL
H_ADD = AR.H_ADD
# d32: h has its own glottal opening (adduction at its middle). h opens the glottis less than f / aspirated stops
# (Frokjaer-Jensen et al., ARIPUC: "the aperture is generally smaller", voice ripple kept between vowels); ours shared the
# voiceless obstruents' 0.35 -> 0.41 cm^2, the jet slowed to ~15 m/s and h sat 20 dB below the men's (-32 vs -10 dB re
# the vowel). Default = H_ADD (as before).
H_ADD_H = float(os.environ.get('SPEAKER_H_ADD', str(AR.H_ADD)))
# d43 (SPEAKER_H_ADDV, off = H_ADD_H): an h between voiced sounds opens the glottis much less than an h after a pause:
# the posterior cricoarytenoid gesture of a word-medial / post-sonorant /h/ is smaller and the folds keep vibrating
# (breathy voice; Hirose & Gay 1972; Loefqvist & McGarr 1987; Frokjaer-Jensen et al.); an initial h starts from the
# breath's open glottis. Singers (NUS, d39_hvoice): h after a voiced sound voiced 1.00, after silence 0.45. With one
# opening (0.9) ours stopped voicing in "home home" (m-h), "road home" (d-h): a 40 ms silent gap ("honk honk", runs/d43).
H_ADDV = float(os.environ.get('SPEAKER_H_ADDV', '0'))
# d32: the w's release (s, whole min-jerk), its own instead of the lips' stop release (EMA). The men's F2 out of a w into
# iy / ih: 20 -> 80 % in 35 ms sung (n 120), 28 spoken; ours ("we") 98. Calibrated through the engine (d32 note). 0 = EMA.
W_REL = float(os.environ.get('SPEAKER_W_REL', '0'))
W_AREA = os.environ.get('SPEAKER_W_AREA', '0') == '1'     # d33: the w's transitions in area, not in parameters
# d33: a stop followed by a sonorant in the same cluster (b r, g r, p l, k w ...) keeps its hold. The release-before-the-
# next-consonant rule (for "boat gently": two closures at different places) cut it to the 20 ms floor: "brown" -> "run",
# "grain" -> "rain" (ASR). Men sung b+r 60 ms, g+r 80, p+r 130, k+r 130 (label, n 72-217); the sonorant's gesture
# overlaps the closure and starts at the release. 0 = the old rule for every following consonant.
STOPSON = os.environ.get('SPEAKER_STOPSON', '0') == '1'
# d39 (SPEAKER_HOMORG): a stop released into a fricative made by the same articulator (d / t + z / s: "words", "its",
# "cats") is one tongue-tip gesture: the closure opens straight into the fricative's channel (as d / t + zh / sh already
# did: the affricate rule), not to an open gap and back (ours: "words can" d held 20 ms, 33 ms open, then a 42 ms z:
# the d was lost and the z had no hiss: heard "wirth"). Browman & Goldstein 1990: same-articulator gestures blend.
HOMORG = os.environ.get('SPEAKER_HOMORG', '0') == '1'
# d59 (SPEAKER_CLOSFRIC, runs/d59): every closure (stop or nasal) released into a fricative made by the same organ hands
# over (task dynamics, as HOMORG's t / d -> s / z): "in sweet" held the n's contact (0.001-0.002 cm^2) through 60 of the
# s's 85 ms, because the n's virtual target (past the wall) and the s's near-closed slit blend past the wall, and only stops
# have a release; the s then burst open like a t ("in tweet", runs/d58). Closure -> closure stays excluded (d39 "antelope").
CLOSFRIC = os.environ.get('SPEAKER_CLOSFRIC', '0') == '1'
_GSTR = json.loads(os.environ.get('SPEAKER_GSTR', '') or '{}')
_FRICS = ('s', 'z', 'sh', 'zh', 'th', 'dh', 'f', 'v')
XART = os.environ.get('SPEAKER_XART', '0') in ('1', '2')       # d49: M11's cluster wait only on the same articulator
XART2 = os.environ.get('SPEAKER_XART', '0') == '2'             # d51: + recoverability (back-to-front clusters start late)
_RANK = {'lips': 0, 'tip': 1, 'body': 2}
XART2_K = float(os.environ.get('SPEAKER_XART2_K', '0.3'))
# d56 (SPEAKER_XART2_KF; empty = XART2_K): the share for a fricative after a fricative (s -> f), refitted on the singers'
# joins with the release lag (d56_fit: 0.2); glides / liquids / stops keep XART2_K (0.2 for them broke "range where",
# "Amazing grace ... sweet" held-out)
XART2_KF = float(os.environ.get('SPEAKER_XART2_KF') or XART2_K)
FRONTINC = os.environ.get('SPEAKER_FRONTINC', '0') == '1'
# d49 (SPEAKER_FRONT_K): the s / z front (C3: the Dresden man's MRI s, channel end 1.5 cm behind his lip opening; spoken
# German) scaled along the tract: the sung men's s is brighter (centroid 6.9-8.1 kHz NUS / GTSinger, 8-11 kHz -3..-6 dB re
# its level; ours 5.2-5.7 kHz, -14..-15: the front cavity's quarter wave). Fitted on sung a-s-a (d42_fricfit); 1 = his.
FRONT_K = float(os.environ.get('SPEAKER_FRONT_K', '1'))      # d49: the sibilant front anchored on the incisors
FFHAND = os.environ.get('SPEAKER_FFHAND', '0') == '1'          # d49: see the fricative-fricative hand-over in build()
HANDOVER = os.environ.get('SPEAKER_HANDOVER', '0') == '1'      # d43: see the hand-over in build()
# d56 (SPEAKER_RTT): release-to-target phasing in back-to-front clusters (Byrd 1996; Chitoran, Goldstein & Byrd 2002):
# the second consonant's constriction becomes as narrow as the first's channel AT the boundary, and the first releases
# from there. XART2's late start plus FFHAND's early release left ~20 ms with no constriction narrow enough to make
# noise ("its fleece": s channel 0.27 cm^2 and lips 0.6 at +20 ms; 2-6 kHz -9 dB, 6-11 kHz -20 vs the singers' +-2).
RTT = os.environ.get('SPEAKER_RTT', '0') == '1'
# d56 (SPEAKER_C1LAG = share of the second's movement time; 0 = off): in a back-to-front fricative pair (s -> f: the noise
# hands over; not into a glide: the held channel muffled the w of "range where", held-out) the first's release waits for the second constriction to form: it starts LAG x the second's tin after the
# boundary (fitted on the singers' joins, d56_fit: their s holds its 2-6 kHz within 1.5 dB to +20 ms, ours opened at 0).
C1LAG = float(os.environ.get('SPEAKER_C1LAG', '0'))
VP_LEAD = AR.VP_LEAD
# SPEAKER_VPT: the velum port's swing time (R29b; default = CV_TRANS, so nothing changes; the velum's own time is not measured)
VP_TRANS = float(os.environ.get('SPEAKER_VPT', CV_TRANS))
# SPEAKER_VPC=1 (R30): centre the swing on the old CV_TRANS swing's midpoint (same port area-time, slower edges); 0 = R29b placement
VP_CENTRE = os.environ.get('SPEAKER_VPC', '0') == '1'
# SPEAKER_VPM=1 (R35): velum swing from MOCHA msak0 EMA (M27 / R34, kind meas, one man, read speech): 10-90 % 0.07 s
# (min-jerk 0.07 / 0.507 s); opening's 90 % at the nasal closure, closing's 10 % at its release
VP_MEAS = os.environ.get('SPEAKER_VPM', '0') == '1'
# d99 (SPEAKER_VPT_OBS, s; unset = VP_TRANS): the velum's rise from a nasal into an obstruent. At CV_TRANS (35 ms, a
# tongue time) it sealed the port while the tongue's slow velar / alveolar release had opened only 0.01 cm^2: the closed
# tract built 3.3 cmH2O in 5 ms and released it as an inserted stop ("song so" -> "song-g so", both voices, older than
# d97). The velum's measured swing (MOCHA EMA, R35: 10-90 % in 70 ms = a 0.139 s min-jerk) keeps it venting through the release.
VP_OBS_T = float(os.environ.get('SPEAKER_VPT_OBS', VP_TRANS))
# d43 (SPEAKER_VPSHIFT, s; 0 = R35's anchor): the velum's lowering before a nasal relative to the oral closure. R35's
# anchor (90 % open at the closure) is read speech (MOCHA EMA); sung vowels stay oral longer before a nasal coda: the
# NUS men's front vowels before m / n lose 26 / 57 Hz of F2 by 85 / 95 % of the vowel, ours 101 / 327 ("range" heard
# "ring", "home" "hung"; runs/d43). Fitted through the engine on that F2 profile.
VP_SHIFT = float(os.environ.get('SPEAKER_VPSHIFT', '0'))
VP_MARGIN = float(os.environ.get('SPEAKER_VPMARGIN', '0'))
CODAL = os.environ.get('SPEAKER_CODAL', '0') == '1'       # d52: a coda l's movement starts at its label
def _vbadj(p):
    # d53: the brain's velum (residual offsets); a relative path is the prototype folder's
    if not p: return {}
    if not os.path.isabs(p): p = os.path.join(os.path.dirname(os.path.abspath(__file__)), p)
    return json.load(open(p))['adj']
VB_ADJ = _vbadj(os.environ.get('SPEAKER_VBADJ', ''))
# d54: the brain's consonant timing (residual): per consonant group a scale of the rules' hold ('hold') and of their
# movement time into / out of it ('tin'); {} = the rules exactly. d54_cbrain.py trains it on whole lines.
CB_GROUP = {'P': 'stop_vl', 'T': 'stop_vl', 'K': 'stop_vl', 'B': 'stop_vd', 'D': 'stop_vd', 'G': 'stop_vd',
            'S': 'sib', 'Z': 'sib', 'SH': 'sib', 'ZH': 'sib', 'F': 'fric', 'V': 'fric', 'TH': 'fric', 'DH': 'fric',
            'M': 'nasal', 'N': 'nasal', 'NG': 'nasal', 'L': 'liquid', 'R': 'liquid', 'W': 'glide', 'Y': 'glide', 'HH': 'h'}
CB = _vbadj(os.environ.get('SPEAKER_CBRAIN', ''))
# d57: the brain's glottis (residual): per voiceless consonant (P T K S SH F TH) a scale of the rules' re-adduction
# time ('readd': GL_READD after a stop's release, FR_READD past a fricative's end) and a shift of the re-adduction's
# start ('shift', s; < 0 earlier). {} = the rules exactly. d57_gbrain.py trains it on the sung men's voice onsets.
GB = _vbadj(os.environ.get('SPEAKER_GBRAIN', ''))
_GBR = GB.get('readd', {}); _GBS = GB.get('shift', {})
VPOBS = os.environ.get('SPEAKER_VPOBS', '0') == '1'
VPOBS_SET = set(os.environ.get('SPEAKER_VPOBS_SET', 'fric,stop,homo,dh').split(','))   # d52: which joins        # d52: port lowering centred on the obstruent's release     # d44: the velum's contact margin (see build())
VP_MAXA = float(os.environ.get('SPEAKER_VPMAXA', '0'))         # d44: a nasal's port area, cm^2 (0 = Story's a_np)
SEAL = os.environ.get('SPEAKER_SEAL', '0') == '1'       # D3 (runs/d3): the velopharyngeal seal during obstruents
VPSON = os.environ.get('SPEAKER_VPSON', '0') == '1'     # d38: velum closes into a glide / liquid after a nasal
SEAL_STOPS = ('p', 'b', 't', 'd', 'k', 'g')
PORT_K = float(os.environ.get('SPEAKER_PORT_K', '1'))     # D6 probe: the nasal port's scale (1 = SV.CONS)
VP_M_T = 0.07 / 0.507
# holds (s): NUS-48E men medians (stops / fricatives / nasals / h), VocalSet row acoustics (r), NUS labels (w, y, l)
HOLD = {'stop_vl': 0.117, 'stop_vd': 0.078, 'fric_vl': 0.131, 'S': 0.177, 'fric_vd': 0.062, 'nasal': 0.090,
        'nasal_coda': 0.109, 'h': 0.083, 'r': 0.0, 'l': 0.104, 'w': 0.128, 'y': 0.162}
# d111 (SPEAKER_HOLD_<KEY>, s): one consonant class's hold set for an experiment (e.g. SPEAKER_HOLD_L 0.055); unset = as above
for _k in list(HOLD):
    if os.environ.get('SPEAKER_HOLD_' + _k.upper()): HOLD[_k] = float(os.environ['SPEAKER_HOLD_' + _k.upper()])
# r: no hold. The singers' 0.118 s is the acoustic half-depth width; a minimum-jerk entry + exit (0.153 + 0.104 s)
# already gives a half-depth width of ~(0.153 + 0.104) / 2 = 0.13 s; a 0.118 s hold on top made it 0.25 s (judge_geo)
TRANS = {'r': (0.153, 0.104)}             # (entry, exit) for r; everything else CV_TRANS both ways
GLIDE_TR = 0.04                           # w / y label durations include their transitions (hand-picked split: flagged)
CODA_K = float(os.environ.get('SPEAKER_CODA_K', '1'))
MAX_CONS = float(os.environ.get('SPEAKER_MAXCONS', '0.5'))   # share of a note its consonants may take (hand-picked: flagged)
# d39 (SPEAKER_MAXCONS 0.74, fitted): NUS sung, consonants between two vowels (d39 cshare.txt, n 1840): on 0.2-0.4 s
# vowel-to-vowel intervals (where the cap binds; n 1031) they take a median 0.41-0.45 and a 90th percentile 0.74-0.75 of
# it, and clusters are NOT compressed there (time / sum of singles 0.95-1.20; 0.74 only below 0.2 s). 0.5 squeezed
# "its fleece" (t s f l) to a third of its singles (l 34 ms vs the singers' fl l 78).
PH = {'B': 'b', 'P': 'p', 'M': 'm', 'F': 'f', 'V': 'v', 'TH': 'th', 'DH': 'dh', 'T': 't', 'D': 'd', 'N': 'n',
      'S': 's', 'Z': 'z', 'L': 'l', 'SH': 'sh', 'ZH': 'zh', 'K': 'k', 'G': 'g', 'NG': 'ng', 'R': 'r', 'Y': 'j',
      'W': 'w', 'HH': 'hh'}
VOWEL = {'AA': 'aa', 'AH': 'ah', 'AX': 'ax', 'UW': 'uu', 'IH': 'ih', 'IY': 'ii', 'EH': 'eh', 'AE': 'ae', 'AO': 'aw', 'UH': 'uh'}
DIPH = {'OW': ('ow0', 'ow1'), 'EY': ('ey', 'ih'), 'AY': ('aa', 'ih'), 'OY': ('aw', 'ih'), 'AW': ('aa', 'uh')}
# D19 (runs/d19): ow and aw from the NUS men's sung paths (25 % -> 90 %): ow 521 / 1109 -> 430 / 1038 (the VocalSet "row"
# glide sat after r: F2 911, 200 Hz back of the men's); aw 701 / 1350 -> 536 / 1152 (was aa -> uh: F2 1083 -> 1040)
NVN = os.environ.get('SPEAKER_NVN', '0') == '1'     # D22: the velum stays lowered between nasals with no obstruent between
# d41 (SPEAKER_NVN=2): between two nasals the velum makes a TROUGH, not a hold: it rises after the first and lowers for the
# second, and when the vowel between is short the two movements overlap and it rises only partway (Bell-Berti & Krakow 1991;
# Kent, Carney & Severeid 1974: the trough deepens with the vowel's length). D22's hold kept the port fully open (1.04 cm^2)
# through "home home on" (m - h - o - m - a - n, 0.8 s): both vowels fully nasal, heard "hung hung round". NVN=2: no fill,
# and every nasal's velum moves at the measured speed (R35: MOCHA EMA, 10-90 % in 70 ms; the 35 ms swings that made D22
# needed were the hand-picked VP_TRANS), so a short gap gives a partial trough by itself.
NVN2 = os.environ.get('SPEAKER_NVN', '0') == '2'
if NVN2: VP_MEAS = True
XOVER = os.environ.get('SPEAKER_XOVER', '0') == '1'     # D19: consonant clusters cross over (no vowel between)
if os.environ.get('SPEAKER_DIPH', '0') == '1':
    DIPH.update({'OW': ('ow0m', 'ow1m'), 'AW': ('aw0', 'aw1')})
# D20 (runs/d20): SPEAKER_DIPH=2: the ends fitted as one path (the posture line between them follows the men's 25-90 %
# path; d19's separately fitted ends passed other vowels mid-glide: "roaeuw", "beAut")
if os.environ.get('SPEAKER_DIPH', '0') == '2':
    DIPH.update({'OW': ('ow0p', 'ow1p'), 'AW': ('aw0p', 'aw1p')})
# D21: SPEAKER_DIPH=3: only aw from the path fit (the user: "down" better; the old ow kept, "row" sounded better with it)
if os.environ.get('SPEAKER_DIPH', '0') == '3':
    DIPH.update({'AW': ('aw0p', 'aw1p')})
# D23 (runs/d23): SPEAKER_VSET=eng: every vowel target refitted to real sung English (men: NUS-48E sung + GTSinger's tenor;
# renders/g_vowels_eng.json); the diphthongs get their own start / end targets from the same singers' 25 / 90 % paths
VSET = os.environ.get('SPEAKER_VSET', '')
if VSET in ('eng', 'low', 'low2'):
    DIPH.update({'OW': ('ow0', 'ow1'), 'EY': ('ey', 'ey1'), 'AY': ('ay0', 'ay1'), 'OY': ('oy0', 'oy1'), 'AW': ('aw0', 'aw1')})
DIPH_GLIDE = os.environ.get('SPEAKER_DIPH', '0') in ('1', '2', '3') or VSET in ('eng', 'low', 'low2')
DIPH_END = ('ow1m', 'aw1', 'ow1p', 'aw1p') + (('ow1', 'ey1', 'ay1', 'oy1') if VSET in ('eng', 'low', 'low2') else ())
# d31 (runs/d31): ow's glide refitted through the engine on a word. The men's sung ow before a non-coronal (m p b l k g f v,
# n 200) falls: F1 / F2 566 / 1113 at 30 % -> 486 / 1025 at 85 % (spoken 963 -> 842); only before t d n and a pause it
# turns up at the end. low2's ow rose (rendered "home" F2 938 -> 1100, like the men's "-own"): d27's engine pass measured
# a held 1 s diphthong and flipped the targets (950 -> 1062). 1 = ow0n -> ow1n (renders/g_ow_d31.json, d31_owfit.py).
OWN = os.environ.get('SPEAKER_OWN', '0') == '1'
USHAPE = int(os.environ.get('SPEAKER_USHAPE', '0'))
if OWN:
    DIPH['OW'] = ('ow0n', 'ow1n'); DIPH_END = DIPH_END + ('ow1n',)
# d34: ey's glide from renders/g_ey_d32.json (d32_eyfit: the sung men's ey, 526 / 1837 at 30 % -> 457 / 2048 at 85 %,
# F1 corrected by the engine's rendered / static offset). Ours started at F1 430 rendered (an /i/-like nucleus: the
# user heard "grace" as "Greece"); ey0n renders ~510. Its F2 stays under the men's (the tongue's reach, d32). 1 = on.
EYN = os.environ.get('SPEAKER_EYN', '0') == '1'
if EYN:
    DIPH['EY'] = ('ey0n', 'ey1n'); DIPH_END = DIPH_END + ('ey1n',)
CARD = {'aa': 'a', 'eh': 'e', 'ii': 'i', 'oo': 'o', 'uu': 'u'}
_T = {}
# /w/ lip opening (cm²). 0.07 (Espy-Wilson 1992 glide relation, as used since slice 1) gave a silent w (R42: −42 dB re vowel,
# men −21; heard "agua"). R43: declared calibration on the sound atlas (isolated a-w-a / i-w-i / u-w-u), checked held-out on the
# R41 lines.
GLIDE_LIB = int(os.environ.get('SPEAKER_GLIDE_LIB', '0'))   # 2: w with a labial-velar shape (d27_wfit)   # D26: w, r targets from the library (runs/d26)
W_LIP = float(os.environ.get('SPEAKER_WLIP', '0.07'))
W_OPEN = float(os.environ.get('SPEAKER_WOPEN', '1'))      # d38: w lip opening scale (1 = as fitted)
# d38 (SPEAKER_WHOLD, s): the w's label length (hold + 2 GLIDE_TR); sung "word(s)" w 145 ms (GTSinger, IQR 110-175). 0 = HOLD['w']
W_HOLD = float(os.environ.get('SPEAKER_WHOLD', '0'))


VIB = os.environ.get('SPEAKER_VIB', '0') == '1'
VIB2 = os.environ.get('SPEAKER_VIB', '0') == '2'
VIB_RATE, VIB_SD = float(os.environ.get('SPEAKER_VIB_RATE', '5.2')), float(os.environ.get('SPEAKER_VIB_SD', '0.20'))     # D23: the NUS men's vibrato on 780 long sung vowels (runs/d21 vibrato_men.json): 5.2 Hz, sd 0.20 st


# d37 (SPEAKER_VIB=2): vibrato as a reflex resonance (Titze, Story, Smith & Long 2002: the laryngeal pitch reflex loop
# is a lightly damped oscillator kept going by neural noise), not a sine. A 2nd-order resonator at VIB2_RATE Hz with
# quality VIB2_Q, driven by white noise, plus a sustained share VIB2_SINE of a sine at the same rate: its rate wanders
# and its depth breathes as real singers' do. Measured on the library's held sung vowels >= 0.7 s (d37_vib.py, men /
# women): rate 5.62 / 5.48 Hz, in-note rate sd 0.77 / 0.85 Hz (a resonator's ~ rate / 2Q -> Q ~ 3.4), depth cv 0.39 /
# 0.45, plateau depth 34 / 31 c where present (20 / 23 % of long notes > 20 c), half depth reached 0.03-0.04 s after
# the vowel's start (IQR 0-0.35 s). Per note (>= VIB2_MIN s) the depth is drawn lognormal (median VIB2_EXT c, sd 0.6 in
# ln) and the onset delay uniform 0-0.2 s, a 0.15 s fade-in; Q / depth / delay tuned so the model's measured statistics
# match the library's (the measure, not the nominal values); seeded by the note's index (renders repeat).
VIB2_RATE = float(os.environ.get('SPEAKER_VIB2_RATE', '5.45')); VIB2_Q = float(os.environ.get('SPEAKER_VIB2_Q', '2.8'))
VIB2_SINE = float(os.environ.get('SPEAKER_VIB2_SINE', '0.3')); VIB2_EXT = float(os.environ.get('SPEAKER_VIB2_EXT', '18'))
VIB2_MIN = float(os.environ.get('SPEAKER_VIB2_MIN', '0.45'))
VIB2_EXT_SD = float(os.environ.get('SPEAKER_VIB2_EXT_SD', '0.6'))     # d76: the depth's spread across notes (sd in ln)
VIB2_DELAY = float(os.environ.get('SPEAKER_VIB2_DELAY', '0.2'))       # d76: the onset delay, uniform 0..this, s


# d38 (SPEAKER_F0SHAPE=1, runs/d38): the note change as singers sing it. Measured on the NUS-48E sung library (d38_f0trans*,
# d38_f0shape): across a voiced consonant half the change is done 23 % into the syllable's first voiced consonant (median
# 32 ms) and all of it by the consonant's middle; across voiceless consonants mostly by the vowel onset (0.86). The mean shape
# (93 changes, aligned on their midpoint, vibrato averaged out): down-steps 10-90 % in ~40 ms with +35 % overshoot and a
# -6 % preparation ~70 ms before; up-steps rise fast to ~80 % and creep the rest over ~200 ms, preparation -20 %. Modelled
# as a 2nd-order response (overshoot -> damping; rise -> natural frequency) plus, for up-steps, a slow first-order part.
# Before: a step at the vowel onset (the onset consonant sung on the previous note). 0 = the step.
F0SHAPE = os.environ.get('SPEAKER_F0SHAPE', '0') == '1'
_VOICED_C = set('w y j l r m n ng b d g v dh z zh jh'.split())


def _so2(t, wn, z):
    """unit step response of a 2nd-order system (underdamped), 0 for t < 0"""
    t = np.maximum(t, 0.0); wd = wn * np.sqrt(1 - z * z)
    r = 1 - np.exp(-z * wn * t) * (np.cos(wd * t) + z / np.sqrt(1 - z * z) * np.sin(wd * t))
    return np.where(t > 0, r, 0.0)


def _f0_resp(up):
    """-> (r(t) as a function, its 50 % crossing time): the measured mean shapes"""
    ts = np.arange(0, 0.6, 0.0005)
    def rise(fn):                         # 10-90 % time of a response function
        y = fn(ts); return ts[np.argmax(y >= 0.9)] - ts[np.argmax(y >= 0.1)]
    if up:
        z = 0.7; wn = 50.0
        for _ in range(40):               # fast part: its own 10-90 % in 40 ms
            wn *= rise(lambda t: _so2(t, wn, z)) / 0.040
        fn = lambda t: 0.78 * _so2(t, wn, z) + 0.22 * np.where(t > 0, 1 - np.exp(-np.maximum(t, 0) / 0.10), 0.0)
    else:
        os_ = 0.35; z = -np.log(os_) / np.sqrt(np.pi ** 2 + np.log(os_) ** 2); wn = 50.0
        for _ in range(40):
            wn *= rise(lambda t: _so2(t, wn, z)) / 0.040
        fn = lambda t: _so2(t, wn, z)
    c50 = ts[np.argmax(fn(ts) >= 0.5)]
    return fn, c50


# d47 (SPEAKER_F0SHAPE2=1): the note change re-fitted on 4 300 changes (NUS men + GTSinger tenor, d47_trans.py): the
# pitch carries over from the previous note and moves at the voice's own speed — falls fast and early, half done
# ~110 ms before the new vowel (in the consonant), 10-90 % in ~50 ms, overshoot 33 / 17 / 12 / 8 % of the step for
# 50-150 / 150-250 / 250-400 / 400+ c; rises slow and late, half done at the vowel onset, 10-90 % in 120-170 ms,
# overshoot 24 / 11 / 5 / 1 % (Xu & Sun 2002: rises slower than falls). d38's placement (on the onset consonant) and
# its 40 ms responses made falls ~80 ms late with twice the overshoot and rises 3x too fast. Each change: a 2nd-order
# response with damping from the overshoot and natural frequency from the 10-90 % time, its 50 % point placed at the
# measured time re the vowel onset (never before the previous vowel's first 50 ms). Plus fresh starts (F0FRESH): the
# first vowel after a rest starts off the note by an offset drawn from the singers' (deciles -198 / -114 / -67 / -36 /
# -14 / 0 / 13 / 30 / 61 c) and relaxes with tau F0FRESH_TAU (settling median 40 ms, p90 0.16 s).
F0SHAPE2 = os.environ.get('SPEAKER_F0SHAPE2', '0') == '1'
F0FRESH = os.environ.get('SPEAKER_F0FRESH', '0') == '1'
F0FRESH_TAU = float(os.environ.get('SPEAKER_F0FRESH_TAU', '0.04'))
_FRESH_Q = np.array([-260.0, -198, -114, -67, -36, -14, 0, 13, 30, 61, 120])
_F2_T50 = {False: (-0.118, -0.106, -0.115, -0.078), True: (-0.016, -0.004, -0.003, -0.007)}
_F2_DUR = {False: (0.065, 0.045, 0.050, 0.055), True: (0.155, 0.120, 0.170, 0.145)}
_F2_OVR = {False: (0.33, 0.17, 0.12, 0.08), True: (0.24, 0.11, 0.05, 0.01)}
_F2_CACHE = {}
_F2_ADJ = __import__('json').loads(os.environ.get('SPEAKER_F0SHAPE2_ADJ', '{}'))   # {'t50_up_j': s, 'dur_up_j': x}


def _f2_resp(os_, dur):
    """2nd-order step response with overshoot os_ and 10-90 % time dur -> (fn, its 50 % time)"""
    key = (round(os_, 3), round(dur, 3))
    if key in _F2_CACHE: return _F2_CACHE[key]
    ts = np.arange(0, 0.8, 0.0005); os_ = max(os_, 0.005)
    z = -np.log(os_) / np.sqrt(np.pi ** 2 + np.log(os_) ** 2); z = min(z, 0.95); wn = 40.0
    for _ in range(40):
        y = _so2(ts, wn, z); r = ts[np.argmax(y >= 0.9)] - ts[np.argmax(y >= 0.1)]; wn *= r / dur
    fn = lambda t, wn=wn, z=z: _so2(t, wn, z)
    out = (fn, ts[np.argmax(fn(ts) >= 0.5)]); _F2_CACHE[key] = out
    return out


def note_f0_2(notes, nf, cps, vt=None):
    tt = np.arange(nf) / cps
    st = np.r_[0.0, np.cumsum([d for _, d in notes])][:-1]
    mid = np.array([float(m) for m, _ in notes])
    y = np.full(nf, mid[0])
    for k in range(1, len(notes)):
        d = mid[k] - mid[k - 1]
        if d == 0 or mid[k] <= 0 or mid[k - 1] <= 0: continue
        up = d > 0; j = int(np.digitize(abs(d) * 100, [150, 250, 400]))
        fn, c50 = _f2_resp(_F2_OVR[up][j], _F2_DUR[up][j] * _F2_ADJ.get('dur_%d_%d' % (up, j), 1.0))
        t50 = max(st[k] + _F2_T50[up][j] + _F2_ADJ.get('t50_%d_%d' % (up, j), 0.0), st[k - 1] + (0.05 if k > 1 else 0.40))
        prep = (0.20 if up else 0.06) * np.exp(-((tt - (t50 - 0.07)) / 0.035) ** 2)      # d38's measured preparation
        y = y + d * (fn(tt - (t50 - c50)) - prep)
    if F0FRESH:
        for k in range(len(notes)):
            if k == 0 or mid[k - 1] <= 0:
                seed = int(sum((i + 1) * 131 * (int(round(m * 10)) + 1) * (1 + int(round(dd * 100))) for i, (m, dd) in enumerate(notes)))
                rng = np.random.default_rng([4700, k, seed % (2 ** 31)])   # per line and note (was one draw for every line)
                D = np.interp(rng.uniform(0, 10), np.arange(11), _FRESH_Q) / 100.0          # semitones
                t0 = (vt[0][0] if vt else st[k] + 0.36) if k == 0 else st[k]   # the first note carries the lead-in
                y = y + D * np.where(tt >= t0 - 0.03, np.exp(-np.maximum(tt - t0, 0.0) / F0FRESH_TAU), 0.0)
    return 440.0 * 2 ** ((y - 69) / 12)


def note_f0(notes, events, nf, cps, sylls=None):
    """d38: the score's pitch (Hz per control frame) with each note change placed and shaped as the library singers do.
    notes [(midi, dur)] back to back from t = 0 (vowel onsets = note starts); events [(kind, ph, a, b, P)]; sylls: the
    build's syllables (their onsets say which consonants before a note change belong to the new syllable; None = all
    touching ones)"""
    tt = np.arange(nf) / cps
    st = np.r_[0.0, np.cumsum([d for _, d in notes])][:-1]
    mid = np.array([float(m) for m, _ in notes])
    y = np.full(nf, mid[0])        # the first note; each change is added as its own shaped response
    ev = sorted([(a, b, ph) for _, ph, a, b, _p in events if b > a], key=lambda e: e[0])
    R = {True: _f0_resp(True), False: _f0_resp(False)}
    for k in range(1, len(notes)):
        d = mid[k] - mid[k - 1]
        if d == 0: continue
        T = st[k]
        chain = [e for e in ev if abs(e[1] - T) < 0.006]                 # the onset consonants ending on the note change
        n_on = None
        if sylls is not None and k < len(sylls):
            n_on = len([q for p_ in sylls[k][2] for q in AR.AFFRIC.get(p_, [p_])])
        while chain and (n_on is None or len(chain) < n_on):
            prev = [e for e in ev if abs(e[1] - chain[0][0]) < 0.006 and e not in chain]
            if not prev: break
            chain.insert(0, prev[0])
        if n_on == 0: chain = []
        vo = [e for e in chain if e[2] in _VOICED_C]
        if vo: t50 = vo[0][0] + 0.23 * (vo[0][1] - vo[0][0])
        elif chain: t50 = T - 0.02
        else: t50 = T
        t50 = max(t50, st[k - 1] + 0.05)
        fn, c50 = R[d > 0]
        t0 = t50 - c50
        prep = PREP_K * (0.20 if d > 0 else 0.06) * np.exp(-((tt - (t50 - 0.07 - PREP_DT)) / 0.035) ** 2)
        r_ = fn(tt - t0)
        if OVS_K != 1.0: r_ = r_ + (OVS_K - 1.0) * np.maximum(r_ - 1.0, 0.0)
        if OVS_P > 0:
            # lr1: a pass beyond the new note after the vowel's onset, peaking 130 ms in (real Row: 133 / 145 ms), its size
            # OVS_P of the step (Saitou and Goto 2009: 11-18 % of the interval)
            u = np.maximum(tt - T, 0.0) / 0.13; r_ = r_ + OVS_P * u * np.exp(1.0 - u)
        y = y + d * (r_ - prep)
    return 440.0 * 2 ** ((y - 69) / 12)


# lr1 (2026-12-09), the literature's F0 fluctuations (Saitou et al. 2005: overshoot the largest effect on naturalness;
# preparation; fine fluctuation above 10 Hz), measured on VocalSet Row against ours (lr1/factors.txt): overshoot 56 /
# 52 cents real (men / women) vs ours 31 / 27; preparation 32 / 36 vs 15 / 16; fine fluctuation 5.0 / 6.3 cents vs 3.5 /
# 3.4. Off by default (1, 1, 0).
OVS_K = float(os.environ.get('SPEAKER_OVS_K', '1'))       # the part of a note change's response past the new note, x k
PREP_K = float(os.environ.get('SPEAKER_PREP_K', '1'))     # the dip before a note change, x k
FINE_C = float(os.environ.get('SPEAKER_FINE_C', '0'))     # added fine fluctuation, 10-20 Hz, sd in cents
OVS_P = float(os.environ.get('SPEAKER_OVS_P', '0'))       # an added overshoot bump, its peak as a share of the step (the
                                                          # d38 rise response has none: OVS_K alone scales nothing there)
PREP_DT = float(os.environ.get('SPEAKER_PREP_DT', '0'))   # the preparation dip moved earlier by this (s): ours falls in the
                                                          # consonant, the real one in the vowel before


def fine_fluct(f0, cps):
    """irregular pitch fluctuation above 10 Hz (Saitou et al. 2005, after Akagi and Kitakaze), FINE_C cents sd; fixed
    seed, the same song fluctuates the same way"""
    if FINE_C <= 0: return f0
    from scipy.signal import butter, sosfiltfilt
    n = len(f0); w = np.random.default_rng(77).standard_normal(n + 400)
    hi = min(20.0, 0.45 * cps); w = sosfiltfilt(butter(2, [10.0, hi], 'band', fs=cps, output='sos'), w)[200:200 + n]
    w = w / (w.std() + 1e-12) * FINE_C / 1200.0
    return np.asarray(f0, float) * 2 ** w


def vibrato2(f0, notes, cps):
    tt = np.arange(len(f0)) / cps; c = np.zeros(len(f0)); t = 0.0
    w = 2 * np.pi * VIB2_RATE; dt = 1.0 / cps
    for i, (m, d) in enumerate(notes):
        if d >= VIB2_MIN:
            rng = np.random.default_rng(1000 + i)
            s_ = np.where((tt >= t) & (tt < t + d))[0]; n = len(s_)
            # resonator x'' + (w / Q) x' + w^2 x = noise, semi-implicit Euler at the frame rate (cps >= 100 >> 5.5 Hz)
            x = 0.0; v = 0.0; out = np.zeros(n); nz = rng.standard_normal(n)
            for k in range(n):
                v += dt * (-(w / VIB2_Q) * v - w * w * x + nz[k] * w * w * 0.5)
                x += dt * v; out[k] = x
            u = tt[s_] - t
            out = out / (np.std(out[n // 3:]) + 1e-9)                           # unit rms (sustained part)
            sine = np.sqrt(2) * np.sin(2 * np.pi * VIB2_RATE * u + rng.uniform(0, 2 * np.pi))
            sig = np.sqrt(1 - VIB2_SINE ** 2) * out + VIB2_SINE * sine          # rms 1
            ext = VIB2_EXT * np.exp(VIB2_EXT_SD * rng.standard_normal())               # half peak-to-peak, cents
            dl = rng.uniform(0.0, 0.2) * (VIB2_DELAY / 0.2)
            g = np.clip((u - dl) / 0.15, 0, 1); g = 0.5 - 0.5 * np.cos(np.pi * g)
            g *= np.clip((t + d - tt[s_]) / 0.08, 0, 1)                         # settle before the next note
            c[s_] = g * ext / np.sqrt(2) * sig                                   # rms = ext / sqrt 2 (a sine's)
        t += d
    return f0 * 2 ** (c / 1200)


# d40 (SPEAKER_ORGANIC = "PU,DU,PD,DD,TAU,SW,TW"; off when empty): the per-note pitch attack and wander of real singers.
# NUS men (1933 vowels, d40_organic.py): every note is different. A share of notes is attacked from below and slides up
# (10 % start >= 126 c flat, on rising, repeated AND falling steps alike), a share from above, and the pitch wanders
# slowly (7.9 c, IQR 4.6-14.6); start and slope go together (r -0.75). Ours: on the note, flat (start p10 -35 c, trend
# IQR -18..+30 c/s vs -37..+133). Per note: from below with probability PU (-DU x lognormal(0, 0.7)), from above with PD
# (+DD x lognormal), relaxing with TAU; its onset smoothed over 60 ms around 30 ms before the vowel. Wander: an OU process
# (time constant TW, sd SW) through the line. All seven fitted to the singers' quantiles of start / trend / drift under
# the same measure (d40_scoopfit2.py). Seeded by the line: renders repeat.
_org = os.environ.get('SPEAKER_ORGANIC', '')
ORG = tuple(float(v) for v in _org.split(',')) if _org else None
ORG_ARRIVE = float(os.environ.get('SPEAKER_ORG_ARRIVE', '0'))   # d46: see organic_pitch()


def organic_pitch(f0, notes, vt, cps):
    if ORG is None: return f0
    if len(ORG) == 11:
        # d41: the attack conditioned on the step from the previous note (rise >= 50 c / repeat / fall <= -50 c): NUS men
        # attack 27-28 % of notes after a rise from >= 60 c below, 17 % repeats, 11-13 % after a fall (the pitch rises
        # more slowly than it falls: Sundberg 1979; Xu & Sun 2002). "PUr,DUr,PUs,DUs,PUf,DUf,PD,DD,TAU,SW,TW" fitted
        # per class to the singers' quantiles (d41_scoopfit.py).
        PUc = (ORG[0], ORG[2], ORG[4]); DUc = (ORG[1], ORG[3], ORG[5]); PD, DD, TAU, SW, TW = ORG[6:]
    else:
        PU, DU, PD, DD, TAU, SW, TW = ORG; PUc = (PU, PU, PU); DUc = (DU, DU, DU)
    nf = len(f0); t = np.arange(nf) / cps; c = np.zeros(nf)
    rng = np.random.default_rng(abs(hash(tuple(round(float(d), 3) for m, d in notes) + tuple(m for m, d in notes))) % (2 ** 32))
    st = np.cumsum([0.0] + [d for m, d in notes])[:-1]; vts = sorted(v for v, _ in vt)
    for k_, a_ in enumerate(st):
        tv = next((v for v in vts if v >= a_ - 1e-6), None)
        if tv is None: continue
        step = 100.0 * (notes[k_][0] - notes[k_ - 1][0]) if k_ > 0 else 0.0
        c_ = 0 if step >= 50 else (2 if step <= -50 else 1)
        u = rng.random(); g = np.exp(0.7 * rng.standard_normal())
        D = -DUc[c_] * g if u < PUc[c_] else (DD * g if u < PUc[c_] + PD else 0.0)
        if D == 0.0: continue
        t0 = tv - 0.06; on = np.clip((t - t0) / 0.06, 0, 1); on = on * on * on * (10 - 15 * on + 6 * on * on)
        tau_ = TAU
        if ORG_ARRIVE > 0:
            # d46 (SPEAKER_ORG_ARRIVE = k): a singer aims to be on the note by a share of it: the attack has decayed to
            # e^-3 (5 %) by k x the note's length. With one tau (0.23 s) the attack on a short note never arrived: "home
            # home on" sat 235 c flat through its middle, "how" 91 c (singers' vowel middles > 100 c off: 4 %,
            # GTSinger tenor; their settling median 50-70 ms, p90 0.23-0.26 s, NUS + GTSinger; runs/d46)
            tau_ = min(TAU, ORG_ARRIVE * notes[k_][1] / 3.0)
        c += D * on * np.exp(-np.maximum(t - tv + 0.03, 0.0) / tau_)
    if SW > 0:
        a = np.exp(-1.0 / (cps * TW)); w = np.zeros(nf); n = rng.standard_normal(nf); w[0] = SW * n[0]
        for k in range(1, nf): w[k] = a * w[k - 1] + SW * np.sqrt(1 - a * a) * n[k]
        c += w
    return np.where(f0 > 0, f0 * 2 ** (c / 1200.0), f0)


def vibrato(f0, notes, cps, delay=0.15, ramp=0.25, min_note=0.4):
    """D23: the men's vibrato on the written pitch: a 5.2 Hz sine of sd 0.20 st (amplitude 0.28 st) on notes of at least
    0.4 s, fading in over 0.25 s after 0.15 s (onset not measured: flagged), continuous phase within a note"""
    if VIB2: return vibrato2(f0, notes, cps)
    if not VIB: return f0
    tt = np.arange(len(f0)) / cps; st = np.zeros(len(f0)); t = 0.0
    for m, d in notes:
        if d >= min_note:
            s_ = (tt >= t) & (tt < t + d); u = tt[s_] - t
            g = np.clip((u - delay) / ramp, 0, 1); g = 0.5 - 0.5 * np.cos(np.pi * g)
            st[s_] = np.sqrt(2) * VIB_SD * g * np.sin(2 * np.pi * VIB_RATE * u)
        t += d
    return f0 * 2 ** (st / 12)


R_LIGHT = float(os.environ.get('SPEAKER_R_LIGHT', '0'))     # d77: the r's posture toward ah by this share (0 = off)
YHOLD_K = float(os.environ.get('SPEAKER_YHOLD_K', '1'))     # d77: the y's hold x this (1 = off)
Y_CARRY = float(os.environ.get('SPEAKER_Y_CARRY', '0'))     # d77: the vowel after y keeps this share of the y's tongue


def targets():
    if not _T:
        G = json.load(open(os.path.join(REN, 'g_vowels.json')))['male']
        M = json.load(open(os.path.join(REN, 'g_vowels_more.json')))
        C = json.load(open(os.path.join(REN, 'g_cons.json')))
        for v, c in CARD.items(): _T[v] = np.array(G[c]['x'])
        for v, r in M.items(): _T[v] = np.array(r['x'])
        if VSET in ('eng', 'low', 'low2'):     # D27: 'low' = refitted to the men at F0 <= 180 Hz (g_vowels_low.json)
            E = json.load(open(os.path.join(REN, 'g_vowels_%s.json' % VSET)))
            for v, r in E.items(): _T[v] = np.array(r['x'])
        if USHAPE:
            # d32 (runs/d32): uu and w fitted to formants AND Story et al.'s MRI /u/ shape (d32_shape.py): a front cavity
            # behind the lips and a velar constriction, where the formant-only fits pinched the front 3 cm behind the lips
            # (0.09-0.19 cm^2, the place of an l) and left the velum open. 1 = uu and w; 2 = w only.
            Dsh = json.load(open(os.path.join(REN, 'g_shape_d32.json')))
            if USHAPE == 1: _T['uu'] = np.array(Dsh[os.environ.get('SPEAKER_USHAPE_U', 'uu_s0.3c')]['x'])
        if OWN and os.path.exists(os.path.join(REN, 'g_ow_d31.json')):
            for v, r in json.load(open(os.path.join(REN, 'g_ow_d31.json'))).items(): _T[v] = np.array(r['x'])
        if EYN:
            for v, r in json.load(open(os.path.join(REN, 'g_ey_d32.json'))).items(): _T[v] = np.array(r['x'])
        _T['r'] = np.array(C['r']['x']); _T['j'] = np.array(C['j']['x'])
        if os.environ.get('SPEAKER_VOPEN', '0') == '1' and os.path.exists(os.path.join(REN, os.environ.get('SPEAKER_VOPEN_FILE', 'g_open_d37.json'))):
            # d37 (least effort): the o-family targets refitted to their own formants with the pharynx >= the epilarynx's
            # 0.30 cm^2 (they pinched it to 0.18-0.27 for no articulatory reason; d37_vopen.py). Applied after the d31 / d32
            # sets below via _VOPEN (see the end of targets()).
            pass
        if 'er_d37' in C: _T['er'] = np.array(C['er_d37']['x'])   # d37: the r-coloured vowel (used with SPEAKER_ERV)
        # d66 (SPEAKER_ERFIT=d66): the er refitted to the published men's er / ah ratios (Hillenbrand et al. 1995) in our body:
        # F 431 / 1384 / 1620 (d37's 2008 F3 target was an LPC merge of F2 / F3; "words" sang "woods", runs/d66)
        if os.environ.get('SPEAKER_ERFIT', '') == 'd66' and 'er_d66' in C: _T['er'] = np.array(C['er_d66']['x'])
        if os.environ.get('SPEAKER_JOPEN', '0') == '1':      # d37: the same j formants with the palatal channel 0.243 -> 0.300 cm^2
            _T['j'] = np.array(C['j_open']['x'])
        w = _T['uu'].copy(); w[7] = GC.h_lips(W_LIP); _T['w'] = w
        if GLIDE_LIB:     # D26: w and r fitted to the library's men's formants (d26_fit)
            _T['w'] = np.array(C[{1: 'w_lib', 2: 'w_lib2', 3: 'w_lib3', 4: 'w_lib4', 5: 'w_prot5', 8: 'w_prot8', 11: 'w_prot11'}[GLIDE_LIB]]['x']); _T['r'] = np.array(C['r_lib']['x'])
            if os.environ.get('SPEAKER_ROPEN', '0') == '1':
                # d37: the same r formants (409 / 1098 / 1497 Hz) with the channel >= 0.30 cm^2 (the D26 fit reached them at
                # 0.09, needlessly: the library men's sung r is -0.8 dB re its vowel, ours -9.5; d37_cons.py)
                _T['r'] = np.array(C['r_lib_open']['x'])
            if os.environ.get('SPEAKER_W_KEY'):                 # d30: any fitted w by its g_cons.json key (experiments)
                _T['w'] = np.array(C[os.environ['SPEAKER_W_KEY']]['x'])
        if USHAPE:                                          # d32: the MRI-shaped w (after GLIDE_LIB / W_KEY)
            _T['w'] = np.array(json.load(open(os.path.join(REN, 'g_shape_d32.json')))[os.environ.get('SPEAKER_USHAPE_W', 'w_s30')]['x'])
        if W_OPEN != 1.0:
            # d38 (SPEAKER_WOPEN): the w's lip opening (height) x W_OPEN. Real singers' w in "word(s)" (GTSinger n 52) sits
            # -2.5 dB under its vowel (300-3000 Hz), ours -8.7 dB: our w is narrower than sung ones. Calibrated on that level.
            _T['w'] = _T['w'].copy(); _T['w'][7] = _T['w'][7] * W_OPEN
        if R_LIGHT > 0:
            # d77 (runs/d77): singers' r is light. VocalSet's men singing "Row row row" dip F3 to ~0.85 of the vowel's
            # (r 1900-2100 Hz); ours to ~0.61-0.71 (1550). The r's posture moved toward the neutral ah by R_LIGHT
            # (a weaker bunching / retroflexion: undershoot of the constriction), fitted with its timing (d77_search.py).
            _T['r'] = _T['r'] + R_LIGHT * (_T['ah'] - _T['r'])
        _T['R'] = json.load(open(os.path.join(REN, 'g_vowels.json')))['R']
        _T['A'] = GTR.anatomy(GV.REF)
        if os.environ.get('SPEAKER_VFIT40', '0') == '1' and os.path.exists(os.path.join(REN, 'g_vowels_d40.json')):
            # d40 (d40_vfit.py): the men's vowel postures refitted to the NUS men's sung vowel quality at our body's size
            # (their F1-F3 x 0.911, our median F2 / F3 ratio: uniform tract-length scaling, Nearey). Ours were ~10 % more
            # closed in F1 on top of the size (ah 479 vs 547, ow end 376 vs 410, ey end 344 vs 365, iy 293 vs 334 Hz):
            # "Home home on the range" heard as "hung hung ... ring". Corrected through the engine on the suite lines.
            for k_, r_ in json.load(open(os.path.join(REN, 'g_vowels_d40.json'))).items():
                if not k_.startswith('_') and k_ in _T: _T[k_] = np.array(r_['x'])
        if os.environ.get('SPEAKER_VFIT48', '0') == '1' and os.path.exists(os.path.join(REN, 'g_vowels_d48.json')):
            # d48: a second engine-corrected pass (S kept at 0.911, d40's rule) for the vowel ends d40 left short: ow's end
            # F2 +101 Hz over the size-scaled singers ("home" toward "hung"), ey's end -125, iy -113 (d40_vours on D48F)
            for k_, r_ in json.load(open(os.path.join(REN, 'g_vowels_d48.json'))).items():
                if not k_.startswith('_') and k_ in _T: _T[k_] = np.array(r_['x'])
        if os.environ.get('SPEAKER_FEMV', '0') == '1' and os.path.exists(os.path.join(REN, 'g_vowels_fem_d37.json')):
            # d37: the woman's own vowel postures (d37_ffit.py: fitted in her anatomy to the library women's sung F1 / F2;
            # her front vowels' F2 had come out 2-3 st under theirs with the man's postures), along the voice axis: a
            # voice at s takes the man's posture + s x (hers - his) (alto 0.6, soprano 1). ii keeps his (hers could not
            # reach their F2 in this anatomy)
            import v2 as _v2
            s_ = float(np.clip(_v2.VOICE_T, 0.0, 1.0)) * float(os.environ.get('SPEAKER_FEMV_K', '1'))
            if s_ > 0:
                for k_, r_ in json.load(open(os.path.join(REN, 'g_vowels_fem_d37.json'))).items():
                    if k_ in _T: _T[k_] = _T[k_] + s_ * (np.array(r_['x']) - _T[k_])
        _vx = os.environ.get('SPEAKER_VOWX', '')
        if _vx and not os.path.isabs(_vx): _vx = os.path.join(os.path.dirname(os.path.abspath(__file__)), _vx)
        if _vx and os.path.exists(_vx):
            # d97 (runs/d97): the man's (both voices' base) postures for named vowels, refitted (uu, oo: rounded with the
            # larynx lowered with the lips' protrusion, SPEAKER_RNDLAR); her own (SPEAKER_FEMV84) still replaces them for her
            for k_, r_ in json.load(open(_vx)).items():
                if k_ in _T: _T[k_] = np.array(r_['x'])
        _fv = os.environ.get('SPEAKER_FEMV84', '')
        if _fv and not os.path.isabs(_fv): _fv = os.path.join(os.path.dirname(os.path.abspath(__file__)), _fv)
        if _fv and os.path.exists(_fv):
            # d84 (runs/d84): her own postures for a e i o u (aa eh ii oo uu), fitted in her anatomy to VocalSet's women
            # (CC BY 4.0) with the engine's miss corrected; along the voice axis as FEMV (the man unchanged)
            import v2 as _v2
            s_ = float(np.clip(_v2.VOICE_T, 0.0, 1.0))
            if s_ > 0:
                for k_, r_ in json.load(open(_fv)).items():
                    if k_ in _T: _T[k_] = _T[k_] + s_ * (np.array(r_['x']) - _T[k_])
        if os.environ.get('SPEAKER_VOPEN', '0') == '1' and os.path.exists(os.path.join(REN, os.environ.get('SPEAKER_VOPEN_FILE', 'g_open_d37.json'))):
            skip_ = os.environ.get('SPEAKER_VOPEN_SKIP', '').split()     # d49: keys d40's size fit owns (VOPEN overwrote them)
            for k_, r_ in json.load(open(os.path.join(REN, os.environ.get('SPEAKER_VOPEN_FILE', 'g_open_d37.json')))).items():   # d110: SPEAKER_VOPEN_FILE = another refit (default as before)
                if k_ in _T and k_ not in skip_: _T[k_] = np.array(r_['x'])
        _sx = os.environ.get('SPEAKER_SINGX', '')
        if _sx and not os.path.isabs(_sx): _sx = os.path.join(os.path.dirname(os.path.abspath(__file__)), _sx)
        if _sx and os.path.exists(_sx):
            # d112 (SPEAKER_SINGX, off): the man's vowels refitted with a singer's posture (the lower pharynx >= 6 x the
            # epilarynx); applied last, but her own postures (SPEAKER_FEMV84) stay hers
            import v2 as _v2
            _her = set(json.load(open(_fv)).keys()) if (_fv and os.path.exists(_fv) and float(np.clip(_v2.VOICE_T, 0.0, 1.0)) > 0) else set()
            for k_, r_ in json.load(open(_sx)).items():
                if k_ in _T and k_ not in _her: _T[k_] = np.array(r_['x'])
        for end_ in 'FM':
            # wd2 (SPEAKER_POSTX_F / _M, off): the last word on named postures, hers / his, from a search toward real singers (runs/wd2); by the voice
            # axis, and SPEAKER_POSTX_K of the way (0 = today, 1 = all) for listening ladders
            _px = os.environ.get('SPEAKER_POSTX_' + end_, '')
            if _px and not os.path.isabs(_px): _px = os.path.join(os.path.dirname(os.path.abspath(__file__)), _px)
            if _px and os.path.exists(_px):
                import v2 as _v2
                s_ = float(np.clip(_v2.VOICE_T, 0.0, 1.0)); s_ = (s_ if end_ == 'F' else 1.0 - s_) * float(os.environ.get('SPEAKER_POSTX_K', '1'))
                if s_ > 0:
                    for k_, r_ in json.load(open(_px)).items():
                        if k_ in _T: _T[k_] = _T[k_] + s_ * (np.array(r_['x']) - _T[k_])
    return _T


def kind(ph, coda=False):
    if CB.get('hold'):
        k_, h_ = _kind(ph, coda); return k_, h_ * float(CB['hold'].get(CB_GROUP.get(ph, ''), 1.0))
    return _kind(ph, coda)


def _kind(ph, coda=False):
    if ph in ('P', 'T', 'K'): return 'stop', HOLD['stop_vl']
    if ph in ('B', 'D', 'G'): return 'stop', HOLD['stop_vd']
    if ph == 'S': return 'fric', HOLD['S']
    if ph in ('F', 'TH', 'SH'): return 'fric', HOLD['fric_vl']
    if ph in ('V', 'DH', 'Z', 'ZH'):
        # d51 (SPEAKER_VFHOLD): each voiced fricative its own sung hold (NUS / GTSinger men medians: z 85 / 101, v 80 / 70,
        # dh 59 / 50, zh 92 / 90 ms). The pooled 62 ms is the frequent dh of "the": our z's ran 30-60 ms against the
        # singers' 90-110 and never built their hiss (-23..-25 dB re vowels vs -17..-20; runs/d51)
        return 'fric', (VF_HOLD[ph] if VFHOLD else HOLD['fric_vd'])
    if ph in ('M', 'N', 'NG'): return 'nasal', HOLD['nasal_coda' if coda else 'nasal']
    if ph == 'HH': return 'h', HOLD['h']
    if ph == 'R': return 'liquid', HOLD['r']
    if ph == 'L': return 'liquid', HOLD['l']
    if ph == 'W': return 'glide', (W_HOLD if W_HOLD > 0 else HOLD['w']) - 2 * GLIDE_TR
    if ph == 'Y': return 'glide', HOLD['y'] * YHOLD_K - 2 * GLIDE_TR
    raise KeyError(ph)


VNAS = float(os.environ.get('SPEAKER_VNAS', '0'))
VNAS_LEVEL = os.environ.get('SPEAKER_VNAS_LEVEL', '1') == '1'   # d51: the singers' level-ish profile (0 = a plain ramp)               # d51: coarticulatory nasal port in vowels (cm^2)
OWL = os.environ.get('SPEAKER_OWL', '0') == '1'                 # d51: no o off-glide before a coda l
VFHOLD = os.environ.get('SPEAKER_VFHOLD', '0') == '1'
VF_HOLD = {'Z': 0.093, 'V': 0.075, 'DH': 0.055, 'ZH': 0.091}
DARKL = os.environ.get('SPEAKER_DARKL', '0') == '1'   # D27: coda l velarized (d27_darkl)
_CODA_L = []
# d39 (SPEAKER_VINPHASE): the vowel's movement starts with its syllable's onset gesture (in-phase CV onsets: Browman &
# Goldstein 1992, Nam et al. 2012 TADA; Lofqvist & Gracco 1999: the vowel movement runs during the consonant). 'h' = only
# for an h onset: h has no oral gesture of its own, it is the voiceless / breathy start of its vowel, so the tongue goes to
# the vowel during the h (ours held the previous vowel's posture through the h and moved at its end: "Mary had" kept /i/'s
# 0.15 cm^2 palatal constriction, the h's open glottis built 4.5 cmH2O behind it and the move released it like a stop:
# the click). 'all' = every onset (research d38 step 4). '' = off (the hand-over centred on the vowel onset, as before).
VINPHASE = os.environ.get('SPEAKER_VINPHASE', '')
# the vowel's movement time when it starts with an onset consonant's approach ('all'): one minimum-jerk move fitted to the
# NUS singers' F2 share across a stop (d38 vvshare.txt, n 135: 0.15-0.23 at the consonant's start, 0.70 at the release,
# 0.95 50 ms later; C 89 ms): starting with the approach (EMA ~0.08-0.10 s before contact), 0.28 s gives 0.26 / 0.75 / 0.95.
# Fitted (one number, three points). An h keeps VV_TRANS: it has no approach of its own and its vowel is reached in it.
VV_IN = float(os.environ.get('SPEAKER_VVIN', '0.28'))
# d41 (SPEAKER_VVO = T s; 0 = off): Ohman's (1966) V-C-V: the tongue body moves from one vowel to the next ACROSS the
# consonant, slowly, and the consonant's constriction rides on it at its own speed. Singers' F2 bends toward the next
# consonant ~110 ms before it and is still settling ~75 ms after it (NUS men, d41_trans.py), ours plateaued; slowing the
# consonants instead (SPEAKER_SKIN) matched the joins but cost clarity (-0.378 nats, Whisper 0.619 -> 0.368): the
# constrictions stay fast. A vowel after an onset consonant takes over in one minimum-jerk move of T s centred on the
# onset consonant's middle; T fitted through the engine to the joins (d41_vvofit.py).
VVO = float(os.environ.get('SPEAKER_VVO', '0'))
_VON = {}          # vowel target index -> (onset gesture start s, first onset phone): filled by timeline()
# d39 (SPEAKER_SONHOLD): a sung sonorant lasts longer when its vowel does (NUS-48E sung, d38 cdur.txt, n 852 w / 697 l /
# 590 r / 1006 nasals onset; codas l 167, r 332, nasal 2097: label duration = a + b x V, V = the vowel's length <= 1.2 s;
# the NUS authors: sung liquids / glides / nasals ~2x speech, more on long syllables; Vurma et al. 2025: longer voiced
# consonants are recognised better in singing). Our holds stay the singers' medians and gain the fitted slope b around the
# vowel length V_ref where the fit gives that median: hold + b (V - V_ref). (b, V_ref) fitted from cdur.txt.
SONHOLD = os.environ.get('SPEAKER_SONHOLD', '0') == '1'
SON_LAW = {('W', 0): (0.042, 0.214), ('Y', 0): (0.064, 0.172), ('L', 0): (0.039, 0.128), ('R', 0): (0.042, 0.119),
           ('M', 0): (0.048, 0.208), ('N', 0): (0.048, 0.208), ('NG', 0): (0.048, 0.208),
           ('L', 1): (0.104, 0.000), ('R', 1): (0.123, 0.187), ('M', 1): (0.070, -0.043), ('N', 1): (0.070, -0.043),
           ('NG', 1): (0.070, -0.043)}
def son_delta(ph, coda, V):
    if not SONHOLD or (ph, int(bool(coda))) not in SON_LAW: return 0.0
    b, vr = SON_LAW[(ph, int(bool(coda)))]
    return b * (min(max(V, 0.0), 1.2) - vr)
R_AFTER_C = float(os.environ.get('SPEAKER_R_AFTER_C', '0'))   # D26: r's hold after a consonant, s (0 = as before)
# d39 (SPEAKER_LCLUS, a factor; 0 = off): an onset l after an obstruent of its own syllable is sung shorter (NUS-48E sung,
# d38 clusters.txt: sl 86, bl 81, fl 78, pl 54 ms vs l alone 114; n 104, weighted 0.70). Fitted ratio on our l hold.
L_CLUS = float(os.environ.get('SPEAKER_LCLUS', '0'))
OBSTR = ('P', 'B', 'T', 'D', 'K', 'G', 'F', 'V', 'TH', 'DH', 'S', 'Z', 'SH', 'ZH')
def onset_holds(onset, prev_coda):
    """D26: an onset r right after a consonant (its own onset's, or the previous syllable's coda) is heard only from that
    consonant's release (its approach is hidden in the closure): it holds R_AFTER_C (NUS men sung r after a consonant
    95 ms, minus the exit's audible half 52 ms = 0.043 s). After a vowel the approach is heard and r keeps hold 0."""
    out = []
    for i, p in enumerate(onset):
        h = kind(p)[1]
        if p == 'R' and R_AFTER_C > 0 and (i > 0 or prev_coda): h = R_AFTER_C
        if p == 'L' and L_CLUS > 0 and i > 0 and onset[i - 1] in OBSTR: h *= L_CLUS
        out.append(h)
    return out


# d41 (SPEAKER_SKIN = json {class: [approach x, release x]}; '' = off): sung gesture kinetics. Our consonants move at read
# speech's speeds (MOCHA EMA, KIN_EMA). Singers' vowels flow: F2 is still moving 70-118 ms after an onset consonant (NUS men
# median: stop 70, nasal 77, fric 74, l 81, r 118, w 76, y 108, h 104) and starts bending 71-124 ms before the next one
# (stop 124, nasal 106, fric 103, l 76, r 71), where ours plateaued within 25-96 ms and turned in the last 31-93
# (d41_trans.py). Each class's approach / release time x its factor, fitted through the engine to those medians
# (d41_skinfit.py). 'h' -> the vowel's move through an h takes VV_IN like the others (its own VV_TRANS was the speech one).
_skin = os.environ.get('SPEAKER_SKIN', '')
SKIN = json.loads(_skin) if _skin else {}
SKIN_CLASS = {**{p: 'stop' for p in ('P', 'B', 'T', 'D', 'K', 'G')}, **{p: 'nasal' for p in ('M', 'N', 'NG')},
              **{p: 'fric' for p in ('F', 'V', 'TH', 'DH', 'S', 'Z', 'SH', 'ZH')}, 'L': 'l', 'R': 'r', 'W': 'w', 'Y': 'y'}


def trans(ph):
    t_ = _trans0(ph)
    k_ = SKIN.get(SKIN_CLASS.get(ph))
    return (t_[0] * k_[0], t_[1] * k_[1]) if k_ else t_


def _trans0(ph):
    if ph == 'R': return TRANS['r']
    if KIN_SRC == 'ema':              # R25: connected-speech times per articulator (MOCHA EMA, M26), /0.507 (min-jerk)
        if ph == 'W' and W_REL > 0:   # d32: the w's own release, calibrated to the men's F2 rise into the vowel
            return (KIN_EMA[_ART.get('w', 'lips')][0], W_REL)
        return KIN_EMA[_ART.get(ph.lower(), 'tip')]
    if KIN_MRI:                       # measured movement times for every constriction gesture, glides included
        return (KIN_CLOSE, KIN_OPEN)
    if ph in ('W', 'Y'): return (GLIDE_TR, GLIDE_TR)
    if False:
        return (KIN_CLOSE, KIN_OPEN)
    return (CV_TRANS, CV_TRANS)


P_ONSET_THR = 3.88        # cmH2O, onset threshold of our folds (gate S2, measured)

# plan step 3b (revision 5, 2026-11-11): the singer's breath per note (skill, kind b). Lung pressure follows the note:
# P = BREATH_P x 2^(BREATH_S x max(0, octaves above F_REF)), capped at BREATH_CAP. 0 = off (the old constant 5.7 cmH2O of
# every caller). Nothing fitted (the b1 fit is dropped, revision 3):
# - BREATH_P 5.7 cmH2O: the plan's speech level (every earlier caller's constant).
# - BREATH_S 1.0, published: Sundberg, Titze & Scherer 1993 (J. Voice 7; ten singers about doubled Ps per octave;
#   Bjorkner 2008 the same for opera and musical-theatre men).
# - F_REF: the men's median note on the fit songs (measured: 195 Hz, p10-p90 147-258, NUS JLEE / VKOW songs 05 / 11), i.e.
#   tension Q 1.13 on the man's folds. Plan revision 7 (decision 2, runs/s7): a body's reference is the note ITS OWN folds
#   sing at that tension, F_REF x F0_Q1(body) / F0_Q1(man): 195 Hz for the man, 203 Hz for the woman as built (no new
#   number). Revision 5 took 195 / v2.FOLD_L = 312 Hz from the published length ratio (Titze 1989: 1.6), but step 1b's
#   folds do not sing 1.6 x higher (her F0 at Q 1 is the man's x 1.04): at 312 her breath stayed at 5.7 cmH2O up to
#   312 Hz on folds with a man's threshold. DECLARED DEBT: until the fold question (step 8) gives her folds their 1.6,
#   she sings her notes as a man sings the top of his range (9-15 cmH2O where the published rule gives a woman 5.7-9.6);
#   when it does, this line gives 312 again. SPEAKER_BREATH_REF=length: revision 5's 312 (the 3b page's women's pair).
# - no fall below F_REF, hand-picked (revision 5, decision 3): people do lower the pressure on low notes, but our folds'
#   onset threshold (P_ONSET_THR 3.88) is above people's there; the rule as first coded gave 2.9-3.9 cmH2O on the lowest
#   notes and they drifted flat (runs/s2b). Debt for step 8 with the fold question.
#   Checked on the men (revision 6, runs/s6): with the rule falling below F_REF too (floor 4.5) the notes under 175 Hz
#   stand 3-15 dB under the men from 2 to 12 kHz; with this floor the gap does not tilt with the note.
# - BREATH_CAP 15 cmH2O, hand-picked (revision 3): the S1 probe's folds are steady at 12 and jump at 20; also the top of
#   the pitch map's measured range (pitch_map2.PS). Nothing in the bench reaches it (s2b: max 9.7).
# The breath follows the note, not vibrato: the target pitch is smoothed over BREATH_TAU (hand-picked: the breath muscles
# are slower than the larynx; 0.1 s).
BREATH_P = float(os.environ.get('SPEAKER_BREATH_P', '0'))
BREATH_S = float(os.environ.get('SPEAKER_BREATH_S', '1.0'))
F_REF = 195.0
BREATH_FLEN = os.environ.get('SPEAKER_BREATH_FLEN', '0') == '1'   # d82: her breath reference by her length (0 = off)
BREATH_REF = os.environ.get('SPEAKER_BREATH_REF', 'folds')
BREATH_TAU = 0.10
BREATH_CAP = 15.0


def breath_frames(f0_frames, cps):
    """the breath's target pressure per frame (cmH2O), before the onset / release envelope: 5.7 when the rule is off"""
    import v2
    f = np.asarray(f0_frames, float).copy(); ok = f > 0
    if BREATH_P <= 0 or not ok.any():
        return np.full(len(f), BREATH_P if BREATH_P > 0 else 5.7)
    f = np.interp(np.arange(len(f)), np.nonzero(ok)[0], f[ok])
    lf = np.log2(f); k = max(1, int(BREATH_TAU * cps))
    pad = np.r_[np.full(k, lf[0]), lf, np.full(k, lf[-1])]
    lf = np.convolve(pad, np.ones(2 * k + 1) / (2 * k + 1), 'same')[k:-k]
    ref = F_REF / v2.FOLD_L if BREATH_REF == 'length' else F_REF * v2.F0_Q1 / v2.F0_Q1_MAN
    if BREATH_FLEN and BREATH_REF != 'length':
        # d82 (runs/d82): the female end of the voice axis takes the length rule (her reference by her fold length, 312 Hz;
        # people: a woman ~3.5 cmH2O at 350 Hz, a man 6.6, Titze 1992) instead of her folds' tension note (203 Hz: up to
        # twice a woman's pressure, the November debt, d81); blended by the body's place on the axis, the man unchanged
        wb = float(np.clip(v2.VOICE_T, 0.0, 1.0)); ref = ref + wb * (F_REF / v2.FOLD_L - ref)
    return np.minimum(BREATH_CAP, BREATH_P * 2.0 ** (BREATH_S * np.maximum(0.0, lf - np.log2(ref))))


# a1 (runs/a1, 2026-11-13): SPEAKER_ONSET=1 places the breath's rise so that the pressure reaches our folds' onset threshold
# (P_ONSET_THR, measured) at t_voice, the start of the first sound that needs the voice, instead of starting at 0 whatever
# the phrase: as built the voice (or an open glottis' noise) sounds at -5 ... -12 dB re the vowels in the 100 ms BEFORE every
# phrase's first label, where the singers are silent (-33 ... -46). The rise's shape and length (0.45 s) are unchanged; no new
# number. Default 0 = as before.
# a2 (runs/a2, 2026-11-14): SPEAKER_ONSET=2 places the rise by the ear instead (missed rule 1: our folds start well after
# the pressure passes their threshold, by a delay that changes with the note and the pressure). In the ear's first pass the
# body hears its own voice onset (the first voiced frame of the same pitch track the ear reads, in a run of >= RISE_RUN
# frames) and moves the rise later by (t_voice - that onset); never earlier than the file's start (as built the rise starts
# at 0), and only once (the second pass is the pitch's). Nothing fitted: t_voice is the first label (after a phrase-initial h,
# which rides the rise: human_bench); RISE_RUN 3 frames (30 ms) hand-picked: a single voiced frame of the tracker in the
# rise's breath noise is not a voice. Default 0 = as before.
# a3 (plan revision 11, 2026-11-14): SPEAKER_ONSET=3 = the ear moves the rise in each of its passes (not only the first) by
# what is left, t_voice - the onset heard, the total shift >= 0 (a2: the first pass heard right, but the onset moves by the
# rise's move +-11-22 ms, the delay from pressure to voice depending on the pressure); no extra render (the ear renders after
# each pass anyway). Batch a3 (runs/a3) kept it, by the rule decided before the rows (revision 11), only where the first
# sound is a vowel, a nasal or a voiced fricative (the voice lands within +-6 ms, median; her body within +-16): the caller
# passes no rise for the rest (RISE_FIRST). b d g landed in the men (-6) but sit on a cliff: in her body a 16 ms later rise
# put the voice 44 / 174 ms late (past the closure), one of the men's +39; kept out (the running model's call after the
# women's row, beyond the rule written before the rows). Glides / liquids and the sound after a phrase-initial h did not follow the rise (their onset
# stayed at -26 / +35 ms while the rise moved 25-35 ms: not the pressure); a phrase-initial p t k shut from the file's start
# made every one of its 7 first phones worse (+0.10 ... +1.86 dB): both as built. No number.
ONSET_MODE = os.environ.get('SPEAKER_ONSET', '0')
BREATH_ONSET = ONSET_MODE == '1'
RISE_EAR = ONSET_MODE in ('2', '3')
RISE_EVERY = ONSET_MODE == '3'
RISE_FIRST = ('aa', 'ae', 'ah', 'ax', 'ao', 'aw', 'ay', 'eh', 'er', 'ey', 'ih', 'iy', 'ow', 'oy', 'uh', 'uw',
              'm', 'n', 'ng', 'v', 'dh', 'z', 'zh', 'jh')   # a3: the first sounds whose voice follows the rise
RISE_RUN = 3


# d36 (runs/d36, SPEAKER_DYN = "A,tau,B", off): the singer's dynamics. Real sung notes swell in: the 100 ms after a
# voiced run starts sit 8 dB under its middle (NUS men -8.4, women -7.7; ours -1.3 / -1.4) and a phrase's level varies
# by sd 8.6-9.1 dB (ours 4.0-4.6) (d36_dyn.py). Per note the breath starts at (1 - A) x and rises to the note's
# pressure with time constant tau from its vowel's onset (a messa di voce's first half; SPL ~ 8-9 dB per doubling of
# Ps, Titze 1994); unstressed syllables (lexical stress 0) sing at (1 - B) x. A / tau / B hand-picked against those
# medians. The pitch map reads the pressure, the ear corrects the rest.
_dy = os.environ.get('SPEAKER_DYN', '')
DYN_A, DYN_TAU, DYN_B = (tuple(float(v) for v in _dy.split(',')) + (0.0, 0.0, 0.0))[:3] if _dy else (0.0, 0.06, 0.0)
_DYN_ONS = []
ERV = os.environ.get('SPEAKER_ERV', '0') == '1'
PREPHON = os.environ.get('SPEAKER_PREPHON', '0') == '1'      # d40: voiced phrase starts: folds first, rise to the voice
VOICELESS_START = ('hh', 'h', 'p', 't', 'k', 'f', 'th', 's', 'sh', 'ch')
_T_VOICE = [None]
PREBREATH = float(os.environ.get('SPEAKER_PREBREATH', '0'))
DYN_L0 = float(os.environ.get('SPEAKER_DYN_L0', '0'))   # d36: notes shorter than this (s) do not swell; full at +0.3 s


# d40 (SPEAKER_NDECAY, dB / s; 0 = off): a sung note eases off. NUS men's vowels lose level through the note (straight-line
# slope median -3.8 dB/s, IQR -9.6..+0.5; d40_organic.py), ours -0.8 with the organic pitch (-1.8 without): the breath held
# every note's pressure flat. From each note's vowel onset its pressure x 2^(NDECAY t / 8.5): SPL rises ~8.5 dB per
# doubling of the subglottal pressure (Titze 1994; d36's 8-9), so the level falls NDECAY dB/s; the next note restarts
# (the 20 ms smoothing joins them). NDECAY fitted to the median gap (-3.0).
NDECAY = float(os.environ.get('SPEAKER_NDECAY', '0'))


# d75 (runs/d75; both 0 = off): the line's shape. VocalSet's men (sung excerpts, d75_lines.py) end a line 2.2-2.5 dB
# under its median note and rise ~0.8 dB per semitone within it; ours ended -0.8..-1.7 and rose ~0.66 (the breath rule
# rises only above F_REF). LINE_FINAL dB: the line's last note sings that much softer; LINE_HILOUD dB per semitone: each
# note re the line's median note ("high-loud" and phrase-final rules of performance models: Friberg, Bresin & Sundberg
# 2006). Applied to the breath as pressure: SPL ~8.5 dB per doubling (Titze 1994), so a factor 2^(dB / 8.5). Both
# searched against the men (d75_search.py).
LINE_FINAL = float(os.environ.get('SPEAKER_LINE_FINAL', '0'))
LINE_HILOUD = float(os.environ.get('SPEAKER_LINE_HILOUD', '0'))
LINE_GMIN = 0.70                     # hand-picked: never under 0.7 x the breath (the folds' onset threshold below ~4 cmH2O)
_DYN_MIDI = []


def line_gain(nf, cps):
    g = np.ones(nf)
    if (LINE_FINAL == 0 and LINE_HILOUD == 0) or not _DYN_ONS or len(_DYN_MIDI) != len(_DYN_ONS): return g
    t = np.arange(nf) / cps; med = float(np.median(_DYN_MIDI)); n = len(_DYN_ONS)
    for i, (tv, stv, dur) in enumerate(_DYN_ONS):
        a = -1e9 if i == 0 else tv - 0.08; b = 1e9 if i == n - 1 else _DYN_ONS[i + 1][0] - 0.08
        db = LINE_HILOUD * (_DYN_MIDI[i] - med) - (LINE_FINAL if i == n - 1 and n > 1 else 0.0)
        g[(t >= a) & (t < b)] = max(LINE_GMIN, 2.0 ** (db / 8.5))
    k = max(1, int(0.02 * cps))
    return np.convolve(np.r_[np.full(k, g[0]), g, np.full(k, g[-1])], np.ones(2 * k + 1) / (2 * k + 1), 'same')[k:-k]


def dyn_gain(nf, cps):
    return _dyn_gain(nf, cps) * line_gain(nf, cps)


def _dyn_gain(nf, cps):
    g = np.ones(nf)
    if NDECAY != 0 and _DYN_ONS and DYN_A <= 0 and DYN_B <= 0:
        t = np.arange(nf) / cps; ons = list(_DYN_ONS) + [(1e9, 1, 0.0)]
        for (tv, stv, dur), (tn, _, _) in zip(ons[:-1], ons[1:]):
            s = (t >= tv) & (t < tn - 0.08)
            g[s] = 2.0 ** (NDECAY * (t[s] - tv) / 8.5)
            s2 = (t >= tn - 0.08) & (t < tn)                       # the next onset's consonants: back up over 80 ms
            if s2.any(): g[s2] = np.interp(t[s2], [tn - 0.08, tn], [g[s][-1] if s.any() else 1.0, 1.0])
        k = max(1, int(0.02 * cps))
        return np.convolve(np.r_[np.full(k, g[0]), g, np.full(k, g[-1])], np.ones(2 * k + 1) / (2 * k + 1), 'same')[k:-k]
    if (DYN_A <= 0 and DYN_B <= 0) or not _DYN_ONS: return g
    t = np.arange(nf) / cps
    ons = list(_DYN_ONS) + [(1e9, 1, 0.0)]
    for (tv, stv, dur), (tn, _, _) in zip(ons[:-1], ons[1:]):
        s = (t >= tv - 0.08) & (t < tn - 0.08)
        if not s.any(): continue
        tt = np.maximum(t[s] - tv, 0.0)
        a_ = DYN_A * (min(1.0, max(0.0, (dur - DYN_L0) / 0.3)) if DYN_L0 > 0 else 1.0)   # swell on held notes only
        gg = 1.0 - a_ * np.exp(-tt / max(DYN_TAU, 1e-3))
        if stv == 0: gg = gg * (1.0 - DYN_B)
        g[s] = gg
    k = max(1, int(0.02 * cps))                                  # 20 ms smoothing: no step at a note's join
    return np.convolve(np.r_[np.full(k, g[0]), g, np.full(k, g[-1])], np.ones(2 * k + 1) / (2 * k + 1), 'same')[k:-k]


def geo_onset_thr(f0):
    """cmH2O: v2's geometric folds' onset threshold for a note f0 (Hz), fully adducted (v2.run's pon, without its lag)"""
    import v2
    fp = v2.geo_params(); L0, fnat, pth0, pthx = fp[0], fp[1], fp[13], fp[14]
    rat = min(max(f0 / fnat, 0.36), 2.56); Lg = L0 * np.sqrt(rat)
    a0 = v2.A_ADD * v2.FOLD_L; a0 = a0 - min(max(a0, 0.0), v2.PGAP * v2.FOLD_L)
    return 10.0 * (0.14 + 0.06 * (f0 / fnat) ** 2) + pthx * max(a0, 0.0) / Lg * 10.0


def breath(f0_frames, cps, N, t_voice=None, start=None):
    """lung pressure per sample (dyn / cm^2) for a target pitch per frame (Hz); off -> v2.lung(N, 5.7). start: the rise's
    start (s), as the ear placed it (SPEAKER_ONSET=2); None = the rule in force"""
    import v2
    if BREATH_P <= 0:
        return v2.lung(N, 5.7, onset=ONSET, start=start or 0.0)
    P = breath_frames(f0_frames, cps) * dyn_gain(len(f0_frames), cps)
    Ps = np.interp(np.arange(N) / v2.FS, np.arange(len(P)) / cps, P)
    start = 0.0 if start is None else float(start)
    if (BREATH_ONSET or PREPHON) and t_voice is not None:
        pt = float(P[min(len(P) - 1, int(t_voice * cps))])
        thr = P_ONSET_THR
        if PREPHON:
            # d40: the threshold of the folds in use, at the first note (v2's geometric glottis: its onset law,
            # 1.4 + 0.6 (f0 / f_nat)^2 + PTHX x rest half-gap, cmH2O; P_ONSET_THR 3.88 was measured on the old folds and
            # put the voice of vowel starts 39-59 ms before the first label)
            thr = geo_onset_thr(float(f0_frames[min(len(f0_frames) - 1, int(t_voice * cps))]))
        start = max(0.0, t_voice - ONSET * (2 / np.pi) * np.arcsin(np.sqrt(min(1.0, thr * 980.0 / pt if pt > 1000 else thr / pt))))
    return v2.lung(N, 1.0, onset=ONSET, start=start) * Ps


# 3b-2 (runs/b2, 2026-11-11): the pitch command through the body's own map F0(Q, pressure, F1) (pitch_map2.py, measured on
# held vowels, nothing fitted), inverted per frame. 0 = the old linear command f0 (Q = f0 / V2_F0Q1).
PITCHMAP = os.environ.get('SPEAKER_PITCHMAP', '0') == '1'
F1_STEP = 5            # F1 read every 5th frame (formants4 costs ~50 ms) and smoothed over 100 ms; hand-picked: vowels
                       # move over 50-100 ms, the pitch command does not need the consonants' F1


def pitch_command(f0_frames, areas, lens, cps):
    """target pitch per frame (Hz) -> the f0 command v2 needs (Hz, = Q x F0_Q1). Off: the target itself."""
    f0 = np.asarray(f0_frames, float)
    if not PITCHMAP:
        return f0
    import pitch_map2 as PM, sv_fit
    nf = len(f0); A = np.asarray(areas, float)
    # F1 only where the tract is open (narrowest cell beyond the larynx >= 0.15 cm^2: vowels, glides); closures and
    # fricatives are bridged by interpolation (their own F1 means nothing to the folds' note, and the estimate fails shut)
    idx = [i for i in range(0, nf, F1_STEP) if A[i, 5:].min() >= 0.15]
    F1v = []
    for i in idx:
        try:
            F1v.append(float(sv_fit.formants4(A[i], float(lens[i]))[0]))
        except (ZeroDivisionError, FloatingPointError, ValueError):
            F1v.append(np.nan)
    idx = np.array(idx, int); F1v = np.array(F1v, float); ok = np.isfinite(F1v)
    F1 = np.interp(np.arange(nf), idx[ok], F1v[ok]) if ok.sum() else np.full(nf, 500.0)
    F1 = np.clip(F1, 250.0, 900.0)                                       # the map's vowels span F1 ~330-690 Hz
    k = max(1, int(0.05 * cps)); F1 = np.convolve(np.r_[np.full(k, F1[0]), F1, np.full(k, F1[-1])], np.ones(2 * k + 1) / (2 * k + 1), 'same')[k:-k]
    return PM.command(f0, breath_frames(f0, cps), F1)


# plan revision 5, decision 2 (2026-11-11): the singer's ear (control, kind b; render time is free). The body sings, hears
# its own note, and scales the pitch command by target / heard per frame where both are voiced; the ratio is smoothed over
# 50 ms and clipped to EAR_CLIP per pass (the bench's code since R41, moved here unchanged so the bench and typed text use
# the same ear). EAR_N passes; 0 = off (the code's default). body.json declares 2 since 3b closed (plan revision 8; runs/s2b,
# runs/b2_ear2: 3.0 % of the men's vowels failing with the map and the breath, against 8.7 % with one pass). Clip and smoothing: the bench's values (R41 / P3),
# carried over unchanged, not re-derived here.
EAR_N = int(os.environ.get('SPEAKER_EAR_N', '0'))
# plan revision 7 (c), 2026-11-12: the command (pitch_map2.command and the ear's passes) never above the highest tension the
# body's pitch map measured (Q 5.0 x F0_Q1: no new number; runs/s7 fault 3). 0 = unbounded, as before.
CMDTOP = os.environ.get('SPEAKER_CMDTOP', '1') == '1'
EAR_CLIP = (0.8, 1.25)
EAR_SMOOTH = 0.05          # s
# D5 (2026-11-18, runs/d5): the ear at a human's speed. SPEAKER_EAR_HUMAN=1: a singer's pitch correction from hearing
# acts no faster than auditory feedback allows (pitch-shift reflex latency 100-150 ms, the response building over
# 150-300 ms: Burnett et al. 1998; Hain et al. 2000), so it cannot follow the fast F0 movement at a voicing edge. The ear
# ignores what it hears within EAR_EDGE of an unvoiced frame (it was raising the command where the folds' pitch moved
# at an offset, and the next pass overshot: +213 cents median at vowel -> voiceless offsets, men +21) and corrects with
# a window of EAR_SMOOTH_H.
EAR_HUMAN = os.environ.get('SPEAKER_EAR_HUMAN', '0') == '1'
EAR_EDGE = 0.10            # s: the reflex's latency (lower end of 100-150 ms)
EAR_SMOOTH_H = float(os.environ.get('SPEAKER_EAR_SMOOTH_H', '0.15'))   # s: the reflex's build-up
# D16 (runs/d16): what the ear hears is the tracker's pitch, which misreads in consonants (murmurs, irregular cycles at
# voicing edges: octave errors). Each misreading became a command spike (clip 1.25 per pass, two passes: up to +7.7 st
# over 50 ms): the "fast octave up and down on consonants". A singer's correction is slow (Burnett 1998; Hain 2000:
# 100-150 ms latency, building over 150-300 ms), so no event shorter than that can steer it. SPEAKER_EAR_MED (s): the
# ear's correction ratio is median-filtered (in log) over this window before smoothing, so an event shorter than half
# the window cannot move the command. 0 = off (as before).
EAR_MED = float(os.environ.get('SPEAKER_EAR_MED', '0'))
LABIODENT = float(os.environ.get('SPEAKER_LABIODENT', '0'))   # d34: f / v outer lip opening, cm^2 (0 = off)
AFFR = os.environ.get('SPEAKER_AFFR', '0') == '1'              # d50: affricates split by the singers' closure share
AFFR_CLOS = {'D': 0.36, 'T': 0.33}
AFFR_CK = float(os.environ.get('SPEAKER_AFFR_CK', '1'))      # wd1: x the closure's share (1 = off; capped at 0.7 of the pair)
AFFRJ = os.environ.get('SPEAKER_AFFRJ', '0') == '1'           # d52: the affricate's closure at its fricative's place
VLS_ADD = float(os.environ.get('SPEAKER_VLS_ADD', str(AR.H_ADD)))   # lr6: sung voiceless stop's adduction at peak (H_ADD = off)
JH_ADD = float(os.environ.get('SPEAKER_JH_ADD', '1'))         # d50: the affricate j's glottal adduction (1 = off)
VFRIC_ADD = float(os.environ.get('SPEAKER_VFRIC_ADD', '1'))   # d34: voiced fricatives' adduction at their middle (1 = off)
VFRIC_SET = tuple(os.environ.get('SPEAKER_VFRIC_SET', 'V,DH,Z,ZH').split(','))   # d39: which voiced fricatives open
LD_LEN = 0.4                 # d34: the labiodental contact's length at the incisor edge, cm (hand-picked)
EAR_HI_K = float(os.environ.get('SPEAKER_EAR_HI_K', '0'))   # d34: the ear's tracker ceiling >= this x the top target (0 = off)


def voice_onset(fo, cps):
    """the first voiced frame (s) of a pitch track per frame that starts a run of >= RISE_RUN voiced frames; None if none"""
    v = np.asarray(fo) > 0
    for i in range(len(v) - RISE_RUN + 1):
        if v[i:i + RISE_RUN].all(): return i / cps
    return None


def ear(go, cmd, target, mask, cps, f0_hi, n=None, out=None, rise=None):
    """the ear's correction: go(cmd) -> (sound at 44.1 kHz, ...); target pitch per frame (Hz); mask: frames the ear
    listens to (where the target means a note). out: go(cmd) if already rendered. rise: (t_voice, set_start) -- with
    SPEAKER_ONSET=2 the first pass hears the voice onset and calls set_start(shift) so that go's breath rises later by
    t_voice - onset (>= 0; a2). -> (go's output, command) after n passes; the shift is in ear.last_rise."""
    import pitch_ac                    # our own pitch tracker (Boersma 1993; replaces parselmouth, GPL, 2026-12-02)
    n = EAR_N if n is None else int(n)
    cmd = np.asarray(cmd, float).copy(); target = np.asarray(target, float); nf = len(cmd); fr = np.arange(nf)
    # d34 (runs/d34): the ear hears the note it sings. Callers passed a fixed tracker ceiling (400 Hz for men): a note
    # near or above it was misread (an octave down or unvoiced), each pass pushed the command up by the clip and the
    # folds were driven into the F1-locked mode (held "ma" at G4 came out at 556 Hz, +607 cents). The ceiling is at least
    # EAR_HI_K x the highest target the ear listens to. 0 = off (the caller's ceiling only, as before).
    if EAR_HI_K > 0 and np.any(np.asarray(mask, bool) & (target > 0)):
        f0_hi = max(f0_hi, EAR_HI_K * float(target[np.asarray(mask, bool) & (target > 0)].max()))
    # and the floor (70 Hz) at most the lowest target / EAR_HI_K (a bass's C2 is 65 Hz)
    f0_lo = 70.0
    if EAR_HI_K > 0 and np.any(np.asarray(mask, bool) & (target > 0)):
        f0_lo = min(f0_lo, float(target[np.asarray(mask, bool) & (target > 0)].min()) / EAR_HI_K)
    out = go(cmd) if out is None else out
    k = max(1, int(round(EAR_SMOOTH * cps)))
    ear.last_rise = None
    total = 0.0
    for j in range(n):
        pxs, pf = pitch_ac.to_pitch(np.asarray(out[0], float), 44100, 1.0 / cps, f0_lo, f0_hi)
        fo = np.interp(fr / cps, pxs, pf)
        if (j == 0 or RISE_EVERY) and RISE_EAR and rise is not None:
            # read on the tracker's own frames (centre times), not the control-rate interpolation
            t_on = voice_onset(pf, 1.0 / (pxs[1] - pxs[0]))
            if t_on is not None:
                t_on += pxs[0]
                shift = max(0.0, total + rise[0] - t_on)
                if ear.last_rise is None:
                    ear.last_rise = dict(t_voice=float(rise[0]), heard=float(t_on), shift=float(shift), moves=[])
                ear.last_rise['moves'].append(dict(heard=float(t_on), shift=float(shift)))
                ear.last_rise['shift'] = float(shift)
                if shift != total:
                    rise[1](shift)
                total = shift
        heard = (fo > 0) & np.asarray(mask, bool)
        if EAR_HUMAN:
            ke = max(1, int(round(EAR_EDGE * cps)))
            unv = np.convolve((fo <= 0).astype(float), np.ones(2 * ke + 1), 'same') > 0
            heard &= ~unv
            k = max(1, int(round(EAR_SMOOTH_H * cps)))
        r = np.where(heard, target / np.maximum(fo, 1), np.nan)
        ok = ~np.isnan(r)
        if ok.sum() <= 5: break
        r = np.interp(fr, np.nonzero(ok)[0], r[ok])
        if EAR_MED > 0:
            from scipy.ndimage import median_filter
            r = np.exp(median_filter(np.log(r), size=max(3, int(round(EAR_MED * cps)) | 1), mode='nearest'))
        r = np.convolve(r, np.ones(k) / k, 'same')
        cmd = cmd * np.clip(r, *EAR_CLIP)
        if CMDTOP:            # revision 7 (c): the ear never commands past the tension the body's map measured
            import pitch_map2 as PM
            cmd = np.minimum(cmd, PM.top())
        out = go(cmd)
    return out, cmd


# 3b-3 (plan revisions 2-3, 2026-11-11): the vowel opens with the note (skill, kind b; resonance tuning). Our folds lock just
# under the vowel's first resonance and cannot cross it (S1 probe: top note / F1 0.87-0.98; opening the vowel lifts the
# ceiling one for one), so a singer whose note nears F1 opens the vowel until F1 = OPEN_K x the note. Sopranos tune R1 to
# just above F0 on high notes (Joliveau, Smith & Wolfe 2004; Henrich, Smith & Wolfe 2011). 0 = off.
# - OPEN_K: bounds 1.0-1.2 (plan revision 2), searched on the women's fit songs, judged on their test songs and the men.
#   body.json declares 1.15, HELD, NOT FITTED (plan revision 8, runs/r7, runs/s8): the objective is flat from 1.15 to 1.30
#   and falls to the bound; 1.15 is the last grid value with a gain over no opening outside the noise. Debt (step 8):
#   in lines the lock sits near 0.77-0.80 x F1 at her top notes, so close vowels at 400-450 Hz stay locked.
# - the open neighbour: the open vowel of the same row (front -> ae, back and central -> aa), along the straight line in
#   the nine shape numbers (as the S1 probe moved ii / uu toward aa); hand-picked: the plan names "its open neighbour",
#   the row keeps F2 (front stays front). Already open vowels (aa, ae) do not move.
# - the vowel's note: the highest of the target pitch over the vowel's span, smoothed as the breath's (BREATH_TAU): the
#   resonance must clear the top note, not the mean.
# - F1 of the shape as sv_fit.formants4 reads it (closed glottis: the S1 probe's F1), on 47 cells (the probe's grid).
OPEN_K = float(os.environ.get('SPEAKER_OPEN_K', '0'))
OPEN_TO = {**{v: 'ae' for v in ('ii', 'ih', 'ey', 'eh')}, **{v: 'aa' for v in ('uu', 'uh', 'oo', 'ow0', 'ow1', 'ow0n', 'ow1n', 'aw', 'ah', 'ax', 'ow0m', 'ow1m', 'aw1', 'ow0p', 'ow1p', 'aw1p', 'oy0')}, 'aw0': 'aa', 'aw0p': 'aa', 'ay0': 'aa', 'ay1': 'ae', 'ey1': 'ae', 'ey0n': 'ae', 'ey1n': 'ae', 'oy1': 'ae'}


def _f1(x):
    import sv_fit
    A, L = frame_areas(x, 47)
    try:
        return float(sv_fit.formants4(A, L)[0])
    except (ZeroDivisionError, FloatingPointError, ValueError):
        return float('nan')


_OPEN_CACHE = {}


# d34 (runs/d34): OPEN_MODE 'jaw' = the singer opens the JAW, not toward another vowel: the tongue's body, blade and tip
# ride down with it (y of the body centre, blade and tip point - d cm) and the lips part (lip height + d / 2). F1 rises,
# F2 holds (female ii 296 / 2455 -> 549 / 1927 at d 1.2, ow 598 / 1260 -> 705 / 1335, aa 662 -> 786) where the line
# toward ae / aa moved F2 by 500-900 Hz and changed the word ("me" -> "make"; n3 at OPEN_K 1.3). Jaw opening grows with
# the note where F0 nears F1 (Sundberg & Skoog 1997; sopranos: Joliveau, Smith & Wolfe 2004, Koeberlein et al. 2021).
# OPEN_JAW_MAX: the largest drop, cm (hand-picked, 1.2: the tongue body's share of a ~2-3 cm incisor opening).
OPEN_MODE = os.environ.get('SPEAKER_OPEN_MODE', 'line')
OPEN_JAW_MAX = float(os.environ.get('SPEAKER_OPEN_JAW_MAX', '1.2'))
OPEN_ABOVE = float(os.environ.get('SPEAKER_OPEN_ABOVE', '0'))   # d34: no opening once the note >= this x the vowel's F1 (0 = off)
# d61 (SPEAKER_SINGJAW, cm; 0 = off): a sung jaw. Singers open the jaw wider than speakers on every vowel, not only where the
# note nears F1 (larger jaw opening in singing than in speech at the same pitch: Sundberg 1987, ch. 6; Mitchell et al.
# 2003). Each vowel's posture is lowered by _jaw(x, d) (tongue body, blade, tip down d; lips part d / 2) on top of any
# note-driven opening; the consonants' constrictions are laid on top as before. User 2026-11-30: "the singing I imagine
# comes out more open than what Im hearing".
SINGJAW = float(os.environ.get('SPEAKER_SINGJAW', '0'))


def _jaw(x, d):
    y = np.array(x, float).copy(); y[[1, 4, 6]] -= d; y[7] += 0.5 * d
    return y


# d74 (runs/d74; SPEAKER_JAWC_T < 0 = off: the d34 / d61 rules above, unchanged): ONE jaw with the tongue and lips
# compensating. The vowel's goals are its constrictions (tongue body, blade, tip) and its lip opening; when the jaw drops
# d cm, the tongue rises inside it by JAWC_T x d and the lips close back by JAWC_L x their part (task dynamics: Saltzman &
# Munhall 1989; bite-block speakers keep their vowels: Lindblom, Lubker & Gay 1979). The singer's jaw is the larger of
# the Jaw knob (SINGJAW) and what the note needs (F1 >= OPEN_K x the note, bisected on the compensated posture, up to
# OPEN_JAW_MAX), so the two no longer stack. JAWC_T, JAWC_L: searched against VocalSet's men (d74_search.py).
JAWC_T = float(os.environ.get('SPEAKER_JAWC_T', '-1'))
JAWC_L = float(os.environ.get('SPEAKER_JAWC_L', '0'))


def _jawc(x, d):
    y = np.array(x, float).copy(); y[[1, 4, 6]] -= d * (1.0 - JAWC_T); y[7] += 0.5 * d * (1.0 - JAWC_L)
    return y


JAWC_N = float(os.environ.get('SPEAKER_JAWC_N', '-1'))   # d80: the tongue's compensation for the note's extra jaw (-1 = JAWC_T)


def _jawn(x0, j0, j):
    """d80: the knob's jaw j0 with the tongue compensating by JAWC_T, the note's extra (j - j0) by JAWC_N"""
    y = _jawc(x0, j0)
    if JAWC_N < 0 or j <= j0: return _jawc(x0, j) if JAWC_N < 0 else y
    y = y.copy(); d = j - j0; y[[1, 4, 6]] -= d * (1.0 - JAWC_N); y[7] += 0.5 * d * (1.0 - JAWC_L)
    return y


def jaw_posture(v, fnote):
    """d74: vowel v's posture on a note of fnote Hz (0 = no note rule) -> (shape, jaw cm, F1)"""
    T = targets(); x0 = T[v]
    key = ('jawc', v, int(round(fnote / 5.0)), SINGJAW, JAWC_T, JAWC_L, JAWC_N, OPEN_K, OPEN_JAW_MAX, OPEN_ABOVE,
           os.environ.get('V2_BODY', 'male'), os.environ.get('V2_VOICE', ''), os.environ.get('V2_VOICE_T', ''),
           os.environ.get('SPEAKER_OPEN_K_F', ''), os.environ.get('SPEAKER_OPEN_K_F_V', ''))
    if key in _OPEN_CACHE: return _OPEN_CACHE[key]
    j0 = SINGJAW; xb = _jawc(x0, j0); fb = _f1(xb); r = (xb, j0, fb)
    # d86: her own opening ratio (SPEAKER_OPEN_K_F; unset = the men's): women keep F1 near the note, not 1.4x above it
    # (R1 ~ F0, Joliveau, Smith & Wolfe 2004; VocalSet women's i F1 296 Hz at C4 = 1.13 F0); along the voice axis
    import v2 as _v2
    # SPEAKER_OPEN_K_F_V: the vowels it applies to (comma list; unset = all). d88: 'ii' only (the user: u stays as the
    # men's rule opens it, for clarity: VocalSet's classical women close u at the cost of the word)
    vs_ = os.environ.get('SPEAKER_OPEN_K_F_V', '')
    k_ = OPEN_K
    if not vs_ or v in vs_.split(','):
        k_ = OPEN_K + float(np.clip(_v2.VOICE_T, 0.0, 1.0)) * (float(os.environ.get('SPEAKER_OPEN_K_F', OPEN_K)) - OPEN_K)
    need = k_ * fnote
    if OPEN_K > 0 and fnote > 0 and np.isfinite(fb) and fb < need and OPEN_JAW_MAX > j0 \
            and not (OPEN_ABOVE > 0 and fnote >= OPEN_ABOVE * fb):
        top = _jawn(x0, j0, OPEN_JAW_MAX)
        if not _f1(top) >= need:
            r = (top, OPEN_JAW_MAX, _f1(top))
        else:
            lo, hi = j0, OPEN_JAW_MAX
            for _ in range(8):
                m = 0.5 * (lo + hi); fm = _f1(_jawn(x0, j0, m))
                if np.isfinite(fm) and fm >= need: hi = m
                else: lo = m
            r = (_jawn(x0, j0, hi), hi, _f1(_jawn(x0, j0, hi)))
    _OPEN_CACHE[key] = r
    return r


def opened(v, f1_need):
    """vowel v's target moved toward its open neighbour until F1 = f1_need (Hz); -> (shape, share moved, F1 reached)"""
    T = targets(); x0 = T[v]; f0_ = _f1(x0)
    if OPEN_MODE == 'jaw':
        if not np.isfinite(f0_) or f0_ >= f1_need:
            return x0, 0.0, f0_
        if OPEN_ABOVE > 0 and f1_need / OPEN_K >= OPEN_ABOVE * f0_:
            # d34 (SPEAKER_OPEN_ABOVE): the note is already well above the vowel's own F1 (past the lock band): sing over the
            # resonance with the vowel kept (F1 below F0, as tenors on /i/ /u/), instead of opening it into another vowel
            return x0, 0.0, f0_
        key = ('jaw', v, int(round(f1_need / 5.0)), os.environ.get('V2_BODY', 'male'), os.environ.get('V2_VOICE', ''), os.environ.get('V2_VOICE_T', ''))
        if key in _OPEN_CACHE: return _OPEN_CACHE[key]
        if _f1(_jaw(x0, OPEN_JAW_MAX)) <= f1_need:
            r = (_jaw(x0, OPEN_JAW_MAX), OPEN_JAW_MAX, _f1(_jaw(x0, OPEN_JAW_MAX)))
        else:
            lo, hi = 0.0, OPEN_JAW_MAX
            for _ in range(8):
                m = 0.5 * (lo + hi); fm = _f1(_jaw(x0, m))
                if np.isfinite(fm) and fm >= f1_need: hi = m
                else: lo = m
            r = (_jaw(x0, hi), hi, _f1(_jaw(x0, hi)))
        _OPEN_CACHE[key] = r
        return r
    if v not in OPEN_TO or not np.isfinite(f0_) or f0_ >= f1_need:
        return x0, 0.0, f0_
    key = (v, int(round(f1_need / 5.0)), os.environ.get('V2_BODY', 'male'), os.environ.get('V2_VOICE', ''), os.environ.get('V2_VOICE_T', ''),
           os.environ.get('SPEAKER_OPEN_K_F', ''), os.environ.get('SPEAKER_OPEN_K_F_V', ''))
    if key in _OPEN_CACHE: return _OPEN_CACHE[key]
    x1 = T[OPEN_TO[v]]; f1_ = _f1(x1)
    if not np.isfinite(f1_) or f1_ <= f1_need:
        r = (x1.copy(), 1.0, f1_)
    else:
        lo, hi = 0.0, 1.0
        for _ in range(8):                   # F1 rises along the line (checked on ii / uu / eh / ow1, both bodies)
            m = 0.5 * (lo + hi); fm = _f1(x0 + (x1 - x0) * m)
            if np.isfinite(fm) and fm >= f1_need: hi = m
            else: lo = m
        r = (x0 + (x1 - x0) * hi, hi, _f1(x0 + (x1 - x0) * hi))
    _OPEN_CACHE[key] = r
    return r


# d36 (runs/d36, SPEAKER_SON_OPEN = k, 0 = off): the singer keeps the first resonance above the note through the glides
# and r as well, not only in the vowels. Sopranos tune R1 to the sung pitch and give up vowel (and consonant) identity
# to do it (Joliveau, Smith & Wolfe 2004); our folds entrain to F1 and slide with it when a y / w / r drops F1 under the
# note (d36: her E5 "to you", F0 = F1 within 2 % from 663 down to 388 Hz, then a flip to 772). The glide's target gets
# the same jaw opening as a vowel (_jaw: tongue body / blade / tip down, lips open) until its F1 >= k x the note; the
# constriction's place is kept. k hand-picked (searched below OPEN_K: the glide is brief).
SON_OPEN = float(os.environ.get('SPEAKER_SON_OPEN', '0'))
_SON_CACHE = {}


def son_opened(c, x0, f1_need):
    key = (c, int(round(f1_need / 5.0)), os.environ.get('V2_BODY', 'male'), os.environ.get('V2_VOICE', ''), os.environ.get('V2_VOICE_T', ''))
    if key in _SON_CACHE: return _SON_CACHE[key]
    f0_ = _f1(x0)
    if not np.isfinite(f0_) or f0_ >= f1_need:
        r = x0
    elif _f1(_jaw(x0, OPEN_JAW_MAX)) <= f1_need:
        r = _jaw(x0, OPEN_JAW_MAX)
    else:
        lo, hi = 0.0, OPEN_JAW_MAX
        for _ in range(7):
            m = 0.5 * (lo + hi); fm = _f1(_jaw(x0, m))
            if np.isfinite(fm) and fm >= f1_need: hi = m
            else: lo = m
        r = _jaw(x0, hi)
    _SON_CACHE[key] = r
    return r


# d36 part 5 (SPEAKER_SON_BAND = "lo,hi", off): keep a glide's F1 out of the folds' drag band (F1 within lo..hi x the
# note; d36 part 4: F0 within ~0.85-1.3 x F1 slides with F1) by tightening it: tongue body / blade / tip up and lips in
# (_jaw with d < 0) until F1 <= lo x note, the narrowest cross-section kept >= SON_AMIN cm^2 (no new fricative). A
# tighter y / w keeps the word (opening it does not: part 4); hand-picked band, measured by d36_glide.py.
_sb = os.environ.get('SPEAKER_SON_BAND', '')
SON_LO, SON_HI = (float(_sb.split(',')[0]), float(_sb.split(',')[1])) if _sb else (0.0, 0.0)
SON_AMIN = float(os.environ.get('SPEAKER_SON_AMIN', '0.10'))


def son_banded(c, x0, fnote):
    key = ('band', c, int(round(fnote / 5.0)), SON_LO, SON_HI, SON_AMIN, os.environ.get('V2_BODY', 'male'), os.environ.get('V2_VOICE', ''))
    if key in _SON_CACHE: return _SON_CACHE[key]
    f = _f1(x0); r = x0
    if np.isfinite(f) and SON_LO * fnote < f < SON_HI * fnote:
        def amin(x): return float(np.min(frame_areas(x, 47)[0]))
        lo, hi = -0.8, 0.0                                     # d < 0: tighter
        if amin(_jaw(x0, lo)) < SON_AMIN:                      # the tightest allowed by the area floor
            a_, b_ = lo, 0.0
            for _ in range(8):
                m = 0.5 * (a_ + b_)
                if amin(_jaw(x0, m)) < SON_AMIN: a_ = m
                else: b_ = m
            lo = b_
        if _f1(_jaw(x0, lo)) > SON_LO * fnote:
            r = _jaw(x0, lo)                                   # as far as the floor lets it
        else:
            a_, b_ = lo, 0.0
            for _ in range(8):
                m = 0.5 * (a_ + b_); fm = _f1(_jaw(x0, m))
                if np.isfinite(fm) and fm <= SON_LO * fnote: a_ = m
                else: b_ = m
            r = _jaw(x0, a_)
    _SON_CACHE[key] = r
    return r


# d37 (SPEAKER_INHALE = cmH2O, 0 = off): the breath before a phrase, made by the same body: the lungs below the air outside
# (an inspiration), the glottis open (abducted), the velum shut, the mouth already in the first vowel's shape; the air
# streaming in through the glottis is the noise (its jet's sound, |P| in the cap). Library singers (NUS, d37_breath.py):
# an audible breath in 95-97 % of the pauses between phrases, its loudest 100 ms -25 / -28 dB re the vowels (men /
# women), centroid 2.1-2.4 kHz, pauses ~0.45 s. The pressure is set so the level lands there (fitted); a sin^2 swell
# over INHALE_D s, then the phrase's own lead.
INHALE = float(os.environ.get('SPEAKER_INHALE', '0')); INHALE_D = float(os.environ.get('SPEAKER_INHALE_D', '0.4'))


def inhale(art):
    import v2
    cps = v2.CPS; nf = int(INHALE_D * cps) + 2
    A = np.asarray(art['aopen'], float); vt = art['vowel_targets']
    k = min(int((vt[0][0] + 0.05) * cps), len(A) - 1) if vt else len(A) // 2
    areas = np.repeat(A[k:k + 1], nf, 0); lens = np.full(nf, float(np.asarray(art['lens'])[k]))
    N = int(nf / cps * v2.FS); t = np.arange(N) / v2.FS
    # INHALE = 1: the pressure fitted per body so the breath lands at the singers' level (-26 / -28 dB re the vowels; men
    # 2.9 cmH2O, women 2.0, between by fold length as the geometric glottis' settings); other values: cmH2O as given.
    # A partly adducted glottis (0.85): a catch-breath's narrower, faster jet (wide open: centroid 0.9 kHz, the singers'
    # 2.1-2.4; 0.85: 1.7-1.8 kHz)
    w_ = float(np.clip((1.6 - v2.fold_lg() * v2.FOLD_L) / 0.4, 0.0, 1.0))
    P_in = (2.9 * (1 - w_) + 2.0 * w_) if INHALE == 1.0 else INHALE
    Pl = -P_in * 980.0 * np.sin(np.pi * np.clip(t / INHALE_D, 0, 1)) ** 2
    ad = float(os.environ.get('SPEAKER_INHALE_ADD', '0.85'))        # adduction during the inhale (0 = wide open)
    y, ug, ag = v2.synth(areas, lens, np.zeros(nf), np.full(nf, ad), np.full(nf, 150.0), Pl, teeth=art['teeth'])
    return np.nan_to_num(np.asarray(y, float))


def vowel_notes(vt, pitch, tend, cps):
    """the note each vowel target sings: the highest of the smoothed target pitch (Hz) over its span"""
    tp, fp = (np.asarray(pitch[0], float), np.asarray(pitch[1], float))
    tt = np.arange(int(tend * cps) + 1) / cps; ok = fp > 0
    lf = np.interp(tt, tp[ok], np.log2(fp[ok]))
    k = max(1, int(BREATH_TAU * cps)); pad = np.r_[np.full(k, lf[0]), lf, np.full(k, lf[-1])]
    lf = np.convolve(pad, np.ones(2 * k + 1) / (2 * k + 1), 'same')[k:-k]
    out = []
    for j, (t, v) in enumerate(vt):
        t1 = vt[j + 1][0] if j + 1 < len(vt) else tend
        m = (tt >= t) & (tt < max(t1, t + 1.0 / cps))
        out.append(float(2 ** lf[m].max()) if m.any() else float(2 ** lf[min(int(t * cps), len(lf) - 1)]))
    return out


def t_voice(P0=5.7):
    r = min(P_ONSET_THR / P0, 1.0)
    return float(ONSET / np.pi * np.arccos(1.0 - 2.0 * r))


def timeline(sylls, P0=5.7):
    """-> notes [(midi, dur, first vowel)], vowel targets [(t, vowel)], consonant events [(kind, ph, t_on, t_off)]"""
    ex = lambda ph: [q for p in ph for q in AR.AFFRIC.get(p, [p])]
    sylls = [(m, d, ex(o), n, ex(c)) for m, d, o, n, c in sylls]
    # d39 (SONHOLD): each syllable's vowel length from the base holds (its note minus its coda and the next onset), then
    # its own onset's and coda's sonorants get son_delta for that vowel. Without the switch both helpers return the base.
    Vk = []
    for k_, (midi, d, onset, nucleus, coda) in enumerate(sylls):
        nxt = sylls[k_ + 1][2] if k_ + 1 < len(sylls) else []
        Vk.append(d - sum(kind(p, True)[1] for p in coda) - sum(onset_holds(nxt, coda)))
    def on_h(k_, prev_coda):
        return [max(h + son_delta(p, False, Vk[k_]), 0.0) for p, h in zip(sylls[k_][2], onset_holds(sylls[k_][2], prev_coda))]
    def co_h(k_, p):
        # sp4 (SPEAKER_CODA_K, 1 = as before): the real singers' word-final consonants are short (Row, VocalSet, landmark
        # durations: "down the" n dh 100 ms, "gently" n t l 175-190, "is but" z b 115-150, her "life" f 25-55); ours
        # 215-220, 280-325, 175-180, 120. Each coda consonant's hold x CODA_K
        kk, dd = kind(p, True); return kk, max(dd * CODA_K + son_delta(p, True, Vk[k_]), 0.0)
    # d108 (SPEAKER_FLAPX): the flap across a word boundary. A word-final t / d after a vowel (or r), before an unstressed
    # vowel-initial word, is sung as the next syllable's flap ("but a dream", "get it", "what a"): the VocalSet men voice
    # the t of "but a" (voiced share 0.59, d108), ours closed a full voiceless t (0.00, 70 ms; Whisper "pep-pe-brim").
    # The consonant moves from the coda to the next onset; the flap branch below then sings it.
    _FLAPPED = set()
    if FLAPX and len(LY_.STRESS) == len(sylls):
        for k_ in range(1, len(sylls)):
            pm, pd, pon, pnu, pco = sylls[k_ - 1]
            if pco in (['T'], ['D']) and not sylls[k_][2] and LY_.WORD_START[k_] and LY_.STRESS[k_] == 0:
                sylls[k_ - 1] = (pm, pd, pon, pnu, [])
                sylls[k_] = (sylls[k_][0], sylls[k_][1], list(pco), sylls[k_][3], sylls[k_][4]); _FLAPPED.add(k_)
    # room: the consonants sung inside a note (its coda + the next onset) take at most MAX_CONS of it; longer ones are
    # shortened in proportion (singers compress clusters on short notes; "the stream": s t r 0.41 s on a 0.35 s note)
    sc = []
    for k_, (midi, d, onset, nucleus, coda) in enumerate(sylls):
        need = sum(co_h(k_, p)[1] for p in coda) + (sum(on_h(k_ + 1, coda)) if k_ + 1 < len(sylls) else 0.0)
        sc.append(min(1.0, MAX_CONS * d / need) if need > 0 else 1.0)
    t = 0.0; notes = []; vt = []; ev = []; del _CODA_L[:]; _VON.clear()
    for k_, (midi, d, onset, nucleus, coda) in enumerate(sylls):
        # onset consonants end on the note change (the singers' b releases at +0 ms); the first syllable starts at 0
        f_on = sc[k_ - 1] if k_ else 1.0
        if FLAP and k_ and onset in (['T'], ['D']) and len(LY_.STRESS) == len(sylls) and LY_.STRESS[k_] == 0 \
                and (not LY_.WORD_START[k_] or k_ in _FLAPPED) and sylls[k_ - 1][4] in ([], ['R']):
            # d34 (SPEAKER_FLAP): American English t / d between a vowel and an unstressed vowel in a word is a flap
            # ("little", "better", "water": Zue & Laferriere 1979, ~25-30 ms, voiced). A full aspirated t split
            # "little star" into "it tells car". Voiced, FLAP_HOLD long.
            onset = ['D']; sylls[k_] = (midi, d, onset, nucleus, coda)
            durs = [FLAP_HOLD]
        else:
            durs = [h * f_on for h in on_h(k_, sylls[k_ - 1][4] if k_ else [])]
        # the first syllable's onset starts when the voice does (singers start voicing on the r of "row"; ours fell
        # in the breath ramp before phonation, user 15:48 "r in row weak"): breath rises as a raised cosine over
        # singer.ONSET and phonation starts at the onset threshold (gate S2: 3.88 cmH2O)
        tc = (t - sum(durs)) if k_ else (t_voice(P0) if onset else 0.0)
        # R7 (2026-11-05): the first syllable's onset comes BEFORE its vowel, as every other onset ends on its note change
        # (R3: syllable periods run vowel onset -> vowel onset); the first note is longer by that lead (it used to start
        # the onset at t_voice inside the note: "She" overlapped "sells", the first vowel had no time)
        lead = (tc + sum(durs)) if (k_ == 0 and onset and LEAD) else 0.0
        if k_ == 0 and not onset and LEAD and VLEAD:
            # d34 (SPEAKER_VLEAD): a phrase that starts on a vowel ("I love you", "Old MacDonald", "Amazing grace") had
            # its vowel from t = 0, while the voice starts at t_voice (the breath's rise, ~0.25 s): the first vowel was
            # silent ("I love you" -> "You'll be"). The vowel now starts when the voice does, as an onset consonant does.
            lead = t_voice(P0)
        t += lead
        for p, dd in zip(onset, durs):
            ev.append((kind(p)[0], p, tc, tc + dd)); tc += dd
        t_end = t + d
        nxt = sylls[k_ + 1][2] if k_ + 1 < len(sylls) else []
        coda_d = (sum(co_h(k_, p)[1] for p in coda) + (sum(on_h(k_ + 1, coda)) if k_ + 1 < len(sylls) else 0.0)) * sc[k_]
        vs = []
        for p in nucleus:
            if p in DIPH:
                if OWL and p == 'OW' and coda[:1] == ['L']:
                    # d51 (SPEAKER_OWL): before a coda (dark) l the o's off-glide is the l's own back tongue ([oɫ], not
                    # [oʊɫ]): the sung men's ow before l keeps F2 flat ~1020 Hz (NUS, 24 tokens). Ours glided to the end
                    # target first, through an F3 2040 / F2 1270 middle ("Old" -> "ulg", runs/d51); the start posture
                    # into the l is a clean path (F2 964 -> 1152, F3 2342-2401)
                    vs.append(DIPH[p][0])
                else:
                    vs += list(DIPH[p])
            elif p == 'ER' and ERV:
                # d37 (SPEAKER_ERV): the r-coloured vowel held as a vowel. Its own posture fitted to the library men's sung
                # er (F1 439, F2 1371, F3 2013 Hz; d37: 436 / 1357 / 2008); before, 'ah' then the consonant r for the
                # last 70 % (F2 ~1085, F3 ~1555: "words" sang "wuh-rrr-dz", 4 st darker than the singers)
                vs.append('er')
            elif p == 'ER': vs.append('ah'); ev.append(('liquid', 'R', tc + 0.3 * (t_end - coda_d - tc), t_end - coda_d))
            else: vs.append(VOWEL[p])
        if Y_CARRY > 0 and onset and onset[-1] == 'Y' and vs and vs[0] in targets():
            # d77 (runs/d77): the vowel after y keeps some of the y's front tongue (carry-over coarticulation): the
            # tongue's 7 numbers moved toward the j's by Y_CARRY, lips and the rest the vowel's own. VocalSet's men sing
            # "your" with F2 ~1500 after the y (ours 915); d73: the tenor's oo after y 1365 (ours 1065).
            T_ = targets(); nm = vs[0] + '@y'
            if nm not in T_:
                b_ = np.array(T_[vs[0]], float).copy(); b_[:7] += Y_CARRY * (np.asarray(T_['j'], float)[:7] - b_[:7]); T_[nm] = b_
            vs[0] = nm
        tc = max(tc, t)
        if onset:
            o0 = [e for e in ev if e[1] == onset[0] and e[3] <= tc + 1e-9][-1]
            _VON[len(vt)] = (o0[2], onset[0])
        span = (t_end - coda_d) - tc
        # diphthong: the second target late in the vowel (the glide ends the syllable): at 70 % of the span
        for j, v in enumerate(vs):
            vt.append((tc + span * ((0.5 if (DIPH_GLIDE and v in DIPH_END) else 0.7) if j else 0.0), v))
        tcc = t_end - coda_d
        for p in coda:
            kk, dd = co_h(k_, p); dd *= sc[k_]; ev.append((kk, p, tcc, tcc + dd))
            if p == 'L': _CODA_L.append(round(tcc, 6))
            tcc += dd
        notes.append((midi, d + lead, vs[0]))
        t = t_end
    # a stop followed by another consonant is released before the next one starts (singers release "boat"'s t before
    # "gently"; overlapping closures at the same place made one silent 0.18 s closure, user 15:48 "t in boat almost
    # non-existent"): the stop's hold ends 2 CV_TRANS before the next onset (its release, then the next one's approach)
    ev.sort(key=lambda e: e[2])
    for j in range(len(ev) - 1):
        k, p, a, b = ev[j]
        affr = p in ('D', 'T') and ev[j + 1][1] in (('ZH', 'SH', 'Z', 'S') if HOMORG else ('ZH', 'SH')) and abs(ev[j + 1][2] - b) < 1e-9   # dZ / tS: released into
        son = STOPSON and ev[j + 1][1] in ('R', 'L', 'W', 'Y') and abs(ev[j + 1][2] - b) < 1e-9   # d33: b+r, k+w ...
        gem = HOMORG and k == 'stop' and ev[j + 1][0] == 'stop' and _ART.get(p.lower()) == _ART.get(ev[j + 1][1].lower()) \
            and ev[j + 1][2] - b < 2 * CV_TRANS
        if gem:
            # d39 (HOMORG): two stops on the same articulator in a row ("antelope play", "top part", "red dog") are one
            # closure with no release between (ours released the first p into a 40 ms gap: a x20 burst, d39 click meter):
            # one gesture from the first's closure to the second's release (the second's phone: its release is heard)
            ev[j + 1] = (k, ev[j + 1][1], a, ev[j + 1][3]); ev[j] = None
            continue
        elif k == 'stop' and not affr and not son and ev[j + 1][2] - b < 2 * CV_TRANS:                # its fricative
            ev[j] = (k, p, a, max(a + 0.02, ev[j + 1][2] - 2 * CV_TRANS))
    ev = [e for e in ev if e is not None]
    if AFFR:
        # d50 (SPEAKER_AFFR): an affricate is one gesture, a closure released slowly into its own frication: the sung
        # men's jh is 24-43 ms closure + 51-68 ms frication, ch 41-48 + 91-92 (NUS / GTSinger, d50_jh.py, n 108-178; the
        # frication = from the 2-6 kHz rise to the end). Ours split d + zh / t + sh by the stops' and fricatives' own
        # holds: 32-223 ms closure, 6-34 ms frication ("range" -> "rain", runs/d50). The pair's total (the note's room)
        # is kept; the closure takes the singers' share of it (jh 0.36, ch 0.33: the mean of the two corpora).
        for j in range(len(ev) - 1):
            k1, p1, a1, b1 = ev[j]; k2, p2, a2, b2 = ev[j + 1]
            if k1 == 'stop' and (p1, p2) in (('D', 'ZH'), ('T', 'SH')) and abs(b1 - a2) < 1e-6:
                c_ = a1 + (min(0.7, AFFR_CLOS[p1] * AFFR_CK) * (b2 - a1))
                ev[j] = (k1, p1, a1, c_); ev[j + 1] = (k2, p2, c_, b2)
    m_, d_, v_ = notes[-1]; notes[-1] = (m_, d_ + TAIL, v_)
    return notes, vt, ev, t + TAIL


def _mj(t, t0, t1):
    return SV.minjerk((t - t0) / max(t1 - t0, 1e-9))


# the singer's technique in the tract (g_tract: larynx lowered 0.8 cm, hypopharynx widened; Mainka 2015). V2_SING=0 = speech
# posture (P2 scan, 2026-11-11)
SING = os.environ.get('V2_SING', '1') == '1'
_BODYKW = {}
def body_kw():
    """plan step 1b (2026-11-11): V2_BODY=female scales the walls by Vorperian et al. 2011's female / male ratios about
    the glottis end of the posterior wall, with the female lip thickness and the epilarynx length scaled by the vertical
    ratio — exactly as g_vowels validates them on VocalSet women (g_vowels.FEM; no new number). Male: no keywords."""
    import v2
    st = v2.VOICE_T
    if not _BODYKW and st != 0.0:
        # d34: V2_VOICE(_T) = s: every ratio to the power s (1 = the woman as before, 0 = the man, in between / beyond)
        T = targets(); O = GTR.outer_wall(T['A'])
        fx_ = float(os.environ.get('V2_FEM_X', GV.FEM['x'])); fy_ = float(os.environ.get('V2_FEM_Y', GV.FEM['y']))   # d35: the woman's tract ratios (default Vorperian 2011)
        # d101 (V2_FEM_S): her size, both ratios times s (a smaller / taller woman: Story 2018's adult women 15.6 cm, the
        # spread of adults ~ +-5 %); 1 = as before
        fs_ = float(os.environ.get('V2_FEM_S', '1')); fx_ *= fs_; fy_ *= fs_
        _BODYKW.update(scale=dict(x=fx_ ** st, y=fy_ ** st, about=(O[-1, 0], O[-1, 1])),
                       lip_th=1.47 * (GV.FEM['lip_th'] / 1.47) ** st, epi=(GTR.EPI[0] * fy_ ** st, GTR.EPI[1]))
    return _BODYKW


def frame_areas(x, n):
    T = targets()
    a, seg = GTR.area_function(T['A'], x[:7], T['R'], x[7], x[8], sing=SING, **body_kw())
    s = np.r_[0, np.cumsum(seg)]; L = s[-1]; c = 0.5 * (s[:-1] + s[1:])
    if HARM_AREA:
        # 2026-11-04 (click root cause): the min-preserving point sampling below is a DISCRETE switch: as the tube length shifts by
        # 0.001 cm the cell at the incisor boundary flips between the oral value (0.5 cm^2) and the lip tube (4.7): the front cavity of a
        # stop changes volume by ~1.7 cm^3 in one step = the click at every consonant. Here each cell takes the series-inertance mean
        # A = dx / integral(ds / A): a narrow constriction still dominates (a closure stays closed) and the value is CONTINUOUS in
        # position and length. No new number.
        F = np.r_[0.0, np.cumsum(seg / np.maximum(a, 1e-4))]
        edges = np.arange(n + 1) * L / n
        Fe = np.interp(edges, s, F)
        return np.maximum((L / n) / np.maximum(np.diff(Fe), 1e-12), 1e-3), L
    g = (np.arange(n) + 0.5) * L / n
    # min-preserving resample (a closure narrower than a grid cell must stay closed: Routine 1 2026-11-02)
    A = np.interp(g, c, a)
    cell = np.minimum((c / L * n).astype(int), n - 1)
    np.minimum.at(A, cell, a)
    return A, L


def frame_open(x, n):
    """M14 (2026-11-04) contact element: the TRUE open area of each network cell, on the same cells and the same series-
    inertance mean as frame_areas, but from the unfloored geometry (g_tract floor 0): a cell any part of which is in tissue
    contact is 0 (no flow can pass a touching wall), and the value grows continuously from 0 as the walls part. The network
    keeps frame_areas (floored) for the cell VOLUMES; the boundary flows use this. No new number."""
    T = targets()
    a, seg = GTR.area_function(T['A'], x[:7], T['R'], x[7], x[8], sing=SING, floor=0.0, **body_kw())
    s = np.r_[0, np.cumsum(seg)]; L = s[-1]
    # contact segments: an infinite series inertance; any cell containing (part of) one is closed
    shut = a <= 0.0
    F = np.r_[0.0, np.cumsum(np.where(shut, 0.0, seg / np.where(shut, 1.0, a)))]
    Z = np.r_[0.0, np.cumsum(shut * seg)]                    # contact length along the tract
    edges = np.arange(n + 1) * L / n
    Fe = np.interp(edges, s, F); Ze = np.interp(edges, s, Z)
    g = (L / n) / np.maximum(np.diff(Fe), 1e-12)
    return np.where(np.diff(Ze) > 1e-9, 0.0, g)


def build(sylls, cps, n_grid=None, P0=5.7, pitch=None):
    """the singer's plan, in two parts (d53, stage 1 of the brain): build_motor (the brain: what the articulators do, per
    frame and per gesture) -> body_geometry (the body: the tract's shape from those movements). pitch: the target pitch on
    the build's clock, (times s, Hz), for 3b-3's opening; None = from the score's notes"""
    return body_geometry(build_motor(sylls, cps, n_grid, P0, pitch))


# d53 (stage 1): the motor plan's fields: the articulators' paths x (per frame: the tongue's 7 numbers, lip opening, lip
# protrusion), the velum's port vp, the folds' adduction addu, and the gesture score (overlays: each consonant's activation
# and target, with the hand-over factors ov_fac / ov_ext / ov_key, stops, sonorants), the clock (cps, tt, nchunk, final)
# and the score it came from (sylls, notes, vt, ev, vw, opening, P0). T: the vowel postures the plan used (the body's).
MOTOR_FIELDS = ('P0', 'T', 'addu', 'busy', 'cps', 'ev', 'final', 'n_grid', 'nchunk', 'notes', 'opening', 'ov_ext', 'ov_fac', 'ov_key', 'overlays', 'son', 'stops', 'sylls', 'tt', 'vp', 'vt', 'vw', 'wout', 'wpre', 'wsh', 'wtg', 'x')


def build_motor(sylls, cps, n_grid=None, P0=5.7, pitch=None):
    """the brain's part of build(): syllables -> the motor plan (dict of MOTOR_FIELDS)"""
    T = targets()
    notes, vt, ev, Tend = timeline(sylls, P0)
    nchunk = int(Tend * cps); tt = np.arange(nchunk) / cps
    P = np.array([T[v] for _, v in vt]); tv = np.array([t for t, _ in vt])
    opening = []
    if JAWC_T >= 0:                                        # d74: one jaw, the tongue and lips compensating
        if pitch is None:
            ed = np.r_[0.0, np.cumsum([d for _, d, _ in notes])]
            pitch = (np.r_[ed[:-1], ed[1:] - 1e-6], np.r_[[440.0 * 2 ** ((m - 69) / 12.0) for m, _, _ in notes] * 2])
            o = np.argsort(pitch[0]); pitch = (pitch[0][o], pitch[1][o])
        for j, (fv, (t, v)) in enumerate(zip(vowel_notes(vt, pitch, Tend - TAIL, cps), vt)):
            if v not in T or v == 'sil': continue
            P[j], a, f1 = jaw_posture(v, fv); opening.append((float(t), v, round(fv, 1), round(a, 3), round(f1, 1)))
    elif OPEN_K > 0:
        if pitch is None:                                  # typed text: the score's notes (midi, dur) back to back
            ed = np.r_[0.0, np.cumsum([d for _, d, _ in notes])]
            pitch = (np.r_[ed[:-1], ed[1:] - 1e-6], np.r_[[440.0 * 2 ** ((m - 69) / 12.0) for m, _, _ in notes] * 2])
            o = np.argsort(pitch[0]); pitch = (pitch[0][o], pitch[1][o])
        for j, (fv, (t, v)) in enumerate(zip(vowel_notes(vt, pitch, Tend - TAIL, cps), vt)):
            P[j], a, f1 = opened(v, OPEN_K * fv); opening.append((float(t), v, round(fv, 1), round(a, 3), round(f1, 1)))
    if SINGJAW > 0 and JAWC_T < 0:
        P = np.array([_jaw(p, SINGJAW) if v in T and v != 'sil' else p for p, (_, v) in zip(P, vt)])
    x = np.empty((nchunk, 9)); x[:] = P[0]
    sj = np.ones((nchunk, len(vt) + 1)); sj[:, len(vt)] = 0.0
    for j in range(1, len(vt)):
        s = _mj(tt, tv[j] - 0.5 * VV_TRANS, tv[j] + 0.5 * VV_TRANS)
        if VVO > 0 and j in _VON:
            cm = 0.5 * (_VON[j][0] + tv[j])
            s = _mj(tt, cm - 0.5 * VVO, cm + 0.5 * VVO)
        elif VINPHASE and j in _VON and (VINPHASE == 'all' or _VON[j][1] == 'HH'):
            # d39: the hand-over starts with the onset's gesture: an h's is its glottal opening (CV_TRANS before t_on, the
            # same window as the abduction below); another consonant's is its approach (trans(ph)[0] before t_on)
            o_t, o_p = _VON[j]
            g0 = o_t - (CV_TRANS if o_p == 'HH' else trans(o_p)[0])
            s = _mj(tt, g0, g0 + (VV_TRANS if (o_p == 'HH' and 'h' not in SKIN) else VV_IN))
        if DIPH_GLIDE and vt[j][1] in DIPH_END:
            # D19: a diphthong glides through most of its vowel (the men's ow / aw paths move from 10 % to 75 %), not a
            # held start and a 35 ms flip: the hand-over from the start target spans its own share of the vowel
            w_ = 1.2 * (tv[j] - tv[j - 1])
            s = _mj(tt, tv[j] - 0.5 * w_, tv[j] + 0.5 * w_)
        sj[:, j] = s
        x = x + (P[j] - P[j - 1])[None, :] * s[:, None]
    vw = np.clip(sj[:, :-1] - sj[:, 1:], 0.0, 1.0)
    vp = np.zeros(nchunk); addu = np.ones(nchunk); busy = np.zeros(nchunk); son = []
    vpobs_pre = []; vpobs_post = []
    # d52 (SPEAKER_AFFRJ): the stop of an affricate (D + ZH / T + SH, AFFR's split) closes with the blade at the fricative's
    # own place. As a tip-alveolar d its release opened cells in front of the zh while the zh's blade narrowed behind: the
    # channel flickered 0.057 -> 0 -> 0.026 -> 0.071 cm^2 and "range"'s j had ~25 ms of real frication (singers 51-68 ms;
    # runs/d52). Its release now opens straight into the zh's channel (the stop + fricative at one place: an affricate).
    _afj = {round(a2, 6) for (k1, p1, a1, b1), (k2, p2, a2, b2) in zip(ev[:-1], ev[1:])
            if AFFRJ and k1 == 'stop' and (p1, p2) in (('D', 'ZH'), ('T', 'SH')) and abs(b1 - a2) < 1e-6}
    # and a nasal right before an affricate takes its place ("range", "change", "lunch": the n is made at the j's place;
    # homorganic within the word): an alveolar n then a postalveolar closure opened the tract between them (0.026 cm^2
    # with the velum rising, runs/d52)
    _afn = {round(a1, 6) for (k1, p1, a1, b1), (k2, p2, a2, b2) in zip(ev[:-1], ev[1:])
            if AFFRJ and k1 == 'stop' and (p1, p2) in (('D', 'ZH'), ('T', 'SH')) and abs(b1 - a2) < 1e-6}
    def _tkey(ph_, t_off_):
        if _afj and ph_ in ('D', 'T') and round(t_off_, 6) in _afj: return {'D': 'dj', 'T': 'tj'}[ph_]
        if _afn and ph_ == 'N' and any(abs(t_off_ - a_) < 0.005 for a_ in _afn): return 'nj'
        return PH[ph_]
    final = Tend - TAIL - 1e-6
    stops = []; nas = []
    ov_key = []; ov_hold = []; ov_rise = []; ov_art = []; ov_tin = []; ov_ext = []
    overlays = []                         # (envelope, consonant): applied per chunk weakest first, so the consonant
                                          # nearest its full target wins an overlap (the r entry of "stream" had
                                          # overwritten s and t when applied last)
    prev_off = -1.0; prev_off_art = {}; last_c = (-1.0, None, None)
    # D3 (2026-11-17, runs/d3): the obstruents' holds, for the velopharyngeal seal (SPEAKER_SEAL)
    obs = sorted([(a_, b_, p_.lower()) for k_, p_, a_, b_ in ev if k_ in ('stop', 'fric')])
    for k, ph, t_on, t_off in sorted(ev, key=lambda e: e[2]):
        tin, tout = trans(ph)
        if CB.get('tin'):
            _ks = float(CB['tin'].get(CB_GROUP.get(ph, ''), 1.0)); tin, tout = tin * _ks, tout * _ks    # d54: the brain's
        # d49 (SPEAKER_XART): M11's wait is one articulator's: the lips are free while the tongue holds an s, so the f of
        # "its fleece" may approach at its measured speed during it (gestural overlap across articulators; Browman &
        # Goldstein 1990, Byrd 1996). Waiting on any consonant squeezed the f's lip closing into CV_TRANS: 1.6 -> 0.31 cm^2
        # in one 10 ms frame, the s cut 25 dB before the f (runs/d49). Same-articulator clusters wait as before.
        a_cur = _ART.get(PH.get(ph, ph.lower()), 'tip')
        po_ = prev_off_art.get(a_cur, -1.0) if XART else prev_off
        late_ = None
        if XART2 and k != 'h' and last_c[1] is not None and last_c[1] != a_cur and abs(last_c[0] - t_on) < 1e-6 \
                and _RANK[a_cur] < _RANK[last_c[1]] and tin > 0:
            # d51 (SPEAKER_XART=2): recoverability (Chitoran, Goldstein & Byrd 2002): when the second consonant is made in
            # FRONT of the first (tongue -> lips: "its fleece"), its constriction would hide the first's release, so speakers
            # overlap them less: the second's gesture starts at the first's release and moves at its measured speed (not
            # squeezed into CV_TRANS: the f's lips shut in one 10 ms frame and cut the s, runs/d49). Front-to-back
            # sequences (lips -> tongue) overlap freely (XART's per-articulator wait).
            late_ = t_on - (XART2_KF if (k == 'fric' and last_c[2] is not None and any(k_ == 'fric' and p_ == last_c[2] and abs(b_ - t_on) < 1e-6 for k_, p_, a_, b_ in ev)) else XART2_K) * tin          # the share of its movement made before the first's release (fitted)
            if RTT:
                # d56: anchor the share at which the second's constriction reaches the first's channel area on the
                # boundary (bisection, as M11's contact share; no new number). Never that narrow: its target at the boundary.
                ic = min(int(t_on * cps), nchunk - 1); xc = x[ic].copy()
                A1 = float(frame_areas(GC.target(_tkey(last_c[2], t_on), xc), 40)[0].min())
                tg2 = GC.target(_tkey(ph, t_off), xc)
                ec = 1.0
                if frame_areas(tg2, 40)[0].min() <= A1:
                    lo_, hi_ = 0.0, 1.0
                    for _ in range(12):
                        m_ = 0.5 * (lo_ + hi_)
                        if frame_areas(xc + (tg2 - xc) * m_, 40)[0].min() <= A1: hi_ = m_
                        else: lo_ = m_
                    ec = hi_
                ss_ = np.linspace(0, 1, 2001)
                late_ = t_on - tin * ss_[min(np.searchsorted(SV.minjerk(ss_), ec), 2000)]
        elif CODAL and ph == 'L' and round(t_on, 6) in _CODA_L and tin > 0 and t_on - po_ >= tin:
            # d52 (SPEAKER_CODAL): a coda l after its vowel. The singers' F2 leaves the vowel at the l's label and is still
            # moving 40 ms into it (GTSinger men, ow / eh / ah / iy + l: the label is where the tongue starts); ours had
            # reached the l's F2 10-20 ms BEFORE the label, its movement begun 50-60 ms into the vowel ("Old" -> "uld",
            # the o's last third spent on the l: runs/d52). The l's movement starts at its label, at its measured speed.
            late_ = t_on
        elif KIN_MRI and k != 'h' and t_on - po_ < tin:
            # M11: in a consonant cluster the next gesture starts from where the previous one holds (s -> t of "stream"):
            # it may not begin before the previous consonant's hold ends, so each reaches its own target (floor CV_TRANS)
            tin = max(CV_TRANS, t_on - po_)
        if k != 'h':
            prev_off = max(prev_off, t_off)
            prev_off_art[a_cur] = max(prev_off_art.get(a_cur, -1.0), t_off); last_c = (t_off, a_cur, ph)
        rise = _mj(tt, t_on - tin, t_on) if late_ is None else _mj(tt, late_, late_ + tin)
        t_rel_ = t_off if late_ is None else max(t_off, late_ + 0.8 * tin)    # d51: a late start reaches its target first
        if C1LAG > 0 and XART2 and k == 'fric' and t_off < final:
            nx2 = [(k2, p2) for k2, p2, a2, b2 in ev if k2 == 'fric' and abs(a2 - t_off) < 1e-6
                   and _RANK[_ART.get(PH.get(p2, p2.lower()), 'tip')] < _RANK[a_cur]]
            if nx2:
                t_rel_ = max(t_rel_, t_off + C1LAG * trans(nx2[0][1])[0])
        fall = 1 - _mj(tt, t_rel_, t_rel_ + tout) if t_off < final else np.ones_like(tt)
        ext = 1.0
        if KIN_MRI and k in ('stop', 'nasal'):
            # M11: the consonant targets lie beyond the wall (a virtual target), so contact comes before the gesture ends:
            # with the slower measured gestures the closure began ~50 ms before the score's closure time. Anchor the
            # CONTACT, not the end of the movement, on the singers' measured closure [t_on, t_off]: e_c = the gesture
            # share at which the closure first closes (geometry, bisection), and the paths are shifted so that
            # rise(t_on) = fall(t_off) = e_c. No new number (closed = A_CLOSED of the network).
            ic = min(int(t_on * cps), nchunk - 1); xc = x[ic].copy(); tg = GC.target(_tkey(ph, t_off), xc)
            lo_, hi_ = 0.0, 1.0
            if frame_areas(tg, 40)[0].min() <= A_CONTACT:
                for _ in range(12):
                    m_ = 0.5 * (lo_ + hi_)
                    if frame_areas(xc + (tg - xc) * m_, 40)[0].min() <= A_CONTACT: hi_ = m_
                    else: lo_ = m_
                ec = hi_
                if STOP_VT and k == 'stop' and ec > 0.5:
                    ext = ec / 0.5; ec = 0.5           # the same direction, reached twice as far: contact at share 0.5
                ss = np.linspace(0, 1, 2001); mj_ = SV.minjerk(ss)
                if ext > 1.0:          # revision 9: the travelled 10-90 % (shares 0.1 / ext .. 0.9 / ext) takes the measured time
                    _s = 0.507 / (ss[np.searchsorted(mj_, 0.9 / ext)] - ss[np.searchsorted(mj_, 0.1 / ext)])
                    tin = tin * _s; tout = tout * _s
                tau_c = ss[np.searchsorted(mj_, ec)]; tau_o = ss[np.searchsorted(mj_, 1.0 - ec)]
                rise = _mj(tt, t_on - tin * tau_c, t_on - tin * tau_c + tin)
                if t_off < final:
                    fall = 1 - _mj(tt, t_off - tout * tau_o, t_off - tout * tau_o + tout)
        if FFHAND and k == 'fric' and t_off < final:
            # d49 (SPEAKER_FFHAND): two fricatives on different articulators ("its fleece": the tongue's s, then the lips'
            # f). The acoustic boundary is where the noise source hands over: where the two constrictions are equally narrow.
            # With the first's release starting at the boundary and the second already formed, both were fully narrow for
            # ~25 ms: the s muffled behind the f's lips, the f's own jet choked by the tongue — the hiss fell 25-30 dB where
            # the singers' runs on (GTSinger men, 16 s/z -> f/v joins: 2-6 kHz within 2 dB across the boundary; runs/d49).
            # The first's release now starts early by the time its channel takes to open to the second's target area
            # (geometry, bisection, as M11's contact share; no new number).
            a1_ = _ART.get(PH.get(ph, ph.lower()), 'tip')
            nx_ = [p2 for k2, p2, a2, b2 in ev if k2 == 'fric' and abs(a2 - t_off) < 1e-6 and _ART.get(PH.get(p2, p2.lower()), 'tip') != a1_]
            if RTT and XART2 and nx_ and _RANK[_ART.get(PH.get(nx_[0], nx_[0].lower()), 'tip')] < _RANK[a1_]:
                nx_ = []          # d56: the second is in front: release-to-target phasing times this hand-over
            if nx_:
                ic = min(int(t_off * cps), nchunk - 1); xc = x[ic].copy()
                tg1 = GC.target(PH.get(ph, ph.lower()), xc); A2 = float(frame_areas(GC.target(PH.get(nx_[0], nx_[0].lower()), xc), 40)[0].min())
                if frame_areas(tg1, 40)[0].min() < A2:
                    lo_, hi_ = 0.0, 1.0
                    for _ in range(12):
                        m_ = 0.5 * (lo_ + hi_)
                        if frame_areas(tg1 + (xc - tg1) * m_, 40)[0].min() >= A2: hi_ = m_
                        else: lo_ = m_
                    ss = np.linspace(0, 1, 2001); tau_eq = ss[np.searchsorted(SV.minjerk(ss), hi_)]
                    fall = 1 - _mj(tt, t_off - tout * tau_eq, t_off - tout * tau_eq + tout)
        env = np.minimum(rise, fall)
        if GLOT_TIMING and k == 'stop' and ph in AR.VOICELESS:
            tp = max(t_on + 0.005, t_off - GL_PEAK)
            t_rd = tp
            if SCLUST and any(p_ in ('S', 'SH') and abs(b_ - t_on) < 1e-6 for k_, p_, a_, b_ in ev):
                # d34 (SPEAKER_SCLUST): s + voiceless stop ("stream", "star", "sky", "spin") is ONE glottal opening that
                # peaks in the fricative and closes during the stop (Yoshioka, Loefqvist & Hirose 1981; Loefqvist &
                # Yoshioka 1980): the stop is unaspirated. Ours gave the stop its own peak at the release, so the r of
                # "stream" sat in the stop's breath (bench: r -34.7 dB re the vowel, men -0.1; heard "steam").
                tp = t_on + 0.005; t_rd = t_on
            if XOVER:
                # D19 (runs/d19): a voiceless stop released into another consonant (a cluster: "boat gently") stays
                # voiceless until that consonant closes; the glottis re-adducts into the next consonant's onset instead
                # of during the open gap, where it voiced a short vowel ("boat-uh-gently")
                nx = [a_ for k_, p_, a_, b_ in ev if a_ >= t_off - 1e-9 and k_ != 'h' and (k_, p_, a_, b_) != (k, ph, t_on, t_off)]
                if SONVOICE:
                    # d45: only an obstruent keeps the stop's opening (the D19 case, "boat gently"); a sonorant after
                    # it is voiced in singing (sw / tw / kw / pl / tr: NUS + GTSinger men voiced 1.00, -1..-2 dB re the
                    # vowel; ours were 0-0.6 voiced at -13..-24 dB, runs/d44 gap 2)
                    nx = [a_ for k_, p_, a_, b_ in ev if a_ >= t_off - 1e-9 and k_ in ('stop', 'fric', 'affric') and (k_, p_, a_, b_) != (k, ph, t_on, t_off)]
                if nx and min(nx) - t_off <= 2 * CV_TRANS + 1e-6:
                    t_rd = max(tp, min(nx) - GL_READD)
            if SONVOICE and any(k_ in ('liquid', 'glide') and abs(a_ - t_off) < 0.03 for k_, p_, a_, b_ in ev):
                # d45: a stop released into a sonorant (tw, kw, pl, tr): the singers voice the sonorant fully (1.00,
                # -1..-2 dB re the vowel); the folds are together by the release instead of a VOT after it (the cluster's
                # one glottal gesture ends with the stop, as the s-stop cluster's does, d34)
                tp = max(t_on + 0.005, t_off - GL_READD - 0.005); t_rd = tp
            grd = GL_READD * _GBR.get(ph, 1.0); t_rd = max(t_on + 0.005, t_rd + _GBS.get(ph, 0.0)); tp = min(tp, t_rd)
            g = np.minimum(_mj(tt, t_on, tp), np.where(tt < t_rd, 1.0, 1 - _mj(tt, t_rd, t_rd + grd)))
            # lr6 (SPEAKER_VLS_ADD, off = H_ADD): the sung voiceless stop's adduction at its opening's peak. The real
            # singers' t closures stay ~20 ms quiet at -24..-35 dB re the vowel, a voice bar (VocalSet Row, 9 + 9
            # singers); ours went 60-85 ms dead (-59..-89 dB) with the folds fully apart
            addu = np.minimum(addu, 1 - (1 - VLS_ADD) * g)
        elif JH_ADD < 1.0 and k == 'fric' and ph == 'ZH' and any(p_ == 'D' and abs(b_ - t_on) < 1e-6 for k_, p_, a_, b_ in ev):
            # d50 (SPEAKER_JH_ADD): the affricate j's own glottis. The sung men's jh is mostly voiceless through its
            # frication (NUS / GTSinger, n 187: voiced 0.17 / 0.37, -15.9 / -14.2 dB re vowel, 94 ms); ours, a d + a voiced zh
            # at z's adduction (0.83), sat at -19..-28 dB and 25-35 ms of weak noise: "range" heard "rain" (runs/d50). One
            # opening over the whole affricate (its closure and frication), adduction JH_ADD at its middle, fitted to theirs.
            a_on = max([a_ for k_, p_, a_, b_ in ev if p_ == 'D' and abs(b_ - t_on) < 1e-6])
            mid = 0.5 * (a_on + t_off); w = np.clip(1 - np.abs(tt - mid) / (0.5 * (t_off - a_on) + CV_TRANS), 0, 1)
            addu = np.minimum(addu, 1 - (1 - JH_ADD) * SV.minjerk(w))
        elif VFRIC_ADD < 1.0 and k == 'fric' and ph in VFRIC_SET:
            # d39: with the geometric folds (d36) a slight opening goes breathy instead of stopping the voice (the d34
            # failure). Fitted on the NUS singers' word-final z (n 107: hiss 3-8 kHz -20.4 dB re vowel, voiced share 0.55):
            # 0.92 -> ours -23 dB / 0.36 (was -35 / 1.00). Their v is fully voiced (n 233: 1.00, hiss -36.7, already ours),
            # so SPEAKER_VFRIC_SET (default all four, as d34) can leave v / dh out.
            # d34 (SPEAKER_VFRIC_ADD): voiced fricatives keep the glottis slightly apart (Stevens 1998 ch. 8: a larger glottal
            # opening than in vowels lets enough air through the constriction for frication while the folds still
            # vibrate); fully adducted, ours were vowel-loud and dark ("love" v -6.9 dB re the vowel, 1250 Hz; men -19,
            # 2840). Same window as the voiceless fricatives', adduction VFRIC_ADD at the middle (hand-picked, flagged).
            mid = 0.5 * (t_on + t_off); w = np.clip(1 - np.abs(tt - mid) / (0.5 * (t_off - t_on) + CV_TRANS), 0, 1)
            va_ = VFRIC_ADD
            if ph == 'ZH' and os.environ.get('SPEAKER_ZH_ADD_F'):
                # lr7 (SPEAKER_ZH_ADD_F, unset = VFRIC_ADD): her zh's adduction, along the voice axis. At 0.83 her folds,
                # slightly apart under the zh's back pressure, jumped up 6-13 st in "gently"'s j (real women 2.6 st
                # median; the man 0.4 st at the same 0.83); 0.90 brings hers to 0.2 st
                import v2 as _v2z
                s_ = float(np.clip(_v2z.VOICE_T, 0.0, 1.0)); va_ = (1 - s_) * VFRIC_ADD + s_ * float(os.environ['SPEAKER_ZH_ADD_F'])
            addu = np.minimum(addu, 1 - (1 - va_) * SV.minjerk(w))
        elif ph in AR.VOICELESS or k == 'h':
            mid = 0.5 * (t_on + t_off); w = np.clip(1 - np.abs(tt - mid) / (0.5 * (t_off - t_on) + CV_TRANS), 0, 1)
            if SONVOICE and k == 'fric':
                # d45: the fricative's opening peaks mid-fricative and the folds are back together by FR_READD after
                # its end (Loefqvist & Yoshioka 1980: the glottal gesture of s ends near the fricative's offset); the
                # symmetric window (+-CV_TRANS around the hold) kept the next sonorant / vowel breathy ("sweet")
                frd = FR_READD * _GBR.get(ph, 1.0); m2 = mid + _GBS.get(ph, 0.0)
                wr = np.clip(1 - (tt - m2) / max(0.5 * (t_off - t_on) + frd, 0.005), 0, 1)
                w = np.where(tt > m2, np.minimum(wr, np.where(tt > mid, 1.0, w)), w)
            ha = H_ADD_H
            if k == 'h' and H_ADDV > 0:
                # after a voiced sound: a vowel within 0.6 s before it and no voiceless obstruent ending at its onset
                vl_prev = any(p_ in AR.VOICELESS and abs(b_ - t_on) < 0.03 for k_, p_, a_, b_ in ev)
                if (not vl_prev) and any(t_on - 0.6 < tv_ < t_on - 0.02 for tv_, _ in vt):
                    ha = H_ADDV
            addu = np.minimum(addu, 1 - (1 - (ha if k == 'h' else H_ADD)) * SV.minjerk(w))
            if k == 'h': continue
        if k in ('nasal', 'liquid', 'glide'):
            son.append((ph, k, env.copy()))
        overlays.append((env, 'lx' if (DARKL and ph == 'L' and round(t_on, 6) in _CODA_L) else _tkey(ph, t_off))); ov_key.append((k in ('stop', 'nasal'), t_on)); ov_hold.append((t_on, t_off)); ov_rise.append(rise); ov_art.append(_ART.get(ph.lower(), ph.lower())); ov_tin.append(tin); ov_ext.append(ext)
        busy = np.maximum(busy, env)
        if k == 'nasal':
            anp = SV.CONS[PH[ph]][7] * PORT_K     # D6: PORT_K scales the nasal port (a probe switch until measured)
            _sh = 0.5 * (VP_TRANS - CV_TRANS) if VP_CENTRE else 0.0    # R30: shift the slow swing so its midpoint stays where the old one's was
            if VP_MEAS:      # R35: 90 % point of the opening at t_on, 10 % point of the closing at t_off (min-jerk 10 % at tau 0.247)
                pr = _mj(tt, t_on - 0.753 * VP_M_T + VP_SHIFT, t_on + 0.247 * VP_M_T + VP_SHIFT)
                pf = 1 - _mj(tt, t_off - 0.247 * VP_M_T, t_off + 0.753 * VP_M_T) if t_off < final else np.ones_like(tt)
            else:
                pr = _mj(tt, t_on - VP_LEAD - VP_TRANS + _sh, t_on - VP_LEAD + _sh)
                pf = 1 - _mj(tt, t_off + VP_LEAD - _sh, t_off + VP_LEAD + VP_TRANS - _sh) if t_off < final else np.ones_like(tt)
            if SEAL:
                # D3: an obstruent needs a sealed velopharyngeal port: its pressure has nowhere else to build, and a port
                # over ~0.2 cm^2 during one is heard as nasal emission (Warren's aerodynamic measurements). The
                # anticipation of a nasal runs through vowels, not through an obstruent (Bell-Berti 1976; Moll & Daniloff
                # 1971): the port starts to open at the preceding obstruent's release and is shut again at the next
                # obstruent's onset. A stop on the same articulator right before the nasal (d n, t n, b m, p m: "hidden")
                # is released through the nose: the port may open from the middle of its closure.
                art_n = _ART.get(ph.lower(), ph.lower())
                s0 = t_on - VP_LEAD - VP_TRANS + _sh
                prev = [(a_, b_, q_) for a_, b_, q_ in obs if s0 < b_ <= t_on + 0.005]
                if prev:
                    a_, b_, q_ = max(prev, key=lambda r: r[1])
                    homo = abs(b_ - t_on) < (0.03 if VPOBS else 0.005) and q_ in SEAL_STOPS and _ART.get(q_, q_) == art_n
                    ts = max(s0, 0.5 * (a_ + b_)) if homo else b_
                    _part = 'homo' if homo else ('stop' if q_ in SEAL_STOPS else 'fric')
                    if VPOBS and _part in VPOBS_SET and abs(b_ - t_on) < 0.03 and q_ in ('b', 'd', 'g', 'v', 'dh', 'z', 'zh'):
                        # (voiced obstruents only: the dropout is the voice's; a voiceless one keeps its pressure to its
                        # release, and t n / p m keep D3's mid-closure nasal release)
                        # d52 (SPEAKER_VPOBS): the velum's lowering is centred on the oral release out of the obstruent
                        # right before the nasal, as its raising is centred on the obstruent's onset after one (below). Begun
                        # at the release, the port opened 20-45 ms after the tract had sealed for the nasal (lips / tongue
                        # already shut): mouth and nose shut together, the flow collapsed and the voice dropped out ("give
                        # me", "cold night": a 100-190 c tracker swing heard as a quick pitch wobble; the folds' own pitch
                        # moved +-20 c). Singers across voiced obstruent -> nasal joins: 60-500 Hz dip -2 dB (GTSinger, 140);
                        # ours -10.7 (runs/d52). A homorganic stop before the nasal (d n, b m, also across a word's edge,
                        # 'cold night'): the singers' voice runs on through it (d-n -2.1, d-m -0.9 dB: the stop is the nasal's
                        # own closure, its velum already lowering), so the port is centred on the stop's closure onset; D3
                        # had it from mid-closure and VEL_SHUT kept it shut until the release (the 'cold night' dropout).
                        ts = (a_ if homo else b_) - 0.5 * VP_TRANS
                        vpobs_pre.append((a_, b_))
                    pr = _mj(tt, ts, ts + VP_TRANS)
                e0 = t_off + VP_LEAD + VP_TRANS - _sh
                nxt = [(a_, b_, q_) for a_, b_, q_ in obs if t_off - 0.005 <= a_ < e0]
                if nxt and t_off < final:
                    a_ = min(r[0] for r in nxt)
                    # the velum's raising is centred on the obstruent's onset, i.e. on the oral release out of the
                    # nasal's closure: shut before it, the closed tract builds pressure and the release becomes an
                    # inserted stop (n s -> n t s; first try, runs/d3: the bench's n s / n d / n b got 2-5 dB worse)
                    pf = 1 - _mj(tt, a_ - 0.5 * VP_OBS_T, a_ + 0.5 * VP_OBS_T)
                    if VPOBS and 'dh' in VPOBS_SET:
                        # d52: a nasal into dh ('in the', also through a short homorganic d: 'and the'): speakers nasalize the
                        # dh (Manuel 1995): the velum stays lowered through it and rises at its end. The singers' voice runs
                        # on (60-500 Hz dip, GTSinger: n dh -1.8 dB, n d dh -1.9); ours raised the velum at the d / dh onset
                        # with the tip still shut from the n: a sealed tract, -9.7 dB and a pitch tracker swing.
                        ch_ = sorted(nxt); k_ = 0
                        if ch_ and ch_[0][2] == 'd' and len(ch_) > 1 and ch_[1][2] == 'dh': k_ = 1
                        elif not (ch_ and ch_[0][2] == 'dh'): k_ = None
                        if k_ is not None and ch_[k_][0] - (ch_[k_ - 1][1] if k_ else t_off) < 0.04:
                            e_ = ch_[k_][1]
                            pf = 1 - _mj(tt, e_ - 0.5 * VP_TRANS, e_ + 0.5 * VP_TRANS)
                            if k_: vpobs_post.append((ch_[0][0], ch_[0][1]))
                elif VPSON and t_off < final:
                    # d38 (SPEAKER_VPSON): a nasal released straight into a glide / liquid ("than words", "in love"): the
                    # port stayed fully open VP_LEAD past the release and closed only at the vowel, so the whole w / l was
                    # nasal (our w after n sat at the n's level, -9..-11 dB re its vowel; singers' w -2.5 dB). The velum's
                    # raising is centred on the sonorant's onset, as for an obstruent (same rule, no new number).
                    son_nx = [a_ for k_, p_, a_, b_ in ev if k_ in ('glide', 'liquid') and abs(a_ - t_off) < 0.006]
                    if son_nx:
                        a_ = son_nx[0]; pf = 1 - _mj(tt, a_ - 0.5 * VP_TRANS, a_ + 0.5 * VP_TRANS)
            if VB_ADJ:
                # d53 (the brain's velum, residual form): the rules' own opening / closing paths shifted in time by a
                # learned offset per join class (d53_vbrain3: the class of the sound before the nasal / after it). All
                # offsets 0 = the rules exactly; the rules' seal, VEL_SHUT and NVN still act on the result.
                import d53_vtarget as _VT
                _pv = [e for e in ev if abs(e[3] - t_on) < 0.03 and e[2] < t_on - 1e-6]
                _nx = [e for e in ev if abs(e[2] - t_off) < 0.03 and e[2] > t_on + 1e-6]
                _cp = _VT.on_class(_pv[-1][1].lower(), ph.lower()) if _pv else 'V'
                _cn = _VT.off_class(_nx[0][1].lower()) if _nx else 'V'
                _do = float(VB_ADJ.get('on', {}).get(_cp or 'V', 0.0)); _df = float(VB_ADJ.get('off', {}).get(_cn or 'V', 0.0))
                if _do: pr = np.interp(tt - _do, tt, pr)
                if _df and t_off < final: pf = np.interp(tt - _df, tt, pf)
            g_ = np.minimum(pr, pf)
            if VP_MARGIN > 0:
                # d44 (SPEAKER_VPMARGIN = m): the velum must lower through its contact with the pharyngeal wall before
                # a port opens (VocalTractLab: VO from -0.1 to the target, the port shut while VO <= 0; Kuehn & Moon's
                # closure firmness). The movement (min-jerk, timed from EMA) is the velum's height; the port is the
                # part of it past the contact margin m: area = anp' * max(0, g - m) / (1 - m).
                g_ = np.maximum(0.0, g_ - VP_MARGIN) / (1.0 - VP_MARGIN)
            anp_ = VP_MAXA if VP_MAXA > 0 else anp
            if VNAS > 0:
                # d51 (SPEAKER_VNAS = cm^2): coarticulatory nasalization. The sung men's vowels before a nasal are nasal
                # through their length, more toward it (A1-P0 re the same vowels between oral consonants at 20 / 50 / 80 %:
                # NUS -1.6 / -2.5 / -3.1 dB, GTSinger -2.3 / -2.7 / -3.3), and after a nasal fade (-1.8 / -1.5 / -1.4, -2.4 /
                # -1.6 / -1.0); ours were oral before (0.0 / +0.2 / -0.5) and a jolt after (-4.7 / +0.4 / +0.5): an oral
                # vowel, then a block of hum (runs/d51; Cohn 1990; Bell-Berti & Krakow 1991: the velum lowers from the
                # vowel's onset). A slow partial port: rising through the vowel before the nasal to VNAS at its onset,
                # falling through the vowel after it; the vowel's span only (the consonants around keep their seal).
                others = [(a_, b_) for k_, p_, a_, b_ in ev if (a_, b_) != (t_on, t_off) and b_ > a_ - 1e-9]
                vb_ = [tv_ for tv_, _ in vt if tv_ < t_on - 0.02]
                if vb_ and not any(abs(b_ - t_on) < 0.02 for a_, b_ in others):          # a vowel right before the nasal
                    v0 = max([b_ for a_, b_ in others if b_ <= t_on - 0.02] + [0.0])        # the vowel's start
                    # the singers' profile is nearly level, growing toward the nasal: 40 % from the vowel's first 30 ms, all
                    # of it at the nasal (shape read off A1-P0 at 20 / 50 / 80 %)
                    ra_ = _mj(tt, v0, v0 + 0.03) * (0.4 + 0.6 * _mj(tt, v0, t_on)) if VNAS_LEVEL else _mj(tt, v0, t_on)
                    g_ = np.maximum(g_, (VNAS / anp_) * ra_ * (tt < t_off))
                    if os.environ.get('VNAS_DBG'): print('VNAS ant', ph, round(t_on, 3), 'v0', round(v0, 3))
                if t_off < final and not any(abs(a_ - t_off) < 0.02 for a_, b_ in others):  # a vowel right after it
                    nx_ = [a_ for a_, b_ in others if a_ > t_off + 0.02]
                    v1 = min(nx_) if nx_ else t_off + 0.3                                    # the vowel's end
                    ca_ = (1 - 0.6 * _mj(tt, t_off, v1)) * (1 - _mj(tt, v1 - 0.03, v1)) if VNAS_LEVEL else 1 - _mj(tt, t_off, v1)
                    g_ = np.maximum(g_, (VNAS / anp_) * np.where(tt >= t_off, ca_, 0.0))
                    if os.environ.get('VNAS_DBG'): print('VNAS carry', ph, round(t_off, 3), 'v1', round(v1, 3))
            vp = np.maximum(vp, anp_ * g_); nas.append((t_on, t_off, anp_ * g_))
        if k == 'stop':
            stops.append((ph, t_on, t_off, env.copy(), rise))
    # R21: for each consonant, the later consonants on the same articulator (lips / tongue tip / tongue body)
    ov_later = [[q for q in range(len(overlays)) if q != j and ov_art[q] == ov_art[j] and ov_hold[q][0] > ov_hold[j][0]]
                for j in range(len(overlays))]
    # R26 (2026-11-08, SPEAKER_CLUSTER): consecutive consonants on the SAME articulator whose holds touch (a cluster, no
    # vowel between) hand over sequentially (TADA: cluster consonants coupled to each other, not both to the vowel): a
    # minimum-jerk hand-over centred on the shared boundary, lasting the later consonant's closing time (M26). The
    # earlier gesture's pull x (1 - r), the later's x r; nothing changes elsewhere.
    ov_fac = [np.ones(nchunk) for _ in overlays]
    if CLUSTER or HOMORG:
        for j in range(len(overlays)):
            for q in range(len(overlays)):
                if q == j or ov_art[q] != ov_art[j]: continue
                # d39 (HOMORG without CLUSTER): only a stop released into its own fricative (d / t -> z / s) hands over;
                # the general cluster hand-over also took n -> t ("antelope") and made a click there (d39 click meter)
                if not CLUSTER and not (overlays[j][1] in ('d', 't') and overlays[q][1] in ('z', 's')) \
                        and not (overlays[j][1] in ('dj', 'tj') and overlays[q][1] in ('zh', 'sh')) \
                        and not (CLOSFRIC and ov_key[j][0] and overlays[q][1] in _FRICS): continue   # d52: an affricate's own release; d59
                b_ = ov_hold[j][1]
                if ov_hold[q][0] > ov_hold[j][0] and abs(ov_hold[q][0] - b_) < 0.005:
                    T_ = ov_tin[q]
                    r_ = _mj(tt, b_ - 0.5 * T_, b_ + 0.5 * T_)
                    ov_fac[j] = ov_fac[j] * (1.0 - r_)
                    if not (HANDOVER and KIN_MRI and ov_key[j] > ov_key[q]):
                        ov_fac[q] = ov_fac[q] * r_
                    # d43 (SPEAKER_HANDOVER): blending on one articulator keeps it fully driven (task dynamics: the
                    # active gestures' targets are averaged by activation, Saltzman & Munhall 1989). With both pulls
                    # scaled (1 - r, r) the vowel's posture kept 1/4 of the tongue at the hand-over's middle and the
                    # channel opened (t -> s of "its": 0.018 -> 0.276 -> 0.071 cm^2, the s then rose 11 dB in 2 ms;
                    # singers 2.6). Gestures are laid on in a fixed order (KIN_MRI: the stop last): the fricative
                    # under it keeps its full pull and the stop's fades, so the tongue goes from the stop's target to
                    # the fricative's (x = r T_s + (1 - r) T_t) and never toward the vowel.
    ov_tgt = {}
    if WCOART > 0:
        for j, (env, c) in enumerate(overlays):
            if c != 'w': continue
            nxt = [jj for jj in range(len(vt)) if tv[jj] >= ov_hold[j][1] - 0.03]
            if nxt: ov_tgt[j] = _w_coart(P[nxt[0]])
    wpre, wsh, wtg, wout = {}, {}, {}, {}
    for i in range(nchunk):
        act = sorted(((e[i], c) for e, c in overlays if e[i] > 1e-4), key=lambda z: z[0])
        if KIN_MRI:
            # M11: gestures are laid on in a FIXED order per chunk - first by class (closures last: a stop or nasal is a
            # contact the tongue / lips hold against the others), then by onset time - instead of weakest-first, which
            # jumped the tongue between targets in one chunk where two envelopes crossed (t -> r of "stream": 186 cm/s).
            # A fixed order keeps the path continuous; the closure wins its hold (contact), later gestures take over
            # from earlier ones as they rise.
            for j in sorted(range(len(overlays)), key=lambda j: ov_key[j]):
                e = overlays[j][0][i] * ov_fac[j][i]; c = overlays[j][1]
                if HOLDWIN:
                    # R21 (2026-11-07, SPEAKER_HOLDWIN): a later consonant on the SAME articulator fades this one's
                    # leftover pull as its own gesture rises (gestures on one articulator follow each other): a closure's
                    # falling tail no longer keeps contact through the next consonant's hold (dh of "down the", l of
                    # "gently" were shut). Smooth (the later rise is min-jerk); a closure still wins its own hold.
                    for q in ov_later[j]:
                        e *= 1.0 - ov_rise[q][i]
                if e > 1e-4:
                    tgt = ov_tgt[j] if j in ov_tgt else (T[c] if c in ('r', 'j', 'w') else GC.target(c, x[i]))
                    if c in _GSTR and j not in ov_tgt:
                        # d68 (SPEAKER_GSTR, json {r|j|w: k}): a glide's pull on the vowel, as Recasens' coarticulatory
                        # resistance: its target laid k of the way from the body's current posture (fitted to the men's
                        # transitions from the landmark, d67: ours bent the vowel 1.5-3x more)
                        tgt = x[i] + _GSTR[c] * (tgt - x[i])
                    if SON_OPEN > 0 and OPEN_K > 0 and c in ('r', 'j', 'w') and j not in ov_tgt:
                        fn_ = float(np.interp(tt[i], pitch[0], pitch[1]))
                        tgt = son_opened(c, tgt, SON_OPEN * fn_)
                    if SON_LO > 0 and OPEN_K > 0 and c in ('r', 'j', 'w') and j not in ov_tgt:
                        tgt = son_banded(c, tgt, float(np.interp(tt[i], pitch[0], pitch[1])))
                    if W_AREA and c == 'w':
                        wpre[i] = x[i].copy(); wsh[i] = min(e * ov_ext[j], 1.0); wtg[i] = tgt
                    x[i] = x[i] + (tgt - x[i]) * min(e * ov_ext[j], 1.0)      # revision 9: the body stops at its target
                    if W_AREA and c == 'w':
                        wout[i] = x[i].copy()
            continue
        for e, c in act:
            tgt = T[c] if c in ('r', 'j', 'w') else GC.target(c, x[i])
            x[i] = x[i] + (tgt - x[i]) * e
    if VEL_SHUT and stops and nas:
        # each nasal's velum opening is shut by the oral stops around it: a stop after the nasal shuts it from the stop's
        # closure on (it does not reopen for an oral sound after the release); a stop before the nasal keeps it shut until
        # its release
        vp = np.zeros(nchunk)
        for n_on, n_off, c in nas:
            for ph, t_on, t_off, env, rise in stops:
                if VPOBS and any(abs(t_on - a_) < 1e-6 and abs(t_off - b_) < 1e-6 for a_, b_ in vpobs_pre) and t_off <= n_on + 0.03:
                    continue          # d52: the stop right before the nasal: its release is the port's (SEAL, above)
                if VPOBS and any(abs(t_on - a_) < 1e-6 and abs(t_off - b_) < 1e-6 for a_, b_ in vpobs_post):
                    continue          # d52: the d of 'and the': the port stays open through it into the dh
                c = c * (1.0 - (rise if t_on >= n_off - 1e-6 else env))
            vp = np.maximum(vp, c)
    if NVN and len(nas) > 1:
        # D22 (runs/d22): between two nasals with only vowels / sonorants between (N V N: "moon", "moon and") the velum
        # stays lowered (Bell-Berti 1976: the velum's lowering runs through vowels; it rises for obstruents). Before, each
        # nasal's port shut 40-75 ms after it and the next one's reopened ~75 ms before: in "moon and" the port went
        # open-shut-open-shut-open within 0.6 s, each swing in 35 ms, and the folds' cycles jumped at every swing.
        ns_ = sorted(nas, key=lambda r: r[0])
        for (a1, b1, c1), (a2, b2, c2) in zip(ns_[:-1], ns_[1:]):
            if any(not (bo <= b1 - 0.005 or ao >= a2 + 0.005) for ao, bo, qo in obs):
                continue
            g_ = (tt >= b1) & (tt <= a2)
            vp[g_] = np.maximum(vp[g_], min(float(c1.max()), float(c2.max())))
    if LIPAHEAD:
        evs = sorted(ev, key=lambda e: e[2])
        for j, (k, ph, t_on, t_off) in enumerate(evs):
            if ph != 'W': continue
            c_on = t_on; q = j - 1
            while q >= 0 and abs(evs[q][3] - c_on) < 0.005 and _ART.get(evs[q][1].lower()) != 'lips' and evs[q][0] != 'h':
                c_on = evs[q][2]; q -= 1
            if t_on - c_on <= trans(ph)[0] + 1e-6: continue          # no lip-free consonant before it: as before
            g_ = (tt >= c_on) & (tt < t_on)
            lip = _mj(tt[g_], c_on, t_on)
            # the lip opening only. DEBT: protrusion (x[8]) belongs to the rounding too, but it lengthens the tract, the
            # s channel resamples 0.071 -> 0.08 cm^2 and a palatal cell (0.074, 6 cm back) becomes the engine's narrowest
            # cell: the jet moves there, out of the teeth's reach, and the s falls 35 dB (v2.run picks one narrowest cell)
            # 3 (d30): protrusion only; the opening narrows with the w's own gesture (protrusion leads, Perkell 1986)
            for c_ in {1: (7,), 2: (7, 8), 3: (8,)}[LIPAHEAD]:
                x[g_, c_] = x[g_, c_] + (T['w'][c_] - x[g_, c_]) * lip
    return dict(P0=P0, T=T, addu=addu, busy=busy, cps=cps, ev=ev, final=final, n_grid=n_grid, nchunk=nchunk, notes=notes, opening=opening, ov_ext=ov_ext, ov_fac=ov_fac, ov_key=ov_key, overlays=overlays, son=son, stops=stops, sylls=sylls, tt=tt, vp=vp, vt=vt, vw=vw, wout=wout, wpre=wpre, wsh=wsh, wtg=wtg, x=x)


DRIFT = float(os.environ.get('SPEAKER_DRIFT', '0'))
X_HOOK = None     # lr1: see body_geometry
# lr3 (2026-12-09): a singer's breath pressure differs from note to note, and with it loudness and voice quality
# (real men's H1-H2 varies 5.1 dB sd across a Row line's vowels, ours 3.2; loudness range 8.9 vs 7.6 dB; Klatt and Klatt
# 1990: no change of quality over an utterance sounds less natural). SPEAKER_PLVAR: each note's pressure x a draw of sd
# this many dB of level (8.5 dB per doubling of pressure), glided over 60 ms; SPEAKER_PLVAR_M: the man's only. Off (0).
PLVAR = float(os.environ.get('SPEAKER_PLVAR', '0')); PLVAR_M = float(os.environ.get('SPEAKER_PLVAR_M', '0'))
# lr3: pressure alone moves loudness but not H1-H2 (calibration: sd 0-6 dB, H1-H2 spread 3.4-3.5). The folds' closeness
# moves H1-H2 (sp5). SPEAKER_ADDVAR_M: each note's adduction (addu, 1 = full) for the man + a draw of this sd (clipped
# -0.3 .. +0.15), only where the plan has the folds adducted, glided over 60 ms. Off (0).
ADDVAR_M = float(os.environ.get('SPEAKER_ADDVAR_M', '0'))
PL_HOOK = None    # lr1: see voice.sing_motor
# lr5 (2026-12-09): her vowels as the real women sing them. SPEAKER_LEARNV: a file of each vowel's posture course (8 points
# over the vowel, the median of the 9 VocalSet women's copied postures, lr5/learn.py); SPEAKER_LEARNV_K: how far the
# rules' posture moves toward it (0 = the rules, 1 = the learned course), only where no consonant holds the tract.
# Voices: the woman's only (VOICE_T 1). Off (no file).
LEARNV = os.environ.get('SPEAKER_LEARNV', ''); LEARNV_K = float(os.environ.get('SPEAKER_LEARNV_K', '1'))
_LV_KEY = {'IY': 'ii', 'IH': 'ih', 'EY': 'ey0', 'EH': 'eh', 'AE': 'ae', 'AH': 'ah', 'AA': 'aa', 'AO': 'ao', 'OW': 'ow0n',
           'UH': 'uh', 'UW': 'uw', 'ER': 'er', 'AW': 'aw0', 'AY': 'ay0', 'OY': 'oy0'}


def learned_vowels(x, free, cps, M):
    import pickle, v2 as _v2
    k_ = LEARNV_K * float(np.clip(_v2.VOICE_T, 0.0, 1.0))
    if k_ <= 0: return x
    C = pickle.load(open(LEARNV, 'rb')); n = len(x); tt = np.arange(n) / cps
    st = np.r_[0.0, np.cumsum([nt[1] for nt in M['notes']])]
    g = np.convolve(free.astype(float), np.ones(4) / 4, 'same')
    for k, sy in enumerate(M['sylls']):
        if k >= len(st) - 1: break
        vw = [p for p in sy[3] if p in _LV_KEY]
        if not vw or _LV_KEY[vw[0]] not in C: continue
        cm = C[_LV_KEY[vw[0]]][0]
        seg = np.where((tt >= st[k]) & (tt < st[k + 1]) & free)[0]
        if len(seg) < 3: continue
        a, b = seg[0], seg[-1] + 1; u = (np.arange(a, b) - a + 0.5) / (b - a); q = (np.arange(len(cm)) + 0.5) / len(cm)
        for j in range(min(x.shape[1], cm.shape[1])):
            xl = np.interp(u, q, cm[:, j]); x[a:b, j] = x[a:b, j] + k_ * g[a:b] * (xl - x[a:b, j])
    return x


def drift(x, free, cps):
    from scipy.signal import butter, sosfiltfilt
    import g_vowels as GV_
    R_, mu_, Ci_, P_ = GV_.prior(GV_.REF); sd = np.sqrt(np.diag(np.linalg.inv(Ci_)))
    sd = np.r_[sd, float(os.environ.get('SPEAKER_DRIFT_LIP', '0.15')) * (GV_.LIP_H[1] - GV_.LIP_H[0]), float(os.environ.get('SPEAKER_DRIFT_LIP', '0.15')) / 1.5][:x.shape[1]]
    n = len(x); rng = np.random.default_rng(31)
    sos = butter(2, [2.0, min(10.0, 0.45 * cps)], 'band', fs=cps, output='sos')
    w = sosfiltfilt(sos, rng.standard_normal((n + 200, x.shape[1])), axis=0)[100:100 + n]; w /= w.std(0) + 1e-12
    k = max(1, int(0.04 * cps)); g = np.convolve(free.astype(float), np.ones(k) / k, 'same')
    # never where the tract is already narrow (an r, an l, a close ee / oo): wandering there closes it (her first "row"
    # went to 0.001 cm2 and the sound diverged). Full drift where the narrowest place is 1 cm2 or more, none under 0.3
    def oral_min(xi):     # the narrowest place above the larynx (the epilarynx, ~0.3 cm2, is always the narrowest)
        A_, L_ = frame_areas(xi, 40); return A_[int(np.ceil(4.0 / (L_ / 40))):].min()
    amin = np.array([oral_min(x[i]) for i in range(len(x))])
    g = g * np.clip((amin - 0.3) / 0.7, 0.0, 1.0)
    x = np.array(x, float); x += DRIFT * g[:, None] * w * sd[None, :]
    return x


def body_geometry(M):
    """the body's part of build(): the motor plan -> the tract per frame (areas, true opening, lengths, incisors) and
    the events the engine needs. M is not changed (its arrays are copied)."""
    M = {k_: (v_.copy() if isinstance(v_, np.ndarray) else v_) for k_, v_ in M.items()}
    (P0, T, addu, busy, cps, ev, final, n_grid, nchunk, notes, opening, ov_ext, ov_fac, ov_key, overlays, son, stops, sylls, tt, vp, vt, vw, wout, wpre, wsh, wtg, x) = (M['P0'], M['T'], M['addu'], M['busy'], M['cps'], M['ev'], M['final'], M['n_grid'], M['nchunk'], M['notes'], M['opening'], M['ov_ext'], M['ov_fac'], M['ov_key'], M['overlays'], M['son'], M['stops'], M['sylls'], M['tt'], M['vp'], M['vt'], M['vw'], M['wout'], M['wpre'], M['wsh'], M['wtg'], M['x'])
    free = (busy < 0.02) & (vp < 0.01) & (addu > 0.99)
    if DRIFT > 0:
        # sp2 (2026-12-08): a real singer's vowel never holds still: the envelope moves 0.035 (men) / 0.051 (women) per
        # 5 ms inside the vowel (WORLD, Row, VocalSet), ours 0.024 / 0.041 (sp1 found the same in speech: 0.05-0.07
        # real, a model's average voice 0.01). Slow wandering of tongue, jaw and lips (band 2-10 Hz, each parameter
        # SPEAKER_DRIFT x its spread across vowels, the d37 prior), only where no consonant holds the tract (free),
        # faded in and out over 40 ms. Fixed seed: the same song wanders the same way.
        x = drift(x, free, cps)
    if X_HOOK is not None:
        # lr1 (copy synthesis): a caller may replace the posture where no consonant holds the tract; X_HOOK(x, free, cps)
        # -> x. None (the default): the rules' posture, as before
        x = X_HOOK(np.array(x, float), free, cps)
    if LEARNV and LEARNV_K > 0:
        x = learned_vowels(np.array(x, float), free, cps, M)
    L0 = np.mean([frame_areas(x[i], 40)[1] for i in range(0, nchunk, max(1, nchunk // 20))])
    n = n_grid or AR.grid_n(L0)
    while True:
        areas = np.empty((nchunk, n)); lens = np.empty(nchunk); aopen = np.empty((nchunk, n))
        for i in range(nchunk):
            areas[i], lens[i] = frame_areas(x[i], n)
            aopen[i] = frame_open(x[i], n)
        # R28 (2026-11-08): the singer builds its network from L = mean(lens) (grid_n(L) sections), but n came from the
        # 20-frame sample L0 above; where the two straddle a rounding edge (the lyric after R25: 46 vs 47) the render
        # stopped on an assertion. The grid now follows the mean actually used; where they agreed nothing changes.
        n2 = AR.grid_n(float(np.mean(lens)))
        if n_grid or n2 == n:
            break
        n = n2
    if W_AREA and wsh:
        # d33 (SPEAKER_W_AREA): the w's onset and release interpolate AREA FUNCTIONS (Story 2005's transitions), not the
        # tongue's parameters: (1 - share) x the tract before the w's pull + share x the w's own tract, per cell, and the
        # length likewise. Parameter interpolation moved the constriction from velar (w) to palatal (iy) through shapes
        # whose resonances switch over abruptly (F2 jumped ~1000 -> 2000 Hz in ~30 ms out of the /u/-shaped w: an l / stop
        # cue, runs/d32); area interpolation narrows one constriction while the other opens. Frames where a later gesture
        # moved the tongue after the w keep the parameter path.
        for i, sh in wsh.items():
            if sh <= 1e-3 or sh >= 0.999 or not np.allclose(x[i], wout[i]): continue
            a0, l0 = frame_areas(wpre[i], n); a1, l1 = frame_areas(wtg[i], n)
            areas[i] = (1 - sh) * a0 + sh * a1; lens[i] = (1 - sh) * l0 + sh * l1
            aopen[i] = (1 - sh) * frame_open(wpre[i], n) + sh * frame_open(wtg[i], n)
    # C3 (plan revision 12, 2026-11-17; runs/c3): the measured front of a sibilant. Our geometric tract has no incisors
    # in the airway (the lip tube starts at the incisor edge), so s had no front cavity and no peak (runs/c3 step 0).
    # SPEAKER_FRONT=1: during an s / z gesture the last FRONT_LEN cm of the area function (and the true opening) move,
    # with the gesture's own envelope, toward the Dresden man's measured s (Birkholz et al. 2020, subject 1, teeth from
    # dental casts; g_dvtd.py): constriction end 1.5 cm behind the lip opening, the space behind and between the
    # incisors (0.2-0.5 cm^2), the lip cavity (~1.6 cm^2). Where our own tract is narrower (our constriction 0.05 cm^2)
    # ours is kept. The jet's obstacle moves with it to FRONT_SRC cm behind the lip opening (the lip cavity just past the
    # incisors, where his replica's noise is matched: runs/c3 step 1). Same-size men, no scaling (declared).
    teeth = body_kw().get('lip_th', 1.47) + x[:, 8]       # d34: the body's own lip thickness (the woman's 1.31 was read as 1.47)
    if FRONT:
        if FRONT_SHARE and KIN_MRI:
            # the share of each sibilant gesture left in the plan: its own pull, times (1 - pull) of every gesture laid
            # on after it in the chunk (the tongue plan's fixed order and weights); gestures with the same measured front
            # (s / z, sh / zh) add their shares, as their targets do in the plan
            order = sorted(range(len(overlays)), key=lambda q: ov_key[q]); acc = {}
            for j, (env, c) in enumerate(overlays):
                if c not in FRONT_PH:
                    continue
                wgt = np.minimum(env * ov_fac[j] * ov_ext[j], 1.0)
                for q in order[order.index(j) + 1:]:
                    wgt = wgt * (1.0 - np.minimum(overlays[q][0] * ov_fac[q] * ov_ext[q], 1.0))
                acc[FRONT_PH[c]] = acc.get(FRONT_PH[c], 0.0) + wgt
            fronts = [(k_[0], k_[1], w_) for k_, w_ in acc.items()]
        else:
            fronts = [(FRONT_PH[c][0], FRONT_PH[c][1], env) for env, c in overlays if c in FRONT_PH]
        for snd, flen, env in fronts:
            prof = _front_profile(snd)
            for i in np.nonzero(env > 1e-4)[0]:
                e = min(float(env[i]), 1.0)
                L_ = lens[i]; xb = (np.arange(n) + 0.5) * L_ / n          # cell centres from the glottis
                back = L_ - xb                                            # cm behind the lip opening
                # d49 (SPEAKER_FRONTINC): the sibilant's front is the tongue's and the incisors', fixed in the head; a lip
                # retraction d (an f / v gesture overlapping the s: "its fleece") shortens the tract in front of the
                # incisors and must not drag the channel and its obstacle toward the opening (the channel-to-obstacle
                # distance fell 1.22 -> 0.15 cm and the s's source collapsed before the f; runs/d49): both move with the incisors
                d_ = max(0.0, -float(x[i, 8])) if FRONTINC else 0.0
                bp = back + d_
                sel = bp < flen
                kk_ = FRONT_K if snd == '11-bass-s' else FRONT_KSH       # d49: the sung s's front length re the Dresden speaker's
                tgt = np.interp(bp[sel], prof[0] * kk_, prof[1])
                for arr in (areas, aopen):
                    cur = arr[i, sel]
                    arr[i, sel] = cur + (np.minimum(cur, tgt) - cur) * e     # his front; ours where ours is narrower
                teeth[i] = teeth[i] + (max(0.0, FRONT_SRC * kk_ - d_) - teeth[i]) * e
    if LABIODENT > 0:
        # d34 (SPEAKER_LABIODENT = the outer opening, cm^2): f / v are made by the lower lip against the upper incisors:
        # the constriction is short (LD_LEN at the incisor edge) and the lips in front of it are apart (the upper lip
        # raised, the lower lip curled under the teeth). The plan narrowed the whole 1.5 cm lip tube to ~0.1 cm^2: a long
        # viscous channel (bench "love" v -6.9 dB re the vowel, centroid 1250 Hz; men -19 dB, 2840 Hz). With the
        # gesture's own envelope the lip tube in front of the contact opens toward LABIODENT (hand-picked, flagged).
        for env, c in overlays:
            if c not in ('f', 'v'):
                continue
            for i in np.nonzero(env > 1e-4)[0]:
                e = min(float(env[i]), 1.0)
                L_ = lens[i]; back = L_ - (np.arange(n) + 0.5) * L_ / n
                sel = back < teeth[i] - LD_LEN
                for arr in (areas, aopen):
                    cur = arr[i, sel]
                    arr[i, sel] = cur + (np.maximum(cur, LABIODENT) - cur) * e
    rels = []                       # (t_off, rate, closed cells, post-release opening per cell) for the network (part 2b)
    if REL_FAST:
        for ph, t_on, t_off, env, rise in stops:
            if t_off >= final:
                continue
            i0 = int(np.ceil(t_off * cps)); i1 = min(nchunk - 1, int(np.ceil((t_off + CV_TRANS) * cps)))
            if i0 >= nchunk:
                continue
            closed = areas[max(i0 - 1, 0)] < 0.05                  # the sections of the closure
            rels.append((float(t_off), float(REL_RATE[ph]), closed.copy(), aopen[i1].copy()))
            if REL_SMOOTH and closed.any():
                # R27 (2026-11-08): the opening decelerates into the post-release shape A1: A1 (1 - exp(-rate t / A1)):
                # initial slope = Massey's rate, no corner (the linear rise capped at A1 stopped dead: clicks at t-l, t-r)
                A1a = np.maximum(areas[i1, closed], 0.01); A1o = np.maximum(aopen[i1, closed], 1e-4)
                i2 = min(nchunk - 1, max(i1, int(np.ceil((t_off + 5.0 * float(A1o.max()) / REL_RATE[ph]) * cps))))   # at least to i1 (path = A1 there)
                for i in range(i0, i2 + 1):
                    dt_ = tt[i] - t_off
                    areas[i, closed] = np.maximum(areas[i, closed], 0.01 + (A1a - 0.01) * (1.0 - np.exp(-REL_RATE[ph] * dt_ / A1a)))
                    aopen[i, closed] = np.maximum(aopen[i, closed], A1o * (1.0 - np.exp(-REL_RATE[ph] * dt_ / A1o)))
                continue
            for i in range(i0, i1 + 1):
                grow = 0.01 + REL_RATE[ph] * (tt[i] - t_off)
                areas[i, closed] = np.maximum(areas[i, closed], np.minimum(areas[i1, closed], grow))
                # M14: the true opening grows from contact (0) at the same rate
                aopen[i, closed] = np.maximum(aopen[i, closed], np.minimum(aopen[i1, closed], grow - 0.01))
    shapes = {v: frame_areas(T[v], n) for v in set(v for _, v in vt)}
    # d40 (SPEAKER_PREPHON): a phrase that starts with a voiced sound starts the way singers do it, folds together first
    # (the prephonatory set) and the breath's rise placed so the pressure reaches the onset threshold at that sound (a1's
    # rule, applied by the caller: art['t_voice']). Ours opened the glottis until 50 ms before the first phone while the
    # lungs rose from 0: 150-250 ms of breath noise before the voice (2-8 kHz -24 dB re the vowel at a w; the NUS singers
    # -43 at glides / liquids, -35 at vowels, d40_onset.py): "Wing" sung as "chwing". Voiceless starts (h, s, f, p t k) keep
    # the open glottis (their noise is the consonant).
    _first = sorted([(a, p) for k, p, a, b in ev] + [(t, v) for t, v in vt])[0] if (ev or vt) else (0.0, '')
    _vstart = PREPHON and PH.get(_first[1], _first[1]).lower() not in VOICELESS_START
    _T_VOICE[0] = float(_first[0]) if _vstart else None
    if PREBREATH > 0 and not _vstart:
        # d36 (SPEAKER_PREBREATH): before the phrase's first sound the glottis is open (the breath's position: inhaled,
        # not yet phonating) and closes over PREBREATH s into the first phone. The plan had it shut from t = 0 while the
        # lungs pressurise, which the geometric glottis voices ("A happy birthday"); a singer adducts at the onset.
        t0_ = min([a for k, p, a, b in ev] + [t for t, _ in vt]) if (ev or vt) else 0.0
        tt_ = np.arange(len(addu)) / cps
        w_ = np.clip((tt_ - (t0_ - PREBREATH)) / PREBREATH, 0.0, 1.0)
        addu = np.minimum(addu, w_) if np.ndim(addu) else addu
    global _DYN_ONS, _DYN_MIDI
    _DYN_MIDI = [float(m) for m, d, v in notes]
    st_ = np.cumsum([0.0] + [d for m, d, v in notes])[:-1]; vts = sorted(t for t, _ in vt)
    _DYN_ONS = [(next((t for t in vts if t >= a - 1e-6), a), (LY_.STRESS[i] if i < len(LY_.STRESS) else 1), notes[i][1]) for i, a in enumerate(st_)]
    return dict(_sylls=sylls, _P0=P0,
                notes=[(m, d) for m, d, v in notes], note_vowels=[v for m, d, v in notes],
                note_areas=[shapes[v][0] for m, d, v in notes], note_lens=[shapes[v][1] for m, d, v in notes],
                L=float(np.mean(lens)), n_grid=n, areas=areas, aopen=aopen, rels=rels, lens=lens, vp=vp, addu=addu, free=free,
                events=[(k, PH.get(p, p), a, b, p) for k, p, a, b in ev],
                releases=[(b, PH.get(p, p)) for k, p, a, b in ev if k == 'stop'], n_chunks=nchunk, vowel_targets=vt, vw=vw, opening=opening,
                sonorants=[(p, k, e, int(np.argmax(e))) for p, k, e in son], vowel_shapes=shapes, x=x,
                teeth=teeth, t_voice=_T_VOICE[0])                    # incisors at the start of the lip tube (g_tract lip_th + protrusion); C3: s / z move it
