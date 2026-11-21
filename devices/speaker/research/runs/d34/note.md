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
