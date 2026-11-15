# 11 Turbulence — frication, aspiration, burst noise

Synced through: R42 (2026-11-09) — "Our model" corrected against `singer.JET_FC` / `phys_glottis.JET_SQA` defaults (it still said "500 Hz off, no √A").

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
| Jongman 2000 fricative spectra (20 speakers, speech) | amplitudes, durations, moments, F2 onsets (`../notes/sources-read-2026-11-04.md` §1) | paper | read |

## Our model
- Jet source option B (user-approved): statistical noise scaled by the body's jet speed, ρv²(v/c) at obstacles, ρv²(v/c)²
  free jets (`JET_AD` 0.19 / `JET_AQ` 0.10, calibration on men's s / f; `OBS_RAMP` 0.4 hand-picked).
  **Since R8 (2026-11-05, default): jet speed from the flow low-passed at 500 Hz** (`SPEAKER_JETFC=500`; 0 = the old < 5 Hz
  mean flow) **and the published √A factor** (p_s ∝ |v|³ √A, Birkholz 2014 after Stevens 1998) written as option-B × √(A / `JET_SQA`),
  `SPEAKER_JET_SQA` = 0.07 cm² = our /s/ constriction area, so the /s/ gain fitted on 11-04 carries over (a normalisation, not
  a new fit; 0 = off). Applied at the tract's jets only; no place colour.
- **Aspiration at the glottis is unchanged: filtered noise on Re (Story's LeTalker source), not the same law.**
- Status: stand-in for the source level (declared; gains fitted on men's s / f); speed filter and √A now published; glottis and
  place colour not.

## Discoveries
- 2026-11-03 slice 1: random-noise frication heard as static; noise following the instantaneous flow chopped at the voicing
  rate → 5 Hz mean flow (now known to be an over-correction: published 500 Hz).
- 2026-11-04 M7: option B calibrated (s / f within; sh z dh 2-7 dB; s / sh / z centroids wrong).
- 2026-11-04 M12 / M14: real releases are followed at once by noise; ours arrives ~30 ms late (5 Hz speed starts at 0 after
  a real seal).
- 2026-11-04 Routine 2: VocalTractLab's noise method read; ours diverges in speed filter, √A, place colour, tapers.
- 2026-11-04 code-literal audit: the jet noise is band-limited at the source to 200 Hz-10 kHz (Butterworth-2, the old
  Stevens band) — the 10-20 kHz release excess (M15) cannot come from the source; it is front-cavity ringing.
- 2026-11-04 Jongman 2000 read (`../notes/sources-read-2026-11-04.md` §1): speech normalised amplitude s −11.0, ʃ −9.9, f −20.8, θ −21.9 dB; s 178 ms;
  s/z mean 6133 Hz (11 kHz low-pass). NUS sung men (M4) agree within 2 dB → M4 reference independently supported.
- 2026-11-05 (R8): √A jet law + 500 Hz jet speed (Birkholz 2014) default; /s/ /sh/ inside the singers; /t/ noise only
  appears once pressure is held (R14). The R2 "/s/ +24 dB" outlier was a vowel-reference artefact (R7b).
  R8 numbers (row line, vs R7): /s/ /sh/ −15.1 / −8.7 dB re vowel (within ±2 dB, inside the singers); /t/ levels fell toward
  the singers (row +3.8 → −7.0, sells −6.7 → −9.3 dB); words 0.33 / 0.17 / 0.25 (row up from 0.22); edges over p90 8 / 10 / 3;
  **/t/ centroid unchanged at 0.56-0.68 kHz (predicted into the singers' 0.86-4.4 kHz: missed).** Reading: the high-frequency
  noise after a /t/ release is mostly the aspiration at the glottis (VOT 47 ms), still on Story's stand-in (see 04).
- 2026-11-05 R14: with the velum held the stops carry noise for the first time (/t/ centroid 0.68 → 3.81 kHz row, 0.61 → 2.73
  sells; /k/ 1.1 → 3.9) — the jet speed at 500 Hz needs the pressure to be held behind the closure; but far too loud inside the
  hold (t hf −32 → +6 dB): the 0.01 cm² floor becomes a jet at full pressure (M13). With the seal (R15) the holds stay loud
  above 2 kHz with no air leaving — sound made inside the sealed tube, cause not found.

- 2026-11-09 R36-R38 (engine v2): R36 gave every narrowing the teeth dipole at the /s/ gain → short hisses at g / dh / d-dh / k
  (ear 16:53). R38 restores the split (dipole only 0.4-2 cm behind the teeth, quadrupole elsewhere; jet speed capped at the lungs'
  Bernoulli speed): those hisses gone; the k still counts as an obstacle jet (its plan contact edge is 1.8-2.2 cm behind the teeth).
  Sells on v2: sh −13.2 dB re vowel (NUS −9.5), s −25.5 / −19.3 (NUS −13), centroids 7.9-9.2 kHz (NUS s 6.6, sh 4.1): v2 needs its
  own calibration of the two gains and a check of the front-cavity spectrum.

- 2026-11-09 R42 (sound atlas, a-C-a vs six NUS men): the noise sounds are too weak in v2 and no simple shape fixes them:
  f −58 dB re vowel (men −41), th −53 (−41), s −50 (−34; a wider 0.22 cm² channel reaches the men's range), sh −34 (−28; colour),
  z, hh −42 (−30; aspiration). Stops t / k are silent through the labelled stop (men −38 / −40: burst + aspiration). → the jet and
  aspiration sources need v2's own level and colour (the next physics piece).

- 2026-11-10 stage 1 (`../runs/stage1/note.md`): **two faults in v2's sources, found by switching each off on sounds alone.**
  (1) Aspiration was Story's noise flow added as a pressure: no effect (hh unchanged with it off) → now a flow source at the
  published level. (2) A jet leaving at the lips had no edge for its source and its speed came from a trachea edge: f and v had
  no noise at all → the free-jet term acts on the lip radiation edge. Joint fit of the three gains on three men (JET 1.4, JAQ 0.35,
  ASP 11.2): fricatives in held-out lines +7.1 → +3.8 dB from man-vs-man, s z hh pass alone on the other three men — **not default**:
  the same teeth gain makes sh 13 dB too loud. The plan's s ends 0.14 cm behind the teeth edge (35 % of the teeth source by the
  hand-picked 0.4 cm ramp), sh 0.9 cm behind (100 %). sh has no front cavity (lips 5 cm²): peak at 7 kHz, the men's at 3 kHz.
  f is a 1.5 cm lip tube of 0.1 cm². Gains alone leave the distance almost flat: shapes and gains have to be fitted together.
- 2026-11-11 P1 (`runs/p1`): **aspiration × 9 is not the band-pass skirt.** v2 carries LeTalker's source exactly (pyLeTalker
  read: (Re² − 1200²) × noise, variance (4e-6)²/12 per sample at 44.1 kHz, 300-3000 Hz). At 1× the breath after p t k is ~21 dB
  short in 0.3-3 and 3-8 kHz alike; h is 11 dB short in 0.3-3 kHz but right above 1 kHz, because our h's high band is the
  jet-noise source at the glottis (mean frequency 5.4 kHz vs the men's 2.4). × 9 overshoots h (+8 / +18 dB) to fill the stops.
  Our post-release noise is too bright (t 6.9 vs 4.8 kHz, k 5.1 vs 2.4).
- 2026-11-12 s7 / r7 (`runs/s7`, `runs/r7`): **the breath noise fed itself.** The aspiration source is a flow ∝ Re² with
  Re read from the same sample's glottal flow; at `V2_ASP` 9 a negative swing over about half the flow grows 12 % per
  sample (the woman's h / s / sh / t diverged in 11-13 of 64 renders; the men's noise share is half hers). Re is now read
  from the flow low-passed at 500 Hz, the jet speed's own smoothing (`V2_ASPLP`, default 1): 0 non-finite; voiced breath
  noise above 8 kHz ~2 dB lower. With `V2_ASP` 9 her h is ~7 dB over the man's at the same pressure, and her 5-8 kHz
  rises +6.1 dB / octave with her note (`runs/s8`): `V2_ASP`'s re-read in step 4.
- 2026-11-14 a1 (`runs/a1`): **the breath noise's two jobs (`V2_ASP`) were mostly timing.** On own releases the breath after
  p t k is −9.9 / −0.8 dB re the singers (0.3-3 / 3-8 kHz), not −16 / −14; away from phrase starts our h is +4 dB (men).
  Left: 10-14 dB at 0.3-3 kHz, the flow after a release (275 cm³/s through 0.12 cm² of glottis against 707 through 0.42 in
  h; people ~1000 through ~0.3 in both): our folds only start when nearly shut, so the glottis cannot stay open through the
  aspiration without a late voice (re-adduction 50 / 80 / 110 ms: voice onset 37 / 62 / 83 ms, the singers 53). `V2_ASP`
  stays 9. The singers' h between vowels is voiced (0.79 of the label); ours never.
- 2026-11-15 st3 (`runs/st3`, fast-mode step 3): **the jet gains re-fitted (`V2_JET` 0.6, `V2_JAQ` 0.8) and f given a
  source at the lip edge (`V2_JLAB` 40)**: s, f inside the men's atlas spread; but **our fricative spectra rise with frequency** (s +23 dB
  over the men above 12 kHz, sh +26-38 above 8 kHz, no front-cavity peak): the front cavity does not shape the noise.

## Couplings
- Reads 06 / 09 (flow, opening area, pressure drop), 08 (teeth position, place), 04 (glottal jet for aspiration).
- Masks release transients (09); colours fricatives (sound).

## Open questions
- One published law for every jet **including the glottis** (aspiration; R8 left it, the iteration-2 item "C4b"): not done.
  The three declared gains (obstacle, wall, glottis) and their held-out check (f, θ, z, ʒ, women's /s/ centroid) are not done;
  after the speed change the /s/ /sh/ levels stayed within ±2 dB, so no recalibration was needed yet (R8).
- Why a sealed tube is loud above 2 kHz in holds with no air leaving (R15): not found.
- Above 5 kHz the noise spectrum also depends on 3D acoustics (06).

## Full history (from `../notes/engine-architecture.md`, read in full 2026-11-04)
- Stage B Job 1 (11-02): TEMPORARY source p_s = K N(t) U³ A^−2.5 (Stevens) above Re_c 1800, band 200 Hz-10 kHz, teeth obstacle
  if the jet leaves > 1.1 cm behind the lips; calibrated on Wilde 1995 (/ʃ/ −22.9, /θ/ −40.2; /f/ check −25.0: FAIL 16 dB loud —
  its jet leaves at the lips with no front cavity); /ʃ/ peak 2.06 kHz (low).
- **Bug found:** the jet (Borda-Carnot) loss faded linearly 0 → 0.1 cm², so /ʃ θ/ got half and /f/ (0.101) none: 778 cm³/s
  through a gap whose Bernoulli limit is ~316 → KIN_A0 0.1 full, fade to 0.3. Gate clicks 39 → 8.
- Slice 1 (11-03): Flanagan & Cherry (Re² − Re_c²) form at jet exits only (U³A^−2.5 exploded at tiny openings: crackle);
  cap at the mean jet's dynamic pressure; user: "static"; → mean-jet (5 Hz) speed.
- Aspiration (S2c): LeTalker model (Re on glottal width, Re_c 1200, 300-3000 Hz noise × (Re² − Re_c²)): harmonic-flicker
  coherence 1-4 kHz now VocalSet-like (0.48 → 0.0-0.14), but noise between harmonics stays ~8 dB too low.

## Physics read so far (from `../notes/physics-hiss-burst-2026-11-03.md`)
- At speech Mach numbers (0.06-0.2) the **dipole** at an obstacle dominates the free-jet quadrupole: power ∝ v⁶ vs v⁸
  (measured pressure exponent with an obstacle ≈ 2.5, Shadle); a duct-confined jet without obstacle: v⁶ below the duct's
  first higher mode, v⁸ above (Zhang et al. 2002), independent of Re 2 000-20 000.
- Where: just behind flow separation, or at the incisors if the jet reaches them within ~2 cm (Birkholz 2014 after Stevens).
- Frequency scale v / d (Strouhal); the shape above follows the front cavity (Shadle's peak ~5 kHz with the obstacle 3 cm back).
  **Test the model must pass without refit:** men's /s/ centroid 6.6 kHz, women's 8.1 kHz (shorter front cavity, M4).
- Voicing weakens the hiss (lower pressure drop; Jesus & Shadle: /z/ devoiced 76 % of the time).
- Our /s/ in the body (probe): A_c 0.05 cm², 182 mL/s, drop 6.4 cmH₂O, jet 36 m/s, Re 5 600, Mach 0.10; orifice relation
  (Stromberg) and Bernoulli agree; real /s/ areas 0.04-0.12 cm². **Voicing stops by itself at /s/** (glottal drop 0.11 cmH₂O).
- Not derivable from what was read: absolute level (papers fit a gain per source type), spectrum beyond scale and slopes,
  whether turbulence is deterministic (vortex-sound: Howe, Krane, Sinder — abstracts only), aspiration's own law.
- Reading list asked of the user (PDFs, bot checks): Krane 2005, Sinder 1999, Narayanan & Alwan 2000, Stevens 1998 ch. 2-3.
- Retraction: "/s/ keeps voicing (0.86)" was wrong (the voiced flag counted a faint residual at −42 dB).

## Human — from `../notes/voice-research.md` (2026-10-31 survey; secondary sources, status: summary)
- /s z/ peak ~4-8 kHz (studies differ), /ʃ ʒ/ ~2.5-4 kHz (near the vowel F3; rounding lowers it), /f v θ ð/ flat and weak,
  identified mainly by transitions. **Jongman, Wayland & Wong 2000 has an open PDF: core.ac.uk/download/213404718.pdf**
  (the map listed it as unreachable) — to read.
