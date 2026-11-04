# 11 Turbulence — frication, aspiration, burst noise

## Human
- A jet through a constriction (v = Q / A) makes noise, much louder when it hits an obstacle (teeth) (Shadle); level grows
  with velocity: p_s = G |v|³ √A (Stevens 1998 p. 103, as used by Birkholz 2014; **verified via fetch**), v = flow
  low-passed at 500 Hz; lingual colour f_c = 0.15 v / d; labiodental and glottal ~flat (6 kHz).
- Aspiration: noise from the glottal jet, modulated within the cycle (Mehta 2008; Stevens 1990).
- VocalTractLab (code, read): noise only for outgoing flow; gain tapered to 0 below 0.15 cm² and above 0.5 cm²;
  per-place gain / colour (fricatives ~5 kHz, t / d bursts 1.5 kHz, p / b 500 Hz, k / x 800 Hz).

## Data we hold
| What | Numbers | Where | Status |
|---|---|---|---|
| Singers' fricatives / stops (NUS men, M4) | e.g. s: level −13 dB, centroid 6596 Hz; sh −9.5 / 4102; f −19.6 / 4931; t hf −22 | `renders/m4_consonant_reference.json`, `m4_consonant_spectra.npz` | verified |
| Wilde 1995 fricative amplitudes | strident −23 ± 5.6, non-strident −41 ± 4.7 | slice 1 | verified |
| Birkholz 2014 | law above | `plan-consonant-releases` S1 | verified (fetch) |
| VTL source constants | above | `/home/claude/ref/vtl` (GPL, read only) | verified (code read) |
| Jongman 2000 fricative spectra | — | — | not read |

## Our model
- Jet source option B (user-approved): statistical noise scaled by the body's jet speed, ρv²(v/c) at obstacles, ρv²(v/c)²
  free jets (`JET_AD` 0.19 / `JET_AQ` 0.10, calibration on men's s / f; `OBS_RAMP` 0.4 hand-picked); speed from the
  < 5 Hz mean flow (500 Hz state `SPEAKER_JETFC=500`, off); no √A; no place colour. Aspiration: filtered noise on Re.
- Status: stand-in (declared); speed filter differs from the published 500 Hz.

## Discoveries
- 2026-11-03 slice 1: random-noise frication heard as static; noise following the instantaneous flow chopped at the voicing
  rate → 5 Hz mean flow (now known to be an over-correction: published 500 Hz).
- 2026-11-04 M7: option B calibrated (s / f within; sh z dh 2-7 dB; s / sh / z centroids wrong).
- 2026-11-04 M12 / M14: real releases are followed at once by noise; ours arrives ~30 ms late (5 Hz speed starts at 0 after
  a real seal).
- 2026-11-04 Routine 2: VocalTractLab's noise method read; ours diverges in speed filter, √A, place colour, tapers.

## Couplings
- Reads 06 / 09 (flow, opening area, pressure drop), 08 (teeth position, place), 04 (glottal jet for aspiration).
- Masks release transients (09); colours fricatives (sound).

## Open questions
- One published law for every jet including the glottis; recalibrate (declared) after the speed change; held-out check.
- Above 5 kHz the noise spectrum also depends on 3D acoustics (06).
