# 03 Breath — lungs and subglottal tract

Synced through: R27 (2026-11-08) — checked R1-R27: the model is unchanged; the hold flows of R13 / R14 are recorded below.

## Human
- Subglottal pressure is the main control of loudness and is tied to pitch (Sundberg 1992, 1995); pressure raises F0
  ~0.5-6 Hz per cmH₂O (review PMC4842124); SPL +8-9 dB per doubling of excess pressure (Titze & Sundberg 1992).
- Singers compensate the lungs' elastic recoil over a phrase (Sundberg 1992).
- Subglottal resonances (Lulich et al. 2012): Sg1 554 ± 42 Hz men / 660 ± 47 women; Sg2 1327 / 1513; Sg3 2179 / 2426;
  pole-zero pairs strongest with an open glottis. Trachea ~12 cm, ~2.5 cm² (Häsner 2021); effective length 19.5 cm men /
  16.0 women (Hanna 2018).
- Mean glottal flow in phonation ~100-200 mL/s (Zhang 2015, Holmberg 1988).

## Data we hold
| What | Numbers | Where | Status |
|---|---|---|---|
| Effort range used | P0 5.7 cmH₂O default (soft 3.5, normal 7, loud 10) | `singer.py` | user choice + S2 suites |
| Flow targets | 220-345 mL/s ours vs 100-200 typical | engine-architecture S2 | verified (ours measured) |
| Subglottal values above | — | `../notes/anatomy-audit.md` §2, §24 | summary |
| Our subglottal resonances (fitted wall mass `SG_WALL_M`) | male Sg 576 / 1252 / 1914 Hz vs Lulich 554 / 1327 / 2179; female as validation | `phys_tract.py` | verified (fit) |

## Our model
- `phys_glottis.build`: Weibel subglottal tree, lung pressure source at its far end; phrase onset 0.45 s; loudness loop
  scales it. No lung volume, no recoil (declared).
- Status: built (pressure source + tree); recoil / volume missing.

## Discoveries
- 2026-11-02 Stage A: steady-flow friction on the mean flow fixed starved folds (`DC_FC`, `_rdc`).
- 2026-11-04 M14: with closures sealed, intraoral pressure reaches lung pressure (t / d 4.6-7.7 cmH₂O at Pl 5.7); with a
  voiceless (abducted) glottis the release is driven by the full lung pressure.
- 2026-11-04 code-literal audit: every note carries a hand-picked breath arch (0.85 + 0.30 sin², peak at 70 %, ±15 %) and a
  0.85 dip at note joins; per-note pressure clipped 0.6-1.6 × P0. Not from data; affects per-note level comparisons.
- 2026-11-05 R13 (probe M23, mean flows over each stop hold, row line, cm³/s, glottis in): b 128, **t 399**, d 107 / 112,
  n 170, m 134 — the voiceless /t/ takes 3-4 × the voiced flow (abducted glottis) and, with the velum unsupported, 230 of it
  leaves through the velum membrane. R14 (velum held): /t/ glottal inflow 399 → 203 as the pressure builds behind the
  closure. Steady voicing in the body needs ~100-130 cm³/s (cf. Rothenberg: 50-100 mL/s).
- 2026-11-11 P2 (`runs/p2`): **the bench sings at a speech lung pressure, and that is most of "muffled".** 5.7 → 10 cmH2O moves the
  vowel spectrum at 3-5 kHz by +8.1 dB re 100-500 Hz (ours −3.5 → +4.6 vs the men; ~7-8 cmH2O would match) and 8-12 kHz by +15;
  vowel distance +2.2 → +0.8 dB, nasals +2.2 → +4.6. The 0.5-1 kHz excess (+3.3) does not move with pressure.

## Couplings
- Drives 04 (Psub), 09 (pressure behind closures), 11 (jet speed cap = lung Bernoulli speed).
- Driven by 02 (loudness loop) and 01 (phrase plan).

## Open questions
- Sg1-3 measured on our tree: not checked against Lulich since S1.
- Lung volume / recoil over long phrases: not modelled.

## Full history (from `../notes/engine-architecture.md`, read in full 2026-11-04)
- S2a: SPL vs pressure +11.8 dB per doubling of Psub (+7.2 per doubling of excess); S2z (adopted posture): +16.1 / +7.0
  (singers 8-9 per doubling of excess, Sundberg, Titze & Scherer 1993). SPL at 30 cm 55 / 61 / 72 / 83 dB at 3 / 4 / 6 /
  10 cmH₂O.
- S3g: the 1 kHz boundary-layer resistance was applied to the MEAN flow (~9× Poiseuille in the epilarynx): supraglottal mean
  4.2 cmH₂O (real ≈ 0), starving the folds → steady-flow friction split at 5 Hz. Psub ≈ lung pressure now; real lower-airway
  resistance (~1 cmH₂O) not modelled.
- Mean flow (adopted posture) 223-262 mL/s at 3-8 cmH₂O, 345 at 10, 467 at 13 (normal 60-340).
