# Primary sources read first-hand — 2026-11-04 (open-items D pass)

Goal: replace "known through summaries" with what the papers say. Method: the web-fetch tool (the shell cannot reach
these sites). Note: the fetch tool returns text through a reader, so figures and image-only tables are not visible;
quoted numbers below are from the papers' text and tables. Status words as in the map: **read** = paper text read here.

## 1. Jongman, Wayland & Wong 2000 (JASA 108:1252) — English fricatives — **read**
- 20 speakers (10 M, 10 F), speech, 22 kHz with **11 kHz low-pass** (moments biased low vs our 176 kHz renders).
- Normalised amplitude (noise − vowel rms, both sexes): f −20.8, v −13.1, θ −21.9, ð −14.0, **s −11.0**, z −9.0, **ʃ −9.9**, ʒ −8.3 dB.
- Duration: f 166, v 80, θ 163, ð 88, **s 178**, z 118, ʃ 178, ʒ 123 ms.
- Spectral mean by place (both sexes): f/v 5108, θ/ð 5137, **s/z 6133**, ʃ/ʒ 4229 Hz; men overall: peak 6122, mean 5018 Hz.
- F2 onset (men): f/v 1509, θ/ð 1701, s/z 1697, ʃ/ʒ 1849 Hz; locus slopes 0.770 / 0.529 / 0.533 / 0.557.
- **Against ours:** NUS sung men (M4) s −13, ʃ −9.5, f −19.6 dB → speech and singing agree within 2 dB; NUS /s/ 0.177 s vs
  178 ms. Independent support for the M4 reference. F2-onset / locus values are a ready target for the never-measured
  formant transitions (open-items B).

## 2. Story, Vorperian et al. 2018 (JASA 143:3079) — age- and sex-dependent tract model — **read**
- 132 CT scans (112 children 0-12 y, 20 adults 18-25, 10 M / 10 F), midsagittal, not during speech.
- Adult VTL: men **17.6 cm** (SD 0.89), women **15.6** (SD 1.14). Four segments (lower pharynx, upper pharynx, oral, lips) with
  normalised landmarks men [0 0.2639 0.5988 0.9180 1], women [0 0.2412 0.5666 0.9090 1] (VTL 15.55).
- Cross-section scaling φ(i) = (VTL_b / VTL_a)·(∇X_b / ∇X_a): the **pharynx shrinks more than the mouth** (4-year-old male:
  0.54 at the glottis → 0.86 at the lips).
- **Does not scale the folds or larynx height**; base model is one adult man; only F1 / F2 checked; no side branches.
- **Against ours:** our female-tract attempt failed G-a.3 (uniform scaling). This paper's method — segment-wise length
  warping plus a length-gradient area scale — is the published recipe for slice 2 (a woman by anatomy). Folds must come from
  elsewhere (Titze 1989 still unread).

## 3. Birkholz 2013 (PLoS ONE 8:e60603) — CV coarticulation — **read**
- Not a dominance model (that is Birkholz et al.'s earlier work): the consonant target in any vowel context is a **weighted
  average of three measured consonant shapes** (in /a i u/), weights from expressing the vowel as a mix of the corner vowels
  (pseudo-inverse, clipped to the triangle); lips weighted separately from tongue.
- One German speaker, volumetric MRI + rtMRI at 8 Hz; 20 listeners: vowels 95.4 %, consonants 82.4 % (/m/ heard as /n/).
- **Timing:** targets approached as a critically damped **6th-order** system; τ **7 ms /l/, 15 ms /b d g r/, 25 ms /m n/**
  (fitted to formant transitions). 10-90 % of a 6th-order step = 6.1 τ → **43 / 92 / 153 ms**. Our rtMRI tissue speed
  (M11) closing 96 ms 10-90 %: **matches the 15 ms stops independently**.
- Release placed **halfway between the virtual consonant target and the vowel target**. VOT b 18, d 22, g 38 ms (speech).
- **Against ours:** our overlay order (score) has no context-dependent consonant shape: a stated published alternative
  that needs consonant shapes in three vowel contexts (we have rtMRI VCV for 3 men — usable).

## 4. Monson, Hunter, Lotto & Story 2014 (Front. Psychol. 5:587) — high-frequency energy — **read**
- HFE = the 8 and 16 kHz octave bands (5.7-22 kHz). Speech above ~5 kHz sits **20-40 dB** below the low band; Moore 2008:
  −16 dB at 6.3 kHz → **−28 dB at 16 kHz**. Singing has more HFE than speech at soft / normal effort, not at loud.
- Trained tenors: a consistent peak near **10 kHz** (Titze & Sung 2003). Difference limens for HFE level **1-6 dB**
  (5-6 dB median in loud singing, 8 kHz octave).
- Low-pass 10.9 → 7 kHz cost the most naturalness (Moore & Tan 2003); listeners prefer 10 kHz over 7.5 kHz.
- **Against ours:** M15 found our releases 20-35 dB **too strong** at 10-20 kHz: far above the ear's 1-6 dB limens, so it is
  audible (the user heard it). The real 16 kHz octave sits ~28 dB below the low band in speech — a ready target for the HF
  layer (06).

## 5. Risse, Hélie & Silva 2025 (Front. Signal Process. 5:1525198) — **read; corrects the map**
- Port-Hamiltonian body-cover folds (Story & Titze 1994) + 1D tract with lumped walls; **no visco-thermal losses, no nose,
  no consonants**; formants "significantly" off Story 1996.
- **"In the order of 10 min of computation time for 1 s of sound"** (~600× slower than real time); real time is a future aim.
- The **~100× faster than real time** figure belongs to a later talk by Risse (LMA seminar, 1 Sept 2026: C++ solver,
  time-varying Webster tube, Max/MSP demo; no paper yet). The map cited it as the 2025 paper's: corrected.
- **Against ours:** the real-time precedent is a newer, simpler model (no losses, no consonants) and unpublished in detail;
  it shows the fold + tube family can run live in C++, not that our layered cover, branched network and jets can.

## 6. Birkholz & Zhang 2025 (Interspeech, pp. 359-363) — wall radiation and the voice bar — **read**
- Wall per unit area: Z = K/(jω) + jωM + B; network R = B/(S l), L = M/(S l), C = S l / K (S = circumference).
  Radiated sound = **sum of all wall volume velocities, through the same mouth radiation** — **no tissue attenuation**.
- Six men, voice bars of /b d g/ in 8 vowels, 46 ms windows; fitted (grid) K 65 000-100 000 dyn/cm³, **M 2.0 g/cm² (all, at
  the grid's top)**, B 800-2000; spectral-shape RMSE 2.3-3.8 dB over 0-800 Hz; knee ~500 Hz real, ~600 Hz model.
- **Levels were peak-normalised: the voice bar's level relative to the vowel was not tested.**
- **Against ours:** our walls (m 3 g/cm², r 1375, k = m (2π·30)² ≈ 1.07e5) sit in their fitted family. Our map said wall
  radiation "needs tissue transmission data": this paper radiates without any and matches voice-bar **shape**. Our 11-03 trial
  (unattenuated) darkened vowels 4 dB — level is exactly what they did not test. So: shape → published model; level →
  still our M4 closure depths (b −26.5, d −17.7 dB re vowel) as the check. This moves "voice bar" from "no data" to
  "published model, level check by our own reference".

## Not reachable here (status and reason)
| Source | Reason |
|---|---|
| Holmberg, Hillman & Perkell 1988 (JASA) | paywalled; an MIT OCW lab handout cites it (secondary) |
| Titze 2002 Appendix A (JASA) | paywalled |
| Stevens 1998 *Acoustic Phonetics* | book |
| Löfqvist & Yoshioka 1980 | located: Haskins SR-59/60 (DTIC ADA082034, p. 103) but the fetch tool extracts only the report's first ~28 pages → ask the user for the PDF |
| Fujimura 1962, Espy-Wilson 1992, Sundberg 1974, Titze & Story 1997, Titze 1989, Krane 2005, Narayanan & Alwan 2000, Dang 2016 | JASA / IEEE paywalls |
| Sinder 1999 thesis | not found open (only a 1996 workshop abstract, no numbers) |
| Fant 1995 (Rd) | STL-QPSR copy not located in this pass |
| Kahn 1976 / Selkirk 1982 | books / theses |
