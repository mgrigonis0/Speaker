# Phase G-a progress (2026-11-03) — geometry + vowels

Plan: `plan-G-2026-11-03.md`. Engine (singer.py / articulate.py) **not yet switched** to the new geometry: G-a is
static checks only. Gate not run (no engine change).

## What was built
- `g_anatomy.py`: measured midsagittal walls and tongue outlines from Ruthven et al. 2023 (CC BY 4.0, 5 adults, 392
  hand-labelled rt-MRI frames). Replaces the singer MRI as the anatomy source (Mainka scans: 1.3 mm, face cropped).
- `g_tongue.py`: geometric tongue (body circle radius R per person; root line to the hyoid level; blade and tip as
  two jointed segments, Mermelstein 1973 style). **Check G-a.0 (fixed before fitting): ≤ 2 mm rms in ≥ 90 % of frames:
  PASS, 94 % pooled** (S1 93, S2 100, S3 90, S4 88, S5 99 %; medians 0.6–1.7 mm). Two fixes on the way: epiglottis hook
  excluded, a model→outline term so the tip cannot overshoot; a looped contour is penalised.
- `g_tract.py`: walls (velum raised, from the closure-labelled frames) + tongue → nearest-gap along the outer wall →
  area by **published** rules (Baer et al. 1991: pharynx 0.865 S^1.81, mouth 1.27 S^1.40, lips 2.0 h^1.97) + epilarynx
  tube (2.4 cm, 0.30 cm²: Story 1996 median) + singer technique (Mainka: larynx −0.8 cm, hypopharynx ×1.22).
- Female targets `sv_vowel_targets_f.py` (VocalSet women, lowest notes, F0 ≈ 340–360 Hz: their o / e F1 lock onto 2F0).

## Results against the fixed criteria
| Check | Result |
|---|---|
| G-a.1 men's vowels (F1, F2 ≤ 5 %, F3 ≤ 8 %) | **PASS 5 / 5** (reference person S4). Errors: a −0.6/−0.1/−1.9, e −1.7/−1.0/−1.2, i +0.3/−4.5/−0.8, o −1.8/−4.0/−5.6, u −1.7/−1.8/−3.3 % |
| G-a.2 shape vs Story male MRI (median log rms ≤ 0.35) | **FAIL 0.45** (1996 set; 2008 not run). Model cannot open the pharynx / front cavity as wide as Story's widest vowels (5–7 cm² vs 4–5) |
| G-a.3 women, anatomy scaled only (F1, F2 ≤ 10 %, F3 ≤ 12 %) | **FAIL 2 / 5** (a, o pass; e F2 +10.6 %, u F1 +17 % / F2 +14 %, i F3 peak missing) |
| G-a.3 shape vs Story female MRI (≤ 0.45) | **PASS 0.42** |
| G-a.4 technique switch | not run yet |

Change made after a failure (declared): the posture limits for the vowel fit were ±3 sd of the person's counting
postures; sung a and i sat on those limits, so the hard limits were widened to ±5 sd (the soft posture penalty, set
before fitting, unchanged).

## Diagnosis
- **Women:** scaling the man's walls by two published ratios (vertical 0.77 = posterior cavity length, horizontal
  0.956 = VT-O) over-shortens the pharynx for back vowels: F2 comes out 8–14 % high where the singers' F2 is only
  7–11 % above the men's. Region-by-region scaling (Story, Vorperian et al. 2018 length warping) is what the plan named
  and was not yet available (PMC blocked by a bot check). Also: the women's own targets are weak (F1 at 2F0), and
  Mainka's technique change is measured on men only.
- **Male shape:** Story's speaker is a different body from the reference person; the check mixes model reach and
  person difference. The width limit is the Baer pharynx rule at the reference person's maximal gap.
