# p3 — step 2, probe P3 of `plan-2026-11-11.md`: can the folds hold the notes? (2026-11-11 03:55-04:15)

**Question.** v2 commands pitch with one tension factor Q = f0 / `F0_Q1` (masses ÷ Q, stiffnesses × Q), calibrated
at one note; the bench corrects it once, open loop. How does F0 follow Q, pressure and vowel, and does repeating the
correction converge (plan: median ≤ 10 cents, p90 ≤ 35, < 5 % of vowels > 50 cents off)? Men and the woman's body.

**Prediction (plan).** Repeated correction converges on the men; the woman's body is the open question (step 3:
"the female-scaled folds hold the women's notes with p90 < 50 cents").

**Reading.**

**1. The map** (`prototype/pitch_map.py`, `map_male.json`, `map_female.json`; held aa / ii / uu, 0.7 s):
- F0 grows **much slower than Q** and saturates: male, 5.7 cmH2O, /a/: Q 1 → 166 Hz (target 173), Q 2 → 285 (346),
  Q 2.5 → 327 (432), Q 3.2 → 345 (554). **/i/ tops out at ~270-300 Hz** (its F1 region: the tract's load holds the
  folds), /u/ ~300. At Q 3.2 several runs break into another regime (detections at 880-1225 Hz).
- Pressure raises F0: 10 cmH2O adds +100-300 cents at low Q and lifts the ceiling a little (/a/ Q 3.2: 450 Hz).
- The female body behaves the same (her shorter tract barely helps: /i/ ~275-315 Hz at the top).
- So the linear command is right only near Q = 1; the bench's single ×0.8-1.25 pass could never reach most notes.

**2. Three correction passes** (`HB_PITCHFIX_N=3`, fast sets; runs `runs/p3_fix3`, `runs/p3_fix3_p10`, `runs/p3_fix3_w`,
`runs/p3_fix3_w_p10`; `pitch_eval.py`, `eval.json`; ours − the singer's own track
per vowel):

| | measured | median | \|.\| median | p90 | > 50 cents | silent vowels | **failing (> 50 or silent)** |
|---|---|---|---|---|---|---|---|
| men, 1 pass (baseline) | 58 / 58 | −16 | 22 | 90 | 31 % | 0 | 31 % |
| **men, 3 passes** | 55 / 58 | −2 | 3 | 25 | 4 % | 1 | **5 %** |
| men, 3 passes, 10 cmH2O | 58 / 58 | +1 | 2 | 15 | 9 % | 0 | 9 % |
| women, 1 pass | 50 / 54 | −72 | 72 | 167 | 84 % | — | 84 % |
| **women, 3 passes** | 42 / 54 | −5 | 6 | 34 | 2 % | **11** | **22 %** |
| women, 3 passes, 10 cmH2O | 45 / 54 | −1 | 2 | 25 | 9 % | 10 | 26 % |

- **Men: converges**, at the line (5 %; the one silent vowel is an /i/ at 286 Hz). Prediction met.
- **Women: converges where the folds can reach — and falls silent where they cannot.** The vowels that stop voicing
  are her notes at **330-430 Hz** (7 of 8 dropped in the 3-pass run; /i/ and /o/ first): pushing Q up stops the
  IF72 folds oscillating. Higher lung pressure does not rescue them (10 silent at 10 cmH2O).
- The measured-only numbers (p90 34) would pass the plan's criterion; **counting the silent notes, the woman's body
  fails it (22-26 % of vowels).**

**Named cause.** The pitch error has two parts: (a) the command map is linear while the folds' F0 is strongly
sublinear and vowel-dependent — a loop (here three open-loop passes) removes it wherever the note is reachable;
(b) **IF72 + Q has a ceiling near 300-350 Hz** (lower on /i/), set by the folds' dynamics with the tract load; above it
the folds stop. Women sing above it. This is the evidence for step 3.

Nothing changed in the defaults (`HB_PITCHFIX_N` = 1, `HB_P0` = 5.7).
