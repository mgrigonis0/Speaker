# w1 — step 1b of `plan-2026-11-11.md`: a woman's body by anatomy alone (opened 2026-11-11 02:20)

**Question.** With nothing refitted — only the body's size changed by published ratios — how far is our woman from the
NUS women, beside the distance between two women, and is the gap by class like the men's? This becomes the standing
held-out test (plan: "Women un-refitted within 1.5 dB of the men's gap" in steps 5 and 6).

**The body (`V2_BODY=female`; declared in `v2.py`, `score.py`; male output sample-identical, gate green).**
- Tract walls: Vorperian et al. 2011 female / male ratios (x 0.956, y 0.767, lip thickness 1.31 cm, epilarynx length
  × 0.767) — published, the scaling `g_vowels` already validates on VocalSet women. Tract of "moon" 15.4 cm (man 18.1).
- Trachea, piriform fossae, nose, sinuses: × 0.87 in length and diameter — the old engine's female subglottal factor,
  validated on Lulich 2012's female subglottal resonances; extended to the nose and sinuses by isometry (hand-picked).
- Folds: membranous length × 1 / 1.6 (Titze 1989) — published; masses, stiffnesses and rest gap area scale with length,
  thickness unchanged (hand-picked: no female fold mass / thickness read). Glottal flow swing 209 vs 289 cm³/s.
- Pitch map: F0 at Q = 1 measured on the model: 167.7 Hz vs the man's 160.9 on the same held /u/; `F0_Q1` × that ratio.
- Everything else as the men's baseline (`s1_c2_asp9`: aspiration 9×, jet gains, skill targets, timing rules).
- The same four songs and phrase numbers, sung by PMAR, MPOL, NJAT; reference = the other woman of the song
  (`human_bench.PAIRS_W`). Pitch tracked to 800 Hz.

**Prediction (before).** Men today: ours 10.6 vs man-to-man 8.0 dB, gap +2.6 (vowel +1.4, stop +5.0, fricative +6.4,
nasal +2.2, liquid/glide +3.5).
- Women's gap **+3.5 ± 1.0 dB** overall: larger than the men's, because the source is a scaled man's (no breathier
  closure, which women have: map 04) and the jet / aspiration gains were set on men.
- **Vowels worse than the men's by ≥ 0.5 dB** (+1.9 or more): at women's F0 (~250-500 Hz) the harmonics sample the
  formants sparsely, and any formant error is exposed; the tract scaling is validated on spoken vowels only.
- Consonant classes within ±1.5 dB of the men's gaps (they depend mostly on shapes and timing, which are shared).
- Renders: some phrases may fail or drift in pitch at Q ≈ 2-4 (untested range for IF72 + Q); expect the bench's
  one-pass pitch correction to leave a larger error than the men's.

First a fast run (`runs/w1_fast`, 8 phrases: gap +3.43, pitch 86 % of vowels > 50 cents) to check that the body renders.

**Reading (2026-11-11 02:45; `scoreboard.json`, `table.json`, `pitch.json`; 64 phrases, all rendered).**

| | women: ours / w-w / gap | men (`s1_c2_asp9`): ours / m-m / gap | women − men |
|---|---|---|---|
| all | 12.60 / 9.58 / **+3.02** | 10.62 / 8.03 / +2.59 | +0.43 |
| fit songs 05 11 | +2.58 | +3.12 | −0.54 |
| test songs 15 20 | +3.79 | +2.15 | +1.64 |
| vowel | +1.95 | +1.42 | +0.53 |
| stop | +1.80 | +5.04 | **−3.24** |
| fricative | +6.80 | +6.39 | +0.41 |
| nasal | +1.63 | +2.17 | −0.54 |
| liquid / glide | +4.18 | +3.53 | +0.65 |

- Overall **+3.0 dB: prediction (+3.5 ± 1.0) met**; vowels +0.53 worse than the men's (prediction ≥ 0.5: met);
  fricative, nasal and liquid/glide within ±1.5 dB of the men's gaps (met). **Stops missed — in the other direction:**
  +1.8 vs the men's +5.0. Not explained yet; candidates: the women's labels place stops differently (the release points
  measured on men may fit them better or the two women differ more), or the shorter folds and airways change the
  closing and the burst. Read it before trusting it (two women per song: the reference itself is noisier, w-w 9.6 vs
  m-m 8.0).
- **Pitch fails badly on the woman's body:** ours − her, per vowel: median **−79 cents**, p90 209, **83 % beyond 50
  cents** (men: 27 %). Flat, and flatter the higher the note: −36 cents below 250 Hz, −72 at 250-320, −94 at 320-400,
  **−178 above 400 Hz**. The Q → F0 map is linear in v2 (`qs = f0 / F0_Q1`) and the folds' F0 grows less than Q at high
  Q; the bench's single correction pass (×0.8-1.25) does not catch it. This is the number step 3 asks for ("the
  female-scaled folds hold the women's notes with p90 < 50 cents"): **today p90 = 209**. P3 (the pitch map and repeated
  correction) decides whether a loop fixes it or the IF72 + Q folds cannot reach these notes.
- Everything is un-refitted: the women's table is the standing held-out test (`bench.py run <tag> --women`).
