# s10 — Fable's review of what Opus did from stop point S2 after st4-a (2026-11-13 17:30 –)

**Question.** The user's request (2026-11-13 17:27): review HANDOFF items 22-25 and plan revision 9 before building on
them, and decide (1) whether the clock fix and revision 9 stand, (2) whether the walls batch (`runs/wl`,
`V2_WALL_M=1.5 V2_WALL_C=2e-5`) becomes default, (3) what comes next for the voice bar. Listening session 4 (`s4w`) is
with the user, not answered yet.

**Stage.** Step 4 (stops), stop point S2 (two batches on the voiced hold without a gain; a body change proposed).
Probe `prototype/s10_probe.py`; nothing in the body changes by default.

**Predictions** (each written before its row ran, except where said).
1. *The walls' own measurement* (`s10_probe.py closed`): no prediction was written before the row; before it ran, Fant's
   relation F1² = F1(rigid)² + Fw² applied to `runs/wp`'s held vowels gave Fw 174-205 Hz for Stage A and 246-290 Hz for
   the batch's values (people: 150-200 Hz, Fant 1972). The row is the direct check of that arithmetic.
2. *The subglottal walls* (`v2.SG_R` is derived from `WALL_M`, so `V2_WALL_M=1.5` doubled the subglottal walls'
   resistance, 197 → 394, against the switch's comment and `runs/wp`'s header): on the fast set (8 phrases) the walls
   row with `SG_R` held at Stage A's differs from the row as run by < 0.05 dB paired on the vowels, and no vowel changes
   side on the pitch test: the batch's reading is the tract walls', not the trachea's. Reason: the wall term is a small
   part of the subglottal loss.
3. *How much the body gives way* (`s10_probe.py holds`, the 12 b d g holds of `st4b_probe.py`, `V2_EXPSEAL=2`, the
   active expansion at 8 / 12 / 16 ml): harness — 8 ml = `runs/st4b/hold_probe_expseal2.json` to the decimal (AC
   0.38 / 0.22, level −23.7 / −26.7 dB). At 16 ml the glottal AC at 30-50 ms ≥ 0.40 and the hold's level there rises by
   4-6 dB (to −21 … −23), still ≥ 3 dB under the men's −17.5. Reason: the volume sink's rate doubles, the folds' mean
   flow with it, and the walls radiate the folds' flow.
4. *(added after rows 1-3 were read, before this row ran)* The men's 64 with the smooth early rise and 12 ml
   (`runs/s10_e12` = `bench.py run s10_e12 --set V2_EXPSEAL=2 --set V2_EXP=12`, against `s9_base`): stops paired better
   (class mean ≤ −0.2 dB); onset peak of b d g and dh ≤ +6 dB (median); d's hold within 10 dB of the men on the fit and
   the test songs (as built −19 / −10, with the smooth rise at 8 ml −29 / −17); vowels paired within ±0.1 dB; failing
   vowels within ±1 point of 1.9 %; 0 non-finite. The stop-edge sum is reported, not predicted (its closing window
   rewarded the step's ringing, `runs/st4c`).

**Reading.**

### 1. The clock fix and revision 9 — stand
- Every caller of `v2.synth` builds its plan at `v2.CPS` (bench, gate, atlas, typed text, every probe; read one by one).
  Inside `synth` the areas, the adduction and the pitch ran at 100 frames / s while the voiced holds' expansion was
  timed in true seconds: the fix also puts the expansion back on its own closures. The frame index is clamped at the
  last frame, so the faster clock cannot read past the plan. From this checkout the gate is green and
  `runs/s10_base` (the men's 64, no switch) = `runs/s9_base` to the decimal (every class +0.00).
- Revision 9's decisions 1 (the clock), 2 (contact at peak speed with the measured times, `SPEAKER_VTGT=1`, off),
  3 (finer frames stay with step 7) and its reading of the transient (the expansion's step) stand. Its decision 4's
  form `V2_EXPSEAL=2` (smooth, under way at the seal) is kept as the expansion's form for the next batch.
- **Corrected** (HANDOFF items 23-24, `runs/st4c`, `runs/wp`): "the holds stay dead with the smooth rise" and "the dead
  voice bar is what leaves the body: a laryngeal / neck path is missing" do not hold — see 3 below.

### 2. The walls batch — not default; Stage A's walls are a person's, the batch's are not
`s10_probe.py closed` (`closed.json`); the tract sealed at the lips and the glottis, the walls' own flow read:

| walls | closed-tract resonance Fw (aa / ii / uu) | its bandwidth | static give of the tract's walls, velum shut | F1 / B1 of aa, ii, uu |
|---|---|---|---|---|
| people | **150-200 Hz** (Fant 1972, men) | **75-100 Hz** (Fant 1972) | **5.3e-4** alveolar, lax; **6.8e-4** bilabial, cheeks and lips tense (Rothenberg 1968, table 7.2; cm⁵/dyn) | B1 aa 45-49 (Hanna), ii 77 (F&L) |
| Stage A (m 3.0, r 1375, 30 Hz) | **174 / 189 / 190** | **76-78** | **6.6-7.9e-4** | 623 / 30, 341 / 50, 398 / 35 |
| the batch (m 1.5, C 2e-5, r 1375) | 239 / 263 / 263 | 139-148 | 1.4-1.7e-3 | 657 / 51, 387 / 92, 438 / 69 |
| m 1.5, r 800, k 66667 (printed as Ishizaka's in PMC4257962, table I) | 242 / 265 / 265 | 86-89 | 1.1-1.3e-3 | 658 / 38, 390 / 63, 440 / 47 |

- Stage A's walls sit inside all three measurements made on people's whole tracts; the batch's values miss all three
  (the tract rings 40-60 Hz too high and twice too damped, and gives way 2-3 times too easily). Fant's relation holds in
  our tract to the hertz (ii: 283 rigid → 341, Fw 189), so the batch's F1 +34-46 Hz **is** its too-high Fw.
- Why measured tissue values miss: Ishizaka et al. measured the cheek and the neck; our wall is one value over the whole
  tract, hard palate and teeth included, on a round tube's (smallest) perimeter. Stage A's 3.0 g/cm² is that average.
- `runs/wp` never measured the closed-tract resonance (`wall_probe.py closed` prints the wall's own 29-30 Hz only), and
  its B1 "toward Hanna" (aa 50 against 49) is reached by over-damping the walls: in Fant's account the walls give aa's
  B1 only 75-100 × (180 / 623)² = 6-8 Hz; aa's missing width is the tract's other losses (revision 4, `V2_BL`).
- **The subglottal walls** (prediction 2: holds): `v2.SG_R` was derived from `WALL_M`, so the batch also doubled the
  subglottal walls' resistance (197 → 394) against its own comment. With `SG_R` held (now fixed in `v2.py`: it reads
  Stage A's 3.0; identical at the default) the fast row moves by −0.004 ± 0.011 dB on the vowels, no token over 0.3 dB
  in any class (`runs/s10_fwl` → `runs/s10_fwlsg`; the walls' own effect on the same 8 phrases: stops −0.58 ± 0.18,
  vowels −0.24 ± 0.14, nasals +0.39 ± 0.09). The batch's reading is the tract walls'. The pitch part of the prediction
  was not run (no token moved).
- What the batch's gains say, with their owners: the stops' gain is the voice bar (3 below gives more of it without
  touching a vowel); the vowels' gain (men −0.08, her −0.27) is a first resonance 34-46 Hz higher and 1.7-2 times
  wider: our F1 region is too sharp or too low, most in her body — `m1`'s fault again; `m2` found the wall loss ×1.8
  (Hanna's widths, no F1 shift) made her row +0.16 dB worse, so her gain is more likely the F1 shift than the width.
  Step 8 (her folds and the lock) owns it; one row there settles which.

### 3. The voice bar — it follows how much the cavity gives way; no path is missing at the men's level
`s10_probe.py holds` (12 b d g holds, `V2_EXPSEAL=2`; the men on them −19.6 / −17.5 dB at 15-30 / 30-50 ms):

| active expansion | glottal AC re the vowels, 15-30 / 30-50 ms | hold, dB re the vowels, 15-30 / 30-50 / 50 ms-end |
|---|---|---|
| 8 ml, the step (as built; `runs/st4b`) | 0.48 / 0.30 | −21.5 / −26.3 / −24.1 |
| 8 ml (= `hold_probe_expseal2.json` to the decimal) | 0.38 / 0.22 | −23.7 / −26.7 / −27.9 |
| 12 ml | 0.61 / 0.56 | **−19.5 / −19.0 / −18.2** |
| 16 ml | 0.74 / 0.73 | −16.5 / −15.7 / −12.7 |

Prediction 3: the harness holds; AC ≥ 0.40 at 16 ml holds (0.73); **the level missed, upward** (+11 dB, not +4 to +6,
and past the men, not 3 dB under): the folds do not only swing wider, they stop dying inside the hold.

The men's 64 (`runs/s10_e12` = `V2_EXPSEAL=2 V2_EXP=12`, against `runs/s10_base` = `s9_base`; `s10_probe.py voiced`,
`voiced_*.json`): b d g holds ≥ 40 ms, Praat's voiced share and the 0.1-1 kHz level by thirds of the hold:

| | voiced share (holds > 80 %) | level by thirds, dB re the vowels | d + g, middle third, ours − man: fit / test |
|---|---|---|---|
| the men | 0.67 (14 of 30) | −11.4 / −18.3 / −12.5 | |
| as built | 0.29 (5 of 30) | −24.6 / **−48.7** / −22.0 | −22.5 / −33.0 |
| 12 ml, smooth, early | **0.55 (12 of 30)** | −14.8 / **−19.2** / −13.6 | **−1.5 / −5.3** |

Prediction 4, part by part: onset peak b d g +0.1 dB, 3 tokens over +6 (the men +1.1, 5): **holds**; d's hold
(`stop_edges`, 0.1-5 kHz) −21 / −19 against the men's −17 / −15, as built −29 / −27, the walls batch −23 / −22:
**holds**; vowels paired +0.060 ± 0.036 (test songs +0.104 ± 0.068, 11 tokens over 1 dB: at the edge): **holds, just**;
failing vowels 2.2 % (1.9): holds; 0 non-finite: holds. **Stops paired better: missed** — +0.23 ± 0.13 dB worse
(18 tokens over 1 dB; b +1.8 by median), cause not traced: candidates are the 3-8 kHz floor where the step's ringing
used to sit (closing −60 against the men's −44; the men's level falls 9-12 dB in the first 5 ms of a stop, ours 32-36)
and weaker releases (more give, less pressure behind the closure: d's release, fit, −35.6 → −39.4).
The stop-edge sum goes 28.9 → 35.4 for the first reason (`runs/st4c`'s finding, reproduced).

- **What it says.** As built, voicing dies in the middle of our b d g holds (30 dB under the men); with the cavity
  giving way 12 ml on a smooth rise that is under way at the seal, d and g hold the men's level through the hold and are
  voiced as much of it as the men's. `runs/wp`'s "6-9 dB short: the laryngeal path" was read at 8 ml; that path stays
  unmodelled and without data, and is not needed to reach the men.
- **Is 12 ml a person's?** Rothenberg 1968 §7.3 (read 2026-11-13): tongue root ~6 ml + larynx ~2 + pharynx walls 1-2 ≈
  10 ml, "6-8 attainable in most contexts" in speech, his estimates good to a factor of two; trapped-air expansions
  measured at 4-15 ml; τ 70-90 ms. Ours (8 ml, 80 ms) is his speech figure; the men sing through their stops. How much
  and how fast a singer gives way is skill (kind b): fitted on the fit songs inside 6-15 ml, judged on the others.
- **Our passive walls are not tense**: the tract's static give (6.6-7.9e-4) is Rothenberg's lax figure, and he gives
  passive expansion 20-30 ms of voicing in almost any closure, as ours (`runs/wp`: stopped by 15-30 ms).
- **b is a different fault** (5 tokens): dead after ng ("ng b l", twice: the men's b there is −3 … −9 dB, voiced
  throughout — their velum is still open; ours shuts) and between uw and iy (−42 against −16); fine phrase-initial and
  after m. People's lax cheeks give a bilabial six times the passive give (Rothenberg: 4e-3 against 6.8e-4); our walls
  have no cheeks. Written to node 07 as an open item; ng belongs to step 5.

**My errors.** No prediction was written before the first row (`closed`); its first pass took F2 for F1 on aa and uu
(the strongest peak; fixed to each vowel's F1 region before any number was used). Prediction 3 was low by 5-7 dB and
prediction 4's stops part missed. The pitch half of prediction 2 was not run.

**Records.** Probe `prototype/s10_probe.py` (`closed`, `holds`, `voiced`, `sg`); `runs/s10/closed.json`,
`holds_e8 / e12 / e16.json`, `voiced_s10_base / s10_e12.json`; rows `runs/s10_base`, `runs/s10_e12` (the men's 64),
`runs/s10_f0`, `runs/s10_fwl`, `runs/s10_fwlsg` (fast set); pitch in `runs/b2/eval.json` (`s10_e12`). In the body:
`v2.SG_R` reads Stage A's wall mass (identical at the default; gate green, no re-record). Decision: plan revision 10.

- Map: 07 (the walls against three measurements on people; the voice bar follows the cavity's give; b's contexts and the
  cheeks), a discovery line each.
