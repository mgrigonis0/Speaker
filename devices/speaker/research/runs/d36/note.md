# d36 — the folds' pitch control, F0 crossing F1 (2026-11-21 evening, Opus 5.5)

**Question.** The folds lock under the vowel's F1 and then flip (d34-d35; the soprano's "to" in "Happy birthday", her
high notes breaking). Does a physiological fold (Titze & Story 2002 muscle rules: cricothyroid / thyroarytenoid instead of
IF72's single Q) stop the lock, and what does "no flip" mean in numbers for real singers?

**Prediction.** (NEXT_CHAT §5) Real singers pass F0 > F1 on /i/ /u/ and y / w glides with few jumps; the Titze-Story fold
(constant cover mass, stiffness ~f^2) is dragged less by the tract's acoustic pressure, so the lock band shrinks.

**Reading.**

Part 1 — the target in numbers (`d36_f1cross.py refs F|M`; library sung tokens, 5 ms ac pitch track; jump = share of
10 ms steps over 100 cents; any = share of segments with at least one; maxj = the largest 10 ms step; NUS + the
GTSinger altos downloaded so far):

| | n | jump | any | maxj p90 | sd |
|---|---|---|---|---|---|
| women iy uw ih uh, midi 67-76 | 250 | 0.008 | 0.10 | 100 c | 9.9 c |
| women y + vowel | 61 | 0.008 | 0.23 | 144 c | 12.8 c |
| women w + vowel | 83 | 0.007 | 0.20 | 132 c | 8.9 c |
| men iy uw ih uh, midi 62-70 | 250 | 0.003 | 0.15 | 115 c | 8.1 c |
| men y + vowel | 111 | 0.010 | 0.23 | 158 c | 8.7 c |
| men w + vowel | 206 | 0.010 | 0.26 | 156 c | 9.0 c |

Reals keep their melismas (real note changes inside a vowel), so these are upper bounds for a clean voice.
Ours as built (`d36_f1cross.py ours`, words me / you / to you / we / see / who held 0.6 s at the same notes, the ear on):
soprano vowels any **0.78**, maxj p90 **269 c**; glides any **1.00**, 257 c; men vowels any 0.33, maxj p90 210 c, glides
0.25 / 288 c. Pitch error at the vowel middles is small (median 3-4 c): the ear holds the note, the jumps are in the
transitions. "Happy birthday" soprano (`d36_f1cross.py hb F`, shifts 0 / +5 / +10 st): largest 10 ms jump 448 / 492 /
396 c; the "to" vowel at +10 ends -611 c below its middle (-104 c off the note).
**Target:** maxj p90 <= ~150 c and "any" <= ~0.25 on these words, the Happy birthday ladders without a > 150 c step.

Part 2 — the Titze-Story fold (`V2_FOLD=ts`, new switch, off). `v2.ts_table()`: the rules
(`archive/phys_glottis.ts_rules`) along CT 0 -> 1 with TA falling `V2_TS_TA0` -> `V2_TS_TA1` (0.3 -> 0.1, hand-picked
register line), LC 0.5; Q indexes the posture by the cover's natural frequency sqrt((k1+k2)/(m1+m2)) re CT 0.2; per
sample in `v2.run`: three masses, springs, coupling, length, the two thicknesses (table on a ln Q grid, argument `tst`).
Held "me" (`d34_folds.py`, man, command -> F0):
- IF72 (as built) Pl 8: 150->160, 250->243, 300->269, 350->286 (locked under F1), 400->414 (jumped), 500->264 / 529.
- ts Pl 8: 150..300 -> 157..185 (flat), 350->220, 400->263, 500+ silent; Pl 15 the same, silent from 500.
  The flat part is the body's in-phase mode sqrt(K / (m + M)) (~163 Hz at CT 0.2, TA 0.4): with the rules' soft body
  the cover and body move together and the pitch does not follow CT. TA 0.4 -> 0.0: same. Glottal area swing 0.3-0.75
  cm^2 (IF72 0.12-0.35): the rules' fold is far too compliant in amplitude.
- ts with a rigid body (`V2_TS_BODY=0`): no oscillation at all (the rules' k2 > k1 and weak coupling give no
  out-of-phase mode without the body).
- `V2_FOLD=bc` (the fixed body-cover, scaled by Q) for reference: 150->137 ... 300->262, 350 locked 282, 400-500 silent.

Part 3 — what drags the folds (`d36_glide.py`: her "to you" held, FIXED command, no ear, fixed lung pressure; dev = the
largest F0 change through the y glide; a tissue-controlled fold moves < ~100 c).
- As built, E5 (659 Hz) with the jaw tuning (u's F1 646): **F0 = F1 within 2 %** from 663 down to 388 Hz as the y
  lowers F1, then a flip to 772 (`/tmp` trace in this run; the soprano's "to" bend). dev 500-800 c at Pl 10-15.
- `V2_DIAG=2` (folds feel a 20 Hz low-passed Pt): dev 91 c. New `V2_DIAG=5` (slow Pt only while the glottis is open):
  91 c; `V2_DIAG=4` (only while shut): 808 c. **The drag is the open phase.**
- Not the fix (dev at E5, Pl 15, unless noted): IF72's own mass pressures from Ps and the flow only (`V2_GPQS=1`, new;
  Pt then acts through the flow): 474-1091 c. Wall losses at Hanna 2016's measured widths (`V2_BL` 2.25, runs/m2) 683 c,
  3.0: 520 c. Epilarynx 0.6 / 1.2 / 2.0 cm^2: 617-919 c. Upper-mass damping 0.2 / 0.1 (`V2_Z2O`, probe): 465 / 443 c.
  Constant mass (`V2_QB=0`): silent at 15, 347-375 c at 25. Body-cover (`V2_FOLD=bc`): 399-682 c. Folds 2x / 4x
  heavier and stiffer at the same F0 (`V2_FSZX`, probe) with 2x / 4x the pressure, B4: 415 -> 381 -> 248 c, voicing
  0.99 -> 0.61 -> 0.40. Every lumped fold we have is resonance-controlled near F1; the published Titze-type coupling,
  stronger than the singers show (Wade et al. 2017: 8 sopranos, few instabilities when R1 could move; heed stable at
  300-500 Hz for most).
- Magnitudes: her E5 at Pl 15: Pt swings 28 cmH2O peak-to-peak, Ps 12, glottal area max 0.07 cm^2, flow AC 147 cm^3/s.

Part 4 — where the folds are stable: by the F0 / F1 ratio, not by the fold law. Same test, her u's closed F1 ~380-390:
| note | tuned (as built, jaw: F1 ~ note) | sung over (vowel kept closed) |
|---|---|---|
| G4 392 | 213 c | 80 c but stuck at 340 (locked under F1) |
| A4 440 | 340 c | stuck at 354 |
| B4 494 | 415 c | 412 c |
| C5 523 | 496 c | **31 c** |
| D5 587 | 663 c | **26 c** |
| E5 659 | 500-800 c | **4-32 c**, F0 on the command |
**F0 >= ~1.35 x the vowel's closed F1 is stable; F0 within ~0.85-1.3 x F1 is not, tuned or not.** Two singer
strategies tried on the line ("Happy birthday", soprano, ear on; worst 10 ms jump per shift 0 / +5 / +10, was 448 / 492
/ 396 c):
- `SPEAKER_SON_OPEN` (new, off): y / w / r get the vowels' jaw opening so their F1 stays >= k x the note. k 1.0: the "to"
  bend at +5 -147 -> -6 c, +10 -611 -> +121 c, the last "you" jump 492 -> 26 c; worst jumps 448 / 304 / 303. But the
  y is gone: high-note suite (`SUITE_SHIFT=20`, 8 glide lines) clipped 0.403 -> 0.272, "Happy birthday to you" ->
  "Happy New Year". Rejected.
- `SPEAKER_OPEN_ABOVE` 1.35 (d34's switch: sing over a closed vowel once the note >= 1.35 x its F1): +10 both u's
  clean (20-23 c jumps, +35 / +51 c), but +5 ("to" on G4, "you" on B4: the unstable band) flips +870 / -484 c. Not
  adopted alone.
Soprano suite (+15, this container's baseline; Whisper here reads 0.629 where d35 logged 0.564 for the same defaults —
library / version drift, compare within a run only): SON_OPEN 1.0 0.605 (only n7 changed).

**Where this leaves §5.** The muscle-rule fold is not a drop-in: the rules' soft body sets F0 (in-phase body mode),
it is silent above ~450 Hz, and its cover alone does not oscillate. No fold-law or loss change we have removes the
drag; the band 0.85-1.3 x F1 is the problem for every lumped fold here. Open choices (for the user): (a) a fold that is
not a lumped two / three-mass model (a continuum cover: more modes, the medial surface's pressure distribution) — a
large build; (b) the singers' avoidance done properly: per note, either tune F1 well above the note or keep the vowel
closed when the note is >= 1.35 x F1, and move the notes in the band's way (vowel modification) — cheap, costs some
vowel identity; (c) both.

Part 6 — fold feasibility, time-boxed (2026-11-22 00:10-00:35; `d36_nmass.py`, standalone, not the engine). A fold
of N masses stacked along the medial surface (lateral springs to a rigid body, shear springs between neighbours;
Titze 1973's idea; N 2 ~ IF72) drives a one-resonance tract (epilarynx inertance into a parallel R-L-C peaking at F1),
quasi-steady flow, Bernoulli pressure up to the narrowest section, Pt past it. F1 sweeps 650 -> 300 Hz under a fold
tuned to 500 Hz. Follow = slope of ln F0 on ln F1 while F1 / F0 is 1.0-1.5:
- peak impedance 1000: N 2 / 4 / 8 / 16 follow +0.37 / +0.25..0.37 / +0.35..0.42 / +0.10..0.42 over shear x0.3-3;
  every N follows, then stops voicing (or flips up) once F1 < ~1.1 x F0 — the engine's behaviour in a toy.
- peak impedance 300: mostly no stable oscillation (the toy needs an inertive load to self-oscillate), N 8-16 follow
  +0.4..+1.0 where it voices.
**Reading: slicing the fold finer does not loosen the drag.** In this family (quasi-steady flow, the jet's Pt past the
narrowest point) the pull comes from the flow and the pressures, not from the masses' layout. A fold that resists
would need different aerodynamics (unsteady / viscous flow separation, a 3D medial surface): a research build, not a
next step. Fold work stops here; the run moves to word clarity and to "organic" (user, 00:05).

Part 7 — "organic": how far ours is from real singers (00:40-01:30). New measures, library singers vs our suite renders
(`MEN36B`: men set 3, 22 lines; `SOP36B`: soprano +15):
- Cycle level (`d36_organic.py`, middle 70 % of sung vowels >= 0.3 s): jitter men / women 0.27 / 0.29 %, shimmer
  0.17 / 0.27 dB, HNR 25.3 / 24.5 dB, fast wobble (sd around a 50 ms median) 3.1 / 3.3 c, slow drift 11.8 / 17.3 c,
  loudness flicker 0.59 / 0.88 dB. Our soprano: 0.23 % / 0.23 dB / 24.2 dB / 5.8 c / 12.0 c / 1.24 dB. **Close**
  (our fast wobble and flicker ~1.5x; our segments are voiced stretches incl. consonants, the reals' are vowels).
- Note moves (`d36_moves.py`, NUS whole songs): 10-90 % transition 55 / 60 ms, overshoot median 39 / 38 c (> 20 c in
  71 / 72 %), scoop into a phrase -21 / -32 c. Ours (soprano) 60 ms, 45 c (72 %), -17 c. **Close.**
- Loudness shape (`d36_dyn.py`): level sd inside a phrase men / women **8.6 / 9.1 dB, ours 4.6 / 4.0**; phrase slope
  IQR 4.6 / 7.8 dB/s, ours 0.8 / 1.9; a note's first 100 ms vs its middle **-8.4 / -7.7 dB, ours -1.3 / -1.4**.
  **The gap: our notes start at full level and every note is as loud as the last** (the breath follows only the
  pitch).
- Source spectrum (`d35_source.py`, sung /a/): men H1-A1 -3.9 / -3.7 / -2.7 at midi 57 / 60 / 63, ours -10.3 /
  -10.8 / -4.8 (the fundamental weak); A1-A3 25.2 / 24.1 / 26.3, ours 23.3 / 17.5 / 17.6 (too bright at 60-64).
  Women H1-H2 +4.7 / +2.8 / -0.5 at 57 / 60 / 63, ours -3.3 / -8.2 / -8.1. `V2_ZIP` 0.06 (zipper over twice the
  displacement): men's A1-A3 at 60 / 64 17.5 / 17.6 -> 23.8 / 20.7 dB, women's H1-H2 +1..+1.7 dB nearer — but ASR
  men 0.725 -> 0.681, soprano 0.629 -> 0.475 ("jingle" -> "tintle", "Twinkle" hallucinated). **Rejected** (spectral
  match is not clarity; the voiced stops lose their voice).

Part 8 — dynamics, and a smoother clarity meter (01:30-02:30).
- `SPEAKER_DYN = A,tau,B` (new, off; `score.dyn_gain`): each note's breath starts at (1 - A) x and rises with tau from
  its vowel onset; unstressed syllables x (1 - B). 0.3 / 60 ms / 0.15: men's level sd in a phrase 4.6 -> 5.4 dB, note
  onset -1.3 -> -3.3 dB (reals 8.6 dB / -8.4 dB); ASR men 0.725 -> 0.762, soprano 0.629 -> 0.465. 0.45 / 80 ms / 0.2:
  men 0.621 (sd 6.0 dB, onset -4.3).
- **The meter's noise.** Renders are deterministic (soprano baseline re-run: 0.629 again), but a negligible change
  (`SPEAKER_DYN` 0.02, 60 ms, 0) moves the men's suite 0.725 -> 0.703, and the soprano's n3 flips 1.00 -> 0.25 with an
  unchanged pitch track. Single-suite ASR differences under ~0.04 (men) / ~0.15 (soprano, 14 lines) are noise.
- `asr_lp.py` (new): Whisper's mean log-probability per token of the lyric given the audio (teacher forcing): smooth.
  Men vs baseline (nats / token, se over 22 lines): DYN 0.3 -0.041 (0.024; 2 lines better / 5 worse by > 0.1), DYN
  0.45 -0.184 (0.055; 1 / 10), ZIP 0.06 -0.093 (0.040; 3 / 10). The swell costs a little clarity: the word's
  onset is quieter.
- Swell on held notes only (`SPEAKER_DYN_L0` 0.3 s: notes < 0.3 s do not swell, full at 0.6 s; 0.3 / 80 ms / B 0):
  men ASR 0.674, log-prob -0.056 (se 0.018; 0 better / 7 worse); women set 3 (+15, 22 lines) 0.532 -> 0.394,
  -0.111 (0.029; 0 / 9). Onsets -1.3 -> -3.2 dB (men), -0.7 -> -2.1 (women). **Every breath swell we tried costs
  clarity on both meters; none is a default.** Listening pairs for the user's ear (old first, then the swell 0.3 / 60
  ms / 0.15): `renders/listen_d36/{men,soprano}_{n2,m0,n5,n6}_old_then_swell.mp3`.
- r in clusters is not the bench's problem: within +-80 ms of the r event our F3 dips to 1200-1810 Hz (median 1527 in
  clusters, men sung ~1780-2130); the bench's 3048 Hz for "stream" reads r's zero-length middle (`d36_r.py`).

**Run summary (d36, 2026-11-21 21:30 - 2026-11-22 03:00).** Measured: the F1-crossing target (reals vs ours), the
fold's drag (open-phase source-tract coupling, F0 = F1 within 2 %; stable once F0 >= 1.35 x F1), that no lumped or
sliced fold we have resists it, the organic gaps (cycle-level and note moves close to the reals; loudness shape is not),
and a smooth clarity meter. Changed defaults: none. New switches (off): `V2_FOLD=ts`, `V2_TS_*`, `V2_GPQS`, `V2_DIAG`
4 / 5, `V2_Z1O` / `V2_Z2O` / `V2_FSZX` (probes), `SPEAKER_SON_OPEN`, `SPEAKER_SON_BAND` (untested: the user stopped
the avoidance route), `SPEAKER_DYN`, `SPEAKER_DYN_L0`. Tools: `d36_f1cross.py`, `d36_glide.py`, `d36_nmass.py`,
`d36_organic.py`, `d36_moves.py`, `d36_dyn.py`, `d36_wl.py`, `d36_r.py`, `asr_lp.py`.

Part 9 — what existing synthesizers do, and the geometric glottis (2026-11-22 04:00-08:20; the user: "search the web for
already existing vocal synthesizers ... and use the info to upgrade ours").
- **VocalTractLab** (Birkholz; the most developed articulatory synthesizer; sings "Dona nobis pacem", Interspeech 2007)
  does not let the folds oscillate on their own for singing: its folds are a *geometric* model after Titze 1984 — the
  edges' motion is prescribed at the commanded F0; the glottal areas drive the aero-acoustic tube model, so the
  source-tract interaction of the flow is kept but the tract cannot pull F0 (Birkholz, Drechsel & Stone 2019, with
  perceptually optimal male / female settings). Pitch-dependent vowel targets (more open jaw, higher larynx when high).
  Perry Cook's SPASM / SINGER: a waveguide tract with a wavetable glottal source (also prescribed). Consonants
  (Birkholz 2013): context-dependent targets from /a i u/ references, "virtual" stop targets beyond contact for fast
  releases, 7-25 ms time constants; 82 % consonant recognition.
- `V2_GLOTTIS=geo` (new, off): Birkholz 2019's model in `v2.run` (L, T vs f0; edges x_rest (1 - y / L) + x_max
  sin(pi y / L) sin(b); amplitude ~ sqrt(Ptrans); phase lag; skew; chink), plus what singing needed: amplitude ~ f0^-0.5
  above f_nat (AK), a phonation threshold that rises with abduction (voiceless consonants stop the swing) and onset
  hysteresis (Titze 1992's onset pressure 0.14 + 0.06 (f0 / f_nat)^2 kPa), Klatt flutter and per-cycle jitter. With it:
  `SPEAKER_PITCHMAP=0` (F0 is exact), `SPEAKER_EAR_N=1` (the ear's onset alignment), `V2_CTV=0`, and the new
  `SPEAKER_PREBREATH=0.05` (the glottis open before the phrase's first sound, closing 50 ms into it; without it the
  lungs' rise voiced an "A" before "Happy birthday"). Preset: `V2_GLOTTIS=geo SPEAKER_PITCHMAP=0 SPEAKER_EAR_N=1
  V2_CTV=0 SPEAKER_PREBREATH=0.05`.
- Pitch: her "to you" through the y at G4-C6: 39-79 c (was 213-800 c), follow 0.0; Happy birthday soprano shifts 0 /
  +5 / +10: every vowel within 50 c (was 0.83 / ... with -611 c bends), worst bend 44-53 c; high lines (+24 st, up to
  A5-B5): > 100 c steps 5.1-5.3 -> 2.0 per s (incl. the melody's own), voiced 0.63 -> 0.76.
- Source (sung /a/, men G3 / C4): published male settings H1-H2 +0.2 / -2.4, H1-A1 -3.9 / -4.5, A1-A3 21.6 / 21.5
  dB (reals ~+3, -4, 24-25; the mass folds -10 / -10.8 H1-A1, 17.5 A1-A3). The published female is whisper-noisy
  in our tract (HNR ~1 dB); hers fitted (rest gaps 0.3 / 0.5 mm, 0.3 chink).
- Words (Whisper; men set 3 / soprano set 3 at +15; smooth meter nats/token vs the mass folds): first try -0.220 /
  -0.226 (voiced through s / t / k, an "A" before phrases); threshold -0.259 / -0.201; lower threshold, no chink
  -0.255 / -0.186; + PREBREATH **-0.093 / -0.055**; men with the full chink -0.082; final (half chink, flutter 12,
  jitter 0.15 %) -0.100 (se 0.053) / -0.131 (0.060); word accuracy 0.725 -> 0.678, 0.532 -> 0.389 (the soprano's 22
  lines swing +-0.15 on noise). PREBREATH alone on the mass folds: -0.062 (not for them).
- **Reading:** the geometric glottis ends the pitch glitches at every range (the user's complaint 4 and the "to" bend),
  with a small word cost (1-2 standard errors on the smooth meter). Listening pairs (old first, then geo):
  `renders/listen_d36/geo_*_old_then_new.mp3`. Not a default yet: the user's ear decides.
