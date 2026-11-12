# 07 Walls (yielding tissue) and the voice bar

Synced through: R39 (2026-11-09) — "Our model" checked against `singer.WALL_RAD` / `WRADM` (R9).

## Human
- Walls yield (mass-dominated, highly dissipative): closed-tract resonance 150-200 Hz, ~70 Hz of F1 bandwidth from walls
  (Fant 1972; Fujimura & Lindqvist 1971; House & Stevens).
- During voiced closures the voice keeps sounding: the voice bar. Sources: wall / neck vibration and **nostril radiation
  through the vibrating velum** (Dang, Wei, Honda & Nakai 2016).
- Voiced stops keep voicing because the cavity expands (walls yield, larynx lowers, cheeks / pharynx expand) — textbook
  (Stevens 1998, Ohala); our data on active expansion not yet read.

## Data we hold
| What | Numbers | Where | Status |
|---|---|---|---|
| Closure depth of real singers (NUS men) | b −26.5 dB re vowel [−36.8..−18.2], d −17.7, g −25.9; voiced share b 0.80, d 0.83 | `renders/m4_consonant_reference.json` | verified |
| Tissue transmission (neck / cheek) | **no measured attenuation found** | `../notes/m5-release-voicebar-2026-11-03.md` §4 | searched, none |
| Birkholz & Zhang 2025 voice-bar model | unattenuated wall radiation; fitted wall K / M / B per speaker; shape RMSE 2.3-3.8 dB | `../notes/sources-read-2026-11-04.md` §6 | read (level untested) |
| Wall parameters | Fant / Hanna values (Stage A calibration) | `phys_tract.py` | verified |

## Our model
- Mass-spring-damper per cell (wall coupling shrinks near closure: `A_WALL`); wall radiation implemented (`wrad`) but OFF
  (`SPEAKER_WALLRAD=0`). The 11-03 form radiated every wall unattenuated: it darkened vowels 4 dB and raised snap 4.4 → 16.8
  (the trachea's pulses). **R9 form** (`SPEAKER_WALLRAD=1`, mask `WRADM`): only the **tract and nose walls** radiate through
  the mouth radiation (Birkholz & Zhang 2025), the trachea does not (it radiates through the chest): no snap, but still off —
  with leaking closures it only adds 5-6 dB where the closure is already too loud (R9).
- No active cavity expansion.
- Status: walls built; voice bar via walls built, off (its purpose needs sealed closures, 09); expansion missing.

## Discoveries
- 2026-11-03 slice 1: wall radiation (unattenuated) tried and turned off; needs tissue data.
- 2026-11-03 M5: our closures −41..−55 dB vs real −18..−27 → the voice bar is missing; velum transmission is the
  derivable candidate (→ 10).
- 2026-11-04 M14: with a seal, voiced stops lose pressure drop → voicing stops sooner than real; expansion is the missing part.
- 2026-11-04 Birkholz & Zhang 2025 read (`../notes/sources-read-2026-11-04.md` §6): walls radiate their volume velocity through the mouth radiation with
  **no tissue attenuation**; voice-bar spectral shape matched (RMSE 2.3-3.8 dB, 0-800 Hz, 6 men); K 65-100 k, M 2.0, B 800-2000
  (ours in the family). Level relative to the vowel was **not** tested (peak-normalised) — our 11-03 trial failed on level.
  The "no data" block is lifted for shape; level is checked against M4 closure depths.
- 2026-11-04 Ohala & Riordan 1979 (abstract): without cavity enlargement voicing stops 5-10 ms after closure; longer for /b/
  and after high vowels (compliance). Expansion to be measured in rtMRI (pharynx width, larynx height; b d g vs p t k) (`../notes/stage-k-data-2026-11-04.md`).
- 2026-11-04 Rothenberg 1968 (read, Westbury substitute): measured wall compliance 0.38-0.68 ml/cmH₂O (lax cheeks up to ~4);
  passive yielding alone voices ~20-30 ms; active pharyngeal expansion 6-8 ml (to 10), τ ~70-90 ms; tongue base ~0.5 cm
  forward, larynx < 0.2 cm down. Ours (static, from k_w and the perimeter): ~1.0 ml/cmH₂O → passive part right, active missing.
- 2026-11-04 K0.1: VocalTractLab's voice bar = pressure above the folds → fixed 4th-order filter → larynx-skin flow added
  to the output (on by default) — the laryngeal-wall path.
- 2026-11-04 M17 (first pass): in read VCV the larynx sits ~0.7 mm lower in voiced than voiceless closures and does not
  move during the hold; tongue root does not advance (≤ 1 mm, at the 2.4 mm resolution) → active expansion not resolved yet.
- 2026-11-05 M18: the M17 entry above is invalid (stop-hold frames lacked the −67 ms audio → video offset). With the
  offset, voiced − voiceless larynx 1.2 mm [0.2-2.6] lower and pharynx widening 0.1 mm [−1.7..1.7] (≤ half a pixel, IQR wider
  than the effect): **2D rtMRI cannot resolve the expansion**; Rothenberg 1968 (published, read) stays the source.
- 2026-11-05 (R9): tract + nose wall radiation (Birkholz & Zhang 2025; trachea excluded: no snap) adds 5-6 dB in
  leaking closures — the voice bar's source once closures seal. Off. Numbers (closure min re vowel, row line): b −11.2 →
  −5.2 (singers −37..−18), d −18.8 → −12.9, g −33.9 → −28.0, dh −20.6 → −15.9 — further from the singers because the
  closures already leak (prediction ≤ 2 dB: missed); words unchanged 0.33 / 0.17 / 0.25, edges over p90 ±1.
- 2026-11-05 R15: with the seal on, voicing stops in every closure (b d g voiced 0.9-1.0 → 0.0; singers 0.5-0.9) — the wall
  voice (R9) was not on in that run; seal + wall voice together do not appear in the run log (R1-R27) — the stop subsystem
  is to be built on the physics bench (PLAN §5b), which does not exist yet.

- 2026-11-09 R37 (engine v2, real seals): wall radiation (Birkholz & Zhang 2025) adds nothing in sealed voiced closures because
  voicing stops within ~20 ms of the seal (glottal AC 300 → 21 cm³/s; the mean flow fills the yielding walls until the oral
  pressure reaches the lungs'). Passive walls alone do not keep voicing: **active expansion (Rothenberg 1968: 6-10 ml, τ 70-90 ms)
  is the missing piece** for the voice bar.

- 2026-11-09 R39 (v2): **active expansion built** (8 ml, τ 80 ms over the pharynx 2.4-8 cm, voiced obstruent holds): voicing
  continues through the d of "and the" (glottal AC 55-75 % of the vowel's, was 9-52 %); the closure dip there −69 → −52 dB because the
  following dh is nearly shut in the plan. Expanding a sealed cavity with no inflow (line start, breath not up) makes an implosive
  click (+37 dB): the gesture is gated on the breath being up.
- 2026-11-13 s9 (`runs/s9`): **the active expansion (R39) switches on as a step in its volume rate at the label's onset**
  and the pressure step radiates through a mouth not yet sealed: +26 dB at dh's onset (no closure at all), +14.5 at z,
  +14.5 at b d g with a fast closure; the men +1 to +6. Smoothed (probe only), the transient goes and the voiced holds
  fall 5-13 dB further: the step's ringing was part of their level. The expansion is keyed to the label, not to the seal,
  and has no onset dynamics (plan revision 9, batch st4-b).

## Couplings
- Absorbs volume in closures (09), radiates the voice bar (sound), sets low-frequency damping (06).

## Open questions
- Measured skin / neck vibration transfer (accelerometer studies) for wall radiation.
- Active cavity expansion in voiced stops: data (intraoral pressure and voicing duration in voiced stops; larynx lowering).

## Tissue values (from `../notes/physics-hiss-burst-2026-11-03.md` §5)
- Inner-wall tissue impedance (Ishizaka via Chen): compliance 1-3 × 10⁻⁵ cm³/dyn per unit area, mass 1-2 g/cm², resistance
  800-2000 dyn·s/cm³ (ours m 3 g/cm², r 1375: same family). Missing: transmission through the outer tissue to the air.

## Closure depth and the laryngeal path (from M4 / M6)
- With noise off (11-03) our closures were much deeper than the men's: t −54 dB (men −30), d −55 (−18), b −41 (−26): real sung stops
  keep voice or leak through the closure; ours fell silent. (M13 later showed our closures leak AIR; the sound through them is
  still missing: these are different things.)
- Dang et al.'s earlier data: the **laryngeal-wall path** dominates the voice bar for word-medial stops (69 %); not modelled, no data.
- With the velum membrane on, b came out ~16 dB too loud while d was right (n = 1 each): velum, token edges, or folds that keep
  sounding as oral pressure rises (real voice bars fade as the pressure grows) — unresolved.
