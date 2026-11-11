# 06 Tract acoustics — 1D network, losses, radiation, above 5 kHz

Synced through: R37 (2026-11-09) — "Our model" and discoveries checked against `phys_tract.py` / `phys_glottis.py` defaults.

## Human
- Plane waves (1D) hold to ~4-5 kHz; above, transverse (3D) modes add resonances / anti-resonances (Freixes 2019; Arnela
  2016; Blandin 2015, 2021). Listeners preferred 3D highs for /o/ /u/ (Blandin, 1D vs 3D study).
- Losses: walls dominate at low frequency; viscous / thermal grow with sqrt(f); radiation grows with frequency and mouth
  size (Fant 1972; Hanna 2016: F1-F3 bandwidths 50-90 Hz men closed glottis).
- Closed-tract resonance 150-200 Hz men (Fant 1972; Fujimura & Lindqvist 1971: bilabial 189-204 Hz, bw 62-73).
- Real stop releases: energy 10-20 kHz is 13-19 dB below 2-10 kHz (our M15 on NUS men).

## Data we hold
| What | Numbers | Where | Status |
|---|---|---|---|
| Story 1996 / 2008 MRI area functions (male), Story 1998 (female) | vowel shapes | `vt_model.py`, `story_q*.json` | verified |
| Dresden Vocal Tract Dataset (3D-printed tracts, measured transfer functions) | G-a.2 L3: FAIL 7/16 men, 9/16 women (resonances high, 1D flat-cut limit) | `/home/claude/data/dvtd`, `g_dvtd_l3.py`, `renders/g_dvtd_l3.json` | verified (measured) |
| Blandin et al. 2021 | 1D TLM differs from 3D above 4-5 kHz; multimodal ~40 min / 1000 freqs; FEM ~30 h / 50 ms; TLM real time | `../notes/routine2-2026-11-04b.md` | summary (fetch) |
| VocalTractLab3D (DFG project) | 3D transfer functions on a laptop, frequency domain | same | summary |
| M15 release HF (singers, VTL, ours) | singers −13.5..−18.6 dB, VTL −10..−34, ours 0..+20 | `prototype/m15_release_hf.py`, `renders/m15_release_hf.json` | verified (measured) |

## Our model
- `phys_tract.py`: branched transmission line at 176.4 kHz, ~47 tract cells; walls (07), sqrt(f) friction / thermal bands
  to 8 kHz (`HF_FC`, `HF_MULT`; continuation above 8 kHz `SPEAKER_HFX`, off), steady-flow friction, Borda-Carnot at
  narrowings (`KIN_LOSS`), subglottal tree, nose + sinuses, piriform; lip and nostril radiation (piston); 1D only.
- **Exit jet loss at the lips and nostrils** (`SPEAKER_LIPEXIT=1`, R12, default): the flow leaving into free air pays its
  dynamic pressure (Borda-Carnot with A_down → ∞, same fade KIN_A0 0.1 → KIN_A 0.3 cm² as inside; implicit). Before it the lip
  end was an open pipe at DC (Flanagan's parallel R-L radiation has no DC resistance).
- Built, **off**: slit (Poiseuille) resistance in every tract section (`SPEAKER_SLIT`, R17: much worse — applied to nose and
  trachea too, where S / 2 is no slit width); true areas per sample (`SPEAKER_TRUE`, see 09); implicit Borda-Carnot everywhere
  (`SPEAKER_IMPBC`, no effect); sqrt(f) losses above 8 kHz (`SPEAKER_HFX`, no effect).
- Status: built; valid < ~5 kHz; no 3D layer (S5).

## Discoveries
- 2026-11-01 S1: F2 bandwidths a bit narrow (46 vs 50-90 Hz); closed-lips resonance 213 Hz (150-200); F1 falls when the
  glottis opens (should rise).
- 2026-11-02 Stage A: losses calibrated on in-vivo data (walls, wet-surface friction, sqrt(f) from below F1).
- 2026-11-03 G-a.2 L3 (Dresden): area → sound fails 7 / 16 (1D flat-cut limit).
- 2026-11-04 M15: after a release the tube in front rings at 14-18 kHz (swing at the lips larger than the flow through the
  opening); releases carry 20-35 dB excess at 10-20 kHz, seal or not.
- 2026-11-04 Test 1: continuing the sqrt(f) law above 8 kHz changes it < 2 dB → not a friction problem.
- 2026-11-04 ear check: removing > 12 kHz removes "a bit, the very high end"; > 8 kHz "softens but doesn't remove" →
  the HF excess sharpens the clicks; the click itself is below 8 kHz.
- 2026-11-04: VocalTractLab (1D, ~40 sections, 44.1 kHz) has releases inside the singers' range: a 1D model can be clean.
- 2026-11-04 code-literal audit: the wetted perimeter of narrow sections uses a hand-picked slit (width 2.5 cm, crossover
  1.5 cm²): every constriction's friction / thermal loss rests on it (source not recorded).
- 2026-11-04 Monson 2014 read (`../notes/sources-read-2026-11-04.md` §4): speech 16 kHz octave ~−28 dB re low band (−16 dB at 6.3 kHz); tenors peak near
  10 kHz; HFE limens 1-6 dB → our 20-35 dB release excess at 10-20 kHz (M15) is far above audibility.
- 2026-11-04 K0.1: VocalTractLab runs at 44.1 kHz and low-passes its output at 12 kHz (8th-order Chebyshev): its clean
  10-20 kHz is a filter, not physics → no 1D recipe to copy; above 10 kHz only 3D data can guide (K0.7).
- 2026-11-05 R5 (bench `m20_tube_release.py`, a tube with no folds / velum / jet): the true-area seal releases exactly at
  Massey's physics — release −1.7 dB re vowel, peak / quasi-steady 0.0 dB, silent hold (2-8 kHz −122 dB re vowel), pressure
  behind = lung (5.72); **10-20 kHz re 2-10 kHz −6.8 dB** (singers −13.5..−18.6; the bench has no frication to fill 2-10 kHz).
  The same seal in the singer failed (R6, R15, see 09): the tube is not the fault.
- 2026-11-05 R12: the lip exit loss raised the pressure behind /b/ 0.14 → 0.61 cmH₂O only (predicted ≥ 2.5): it is not what drains /b/.
- 2026-11-07 R18 / R20 (plan bench): the same movements through **VocalTractLab's physics** (time-domain tube, 5 ms frames) are
  "cleaner and a bit more understandable" than ours → the physics' share is cleanliness (closures, clicks), the plan's share is
  words; through VTL's physics the releases of our plan are as steep as the singers' or steeper (t 29.8 vs p90 14.8 dB / 5 ms),
  and R27 showed that steepness is set by VTL's physics, not by the plan.

- 2026-11-08 R32: the click on every consonant of the moon is made in our tube's acoustics: it survives switching off jet noise,
  velum membrane, glottal abduction, lip exit loss, and losses above 8 kHz on; it comes as single voice pulses (trains one period
  apart) that reach the lips with 12-30 dB more > 6 kHz energy while a constriction forms or opens, with no sharper glottal pulse.
  Which term is not found; the side-by-side tube test against VTL's tube (PLAN §5b) needs VTL rebuilt.
- 2026-11-08 R33 / Routine 2: Birkholz, Jackèl & Kröger 2007 show that a kinetic loss lumped at the constriction makes artifacts
  when the constriction moves; ours is lumped behind constrictions < 0.3 cm² (fade 0.1-0.3). Off (`SPEAKER_KINLOSS=0`) it removes
  ~20 % of the moon's clicks (2.96 → 2.43 /s, `click_probe2.py`): a part, not the main source. Published replacement: Birkholz &
  Häsner 2024 (open PDF, read): at every section junction ΔP = k (ρ/2)(1/A₂² − 1/A₁²) U², k = 1 contracting, 0.29 expanding;
  viscous l R_ref (A_ref / A)^2.9 (R_ref 347 922 Pa s m⁻⁴); 14.9 % error on printed models. Not built.

- 2026-11-08 R36 (engine v2, `prototype/v2.py`): one per-sample lumped line from the papers (Birkholz 2004 network, slit viscosity,
  kinetic loss wide → narrow only and none at branches, 1e-4 floor, IF72 folds, implicit radiation) gives the uniform tube exactly
  (477 / 1433 / 2390 Hz with the end correction) and the moon 0.81 clicks /s (old engine 2.96): **the old engine's clicks are mostly its
  own construction**. The k click left is the displacement flow (Maeda) of 16 cells shutting together with no path out for their
  air; without it 0.27 /s. Seals now silent: voice bar missing (07).

- 2026-11-09 R37 (v2): √f boundary-layer friction (banded, Stage A factor 1.25) alone gives closed-glottis B1 25-31 / B2 30-32 Hz;
  with the wall heat-conduction shunt (Flanagan) B1 30-37 / B2 37 (Hanna 45 / 60); the moon's voiced 4-12 kHz −20.8 → −26.3 dB re
  loud level (singers −36): the losses give 5 dB, the rest is the source (IF72 closure).
- 2026-11-11 m1 (`runs/m1`): **the narrow resonances are audible.** While voicing ours are B1 50-80 / B2 60-80 Hz (×1.6-1.9 the
  closed glottis), at the floor of Hanna 2016's 50-90 *without* phonation. On 380 sung vowels the 0.5-1 / 1-2 kHz bands
  stand +4.1 / +3.0 dB over the men (re 100-500 Hz; men's medians within 0.5), H1−A1 −3.8 (open vowels −5.1, close
  −1.4), H1−H2 right (−0.6). Not the room (≤ 0.3 dB). To stop point S3 (plan revision 3).
- 2026-11-11 s3 / m2 (`runs/s3`, `runs/m2`): **Hanna 2016 re-read: lips sealed on the impedance head, no radiation
  in their widths.** With ours lossless (`v2.impulse(rad=False)`), `V2_BL` 2.25 (×1.8) gives the neutral shape 46 / 58 /
  29 / 72 Hz (Hanna 45 ± 5 / 60 ± 15 / 65 ± 20 / 75 ± 25) and ii B1 72 (F & L ~70); voiced widths 70-90 / 90-110
  (Hanna phonating 85 ± 30 / 90 ± 25). B3 is short at every value (one factor on √f cannot give Hanna's flat widths).
  On the bench it takes 0.5-2 kHz ~1 dB toward the men, 2-12 kHz 2-4 dB away, stop edges 28.8 → 32.9: **not default**;
  the 3b listening page decides. Lip radiation adds ~200 Hz to aa's B3 (36 → 248): to check against open-mouth data.

## Couplings
- Every source (04, 11) goes through it; loads the folds (04); front-cavity ring at releases (09); output (sound).

## Open questions
- Why VocalTractLab's 1D does not ring (grid, rate, radiation, losses near the lips) — not yet compared.
- Which high-frequency (3D) layer gives the most for its render time (precomputed 3D, 2D mesh, multimodal). No real-time
  limit since 2026-11-05 (offline generator): render time is a budget the user sets.

## Full history (from `../notes/engine-architecture.md`, read in full 2026-11-04)
- S1 (11-01) acoustic core: uniform tube 476 / 1435 / 2393 / 3354 Hz (pass); closed lips 194-196 Hz BW 94 (pass; old engine
  974 Hz); closed-glottis F1 BW 27-35 (half-open), 65-102 (close vowels); F2 BW 22-102 (back vowels too narrow); open glottis
  F1 +3 %, BW 30 → 51; **Sg 576 / 1252 / 1914 Hz (wall fitted), female 635 / 1424 / 2191 (validation)**; piriform dips 4.12 /
  5.15 kHz; nasal coupling partial. Wall m 2.0 g/cm², r 1100 (S1) → Stage A 3.0 / 1375.
- S2p: one acoustic model for singing and diagnostics. On MRI vowels: F1 BW median 62, F2 BW 46 (target 50-90); **closed lips
  213 Hz (fail on MRI /a/)**; **open glottis lowers F1 −12 % (should rise ≤ 13 %: fail, unexplained)**.
- S2z / S1b: /a/ 1-2 kHz excess is tract (formants too narrow, Praat BW 91 / 24 vs singers 185 / 296, indicative).
  **Mistake corrected:** pitch-averaged comparison without breath noise read 7-29 dB low at 1.6-4 kHz; fair comparison
  (full singer, `s1b_sung_ltas.py`): singer's-formant region within ±3 dB; F2 +7 dB; 3.1-4.3 kHz deficit.
- **Hanna, Smith & Wolfe 2016** (read, Table II): men closed glottis R1 585 ± 70 / B 45 ± 5, R2 1415 / 60 ± 15, R3 2465 /
  65 ± 20; phonating B 85-90; tract losses ~5× a smooth rigid cylinder.
- Stage A: friction sqrt(f) from below F1 (4 bands on a 500 Hz base); wall ×1.5 mass, ×1.25 resistance, BL_LOSS 1.25 →
  closed lips 175 Hz / BW 78 (pass), B1 51 (pass), B2 46 (edge: friction alone cannot widen B2 without overshooting B3), B3 73.
  3-band layout over-damped 5-8 kHz (/u/ > 6 kHz −46 vs −37). VocalSet /a o u/ > 6 kHz −37 dB; ours −28.5 / −25.2 / −21.0
  (too bright: part of the fizz).
- Stage B engine: radiation implicit (trapezoidal; explicit NaN at lip closure); wall coupling scales below A_WALL 0.2 cm²;
  explicit loss terms capped at closures; Borda-Carnot only downstream of constrictions < KIN_A (at every junction it
  modulated vowel changes).
- S2z-b: vowel-change "underlayer" = moving-wall flow stepping per chunk → ramped (Hermite area path, monotone slopes).

## Dresden L3 detail and a pending decision (from `../notes/g-a-progress-2026-11-03.md`)
- Dresden (Birkholz et al. 2020; s1 man 39 y phonetician, s2 woman 32 y trained choir singer; printed hard-walled tracts, nose and
  glottis closed, measured U_lips / U_glottis). Our 3D → centre line → flat cuts every 2.5 mm → areas (volume within ~5 %).
- Our resonances mostly above the measured (man R1 +1.6, R2 +2.0, R3 +3.6 %; front vowels R2 / R3 up to +10-26 %); not one length
  error (best stretch 0.96-1.19 varies by vowel). **Cause: flat cuts and plane waves misstate path and areas in the bends.**
- **Decision pending since 2026-11-03 (user):** make the 1D input faithful (curved wavefront cuts) or move the 3D layer earlier.
  Never taken; relevant to the S5 question now.

## Human — from `../notes/voice-research.md` (2026-10-31 survey; secondary sources, status: summary)
- Bandwidth references: Klatt & Klatt defaults B1-B4 60 / 90 / 120 / 150 Hz; Praat 80 / 80 / 100; measured Spanish 84 / 117 /
  183; breathy phonation widens B1.
- **High frequencies matter perceptually** (Monson et al. 2014, abstract): real clips had 8-16 kHz at ~−28…−33 dB below the
  loudest band (MTG clips, 2026-10-31) — "air"; Klatt: aperiodicity rises with frequency (noise replaces high harmonics).
- Tracheal pole-zero pairs matter for (breathy) women: poles ~1650 / 2350 Hz, zeros ~900 / 1800 / 2200 / 3100 (Klatt & Klatt).
