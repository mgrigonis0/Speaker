# d34 — range: both bodies from the bottom to the top of their voices (Opus 5.5, 2026-11-21)

**Question.** The user (02:08): the end goal is an engine that sings anything, female or male, in all ranges and voice
colours. Where does each body stop working, and why?

**Prediction.** Two-mass folds stiffened by IF72's Q cannot reach high notes (a register change is missing).

**Reading.**

**Capability map** (`d34_range.py`; per body and note: a held "ma" 1.2 s — F0 error in cents over its middle, HNR — and
asr_suite's n3 "Hold me close and never let me go" transposed so its median note is that pitch — Whisper word
accuracy). Files: `range_<body>_before.json` (as found), `range_<body>.json` (after the ear fix below).

As found: male F2-E4 accurate, C2 -574 cents, G4 +607, A4 +450; female D3-E4 accurate, every note G4-A5 a ~560-680 Hz
near-pure tone (HNR 34-46). Both bodies: a fixed tone above ~380 Hz. Breath pressure already rises with the note
(6.5 -> 14.4 cmH2O).

**Why (three mechanisms tested, `d34_folds.py`: held vowel, fixed pressure, command swept, glottal area swing):**
1. **The ear's tracker, not the folds** (the main cause). The renderers called `score.ear` with a fixed 70-400 Hz
   pitch range (`line_probe`, `cx_probe`, `d14_line_f0`; 800 for women in human_bench). Notes near or above 400 Hz were
   misread, each pass pushed the command up by the clip (x1.25) and drove the folds into the F1-locked mode; a bass C2
   (65 Hz) was misread under the 70 Hz floor and went to 47 Hz. Without the ear the folds follow the command to ~0.85 x
   F1 (male "ma": 400 -> 385, 500 -> 454 Hz at 8 cmH2O). Fix: `SPEAKER_EAR_HI_K` (score.ear; now default 1.5): the
   tracker's range always spans the notes it listens to (ceiling >= 1.5 x the top target, floor <= the lowest / 1.5).
   **After: male A1-C5 within 60 cents (HNR 21-38), female D3-E5 within 90 cents.** n3 at C4 (male): ASR 0.62 -> 1.00.
2. **F1 lock (real physics, now the true ceiling).** Held: male /a/ (F1 598-614) locks at ~560-590 Hz for any
   command 650-900, then jumps (1000 -> 941); /i/ (F1 ~300) locks under F1 for commands 300-350 and follows again
   above 400 (409, 525, 666). Female /a/ locks at ~677 (E5+). This is Titze's nonlinear source-filter coupling (Titze
   2008: two-mass models jump when F0 crosses F1; Aalto et al. 2015: modal locking at F1 of [i]); sopranos avoid it by
   tuning R1 above F0 (Joliveau et al. 2004) — Koeberlein et al. 2021 (9 sopranos, 3D MRI): fR1 of [a:] ~1021 Hz at C5,
   tracts shorten and mouths widen with pitch, fR1 meets fo at F6. Our open vowels end at F1 614 (male aa) / 662
   (female): even a 3 cm larynx rise + 10 cm^2 lips only gives ~780 / ~830 Hz (g_tract area_function, `low`): the
   tongue's posture prior (counting postures +-5 sd) has no high-soprano posture. Open.
3. **The fold's mass law** (tested, not adopted). IF72's Q divides mass by Q; Titze & Story 2002's muscle rules
   (`archive/phys_glottis.ts_rules`, CT 0 -> 1) keep the cover's mass constant (d ln m / d ln f = -0.01) and raise its
   stiffness as f^2 (1.99). `V2_QB` (new, default 1 = IF72; 0 = Titze-Story): QB=0 does not move the F1 lock and the
   folds stop above ~500 Hz (amplitude falls as 1/f^2: phonation threshold), so the length / thickness rules would be
   needed with it. The body-cover fold (V2_FOLD=bc) locks at the same ~580 Hz.

**Intelligibility at high notes** (n3): male E4-D5 0.25-0.50, female E4-D5 0.25-0.50: "Hold me close" -> "Oh my gosh".
The lost parts are the h, the k's breath (heard as g) and the l, plus the vowels opened for resonance tuning ("me" ->
"my"; OPEN_K 0 gives "Holy Ghost"). The h and the k's breath are d33's glottal-noise problem; at low notes the ASR
copes without them, at high notes (sparse harmonics) it does not.

**Changes.** `SPEAKER_EAR_HI_K` 1.5 (default, body.json); `V2_QB` (off); tools `d34_range.py`, `d34_folds.py`,
`d34_openfit.py` (aa / ae opened past F1 with the d27 cost: F1 saturates at ~720 Hz, renders/g_open_d34_*.json, not
used).

## Part 2 — breath noise, voices (03:00-03:45)

**Glottal breath noise** (d33's open problem: h ~20 dB, voiceless releases far under the men). Our vowel flows are low
(held "ma" at the default 5.7 cmH2O: peak 150-240 cm^3/s, max glottal area 0.08-0.12 cm^2; Holmberg et al. 1988 men's
normal speech ac flow ~0.3 l/s — logged, not changed), so the vowel's glottal jet stays under the critical Reynolds
number (jet's own Re = speed x slit width / nu: max 650-1050), while h / aspiration (open glottis, ~500-600 cm^3/s)
reach Re ~2000-3000. D25's law (gain set on vowel HNR) applies the transitional regime's gain to fully turbulent jets.
`V2_GJRE` 1200 (Story's LeTalker critical Re) + `V2_GJT`: the excess x (1 + GJT (1 - (Re_c/Re)^2)) above it, none
below. Tried first and rejected: a pure Re threshold on the whole source (vowel HNR jumps 24 -> 80 between Re_c 800 and
1000: a knife edge). GJT fitted to ONE measured target, the aspiration after p t k (d24_vot2, men -19.7 dB, n 135):
GJT 8 -> ours -19.2 (was -25). h in "home" -30 -> -13.8 dB (men -10, their h partly voiced); vowel HNR unchanged
(G3 29.8, C3 26.5). ASR suite 0.670 -> **0.705** ("the cold night" heard again). Defaults now (body.json).
Context spread is wider than the men's pooled figure: a-C-a -9..-10, i-C-i -19..-27 (the vowel's 0.06 cm^2 palatal
constriction chokes the flow), u-C-u -20..-29.

**Stop bursts** (the 15 ms after a release, 2-8 kHz): ours t -20..-26, k -43..-48 dB re vowel (men t +3, k -3). Traced
on "tea": the alveolar gap passes the vowel's palatal constriction (0.056 cm^2) within ~3 ms, so the jet (one source,
the narrowest cell) jumps 4-6 cm back out of the teeth's reach; s at the same speed and area is 18 dB louder. A second,
front jet (each constriction in series its own source; tried as V2_JET2, removed) changed nothing: once open the
alveolar gap is ~0.3 cm^2 and slow. VTL's onset limit off at the release (V2_GATE 2) + no lower taper: +4-6 dB only.
Open: the burst's first ms (the transient) and the i-C-i flow choke.

**ey ("grace" -> "Greece")**: sung men's ey starts at F1 701 / 476 ("day" / "stay"), ours 430. `SPEAKER_EYN` (ey's
d32 fit, g_ey_d32.json): suite 0.693 (n2 worse: "They think they sound"). Not adopted.

**Voices** (`V2_VOICE` = s, continuous between the two bodies, every ratio ^s; `V2_VOICE_T` / `_F` apart; voices.json:
s from Roers, Muerbe & Sundberg 2009's fold lengths, bass -0.26 .. soprano 1). Colour knobs exposed: `V2_EPI_A`
(epilarynx area, ring), `V2_LARYNX` (cm, darker / brighter), `SPEAKER_VIB_RATE` / `_SD`. Fixed: the teeth sat at the
man's lip thickness in the woman's body. `voices_demo.py` (n3 at each type's middle note): bass / baritone / tenor 1.00,
alto 0.62 (D4), mezzo 0.50 (E4), soprano 0.50 (G4); alto and soprano moved to 52 / 57: 1.00 — the loss is the pitch.
**The meter is fair** (`d34_ref_asr.py`, GTSinger Control_Group phrases, Whisper): real altos 0.77-0.90 from C4 to B4
(EN-Alto-2 C5+ 0.47), the tenor 0.83 at G#3 falling to 0.54-0.64 above E4. Our women at E4-G4 lose "Hold me close"
("Oh / How / Only", "cuss / gosh / Nicholas"): h, k, l and the ow. Not the vowel opening (OPEN_K 0 / 1.0: same or
worse).

## Part 3 — women's suites, the soprano's pitch, colours (04:00-05:10)

**Suite in the women's ranges** (`asr_suite.py` now takes `SUITE_SHIFT` semitones; tags ALTO = V2_VOICE 0.6 +10 st,
SOP = V2_VOICE 1 +15 st; clipped word accuracy): men (T8) 0.705, alto 0.628, soprano 0.350. Pitch accuracy
(`d34_pitchacc.py`, vowel middles within 50 cents / more than 3 st off): men 0.93 / 0.00, alto 0.81 / 0.04, **soprano
0.47 / 0.23**. The soprano's loss is mostly pitch: "She sells sweet wine to you" on F4 (349 Hz) jumps to 640-720 Hz on
she / sweet / wine / you. Held: her "me" / "you" (F1 ~330-400) lock under F1 (command 350 -> 279 / 299 Hz); the ear
raises the command past the lock and the folds jump into an upper mode the ear cannot bring back (EAR_N 4: same).
Real women sing /i/ /u/ above F1 at F4-A4 every day: our fold-tract coupling is too strong there.
- `V2_QB=0` (Titze-Story mass law, part 1): no jumps (>3 st 0.00, within 50c 0.80) but she stops voicing (voiced 0.25:
  amplitude ~1/f^2, threshold). + breath 9 cmH2O (SPEAKER_BREATH_P 9, real sopranos 10-20+): within 50c 0.72, voiced
  0.67, >3 st 0.05 — in tune, but the ASR does not rise (0.17-0.38 on the 4 lines). QB 0.5: in between. Not adopted:
  the direction (constant cover mass, more pressure, a thinner vibrating layer — the head register) needs the fold's
  length / depth rules, not a number.
- **Jaw opening for resonance tuning** (`SPEAKER_OPEN_MODE=jaw`, new, off): the tongue rides down with the jaw (body,
  blade, tip y - d, lips + d/2, d <= 1.2 cm) — F1 rises, F2 holds (her ii 296/2455 -> 549/1927, ow 598/1260 ->
  705/1335, aa 662 -> 786), where the old line toward ae / aa moved F2 by 500-900 Hz ("me" -> "make"). n3 alto 0.62 ->
  1.00; suites ALTO 0.628 / ALTOJ 0.616, SOP 0.350 / SOPJ 0.377 (noise level). OPEN_K 1.22 / 1.3 with the jaw: worse
  (ii at its jaw limit sounds like "may"). Kept off; physically preferable, waiting for the pitch fix.

**Colours** (`colours_demo.py`, all physical knobs; every render word-perfect on "Happy birthday"; measured on the
baritone: breathy (V2_AADD 0.08) HNR 20.3 -> 15.6 and 2-4 kHz -6 dB; pressed (breath 8 cmH2O) 2-4 kHz +3 dB; dark /
bright larynx 1.6 / 0 cm; ring (epilarynx 0.2 cm^2); vibrato (line_probe now applies SPEAKER_VIB: it never did);
big / small tract (V2_VOICE_T -/+ 0.25 at the same folds). Listening: `renders/listen_d34/colours_*.mp3`.

## Part 4 — the lock's mechanism, bursts, w, effort (05:00-05:45)

- **The lock is the supraglottal acoustic pressure on the folds** (`V2_DIAG`, diagnostic only: the fold forces see a
  20 Hz low-passed Ps and / or Pt). Her held "me" at 10 cmH2O, command 250-550: as built 224 / 253 / 279 / 331 / 384 /
  519 Hz (locked under F1 ~330 for 300-350); Pt low-passed (DIAG 2): 241 / 287 / 334 / 374 / 430 / 522 — smooth
  through F1. Titze 2002 intraglottal pressures (V2_GPRESS=titze): same lock. A rest gap (V2_AADD 0.03-0.1) makes it
  worse (lower glottal impedance = stronger coupling, as Titze 2008 predicts).
- The fold geometry following the pitch (`V2_QL` 0.27 length, `V2_QT` 0.22 thinning, from ts_rules; with QB 0 / 0.5 /
  1): the lock stays (350 -> 275-278 in all). Off.
- **Bursts**: a jet leaving at the upper incisors' line had no obstacle (window 0 < rel < 2 cm): `V2_DIPLO` 0.4 gives
  it the dipole (t burst -26 -> -20 dB; men +3). With VTL's onset limit only on closing (V2_GATE 2): suite 0.697 (no
  gain). Off.
- **w with a back constriction** (d32_shape `BACKMIN`, no front pinch): F 355 / 802 / 2256 (F3 up from 1954), but its
  constriction lands in the low pharynx and the suite's w-lines collapse (0.32: "Sleep slum slim", "Leelalorola") —
  the high-F3 w is heard as l again. The "kw" colouring is the lesser fault. `w_b10f` kept in g_shape_d32.json, unused.
- **Effort** (SPEAKER_BREATH_P 7.5 instead of the speech 5.7): suite 0.633 ("twinkle twinkle" heard, "coat" lost). A
  colour, not a default.

## Part 5 — the soprano's resonance tuning made the default (05:20-06:00)

The lock band (~0.8-0.95 x F1) is the folds' (Part 4); a singer keeps R1 above it. With the jaw opening
(`SPEAKER_OPEN_MODE=jaw`) and a larger reach (`SPEAKER_OPEN_JAW_MAX` 2.0 cm: her ii 646 / 1852 Hz, an /e/-like /i/
as sopranos sing at C5) and `SPEAKER_OPEN_K` 1.35 (R1 >= 1.35 x the note):

| suite (clipped ASR / pitch within 50 c / > 3 st) | before | jaw 2.0, K 1.2 | jaw 2.0, K 1.35 | jaw 2.5, K 1.5 |
|---|---|---|---|---|
| soprano (+15 st) | 0.350 / 0.47 / 0.23 | 0.375 / 0.52 / 0.19 | **0.452 / 0.73 / 0.05** | 0.399 / 0.79 / 0.02 |
| alto (+10 st) | 0.628 / 0.81 / 0.04 | | 0.621 / 0.82 / 0.03 | |
| men | 0.705 / 0.93 / 0.00 | | 0.705 / 0.93 / 0.00 (identical) | |

Defaults now (body.json). Held "ma": the woman reaches G5 (784 Hz, +3 cents; was E5), the man F5 (D5 +145 cents).
Still: soprano n3 at G4 0.38 ("I'll make a send": the opened "me"); her ASR is far under real altos' 0.8-0.9.
Listening: `renders/listen_d34/soprano_*_old_then_jaw.mp3`.

## Part 6 — fricatives, a singing command (05:50-06:20)

- **f / v** (bench: v 7.24, f 5.87 — the worst phones after h): our f centroid ~2100 Hz (men 3150-4060), v vowel-loud and
  dark ("love" v -12.8 dB re the word's loudest frame, 1250 Hz; men -19, 2840). The plan narrows the whole 1.5 cm lip
  tube to ~0.1 cm^2. `SPEAKER_LABIODENT` (new, off; outer lip opening, cm^2): only LD_LEN 0.4 cm at the incisor edge
  stays narrow, the lips in front open (the lower lip under the teeth, the upper raised). With 1.0 cm^2 the f loses
  its lip-edge source (-41 dB); with the teeth-line dipole (`V2_DIPLO` 0.4) its centroid is right (4325 / 4326 / 4900 Hz)
  at -18..-22 dB (men -24..-28), but v gets louder (-6..-13). `SPEAKER_VFRIC_ADD` (new, off: voiced fricatives' glottis
  slightly apart, Stevens 1998): 0.9 / 0.8 stop the voicing ("voice" v -42..-48 dB) — our folds stop rather than go
  breathy (d10). Both off; a v needs a fold that stays voiced when slightly abducted.
- **`sing.py`** (new): words + a melody (note names or MIDI, /seconds) + `--voice` (voices.json or `--s`) + `--colour`
  (breathy, pressed, dark, bright, ring, vibrato, big, small) -> wav. "Twinkle twinkle little star" (C4-A4): baritone (an
  octave down) 0.9, alto 0.5, mezzo 0.8, soprano 0.3 ("twinkle" -> "Quinto" / "Queen to": the w's "kw" again).
  Listening: `renders/listen_d34/sing_twinkle_baritone_alto_mezzo_soprano.mp3`.
- Word bench with today's defaults (`bench_D34`): 2.95 (W11A 2.79): hh 7.68 -> 6.03 better; r 2.63 -> 4.52 and uw
  worse: "stream" / "dream" r now sits in the stop's breath (STOPSON + the louder aspiration; men's spoken r -0.1 dB),
  "moon" uw from US's MRI uu.

**Suites per voice type** (today's defaults, each type's range via SUITE_SHIFT; clipped ASR / pitch within 50 c):
bass (-4 st) 0.627 / 0.93, baritone (0) 0.705 / 0.93, tenor (+5) 0.673 / 0.91, alto (+10) 0.621 / 0.82, mezzo (+12)
0.543 / 0.80, soprano (+15) 0.452 / 0.73. Listening: `renders/listen_d34/sing_happy_birthday_*.mp3` (sing.py: baritone,
tenor + ring, alto + airy, soprano; all with vibrato): ASR 1.0 / 1.0 / 1.0 / 0.5 ("to you" -> "Toya": her opened u).
- `SPEAKER_OPEN_ABOVE` (new, off): no opening once the note is already >= ratio x the vowel's closed F1 (sing over
  the resonance, as tenors on /i/ /u/). Soprano suite: 1.25 -> 0.398 (pitch 0.69 / >3 st 0.09), 1.4 -> 0.431 (0.70 /
  0.08), vs 0.452 (0.73 / 0.05) without: the folds jump when the note sits above a closed vowel's F1. Off.

**Final range check** (`range_<body>.json` now = today's defaults): held "ma" male A1 -3, C3 -1, G3 +1, E4 0, C5 -14,
E5 +61 cents; female D3 -1, C4 +1, G4 +58, C5 +6, E5 +36, G5 +3 cents. Line n3: male E4 0.5 -> 1.0 (the jaw), C5 0.5;
female G4 0.0, C5-G5 0-0.25 (still the open problem). Listening: `renders/listen_d34/range_final_*.mp3`.

## Part 7 — a larger meter, and the silent first vowel (06:20-07:25)

- `asr_suite.py` set 2 (`SUITE_SET=2`; 3 = both): 8 public-domain song lines (Mary had a little lamb, London bridge, Old
  MacDonald, Clementine, Swing low, Home on the range, Jingle bells, Silent night). Men 0.477 (pitch 0.92), soprano 0.129.
  Harder than set 1 (0.705): "white" -> "right" (the w's low F3 again), "fleece" -> "the squad", "Old MacDonald had a
  farm" -> nonsense.
- **Bug: a phrase that starts on a vowel lost that vowel.** The timeline gave a consonant onset a lead-in to the voice's
  start (t_voice, the breath rise ~0.25 s) but started a vowel at t = 0: "I" of "I love you" was silent (voicing from
  0.28 s, the l). `SPEAKER_VLEAD=1` (now default): the vowel starts with the voice. 22 lines 0.622 -> 0.679 ("I love
  you more than..." 0.25 -> 0.75, "Oh my darling Clementine" 0.25 -> 1.00); soprano 0.452 -> 0.458.
- A posterior gap weakens the lock (her held "me": 400 -> 351 / 367 Hz with 0.02 / 0.04 cm^2, 331 without; 450 -> 431 /
  434, 384 without: the gap's DC flow damps F1). Women's suites with V2_AADD = V2_PGAP = 0.03: pitch within 50 c soprano
  0.73 -> 0.76, alto 0.82 -> 0.86; ASR 0.452 -> 0.453 and 0.621 -> 0.587. Not a default (the "airy" colour has it).
- The w fit with small lips + a back constriction + no front pinch: F3 2283 only through a low-pharynx constriction
  again (our tongue cannot raise F3 with a velar / uvular w). Not used.
- 22-line checks of the f / burst switches: `V2_DIPLO` 0.4 alone 0.679 (= now); `SPEAKER_LABIODENT` 1 + DIPLO 0.679 ->
  0.656 ("the cold night" -> "the tall knife", the pangram's "jumps over" lost; "Mary ... white as snow" better). Off.
- **s + voiceless stop = one glottal opening** (`SPEAKER_SCLUST=1`, now default; Yoshioka, Loefqvist & Hirose 1981):
  the stop after s / sh is unaspirated (the glottis peaks in the fricative, closes during the stop). Ours aspirated it:
  "star" VOT 51 -> 1 ms, "stream" 61 -> 36 ms; "down the steam" -> "down the screen" (the r is heard). Gate re-recorded
  (the row line's plan).
- **Flapping** (`SPEAKER_FLAP=1`, now default; Zue & Laferriere 1979): t / d alone between a vowel (or r) and an
  unstressed vowel inside a word is a voiced ~25 ms flap ("little", "lady"). `lyrics.parse` now keeps the CMU stress
  per syllable (`lyrics.STRESS`, `WORD_START`). 22 lines 0.679 -> **0.706** (only gains: "little star" heard, "Mary had a
  little lamb" 0.18 -> 0.46, "my fair lady").
- Rejected: `SPEAKER_SCHWA=1` (d18's reduced AH0) with today's defaults: 22 lines 0.706 -> 0.611 (sung unstressed
  vowels are not reduced). Soprano suite with all final defaults 0.436 (pitch 0.73 / 0.05; noise level vs 0.458).

**End of d34 — defaults added today:** SPEAKER_EAR_HI_K 1.5, V2_GJRE 1200, V2_GJT 8, SPEAKER_OPEN_MODE jaw,
SPEAKER_OPEN_JAW_MAX 2.0, SPEAKER_OPEN_K 1.35, SPEAKER_VLEAD 1, SPEAKER_SCLUST 1, SPEAKER_FLAP 1. Men's suite set 1
0.670 -> 0.705 (22 lines 0.622 -> 0.706 after VLEAD / FLAP); ranges male A1-F5, female D3-G5; soprano pitch within 50 c
0.47 -> 0.73.
