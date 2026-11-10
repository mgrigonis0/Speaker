# Parameter register — every number the body runs on, its node, kind and source

Kinds (CONVENTIONS, Routine 1): **pub** = published physical quantity (read) · **pub?** = published, read only via a
summary / secondary · **meas** = measured by us on real singers / scans · **cal** = declared calibration constant (fitted
once, validated held-out) · **hand** = hand-picked (flag; to replace) · **num** = numerical / solver choice.
Update in the same commit as any change. (Created 2026-11-04 from the code; values as on `stage-b`.)

Synced through: R43 (2026-11-10) — re-checked against the code defaults and `prototype/code_literals.py` (1 226 literals now,
25 new since 11-04: the real numbers among them are registered below; the rest are the same numbers repeated in a table).

| Node | Name (file) | Value | Kind | Source / note |
|---|---|---|---|---|
| 01 | HOLD (score) | stop vl 0.117, vd 0.078, fric vl 0.131, S 0.177, fric vd 0.062, nasal 0.090 s | meas | NUS / GTS (Phase M) |
| 01 | TRANS r (score) | entry 0.153 / exit 0.104 s | meas | VocalSet row |
| 01 | KIN_CLOSE / KIN_OPEN (score) | 0.189 / 0.237 s (= 0.096 / 0.120 ÷ 0.507) | meas | rtMRI USC (M11), slow read VCV, 3 men: **used only with `SPEAKER_KINSRC=mri`** since R25 |
| 01 | **KIN_EMA (score), default since R25** | 10-90 % close / open, ÷ 0.507 (min-jerk path): lips 0.040 / 0.050 s, tip 0.050 / 0.060, body 0.040 / 0.060 | meas | MOCHA-TIMIT msak0 EMA, connected read speech, **one man** (M26 / R24; closing reproduces M19; kept by the ear, R25); sung times unknown |
| 01 | SYL_S / FINAL_S (lyrics) | 0.347 s / 0.69 s per syllable (last) | meas | NUS-48E men's sung phrases, vowel onset → vowel onset, n 4071 / 733 (R3) |
| 01 | DEFAULT_MIDI (lyrics) | 50 (D3) | hand | one comfortable pitch inside the men's VocalSet row range, until notes are an input |
| 01 | CV_TRANS (score / articulate) | 0.035 s (floor in clusters) | hand | published CV transitions 25-48 ms used as a floor |
| 01 | GLIDE_TR (score) | 0.04 s | hand | flagged |
| 01 | MAX_CONS (score) | 0.5 of a note | hand | flagged |
| 01 | VV_TRANS / VOWEL_TRANS | 0.12 s | hand | not measured |
| 01 | VP_LEAD (articulate) | 0.04 s | hand | measured alternative R34 (M27): the swing sits on the nasal's edges (`SPEAKER_VPM`) |
| 01 | GL_PEAK (score) | 0.010 s | pub? | Ridouane / Löfqvist ranges overlap (hand-picked within published) |
| 01 | GL_READD (score) | 0.05 s | cal | fitted to NUS /t/ VOT 47 ms; /p/ fails, /k/ inside |
| 01 | REL_RATE (score) | 100 lab/alv, 25 velar cm²/s | pub | Massey 1994 §2.3 / 2.6 (verified 2026-11-04) |
| 01 | VOWEL_DB_MIN (singer) | −6 dB | pub? | Lehiste & Peterson 1959 (intrinsic vowel intensity) |
| 01 | ONSET / RELEASE / ADD_ONSET (singer) | 0.45 / 0.25 / 0.12 s | hand | phrase onset; singers' onset p10 51 ms (S2) |
| 01 | TAIL (articulate) | 0.25 s | meas-ish | row: most singers stop within ~30 ms of −6 dB (style) |
| 01 | H_ADD (articulate) | 0.35 | hand | adduction at /h/ |
| 02 | DELAY / TI / GATE (singer) | 0.13 s / 0.2 / 150 c | pub? | Hain et al. 2000 (reflex latency) |
| 02 | L_DELAY / L_TI / L_GATE / L_MAX | 0.157 s / 0.25 / 12 dB / 4 dB | hand | loudness loop |
| 02 | SPL_PER_DOUBLING (singer) | 11.7 dB | meas | our engine (Titze & Sundberg: 8-9 dB per doubling of excess pressure) |
| 02 | DF0_DP (singer) | 2.0 Hz / cmH₂O | pub? | 0.5-6 Hz / cmH₂O range |
| 03 | P0 default | 5.7 cmH₂O | user | between soft and normal |
| 03 | WEIBEL tree (phys_tract) | generations, lengths, areas | pub | Weibel model |
| 03 | SG_WALL_M (phys_tract) | 0.43 g/cm² | cal | fitted: male Sg 576 / 1252 / 1914 Hz (Lulich 554 / 1327 / 2179); female = validation |
| 04 | TRI / NSLICE / NV | 5 / 12 / 5 | num | layered cover |
| 04 | COLK | 0.03 | cal | contact pressure 0.5-2.4 kPa vs in vivo 1.0 / 1.8 / 3.8 |
| 04 | POSTURE | LCA = IA 0.45, TA 0.2, PCA 0 | cal | S2x adduction sweep (0.5 pressed, 0.6 closed gap) |
| 04 | TA_SCHED | 0.12 / 0.27 / 0.27 at 3.5 / 7 / 10 cmH₂O | cal | flow human (Zhang 2015), capped against period doubling |
| 04 | TS_* , ETA_K / ETA_H, HZ_* , LG0 | Titze & Story 2002, Story & Titze 1995, IF72 | pub | fold rules and nonlinearities |
| 04 | aspiration rec_c | Re_c 1200, band 300-3000 Hz | pub? | Story's LeTalker (stand-in) |
| 05 | EPI (g_tract) | 2.4 cm, 0.30 cm² | pub | Story 1996 median |
| 05 | **EPI_LEN / EPI_WIDTH (phys_tract)** | **3.2 cm**, 1.0 cm (loss perimeter) | pub | MRI /a/; **inconsistent with EPI 2.4 cm of the geometry** (loss perimeter treats 0.8 cm of pharynx as epilarynx) |
| 05 | LARYNX_DROP / HYPO_WIDEN / HYPO_LEN | 0.8 cm / 0.219 / 1.0 cm | pub | Mainka 2015 |
| 05 | PIRIFORM (phys_tract) | (1.75 cm, 0.74 cm²) × 2 | pub | Dang & Honda MRI means |
| 06 | FS_INT | 176.4 kHz | num | Courant c·dt 0.198 cm |
| 06 | VISC_F / BL_LOSS / HF_FC / HF_MULT | 500 Hz / 1.25 / 0.8-2-4-8 kHz / sqrt(f/500) | cal | Stage A on in-vivo bandwidths |
| 06 | DC_FC | 5 Hz | num | quasi-steady split for steady friction |
| 06 | KIN_LOSS / KIN_A / KIN_A0 | 1.0 / 0.3 / 0.1 cm² | pub / hand | Borda-Carnot (pub); range limits hand-picked |
| 06 | A_CLOSED | 0.01 cm² | num | solver floor (a leak: M13) |
| 09 | TSUB / A_TRUE (singer; `SPEAKER_TRUE`, off) | 10 frames per chunk (1 ms) / 1e-4 cm² | num | resolution choice / numerical floor tested stable on the bench (R5); contact threshold `tshut` = 1.1 × A_TRUE (num) |
| 09 | release window (score, `SPEAKER_RELSMOOTH`, default) | 5 A1 / rate after t_off | num | the decaying exponential A1 (1 − exp(−rate t / A1)) is spent after ~5 time constants (R27); rate = REL_RATE (pub), asymptote A1 = the post-release shape |
| 07 | WALL_M / WALL_R (phys_tract) | 3.0 / 1375 | cal | Fant / Hanna (Stage A) |
| 07 | A_WALL | 0.2 cm² | hand | wall coupling shrinks below |
| 07 | WALL_RAD (singer, `SPEAKER_WALLRAD`) | 0 (off) | — | R9 form built (tract + nose walls radiate, trachea excluded): +5-6 dB in leaking closures; Birkholz & Zhang 2025 radiate with no tissue attenuation; to be switched on with the seal |
| 08 | PHAR / ORAL / LIPS (g_tract) | Baer 1991 power laws | pub | area rules |
| 08 | vowel fit limits | posture mu ± 5 sd | hand | widened from ±3 sd after sung a / i hit them |
| 08 | CONTACT (g_cons) | −0.1 cm (target beyond the wall) | hand | virtual target depth |
| 08 | W_LIP (score, `SPEAKER_WLIP`) | 0.07 cm² default; **0.25 with R43** | cal | /w/ lip area: 0.07 (Espy-Wilson 1992 relation) made w silent; 0.25 = smallest area within 0.5 dB of the plateau on the sound atlas (a-w-a / i-w-i / u-w-u vs six NUS men), held-out check on the R41 lines (R43) |
| 08 | VEL_FRONT (g_cons) | 3.5 cm behind the incisor | hand | front end allowed for a velar contact (= S_VEL[0] − 0.5); `SPEAKER_VELAR2` only (R43) |
| 08 | port junction (g_cons.port_s) | 8.15 cm behind the incisor (computed) | meas | where the outer wall (velum raised, Ruthven S4) turns steeply down onto the posterior pharyngeal wall; a velar contact must end in front of it (R43) |
| 08 | velar airway rule (g_cons) | ≥ 0.15 cm² from 15 % of the tract to the network's velum branch (0.55) | hand | a velar may not pinch the pharynx behind the nasal branch (R43 first pass: 0.02-0.06 cm²) |
| 08 | MALE_LIP / LIP_A / V_MIN_A (g_vowels) | 1.47 / (0.11, 5.03) / 0.09 | meas / pub | lip geometry |
| 08 | /l/ gap | 0.1 cm² midline | pub? | Story's lateral (no side channels) |
| 10 | VEL_A / VEL_M / VEL_K / VEL_R | 8.77 cm² / 5.894 g / 2 × 2.38e4 / 2 × 61.96 | pub | Dang 2016 Tables I / II |
| 10 | VP_CLOSED | 1e-6 cm² | num | shut port |
| 11 | JET_AD / JET_AQ | 0.19 / 0.10 | cal | men's s / f (M7); held-out sh z dh 2-7 dB |
| 11 | JET_SQA (phys_glottis) | 0.07 cm² (default since R8) | cal (normalisation) | the √A factor (published, Birkholz 2014 / Stevens 1998) written √(A / 0.07): 0.07 = our /s/ constriction area, so the /s/ gain fitted on 11-04 carries over; not a new fit |
| 11 | JET_FC (singer) | 500 Hz (default since R8) | pub | jet speed = flow low-passed at 500 Hz (Birkholz 2014); 0 = the old < 5 Hz mean flow |
| 11 | OBS_RAMP | 0.4 | hand | flagged since M7 |
| 11 | TEETH_REACH / TURB_TEETH | 2.0 / 1.1 cm | hand / pub? | VTL uses 2 cm (MAX_TEETH_DISTANCE); Birkholz 2014 D ≤ 2 cm |
| 11 | TURB_REC | 1800 | pub? | "commonly used"; primary not read |
| 11 | TURB_A / A_SHUT | 1.0 / 0.02 cm² | hand | source range gates |
| 11 | jet speed filter | 500 Hz state (`JET_FC`, default since R8) | pub | Birkholz 2014; was the < 5 Hz mean flow (no noise right after a release) |

## Inside other modules (added 2026-11-04 full pass)
| Node | Name (file) | Value | Kind | Source / note |
|---|---|---|---|---|
| 04 | NUNITS (mu_pool) | CT 431, TA 268, LCA 268 | pub | Santo Neto & Marques 2008 (TA / LCA = IA count as a lower bound) |
| 04 | KELVIN (mu_pool) | activation 0.010 s, series 0.044 s (CT ×2.92) | pub | Hunter, Titze & Alipour 2004 canine TA; CT scaled by posture-time ratio |
| 04 | POOL (mu_pool) | RR 30, RP 100, RCT 3, MFR 8, PFR1 30, PFRD 5 Hz, ISI cv 0.2 | pub / hand | Fuglevand 1993 pool form; rates near Luschei 1999 (~24/s); RCT 3 is the limb-muscle spread (Kelvin twitch replaces its timing) |
| 04 | TL (mu_pool) | CT 0.093, TA / LCA 0.032 s | pub | twitch contraction times (Alipour-Haghighi 1987; CT scaled) |
| 04 | T_AX.. / T_T.. (posture) | CAJ 0.02 s, CTJ 0.04 s | pub | Titze & Hunter 2007 |
| 04 | LG0 (posture) | 16 mm | pub | cadaveric fold length (Table I) |
| 05 | **EPI_TOP (vt_model)** | **3.2 cm** | meas | top of the epilarynx from the MRI /a/ (also `phys_tract.EPI_LEN`) — vs `g_tract.EPI` 2.4 cm |
| 05 | HYPO_TOP (vt_model) | 5.2 cm | meas | MRI /a/ |
| 08 | PLACE (g_cons) | dental s 0.1, alveolar 0.6, postalveolar 1.6 cm, velar body touch at s 4-6.5 | hand / pub | places on the wall from the anatomy (declared rules); front of the wall rough (teeth not traced) |
| 08 | constriction sizes (g_cons) | s / sh / th 0.05 cm² → 0.10 cm gap; f 0.1 cm² lips → h 0.22; l 0.1 → 0.16 | pub | Story 2005 Tables I / II via Baer 1991 rules |
| 08 | blade geometry (g_cons) | blade 1 cm behind the tip, 0.4 cm below the wall | hand | declared geometric rules |
| 08 | ROOT_Y / DATA_Y (g_tongue) | 0.3 / 1.2 cm | hand | outline fitting conventions |
| 08 | PX (g_anatomy) | 0.117 cm / pixel | meas | Ruthven reconstruction |
| 08 | Story 2005 OMEGA / PHI1 / PHI2 / tables (story_vt) | Appendix A Table III, Tables I-IV | pub | old articulator (`SPEAKER_ART=old`) |

## Further hand-picked numbers (from the audits, added in the completion pass)
| Node | Name | Value | Kind | Note |
|---|---|---|---|---|
| 01 | cluster boundary tolerance (score, `SPEAKER_CLUSTER`, off) | 0.005 s | hand | two holds "touch" when they are within 5 ms (R26) |
| 06 | slit resistance (phys_glottis, `SPEAKER_SLIT`, off) | R = 12 μ dx (S / 2)² / A³ | pub | Poiseuille slit as in the folds (Ishizaka & Flanagan 1972), width = half the cell perimeter (R17: made the line much worse) |
| 01 | diphthong second target | at 70 % of the vowel | hand | slice 1 |
| 01 | stop-release gap before a following consonant | 2 × CV_TRANS | hand | slice 1 |
| 01 | first onset | at the computed voice onset | hand | slice 1 |
| 08 | /S/ lip protrusion | 0.3 cm | hand | g_cons |
| 08 | velar search window | s 4-6.5 cm | hand | g_cons |
| 08 | /w/ lips | 0.07 cm² | pub? | old glide relation (Espy-Wilson 1992 abstract) |
| 09 | REL_FAST "closed" threshold | 0.05 cm² | hand | score.py |
| 06 | explicit-loss cap at closures | 0.2 × implicit term | num | Stage B stability |
| 06 | area-path slope limit | 3 × the smaller neighbouring slope | num | Fritsch-Carlson style |
| 08 | airway-floor weight in vowel fits | 25 % narrower ≙ 5 % formant error | hand | Stage B(a) |
| 12 | 5-vowel band check limit | ≤ 5 of 40 bands | hand | gate |
| 12 | M5 release rule | 15 / 12 dB, ±70 ms, 1 kHz | hand | measurement only |

## Nose geometry (phys_tract.nasal, added in the completion pass)
| Node | Name | Value | Kind | Note |
|---|---|---|---|---|
| 10 | nasal area profile, nasopharynx → nostrils | 2.5, 2.8, 2.4, 1.8, 1.6, 1.8, 2.2, 2.4, 2.0, 1.6, 1.4 cm² over 11.0 cm | pub? | Stevens summary: ~11 cm, ~23 cm³, nostrils 1-2 cm² (profile shape: source not recorded) |
| 10 | female scale of the nose | ×0.9 length, ×0.81 area | hand | not from data |
| 10 | wetted perimeter | 6 → 15 → 6 cm (mucosal surface ~150-200 cm²) | pub? | turbinates |
| 10 | sinuses (attach, neck area / length, target zero) | maxillary 0.55, 0.05 cm² / 0.5 cm, 450 Hz ×2; frontal 0.75, 0.04 / 1.0, 1000 Hz ×2; sphenoidal 0.25, 0.06 / 0.4, 1500 Hz ×1 | cal | volumes computed to put the Helmholtz zeros at targets ~450 / 1000 / 1500 Hz (Sundberg 2007; Dang & Honda); pairs from anatomy |
| 10 | velopharyngeal port position | velum section (`G.PT._VEL`) | pub? | Story; scan 0.55 → 0.45 had small effect |

## Bare literals acting on the sound (added from the code-literal audit 2026-11-04; full list `code-literals.md`)
| Node | Name (file) | Value | Kind | Note |
|---|---|---|---|---|
| 04 | posterior (cartilaginous) gap geometry (phys_glottis Rvc, Lc) | depth 0.3 cm × length 0.3 cm | hand | Poiseuille slit + inertance of the posture's posterior opening |
| 06 | perimeter slit (phys_tract.perimeter) | width 2.5 cm, crossover exp(−A / 1.5 cm²) | hand | "MRI cross-sections", source not recorded; sets narrow-section losses |
| 03 | note breath arch (singer.sing) | 0.85 + 0.30 sin²(π u^α), peak at 70 % of the note; DIP 0.85 over 60 ms at joins | hand | expressive shape on every note, not from data |
| 03 | note pressure limits (singer.sing) | 0.6-1.6 × P0; back-off ×0.9 while p > 3 cmH₂O and pitch reachable at 1.25 × p | hand | control patch |
| 02 | reflex gains / windows (singer.sing) | 0.01 / TI, 0.01 / L_TI; level window 40 ms; reference after ONSET + 0.1 s | hand | auditory loop tuning |
| 11 | jet base noise band (singer.sing) | Butterworth-2 200 Hz-10 kHz | hand (old Stevens band) | almost no jet source energy above 10 kHz |
| 11 | aspiration amplitude (phys_glottis.aspiration_source) | ±2e-6 white × √(fs / 44.1 k) | cal | S2c |
| 05 | `ep` (singer.sing) | 3.2 cm literal | dup | duplicate of phys_tract.EPI_LEN |
| 09 | closure extent / release start (score.build) | cells < 0.05 cm² open; opening grows from 0.01 cm² | hand | M14 release |
| 01 | free-chunk gate (score.build) | busy < 0.02, velum < 0.01, adduction > 0.99 | hand | where the ear measures |
| 01 | /ɝ/ r start; min event (score.timeline) | 30 % of the vowel; 20 ms | hand | |
| 08 | virtual target depth (g_cons.target) | 0.4 cm beyond the wall | hand | closure pressing depth |
| 08 | vowel-fit conventions (g_vowels, sv_fit) | /u/ F2 weight 0.3; loop > 1.2π penalised; clean fit rms ≤ 0.20 cm | hand | fitting |
| 03 / 10 | female scale (phys_tract) | subglottis 0.87, nose 0.9 | hand | no female body yet |
| 04 | arytenoid collision (posture) | 1e4 N/m penalty | hand (declared) | |

## Switches (environment variables; defaults on `stage-b` as of 2026-11-08, checked against the code: `grep -n "environ" prototype/score.py prototype/singer.py prototype/phys_glottis.py`)
| Switch | Default | Node | What |
|---|---|---|---|
| SPEAKER_ART | geo | 08 | articulation: geometric body (geo) or Story model (old) |
| SPEAKER_KIN | 1 | 01 | tissue-speed gestures (times from `SPEAKER_KINSRC`: ema by default since R25; mri = M11) |
| SPEAKER_AREA | harm | 08 | continuous cell areas (series-inertance mean) |
| SPEAKER_CVT | 0.035 | 01 | consonant gesture floor time |
| SPEAKER_VPT | = CV_TRANS (0.035) | 10 | velum port swing time (R29b: 0.10 s tried; hand-picked, never measured) |
| SPEAKER_VPC | 0 | 10 | 1 = a slower velum swing (`VPT`) is centred on the old `CV_TRANS` swing's midpoint (R30: same port area-time, slower edges); 0 = R29b placement |
| SPEAKER_KINLOSS | 1.0 | 06 | measurement switch (R33): scales `KIN_LOSS`, the lumped Borda-Carnot loss behind constrictions and at the exit; 0 = off. Not a tuning knob |
| SPEAKER_VPM | 0 | 10 | 1 = velum swing from MOCHA EMA (R34 / R35, meas, one man): min-jerk 0.07 / 0.507 s, opening's 90 % at the nasal closure, closing's 10 % at its release |
| SPEAKER_VPS | 0 | 10 | 1 = velum port area per sample (PCHIP through the chunk values) instead of linear per 10 ms chunk (R35b) |
| SPEAKER_VELAR2 | 0 | 08 | 1 = velar contact kept between 3.5 cm behind the incisor and the velopharyngeal port junction, root never moves back, airway behind the nasal branch kept open (R43) |
| SPEAKER_WLIP | 0.07 | 08 | /w/ lip area (cm²); R43 uses 0.25 |
| SPEAKER_CPS | 100 | 01 | control chunks per second (500 tested: breaks pitch / loudness) |
| SPEAKER_GLOT / SPEAKER_GL_READD | 1 / 0.05 | 04 | glottal timing at voiceless stops / re-adduction time (fitted) |
| SPEAKER_REL | 1 | 09 | release opening rate (Massey) on chunk edges |
| SPEAKER_RELTIME | 1 (acts only with CONTACT) | 09 | release per sample at its own time |
| SPEAKER_VELSHUT | 1 | 10 | velum shut during oral stops |
| SPEAKER_VEL | 1 | 10 | velum membrane (Dang) |
| SPEAKER_CONTACT | 0 | 09 | contact element (seal) |
| SPEAKER_SEAL / SPEAKER_SEAL_A | 0 / 1e-4 | 09 | smaller closure floor (tested: unstable) |
| SPEAKER_JET_AD / SPEAKER_JET_AQ | 0.19 / 0.10 | 11 | jet source constants (0 = off) |
| SPEAKER_JETFC | 500 (R8) | 11 | jet speed state (0 = 5 Hz mean flow; 500 = published, Birkholz 2014) |
| SPEAKER_IMPBC | 0 | 06 | implicit Borda-Carnot everywhere (no effect; numba bakes it at compile time) |
| SPEAKER_HFX | 0 | 06 | sqrt(f) losses above 8 kHz (no effect) |
| SPEAKER_LEAD | 1 (R7) | 01 | the line's first onset comes before its first vowel (lead-in) |
| SPEAKER_KINSRC | ema (R25) | 01 | consonant gesture times: ema = connected speech (MOCHA, M26: close / open lips 40 / 50, tip 50 / 60, body 40 / 60 ms 10-90 %); mri = slow VCV (M11, 96 / 120) |
| SPEAKER_RELSMOOTH | 1 (R27) | 09 | stop release starts at Massey's rate and decelerates into the post-release shape (no corner: the clicks at t-l, t-r) |
| SPEAKER_JET_SQA | 0.07 (R8) | 11 | jet law √(A / 0.07): Birkholz 2014 √A factor, normalised at our /s/ area (0 = off) |
| SPEAKER_LIPEXIT | 1 (R12) | 06 / 08 | Borda-Carnot exit loss at the lips / nostrils (small effect) |
| SPEAKER_TRUE | 0 (R6, R15 miss) | 09 | true open areas per sample from 1 ms frames, 1e-4 floor, contact shuts the boundary (seal) |
| SPEAKER_VELSUP | 0 (R14: works, line worse without seal) | 10 | raised velum held by the pharyngeal wall during stop holds (stops a 230 cm³/s vent) |
| SPEAKER_WALLRAD | 0 (R9) | 07 | tract + nose walls radiate (Birkholz & Zhang 2025); +5-6 dB in leaking closures |
| SPEAKER_SLIT | 0 (R17 miss) | 06 | slit Poiseuille resistance in every section (much worse; applies to nose / trachea too) |
| SPEAKER_HOLDWIN | 0 (R21: ear heard cuts) | 01 | same-articulator takeover by the later consonant's rise (across vowels too) |
| SPEAKER_CLUSTER | 0 (R26: ear not better) | 01 | same-articulator clusters hand over at their boundary |
