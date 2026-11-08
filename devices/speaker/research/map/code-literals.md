# Code literals — every bare number in the shipping code, classified (audit 2026-11-04)

Scope: the 21 modules the singer imports (singer, phys_glottis, phys_tract, mu_pool, glottis_posture, posture, vt_model,
score, g_tract, g_anatomy, g_tongue, g_vowels, sv_fit, articulate, story_vt, g_cons, shipping, lyrics, judge,
m3_row_measure, s3g_soft). Extracted by AST walk (`prototype/code_literals.py`; rerun after any change). Trivial values
(0-4, 0.5, 10, 100, small integers, epsilons) and array indices skipped.

**Count: 1 226 non-trivial literals** (re-extracted 2026-11-08) = 516 inside data tables + 205 named module constants + 505 bare numbers inside code.
`parameters.md` is the register of named constants; this file covers the rest. Every bare literal was read in context.
The 11-04 audit below covered 1 201; the 25 added since are listed in "Since 2026-11-04" at the end of this file.

## Summary by class
| Class | Share (approx.) | Examples | Status |
|---|---|---|---|
| Physics / maths | ~35 % of bare | π² = 9.8696 and π²/4 = 2.4674 (string modes), 128/(9π²) and 8/(3π√π) (piston radiation R and L, Flanagan), 12 μ (Poiseuille slit), 8π μ (round duct), Blasius 0.316 Re^-0.25 above Re 2300, RK4 /6, 980.665 dyn/cm² per cmH₂O | correct |
| Published model constants written inline | ~20 % | Titze 2006 fibre stress-strain (10 000, 300 000, 4.4; 8 000, 13 930, 17; 20 000, 15 000, 6.5; active 1.07 (ε − 0.4)²), Titze & Story 2002 rules (T /(1+0.8ε), depths /(1+0.2ε), x01 = x02 + T(0.05 − 0.15 a_TA)), Titze 2002 App. A separation (a_d = min(a2, 1.2 a1), z_d = −0.2 ξ1/tan), LeTalker aspiration (Re_c 1200, 300-3000 Hz) | sourced (Titze 2002 App. A itself unread, see open-items D) |
| Numerical / housekeeping | ~25 % | DC fix every 32 samples, HF_MULT loss clamp 0.2·L/dt (stability), 1e8 / 1e9 "no constraint" sentinels, resampler 129-tap sinc, fit tolerances, plot sizes | harmless; sentinels documented in 09 |
| Measurement / judge code | ~105 literals in judge, m3_row_measure, s3g_soft | C4 / C5 windows (= slice-1 criteria, 01), level windows, peak-picking floors | sourced from criteria; measure blind spots in 12 |
| **Hand-picked numbers that act on the sound and were not on the map** | ~25 | table below | **added to `parameters.md` (kind hand) and open-items C** |
| Legacy (code path not used by the shipping `score.build`) | articulate `DUR`, `LOWER` (drop 1.2 / widen 0.45 vs Mainka 0.8 / 0.219), story_vt `LIQ_TUNED`, phys_tract `simulate` glottis (1.4 × 0.3 cm), phys_glottis `simulate_voice` two-mass constants | — | not shipping; kept for old checks. Danger only if re-wired |

## Hand-picked numbers on the sound path, newly recorded
| Node | Where | Value | What it does | Why it matters |
|---|---|---|---|---|
| 04 | `phys_glottis.simulate_bcm(_chunk)` Rvc, Lc | cartilaginous (posterior) gap **depth 0.3 cm × length 0.3 cm** (Poiseuille 12 μ d l² / a³, inertance ρ·0.3/a) | flow through the posterior glottal opening (breathiness, DC flow) | posterior gap geometry hand-picked; size of the gap itself comes from posture (pgo, Titze 2006) |
| 06 | `phys_tract.perimeter` | slit width **2.5 cm**, circle↔slit crossover **exp(−A/1.5 cm²)** | wetted perimeter → friction / thermal loss of narrow sections | "MRI cross-sections" in the docstring, no source recorded; sets loss at every constriction (consonants, /i/ /u/) |
| 03 | `singer.sing` note shape | breath swell **0.85 + 0.30 sin²(π u^α)**, peak at **70 %** of each note (α = ln 0.5 / ln 0.7); dip `DIP` 0.85 over a **60 ms** raised cosine at each note join | every note gets a ±15 % pressure arch | an expressive gesture (messa di voce-like) chosen by hand on every note, not from data; colours loudness/brightness comparisons per note |
| 03 | `singer.sing` pressure plan | per-note pressure clipped to **0.6-1.6 × P0**; backed off ×**0.9** while p > **3 cmH₂O** and the note's pitch is reachable at CT_MARGIN with **1.25 ×** the pressure | keeps the breath plan in range | control patch (like the anti-windup limits) |
| 02 | `singer.sing` reflex | gains **0.01/TI**, **0.01/L_TI**; level window **40 ms**; level reference taken after ONSET + **0.1 s** or 0.8 of note 1 | pitch / loudness feedback | tuning of the auditory loop |
| 11 | `singer.sing` jet noise | base noise **2nd-order Butterworth 200 Hz-10 kHz** (from the old Stevens source), seed + 23 | the noise every jet source (option B) filters | **jet noise has almost no source energy above 10 kHz** (12 dB/oct beyond): the 10-20 kHz release excess (M15) is therefore ringing, not source — consistent with M15's finding |
| 11 | `phys_glottis.aspiration_source` | white **±2e-6** × √(fs/44.1 k) | aspiration amplitude | calibration (S2c); noise between harmonics still ~8 dB weak |
| 11 | `phys_glottis` jet | obstacle share ignored below **0.01** | numerical floor | harmless |
| 05 | `singer.sing` | **ep = 3.2 cm** written again as a literal | where the epilarynx ends for the noise mask | **duplicate of `phys_tract.EPI_LEN`**: changing one leaves the other (same family as the 3.2 vs 2.4 cm inconsistency, 05) |
| 09 | `score.build` release | true opening grows from **0.01 cm²**; sections counted as the closure where area < **0.05 cm²** | release start and which cells open | the 0.05 threshold decides the closure's extent |
| 01 | `score.build` free chunks | "free" (ear integrates) when busy < **0.02**, velum < **0.01**, adduction > **0.99** | where pitch is measured | ear gating |
| 01 | `score.timeline` | /ɝ/ r-colouring starts at **30 %** of the vowel; events at least **20 ms** long | timing rules | hand |
| 08 | `g_cons.target` | virtual tongue target **0.4 cm beyond** the wall | how hard a closure presses (overlay depth) | sets closure duration / contact timing with tissue speed |
| 08 | `g_vowels.fit`, `sv_fit` | /u/ F2 weight **0.3**; loop penalty above **1.2π** span; clean-fit gate rms ≤ **0.20 cm** | vowel-shape fitting | fitting conventions; /u/ F2 deliberately down-weighted |
| 08 | `vt_model.area` | minimum diameter **0.05 cm** | area floor of the MRI vowel | legacy floor |
| 03 / 10 | `phys_tract.subglottal` / `nasal` | female scale **0.87** (subglottis) / **0.9** (nose) | female body | hand; no female body built yet (open-items A) |
| 04 | `posture.step` | arytenoid collision penalty **1e4 N/m** | stops the vocal process crossing the midline | declared ours in the module |

## Second-hand transcriptions (to open-items D)
- The posture's nonlinear joint stiffnesses (k_cax 60 (1 + 2e5 ξ² + 2e13 (|ξ| − 3e-3)⁴), k_cay 200 …, κ_ca 0.005 …,
  k_ctt 500 …, k_ctr 0.05 …) and the tissue table `T` (83 values) are Titze 2006 eqs. 3.14-3.19 / 3.47-3.53 **as
  transcribed in the Zañartu lab's MATLAB code**, not read in the book.

## Data tables (516 values) — sources
posture `T` (Titze 2006 via Zañartu code) · story_vt OMEGA / PHI1 / PHI2 / TABLE_IV / CONS (Story 2005 / 2008: read /
spot-checked) · phys_glottis STORY96_AA (Story 1996 /a/) · phys_tract WEIBEL (Weibel 1963 airway) · nasal profile (shape
not sourced, already flagged in parameters) · score HOLD / REL_RATE (NUS / Massey 1994) · g_cons PLACE (declared rules) ·
HF_FC / HF_MULT (√f law, Stage A) · test melodies (lyrics, judge) · singer TA_GRID (posture scan grid).

## Lessons
- The named-constant register covered the knobs; the hand-picked behaviour hiding in code was mostly **control shape**
  (note arch, pressure clip, loop gains) and **geometry conventions** (perimeter slit, posterior gap, closure threshold).
- One duplicate literal (3.2 cm) can silently diverge from its named twin: literals that restate a named constant
  should reference it.

## Since 2026-11-04 (25 literals, runs R8–R27)
Read in context; each is a declared or fitted value, none hides a behaviour switch.
- `singer` / `phys_tract` (TRUE switch, off): TSUB 10 (frames per chunk) and A_TRUE 1e-4 cm² (true-area floor) · tshut 1.1
  (contact threshold = 1.1 × A_TRUE) · slit resistance 12.0 (two places; SLIT switch, off, R17 worse).
- `score` KIN_EMA gesture times (EMA source, R24/R25): the per-organ close / open 10–90 % times and the 0.507 divisor
  (10–90 % → exponential constant).
- release window: 0.01, 1e-4 and 5.0 (decelerating release, R27: shape floor, rate floor, window = 5 × A1/rate).
- cluster tolerance 0.005 (CLUSTER, off, R26).
- `lyrics` SYL_S 0.347 s, FINAL_S 0.69 s (R3 syllable period, final-syllable period) and DEFAULT_MIDI 50 (default note when
  the lyric gives none).
Exact lines: rerun `python3 prototype/code_literals.py` (the 11-04 list was not saved as a file, so the 25 were found by
diffing against the 11-04 snapshot of the code).
