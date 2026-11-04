# 06 Tract acoustics — 1D network, losses, radiation, above 5 kHz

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
| Blandin et al. 2021 | 1D TLM differs from 3D above 4-5 kHz; multimodal ~40 min / 1000 freqs; FEM ~30 h / 50 ms; TLM real time | `routine2-2026-11-04b.md` | summary (fetch) |
| VocalTractLab3D (DFG project) | 3D transfer functions on a laptop, frequency domain | same | summary |
| M15 release HF (singers, VTL, ours) | singers −13.5..−18.6 dB, VTL −10..−34, ours 0..+20 | `prototype/m15_release_hf.py`, `renders/m15_release_hf.json` | verified (measured) |

## Our model
- `phys_tract.py`: branched transmission line at 176.4 kHz, ~47 tract cells; walls (07), sqrt(f) friction / thermal bands
  to 8 kHz (`HF_FC`, `HF_MULT`; continuation above 8 kHz `SPEAKER_HFX`, off), steady-flow friction, Borda-Carnot at
  narrowings (`KIN_LOSS`), subglottal tree, nose + sinuses, piriform; lip and nostril radiation (piston); 1D only.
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

## Couplings
- Every source (04, 11) goes through it; loads the folds (04); front-cavity ring at releases (09); output (sound).

## Open questions
- Why VocalTractLab's 1D does not ring (grid, rate, radiation, losses near the lips) — not yet compared.
- Which S5 layer is real-time feasible (precomputed 3D, 2D mesh; multimodal is frequency domain).
