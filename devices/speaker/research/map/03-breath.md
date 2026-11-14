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
- 2026-11-11 s2b (`runs/s2b`): the published breath rule (5.7 × 2^(octaves above the reference note), s 1.0,
  Sundberg, Titze & Scherer 1993) as first coded fell to 2.9-3.9 cmH2O on the lowest notes, under our folds' onset
  threshold (3.88): they drifted flat. The breath rises only above the reference note (floor 5.7, hand-picked).
- 2026-11-11 s6 (`runs/s6`): **at a constant 5.7 cmH2O our vowels darken with the note; the men's do not.** Gap at
  3-5 kHz −2.0 dB under 175 Hz → −18.5 at ≥ 270 Hz (−11 dB / octave; 8-12 kHz −19): the folds' threshold rises with the
  note, so the pressure above it and the flow swing shrink (held aa 383 → 224 cm³/s, 130 → 290 Hz). The breath removes
  the tilt (−0.1 dB / octave at 3-5 kHz) and moves nothing under the reference note: in this body range and brightness
  are one control. The rule falling below the reference too (floor 4.5) puts notes under 175 Hz 3-15 dB under the men
  at 2-12 kHz: the floor is checked on the men.
- 2026-11-12 s7 / r7 (`runs/s7`, `runs/r7`): a body's reference note is the note its own folds sing at the reference
  tension (Q 1.13): 195 Hz for the man, **203 Hz for the woman as built** (not the length ratio's 312: her folds do not
  sing 1.6 × higher, node 04). Her breath then reaches 9-15 cmH2O on her notes (Titze's threshold would give a woman
  5.7-9.6): declared debt until step 8 scales her folds. Failing 19.3 → 12.2 % with the command's bound (node 04).
- 2026-11-12 **3b closed** (plan revision 8): `body.json` declares the breath (`SPEAKER_BREATH_P` 5.7, with the map,
  two ear passes and k 1.15); the 3b listening page holds a pair set constant 5.7 vs the breath and her 312 vs 203.
- 2026-11-14 a1 (`runs/a1`): **every phrase of the bench starts ~100 ms early.** In the 100-20 ms before the first label our
  sound is at −5 … −12 dB re the vowels (the singers −33 … −46): 0.40 s of breath before the first phone, the voice from
  ~0.3 s. A phrase-initial h is +22 dB over the singers' (theirs rises through its label, −36 → −16 dB). Placing the rise
  so that the pressure meets the folds' onset threshold at the first label (`SPEAKER_ONSET=1`, the rule typed text uses)
  silences the lead but starts the voice late (first phone +2.2 dB): the body's delay from pressure to voice is missing
  from the rule. Off; next: the ear's first pass places the rise.
- 2026-11-14 a2 (`runs/a2`): **the rise placed by the ear's first pass** (`SPEAKER_ONSET=2`, off; missed 2 of 7 parts).
  Vowel- and nasal-initial phrases start where the singers' do (before the label −60 / −41 dB, first 40 ms −3 against −8,
  first phone −0.11 dB paired), but the delay from pressure to voice changes with the pressure the rise is moved to: the
  voice moves +14 ms (vowels) … −16 ms (nasals) off the rise's move, glides still start 26 ms early (−23 dB before the
  label), the voice after a phrase-initial h 46 ms late while the h stays 18 dB loud (its own flow, not the rise's place);
  phrase-initial p / k lose pressure at the burst (+1.2 … +2.2 dB). To Fable.

## Couplings
- 2026-11-14 a3 (`runs/a3`; step 4 closed, `body.json` `SPEAKER_ONSET=3`): **the ear moves the rise in both passes, where the
  voice follows it.** Vowel-, nasal- and voiced-fricative-initial phrases: onset +4 / −6 / −6 ms re the label (men; her
  +4 / −11 / −16), before the label −60 / −52 dB (singers −40 / −33). **Glides / liquids, the sound after an h and b d g do
  not follow the rise**: their onset stays put while the rise moves 25-35 ms, or jumps past the closure (her b d g +44 /
  +174 ms after a 16 ms move; two glides +124 / +283): set by the gesture and the folds (they start under a narrowed tract
  only with the pressure already up), not by the breath's place — step 8. p t k shut from the file's start: every first
  phone worse; dropped. Those phrases keep the rise from the file's start (their lead −7 … −14 dB stays).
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
