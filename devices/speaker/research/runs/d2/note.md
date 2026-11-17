# d2 — step 1: is our jet speed physical? (Opus 5.5, 2026-11-17)

**Question.** In closings / openings and held fricatives, is v2's jet speed (U / A low-passed at 500 Hz, capped at the
lungs' Bernoulli speed) above the Bernoulli speed of the pressure drop actually across the constriction? That was the
hypothesis for the implosion bursts (d1 / the user's "see if you can do better").

**Prediction.** U / A overshoots the drop's speed in closings (ratio > 1); in held s it matches (ratio ≈ 1).

**Method.**
- `prototype/jet_probe.py`, measurement only. v2 keeps a per-sample trace (`v2.TRACE = 1`, an argument of `run`):
  - amin
  - the speed used
  - U / A
  - √(2 |p_before − p_after| / ρ) over the contiguous narrow region (Birkholz's A < A_min + 0.2 cm²)
- On a-C-a renders at the current default, by phase:
  - transitions through 0.02-0.15 cm²
  - held (the middle half)

**Reading.** The speed used, as a fraction of the drop's speed (median / p90):

| phase | phone | median | p90 |
|---|---|---|---|
| **transitions** | p | 0.42 | 0.70 |
| | b | 0.12 | 0.69 |
| | d | 0.38 | 1.13 |
| | t | 0.66 | 1.04 |
| | m | 0.16 | 0.79 |
| | n | 0.32 | 1.59 |
| **held** | s | 0.94 | 0.97 |
| | f | 0.66 | 0.68 |
| | z | 0.34 | 0.87 |
| | v | 0.14 | 0.61 |
| | dh | 0.21 | 1.20 |

- **The hypothesis is rejected.** Our jet speed does not overshoot in closings; it sits below the drop's speed. The
  implosion clicks are not a speed-estimate fault. U / A is the jet's real exit speed (mass conservation); the drop's
  Bernoulli speed is an upper bound that viscous and inertial drops lower. U / A stays.
- **Splitting the voiced fricatives' missing noise** (a-C-a, 4-8 kHz re the vowel; men: z −19.7, v −39.6):

  | setting | z | v |
  |---|---|---|
  | now (C2 + C3) | −54.2 | −60.8 |
  | lower area taper off (`V2_GATE_LO=0`) | −50.2 | −57.8 |
  | taper and onset limit off (`V2_GATE_LIM=0`, new) | −37.6 | −44.6 |

  - The per-pulse onset limit costs voiced frication 13-16 dB; the taper costs 4-6 dB.
  - Even with both off, **z is 18 dB short of the men**.
- **Why: our voiced fricatives carry too little air.**
  - z's jet speed is 707 cm/s against s's 2708 (×0.26). z's flow through 0.074 cm² is about 52 cm³/s, s's about 200.
  - The noise goes as v³, so −35 dB, where the men's z is only 4 dB under their s.
  - The drop across z's constriction is only about 1.9 cmH₂O, and the flow pulses on a small mean: the voicing glottis
    passes little mean flow.
  - Real voiced fricatives are made with a glottis less adducted than a vowel's, which passes more mean flow (Stevens
    1998 ch. 8). Our plan voices them with the vowel's adduction. **This is a body / plan design fault, not a noise
    one.**
- **Without the limit and taper, clicks rise from 31 to 50** (0.87 → 1.40 / s). 39 of them have the voice running on
  both sides, at 0.02-0.15 cm²: pitch-pulse noise in voiced closings, the same mechanism as C2's leftovers.
  - Held z and a voiced closing look alike in our body: noise riding on pulsed flow with a small mean.
  - In a man's held z the pulses ride on a large mean flow, so the noise is continuous and modulated.
  - So the limit is suppressing the symptom of the same fault in two places.

**What this changes.**
- Not the noise law, and not the speed.
- **The next design question is the voiced obstruents' aerodynamics:** the glottal posture (abduction) and the mean
  flow in z, v, dh, zh, and in the voiced stops' closures.
  - First measure them against published values (oral airflow and pressure for voiced fricatives; glottal area).
  - Then build. Then re-test the limit and the taper: with a real mean flow they may no longer be needed.
- Switch `V2_GATE_LIM` (default 1 = as C2) added for the test. No sound change.

- Map: 11 (voiced fricatives starve for mean flow; the onset limit hides it), 02 / 04 (the glottis keeps the vowel's
  adduction through voiced obstruents), a discovery line each.
