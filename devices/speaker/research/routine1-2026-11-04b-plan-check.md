# Routine 1 on the consonant-release plan, before building (2026-11-04 ~14:55)

User: "before starting, check it against routine 1. if its okay, then go". Plan checked:
`research/plan-consonant-releases-2026-11-04.md` (first version). Nothing built yet, so "progress" = what the plan rests on.

**Verdict: OK in direction, with amendments (below, all inside the plan's scope; none needs a user decision). Plan amended,
then started.**

## Skipped (planned before, missing from the plan)
- **Release timing and rate inside the chunk.** The opening of a closure is interpolated linearly between 10 ms chunk
  edges: the release starts on a chunk edge (up to 10 ms off the score) and opens 0 → 0.12 cm² over a whole chunk
  (~12 cm²/s), while the plan's own release rate is ~100 cm²/s (8× faster). It shapes the release directly (C3, C4). Was on
  the old next-step list ("sub-chunk release timing"). → **Added as part 2b:** the true opening follows the release time
  and the published rate per sample.
- Voicing during voiced closures (voice bar): the seal raises the pressure behind b / d, which stops the folds sooner; real
  singers keep a voice bar. No criterion. → **Added C2b.**

## Compromised / declared
- The hiss itself is a **statistical stand-in** (white noise scaled by the body's jet speed; option B, user-approved): a 1D
  tube cannot make turbulence. Declared in the plan; the body would need a 3D flow model.
- 500 Hz is a **published modelling constant** (Birkholz's choice for his synthesiser), not a measurement on people.
  Declared (number kind: published model constant, not fitted by us).
- Third change to the jet speed (5 Hz in slice 1; faster state JETFC rejected; now 500 Hz). Allowed by the two-patch rule
  only because it goes back to published data, and the plan stops after it if the criteria fail. Declared.
- The glottal aspiration after /t/ (VOT) stays the filtered-noise stand-in; it may limit C3 for t. Declared.

## Unverified / possibly hallucinated
- Birkholz 2014 known only through a fetch summary; source-law exponent and the d formula look wrong in it → S1 reads the
  PDF (already in the plan).
- **Release rate 100 / 25 cm²/s (Massey 1994, from Fujimura) is summariser-read** (HANDOFF "Unverified"). Part 2b leans
  on it → **S1 also reads Massey 1994** (or Fujimura) for the rate; if unreadable, it is flagged in the results.
- **The singers' release-shape ranges in C3 rest on 6-17 tokens per stop** (t 17, d 7, b 6, k 1, p 1): only one sung file
  per singer is downloaded. The handoff's "50-60 tokens per stop" (M12) cannot be reproduced from this data. → **S0 fetches
  all NUS sung files** (`tools/fetch_nus_all_wavs.py`) and recomputes; C3 uses the new ranges, and stops with < 15 tokens
  are reported, not judged.

## Mistakes (in the measures the plan uses)
- `m14_contact_check` finds our releases with the M5 window [t0 - 70 ms, t_end + 10 ms], which reaches into the previous
  stop: the d of "gently" was given the t release of "boat" (3.572 s). → **S0 fixes the window** (start after the previous
  stop's release) before any baseline is taken.
- The old probe `Q_mls` (5 Hz mean flow) cannot show a seal (lags ~30 ms); C1 uses the exact contact-boundary flow (as
  planned).
- C2 pressure comes from 10 ms chunk snapshots (alias the voicing): reported as mean and max over the hold, not one sample.

## Control numbers and their source
| Number | Kind |
|---|---|
| 500 Hz jet-speed low-pass | published model constant (Birkholz 2014; to read in S1) |
| f_c = 0.15 v / d | published (Birkholz 2014; Strouhal-type scaling) - part 3 only |
| release rate 100 / 25 cm²/s | published, summariser-read (Massey 1994) → read in S1 |
| jet constants JET_AD 0.19 / JET_AQ 0.10 | calibration (c), fitted on men's s / f with the 5 Hz speed |
| OBS_RAMP 0.4 | hand-picked (flagged since M7) |
| tissue gesture times | measured (rtMRI, M11) |

## Modelling or number-picking?
- **The jet calibration c1 goes stale with part 2:** with a 500 Hz speed the voicing ripple stays in v, and the mean of v³
  exceeds the cube of the mean, so fricative levels rise. → **Added C6b:** s / f levels re-measured against the M7 targets;
  one declared re-fit of the two constants allowed, validated on held-out sh / z / dh; anything more is a stop.

## Body or add-on?
- Seal: body (tissue contact). Jet speed from the flow through the true opening: body. Noise generator: stand-in (declared).

## Interactions (to measure, now in the criteria)
- Voiced fricatives (z, v, dh): a 500 Hz speed lets the voicing modulate the hiss. Real voiced fricatives are modulated,
  but the user heard over-modulated noise as "static" before. → **Added C9b:** modulation depth of the hiss at the voicing
  rate in z / dh, ours vs singers (spectrogram + number).
- Pitch and loudness reflexes with the seal + jet (the seal alone left pitch unchanged): in the gate (C7).

## Patch chains
- Jet speed: third change (above). Clicks chain: the plan replaces rule-making with the published method and stops after
  part 3. OK.

## Judge the whole
- Word judge, spectrograms with singers and VocalTractLab, and the user's listening are in the plan (C8-C10). OK.
