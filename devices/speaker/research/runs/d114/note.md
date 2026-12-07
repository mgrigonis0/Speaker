# d114: the whole-envelope fit (2026-12-08, overnight; plan `research/plans/envelope_fit_plan_2026-12-08.md`)

**Question.** User go 01:45 (style "blend"). Can each vowel's whole spectral envelope (0.3-4.5 kHz) be fitted to the
real singers, so the man's ring and her 2-3 kHz excess are fixed by posture (or shared anatomy) rather than one band at
a time?

**Prediction.** A fast model (the engine's own tube transfer + its own glottal flow + radiation) matches the engine
within 2 dB per band; the remaining real-vs-ours gap is vowel by vowel (posture), not one tilt (source).

**Tunnel check.** 1. Man and woman. 2. Partial levels re the strongest, 7 bands 0.3-4.5 kHz, over time at vowel
landmarks (d105 events). 3. Real singers' medians (fit set; held-out singers judge). 4. Held vowels; later the Row song.
5. "the man sounds muffled", "the first thing that gives it away is the timbre".

## Stage A: targets (done, commit 80633de)

- `d114_targets.py`: per voice / vowel / pitch band / style, medians across singers of per-singer medians.
- Fit / held split: every third singer by name is held out (man albumM, male11, male4, male7; woman female2, female5,
  female8). The held-out singers agree with the fit set (fig_targets.png).
- Fit-able cells (4+ singers): man IY 8, AH 9, OW 10, AW 6, AY 7; woman IY 7, OW 7. All others flagged thin.

## Stage B: the fast model and its calibration (done)

**Mechanism.** `d114_fast.py`: posture frames (the engine's own area function over the held stretch) →
`v2.impulse` (the engine's own tube) → transfer, power-averaged over frames → + the engine's glottal-flow partials at
that pitch → + radiation (+6 dB / octave) → partials re the strongest. Checked against the engine on held see / said /
saw / so / sue at three pitches per voice (man MIDI 48 / 55 / 60, woman 55 / 60 / 64).

**Evidence.**
- **First try (glottis shut in the tube):** the woman within about 2 dB below 2.8 kHz, but the man 7-20 dB too low in
  the engine at 1-2.8 kHz (all vowels).
- **Cause: the engine's folds never shut.** In a held vowel the least glottal area is 0.015 cm² (man) and 0.025 cm²
  (woman); 0 % of samples are below 0.005. A tube with the glottis held at 0.02 cm² loses, for the man's ee,
  −2 / −6 / −9 / −9 / −6 / −4 / +1 dB by band: the same shape as the engine's gap (−3 / −7 / −10 / −9 / −5 / −2 / +3).
  The leak couples the trachea and drains exactly the man's 1-2.8 kHz, where his ring is missing.
  - `V2_GEO_CHINK=0` changed this by under 1 dB: the leak is not the chink alone.
- **Calibration (`d114_calib.py`, calib.txt):** the leak held at a share of the least area, one number per voice:
  - man share 0.5: rms 2.35 dB; after the per-band correction the spread (q1-q3) is 0.8-1.8 dB per band;
  - woman share 0.25: rms 1.45 dB; spread 0.2-1.5 dB.
  - Done: within 2 dB at 0.3-4.5 kHz on held vowels (after the correction).
- **Source check (`d114_srccheck.py`, srccheck.txt), real − ours:**
  - man: no shared tilt (ee and oh differ by up to 13 dB per band); the big gap is oh at 2.2-2.8 kHz, +12.5 dB (his
    ring), and ee 0.6-1.6 kHz −7 (ours too full there).
  - woman: a shared +8 to +11 dB at 2.8-4.5 kHz in both vowels (the real women are brighter up top): reported as
    source / high-band, not fitted into postures. Her oh 2.2-2.8 kHz −10 (ours too strong: her known excess).

**Reading.**
- The fast model is good enough to fit with.
- New lead, outside the posture fit: **the man's never-closing glottis may be part of his missing ring.** It is a
  candidate for its own trace (how much the 1-2.8 kHz recovers if his folds close for part of the cycle), not changed
  tonight (the plan fits postures; nothing becomes a default).

**Heard.** Nothing yet (overnight).

**Trace.** Per stage, in this note; the data in `/home/claude/data/d114/` (calib_male.pkl, calib_female.pkl, calib.pkl).
