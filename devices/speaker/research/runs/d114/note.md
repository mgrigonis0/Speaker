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

## Stage C: shared anatomy (done: no)

**Mechanism.** The stage D fit (`d114_fit.py`, below) first, with today's anatomy; then, on the fitted postures, one
shared number at a time in the fast model (`d114_shared.py`: the glottal leak; `d114_shared2.py`: epilarynx area 0.30 →
0.20 / 0.15 and length 2.4 → 3.0 / 1.8 cm, lower-pharynx widening 0.22 → 0.4 / 0, its length 1.0 → 1.5, wall loss
2.5 → 1.25).

**Evidence.**
- Postures alone (F1 / F2 kept within about 5 %): the man's 2.2-2.8 kHz stays 9-10 dB under the real men in ah, o, ow,
  ay (ee: 3 dB over), and 2.8-3.5 kHz 6-9 dB under in ee, ah, ow, ay. Her vowels come within the real spread except
  the source band left out (3.5-4.5 kHz).
- No shared number lifts the man's 2.2-2.8 kHz in every vowel. Mean change over his five vowels at 2.2-2.8 kHz:
  epilarynx 0.20 −0.3, 0.15 −1.5; length 3.0 −1.5, 1.8 −1.1; lower pharynx ±0.4; wall loss −0.4 dB. A narrower
  epilarynx helps ee only (+4.5) and costs the others.
- The glottal leak: half or double changes under 2 dB; shut makes F1 sharper (the strongest partial moves), so the
  relative picture changes vowel by vowel (o +10 at 2.2-2.8, ah +3, ow −0.5). Not a shared lift by itself.

**Reading.** "Not possible with this tube and these numbers": the man's missing ring (a shared 2.2-3.5 kHz cluster,
about 9 dB) is not reached by posture within the vowel, nor by any one published anatomy number tried. Left for a
separate trace (the sources of a ring in a real man: F3-F5 clustering from the epilarynx-to-pharynx ratio *together*
with the posture, or a source with a real closed phase).

## Stage D: the per-vowel posture fit (done)

**Mechanism.** `d114_fit.py`: Nelder-Mead on the 9 posture numbers per vowel; the cost is the envelope error in units
of the real spread (bands, two pitches where the real cell exists), F1 / F2 anchors (a 5 % move costs 1), the d37
posture prior (x 0.05) and the physical limits. Her 3.5-4.5 kHz band is left out (source, stage B). Pass 1 on the fast
model; `d114_engine.py` renders each vowel in the full engine (today vs fitted, 0.3-0.7 s of a held note); pass 2 adds
the engine's per-vowel miss to the fast model (as d97) and refits from pass 1.

**Evidence** (engine, rms error in real spreads; mean of the pitches):

| Voice | Vowel | Today | Pass 1 | Pass 2 | Kept | F1 / F2 today → kept (tube) |
|---|---|---|---|---|---|---|
| man | ee | 1.47 | 1.45 | 1.45 | today (ring band worse: −24.9 vs real −15.2 at G3) | |
| man | ah | 0.96 | 0.83 | 0.83 | pass 1 (2.2-2.8 kHz −34.2 → −28.2, real −20.6) | 533 / 1233 → 517 / 1222 |
| man | o (row) | 0.83 | 0.74 | 0.65 | pass 2 | 495 / 937 → 511 / 915 |
| man | ow (down) | 1.24 | 1.02 | 0.99 | pass 2 (1.0-1.6 kHz −16.4 → −22.8, real −23.0) | 684 / 1233 → 673 / 1179 |
| man | ay (life) | 0.73 | 0.96 | 0.96 | today (the fit's gain in the fast model was a loss in the engine) | |
| woman | ee | 0.93 | 0.80 | 0.75 | pass 2 | 436 / 2213 → 415 / 2213 |
| woman | o (row) | 0.84 | 0.77 | 0.77 | pass 2 (2.8-3.5 kHz −38.9 → −33.4 at C4, real −30.2) | 565 / 953 → 565 / 974 |

- All F1 / F2 moves are within 5 % (the vowels stay themselves).
- The man's 2.2-2.8 kHz stays 7-12 dB under the real men in every vowel (stage C): the fit moved it at most 6 dB (ah).

**Candidate files (not defaults):** `prototype/sing_d114_m.json` (his ah, o, ow; via SPEAKER_SINGX) and
`prototype/fem_vowels_d114.json` (today's d110oe with her ee and o from pass 2; via SPEAKER_FEMV84).

## Stage E: checks on what was never fitted (done)

- **Pitch spread** (`engine_*_spread.json`; the changed vowels at notes never fitted: him MIDI 43 / 62, her 53 / 69):
  mostly neutral. His ah 1.13 → 1.12 / 0.73 → 0.66, o 0.54 → 0.70 / 0.58 → 0.43, ow 1.98 → 1.98 / 2.12 → 1.73; her ee
  1.03 → 1.19 / 1.29 → 1.35 (slightly worse), o 1.35 → 1.26 / 1.06 → 1.07.
- **The Row bench** (d108 `cand.sh d114`, against today's defaults = `ranked_skoct`): neutral. Man mean score
  0.53 → 0.55 (outside the middle half 67 → 68), woman 0.76 → 0.74 (61 → 62).
  - In the song the vowels moved far less than held: his o envelope within ±2 dB; her ee mixed (1.2 kHz better,
    2.4 kHz worse); **her o at 1.9-2.4 kHz is still +14-17 dB over the real women in "row", although her held o
    now sits on the real median there** (−39 / −40 dB). So that excess comes from the context (the r before it, the
    glide to ow1n), not from the held posture.
- **Clarity** (Whisper, Row; noisy): man median 0.50 → 0.44, woman 0.39 → 0.44. Within the noise seen before; no
  clear drop.
- **Gate:** green on today's defaults. With the candidate, `plan` and `sound` change (expected: the postures change;
  nothing else fails). No engine code changed, so cpp_check was not rerun.

## Stage F: listening files

`listen/start_A_today.wav` / `start_B.wav` ("row, row, row your boat, gently down the stream") and `end_A_today.wav` /
`end_B.wav` ("merrily x4, life is but a dream"); each file has the man, then the woman, same notes. A = today's
defaults, B = `SPEAKER_SINGX=sing_d114_m.json SPEAKER_FEMV84=fem_vowels_d114.json`.

**Reading (whole run).** The whole-envelope fit works as a method (fast model within 2 dB of the engine, fits
confirmed in the engine), but within the vowels' own F1 / F2 it buys little: about 0.1-0.25 spreads per vowel held,
and nothing measurable in the song. The two big faults are not posture: the man's ring (a shared 9 dB at 2.2-3.5 kHz
that no posture or anatomy number tried reaches) and her "row" excess (context). The new lead is the man's glottis,
which never shuts (stage B).

**Heard.** Not yet: the files wait for the user's ear.

**Trace.** Per stage, in this note; the data in `/home/claude/data/d114/` (calib_male.pkl, calib_female.pkl, calib.pkl).
