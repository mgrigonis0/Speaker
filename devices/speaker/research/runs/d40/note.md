# d40 — E as default, "chwing", "Home home on the range", the vowel postures, organicity (2026-11-23 22:07-, Opus 5.5)

**Question.** Why is "wing" heard as "chwing" and "Home home on the range" as "hung hung long the ring", and how does real
singing differ from ours where it makes ours sound less organic?

**Prediction.** "chwing": noise at the w's onset. "hung / ring": the vowels' postures (d39 §8: formants low, ah / eh
too closed). Organicity: d36 / d37 found the cycle level, the note moves, vibrato and phrase dynamics close, so the gap
should be in something not yet measured; the first guess was a held vowel's frozen formants. (Wrong: ours move, F1
more than the singers'; the gap is the note-to-note variety of pitch attacks, §4-5.)

**User (22:06):** "wing sounded like chwing. yes, go with those [E default, trace 'Home home on the range', fit ah / ow].
But maybe make it a long run again. and while you're at it, you need to really look into organicity. how does real
singing differ from what our model does." Also: "a little click on the anTelope on the T".

## 0. E is the default
body.json gets sets/D39.env (F0SHAPE, VPSON, WHOLD 0.145, V2_GJT 0, H_ADD 0.9, VINPHASE all, VFRIC_ADD 0.92 on Z,ZH,
SONHOLD, HOMORG), each with its d38 / d39 reason and the user's verdict. Gate re-recorded: plan / sound / losses move with
the vowel timing (losses reads the moon plan's most open frame; the tube check is unchanged). Suite D40A (22 lines,
men): smooth meter -2.834 (+0.068 vs D39A), Whisper 0.560 (D39A 0.506), click events 3 (D39A 24).

## 1. "Wing" heard as "chwing": the phrase start (`d40_onset.py`, `SPEAKER_PREPHON`)
- NUS sung phrase starts (after >= 0.3 s pause), 150 ms before the first voiced frame re the first vowel (2-8 kHz):
  vowel -23.9 (-34.8, n 533), glide / liquid -32.4 (-43.0, n 268), nasal -33.1 (-45.1), voiced fric -28.5 (-39.4),
  h -24.3 (-32.8), voiced stop -25.8; the voice within +5..+16 ms of a voiced first label.
- Ours (poem lines): "Wing" -19.7 (-24.2), "Ever" -17.3 (-21.4), "Had I" -21.6; sound starting 230-430 ms before the
  voice. Cause: the glottis open (PREBREATH) until 50 ms before the first phone while the lungs rose from t = 0 (the
  typed-line renderer never used the ear-placed rise of a1-a3): 150-250 ms of breath through an open glottis, through
  the w's narrow lips a voiceless "hw".
- SPEAKER_PREPHON: a voiced first phone starts with the folds together (no PREBREATH) and the breath's rise placed so the
  pressure reaches the folds' onset threshold there (a1's rule) — the threshold now from the geometric folds' own law at
  the first note (1.4 + 0.6 (f0 / f_nat)^2 + PTHX x gap, cmH2O; 1.7-1.9 for the men's notes; P_ONSET_THR 3.88 was the
  old folds' and put vowel starts' voice 39-59 ms early). Voiceless starts keep the open glottis.
- Result (men / soprano): 150 ms before the voice -38..-47 dB (2-8 kHz -51..-65); voice +31..+41 ms after the first
  label (singers +5..+16: our folds' build-up from rest). Voiced stops start at the release (no closure voicing): open.

## 2. "Home home on the range" -> "hung hung long the ring"; the vowel postures (`d40_vtargets.py`, `d40_vours.py`, `d40_vfit.py`, `SPEAKER_VFIT40`)
- (ow0n / ow1n are d31's refitted o targets, not nasal ones; the velum leads the m by 40 ms.) Formants: "home" F1
  313-530 falling to ~330 Hz (singers' ow 518 -> 450), "range" ey F1 424-436, F2 peaking 1757 then pulled down by the n
  (singers 487 / 1852 -> 401 / 2066). The vowel timing switch is not it (VINPHASE on / off: the same formants).
- NUS men's sung vowels (vtargets_men.json, n 17-541 per vowel) vs ours on the suite (vours_D40A.json): every formant
  lower: F2 / F3 by a uniform ~9 % (median ratio 0.911, IQR 0.887-0.937: our tract ~10 % longer than these singers', a
  larger man: kept) and F1 a further 8-12 % (ratios 0.80-0.88: our vowels more closed — "hung", "ring").
- Fit: each vowel to the singers' F1-F3 x 0.911 (uniform scaling, Nearey: their vowel quality at our size), corrected
  through the engine (static target = static F x wanted / rendered), d31's cost (posture prior, physical limits) plus
  the lip opening kept near today's.

## 3. The click on the t of "anTelope" (`d40_burst.py`)
- The click meter finds nothing there (today's or yesterday's soprano). Burst vs singers (NUS p t k between a voiced
  sound and a vowel, n 332): peak +4.7 dB re the vowel rms, sharpest 1 ms step +10.2 dB; ours -2.6 / +8.9: not sharper.
- Voicing into the closure: singers p / t / k 21 / 31 / 23 ms (IQR 11-42); ours 19-26 ms: the same.
- Our closure's middle is digital silence (-35 dB re vowel; singers' t -11, k -22, p -34, label-limited). The burst
  starts from true zero; whether that is what the ear calls a click is not shown. Open: the user to point at the file.

## 4. Organicity: how real singing differs (`d40_organic.py`, `d40_fvar.py`)
Same measures on NUS men (1933 vowels >= 0.3 s, 211 phrases) and ours (D40A, 51 vowels, 6 phrases >= 4 vowels).
Medians [IQR]:
| measure | singers | ours |
|---|---|---|
| vibrato half extent, c | 13.8 [7.3, 23.6] | 11.5 [8.8, 17.0] |
| vibrato rate, Hz | 5.18 | 5.27 |
| slow wander < 3 Hz, c | 7.9 [4.6, 14.6] | 5.9 [3.4, 9.0] |
| pitch trend in the vowel, c/s | +17.8 [-37, +133] | +3.6 [-18, +30] |
| fast flutter 9-20 Hz, c | 3.9 | 3.9 |
| start (first 40 ms) re the vowel, c | -5.7 [-34, +10.5] (p10 -126) | -3.5 [-7.6, +4.3] (p10 -35) |
| end re the vowel, c | +2.4 [-9.5, +17.4] | +1.3 [-10.3, +10.5] |
| level slope, dB/s | -3.8 [-9.6, +0.5] | -1.8 [-5.5, +1.5] |
| swell (middle - ends), dB | +0.46 | +0.58 |
| AM at the vibrato rate, dB | 0.26 | 0.25 |
| level flicker 9-20 Hz, dB | 0.15 | 0.12 |
| tilt (1.5-5 kHz re 0-1.5), dB | -15.9 | -19.3 |
| tilt sd within the vowel, dB | 1.73 | 1.77 |
| HNR, dB | 25.3 | 24.1 |
| phrase level sd, dB | 2.97 [2.3, 3.8] | 2.45 [2.2, 2.7] |
| phrase r(pitch, level) | 0.72 | 0.54 |
| phrase r(pitch, tilt) | 0.23 | 0.05 |
- **Reading:** the medians mostly match (with d36 / d37's cycle-level, note-move, vibrato and phrase-dynamics checks);
  the SPREAD does not. Every sung note is different: 10 % of the singers' vowels start >= 126 c under the note and slide
  up (start and slope r -0.75), on rising, repeated (p10 -113 c) and falling steps (p10 -78..-89 c) alike — an attack
  habit, not the melody arriving late; others fall in from above (p90 +31 c; trend p5 -588 c/s). Ours: on the note,
  flat, alike. Also: louder-with-pitch and brighter-with-pitch weaker in ours.
- Formants inside held vowels (>= 0.4 s, middle 70 %): singers F1 / F2 trend 325 / 299 c/s, slow wander 24 / 20 c;
  ours 938 / 69 c/s, 47 / 22 c — ours moves F1 more (planned transitions) and F2 much less.

## 5. A model of the singers' note attacks (`d40_scoopfit*.py`, `d40_vstart.py`, `SPEAKER_ORGANIC`)
- Where the spread comes from (NUS men, by the step from the previous vowel): the start's p10 is -113 c on repeated
  notes, -144 / -145 after rises, -78 / -89 after falls: an attack habit from below, independent of the melody's
  direction; others fall in from above. The vowel's own first 0-40 / 40-80 / 80-120 ms re its middle (no trim, n 1925):
  p10 -203 / -161 / -134 c, p25 -114 / -82 / -48, p90 +65 / +38 / +30 (ours p10 -61 / -54 / -22).
- Model per note (cents re the note): from below with probability PU (-DU x lognormal(0, 0.7)), from above with PD
  (+DD x lognormal), relaxing with TAU, onset smoothed over 60 ms ending at the vowel; an OU wander (TW, SW) through the
  line; seeded by the line. Seven numbers fitted (Nelder-Mead, common random numbers) to the singers' quantiles (5-95 %)
  of start, trend, drift and the three start windows under the same measures, with our measured rows as the base:
  **PU 0.33, DU 247 c, PD 0.18, DD 113 c, TAU 0.16 s, SW 11.5 c, TW 0.33 s** (err 0.476; every quantile within a few
  cents to ~20 c). Without the start windows the fit drifted to 337 c / 0.48 s (the trimmed measures cannot tell deep-
  slow from shallow-fast): constrained by them.
- Through the folds and the ear (suite D40C): start p10 -91 (singers -126, A -35), trend p10 / p90 -181 / +338 c/s
  (-213 / +461; A -80 / +82), drift median 7.0 c (7.9; A 5.9).

## 6. Suites (22 lines, men)
| set | what | smooth meter vs A | Whisper clipped | click events |
|---|---|---|---|---|
| D40A | defaults (E) | 0 (-2.834) | 0.560 | 3 |
| D40B | + PREPHON + VFIT40 (first fit pass) | +0.042 (8 better / 4 worse) | 0.608 | 7 |
| D40C | B + ORGANIC | **+0.082** (10 / 4) | **0.612** | 5 |
B's and C's extra click flags are marginal (x4.0-4.6) on consonants ("words can", the dZ of "jingle", t), none at the
phrase starts. Vowels after the first fit pass (D40B rendered): F1 ratios 0.84-0.95 (target 0.91): a second engine-
corrected pass from D40B.
| D40D | C + NDECAY -3 | +0.079 (11 / 4) | **0.625** | 6 |
| D40E | D with the 2nd-pass vowels | -0.009 (9 / 7) | 0.580 | 1 |
- NDECAY -3 (D40D): the vowels' level slope median -3.1 dB/s (singers -3.8, C -0.8; IQR -5.5..+1.4 vs -9.6..+0.5).
- **The 2nd vowel pass was a mistake, reverted.** It re-measured the size ratio on the 1st pass's own renders (0.895),
  lowering every target: F1 no nearer (aa 0.91 -> 0.87, ay start 0.92 -> 0.86 of the singers'), clarity -0.088 nats and
  Whisper 0.625 -> 0.580. The ratio is now a constant measured once (S_BODY 0.911, D40A) and the 1st pass regenerated
  (deterministic: the same inputs); the 2nd kept as renders/g_vowels_d40_pass2.json for the record.
| D40F | D with the regenerated 1st pass (S fixed 0.911) | +0.074 (11 / 3) | 0.586 | 6 |
- D40F reproduces D within the meter's noise (+0.074 vs +0.079; Whisper moves +-0.04 by itself). Its vowels vs the singers
  (F1 / F2 / F3 ratios; the target is 0.911 throughout): ah 0.85 / 0.92 / 0.89 (A 0.80 / 0.96 / 0.92), iy 0.89 / 0.86 /
  0.89 (0.80 / 0.88 / 0.96), ey end 0.90 / 0.84 / 0.88 (0.86 / 0.86 / 0.91), ow start 0.94 / 0.92 / 0.90, **ow end 0.84 /
  1.02 / 0.92 (unchanged: its static posture is right, 409 Hz, but before the m of "home" on a short note it renders 377)**.
  Partly closed: F1 0.84-0.94 (A 0.80-0.98). iy / ey's F2 stays low (the tongue's reach in this anatomy, as d37).

## 7. Listening, reading, open
`renders/listen_d40/{home,mary,happy,wing}_{men,soprano}_A_B_C.mp3`: A defaults (E) | B + PREPHON + VFIT40 | C B +
ORGANIC + NDECAY -3. Click meter: 0 events in every version. Defaults unchanged.
**Reading.** "chwing" was the phrase start, not the w: breath through an open glottis before the voice; singers close the
folds first. The vowels are ~10 % more closed than the singers' beyond our size; refitting closes about half of the F1
gap in sung context (the o of "home" not at all: it does not reach its target before the m). Organicity: what ours lacks
is not a missing mechanism at the cycle or vibrato level but variety from note to note — the singers attack a third of
their notes from ~2.5 st below, others from above, wander, and ease off; a seven-number model fitted to their
distributions reproduces them through our folds and ear, and clarity does not suffer (it rose).
**Open:** the o's undershoot before a coda nasal (target reach, not posture); the click on the t of "anTelope" (not
found; which file?); voiced stops at a phrase start voice only at the release (singers +16 ms: closure voicing);
F2 inside held vowels moves less than the singers' (69 vs 299 c/s); pitch-loudness / pitch-brightness coupling weaker
(0.54 / 0.05 vs 0.72 / 0.23, few phrases measured); vibrato depth less varied (IQR 8.4-17.9 vs 7.3-23.6 c).
