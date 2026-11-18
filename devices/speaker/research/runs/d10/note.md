# d10 — our folds' pitch sensitivities against the human ones (Opus 5.5, 2026-11-18)

**Question.** d9 found the chirp after consonants in the folds themselves. How does our fold's pitch react to the three
things a consonant changes: the lung / transglottal pressure, the glottal gap (abduction) and a narrowed tract? And how
does each compare with the human larynx?

**Prediction.** Pressure within the human range; the gap and the narrowing far outside it (d9 per-cycle sags).

**Method.** `d10_sens.py`:
- the plan's held aa, constant pitch command 147 Hz, no ear
- F0 per glottal cycle from v2's flow (median 0.5-0.9 s)
- three sweeps:
  - lung pressure: 4 / 6 / 8 / 10 cmH2O
  - adduction: 1 → 0.5
  - a lip constriction: 2 → 0.03 cm² at 6 cmH2O, with the oral pressure estimated from the mean flow (Bernoulli at the
    lips)

Human references:
- dF0 / dPtransglottal: 2-4 Hz per cmH2O in the speech range under forced pressure changes (Hixon-type and Baer
  studies); 2-6 in Titze 1989.
- A narrowed tract changes the transglottal pressure by the oral pressure, so pressure alone predicts 2-4 Hz per
  cmH2O of oral pressure.
- The prephonatory gap has a small main effect on F0 in excised larynges (Zhang 2016-2024; Alipour).

**Reading.**
1. **Pressure: human-like.** 3.9 Hz per cmH2O (140.6 / 149.2 / 156.9 / 164.2 Hz).
2. **Gap: the folds stop rather than detune.**
   - Adduction 0.9: +0.5 st.
   - 0.8 (rest area 0.16 cm²): no collision, irregular (2.4 % cycle jitter).
   - 0.7 and below: no oscillation at 6 cmH2O.
   - The d9 low cycles at voice onset and offset are these starting and stopping transients, not a steady detuning.
3. **Narrowing: about 20× too sensitive, then mode jumps.**

   | lip area | oral P | F0 | pressure-only (human-like) |
   |---|---|---|---|
   | 0.5 cm² | 0.03 cmH2O | −0.3 st | 0 st |
   | 0.2 cm² | 0.19 cmH2O | −1.1 st | −0.05 st |
   | 0.1 cm² | 0.72 cmH2O | −3.7 st | −0.1 to −0.2 st |
   | 0.05 cm² | 2.0 cmH2O | **+8.7 st**, no collision | −0.6 to −1.2 st |
   | 0.03 cm² | 1.6 cmH2O | +6.3 st | about −1 st |

   - The narrowing drags the pitch far more than its pressure explains. That is the acoustic load: the narrowed tract's
     first resonance falls toward F0 and entrains the light folds.
   - Narrower still, the folds jump to a different mode.
   - In a line, every fricative and stop sweeps through these areas in 30-50 ms: the chirp the user hears.

**Pass marks for the fold fix (step 2).** All with a constant pitch command, no ear:
- dF0 / dPs 2-4 Hz per cmH2O (kept)
- a lip of 0.1 cm²: |ΔF0| ≤ 0.5 st; down to 0.03 cm², no mode jump (|ΔF0| ≤ 1.5 st)
- a-s-a / a-t-a / a-z-a per-cycle pitch (d9_cycles): within ±1.5 st from 30 ms after the release; voicing still ends
  and starts where the plan says
- the bench's after-fricative F0 deviation (after_probe) ≤ 1.5 st (men 0.7)
- gate green; vowels' formant and flow checks unchanged

**Next.** Step 2 on the folds. A pitch command, an ear or a breath change cannot fix a 30 ms entrainment, so the
candidates are fold physics:
- (a) the body-cover fold (Story & Titze 1995) driven by Titze & Story 2002's muscle rules, in which a body mass and
  tension carry the pitch
- (b) IF72 with tissue-measured masses / stiffness / damping

Each is measured on these sweeps before anything is rendered for the ear.

- Map: 04 (the folds: pressure sensitivity human-like; tract-load sensitivity ~20× the human; a gap stops them). A
  discovery line.
