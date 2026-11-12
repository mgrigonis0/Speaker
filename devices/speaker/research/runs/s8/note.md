# s8 — stop point S3 after 3b-3's second fit: k at its bound, and the men's ±0.1 (Fable, 2026-11-12)

**Question.** `runs/r7` left two things: k ends at its bound (1.20) on the women's fit songs, and two of the men's
classes moved 0.12 / 0.13 dB against a ±0.1 rule. Does 1.20 hold on the judge songs and on the men, what does the
bound hide, and are the two class moves a change of the voice?

**Stage.** 3b, stop point S3. Decisions: plan revision 8 (`research/plan-2026-11-11.md`).

**How.** Nothing in the body changed; gate green (commit `292361e`). The rows `runs/r7` did not run, with `bench.py`
as it is (the map, the breath 5.7 / s 1.0 / cap 15 with the folds' reference, two ear passes, `HB_EAR=0`, 64 phrases,
no atlas): `runs/s8_wk120`, `runs/s8_wk115` (women), `runs/s8_mk120`, `runs/s8_mk115` (men), and one diagnostic row
past the bound, `runs/s8_wk130` (not a candidate value). Vowel by vowel: `prototype/s8_probe.py vowels` (b2_eval's rule, paired between two
rows, with the opening each render recorded; `vowels_*.txt`). Per token: `s8_probe.py paired` on the stored tables
(`paired.txt`). Her bands: `m1.py balance s8_wk115 / s8_wk120 --women`. Renders are deterministic: `s8_wk115`
reproduces `r7_wk115` to the decimal (scoreboard, failing 8.2 %, p90 40.5), `s8_wk120`'s fit songs `r7_wk120`. Pitch:
`runs/b2/eval.json` (keys `s8_*`). The rows' renders are not kept.

**Prediction.** For the four missing rows, revision 7's row 3 (women ≤ 10 %, p90 < 50, her gap ≤ +2.4 dB, men
unchanged). For `s8_wk130` none was written before the row (my omission): it is read as a description only.

**Reading.** Sections 1-2; decisions in plan revision 8.

## 1. k: what 1.20 buys over 1.15

**The women, 64 phrases** (425 vowels; fit songs 222, test songs 203):

| k | failing all (fit / test) | silent | p90 | vowel distance fit / test, dB | gap all / test / vowel / nasal | vowels opened; over half-way |
|---|---|---|---|---|---|---|
| off (`r7_w0`) | 12.2 % (11.3 / 13.3) | 17 | 42.7 | 9.69 / — | +1.66 / +1.78 / −0.95 / +2.44 | 0 |
| 1.15 | **8.2 %** (8.1 / 8.4) | 5 | 40.5 | 9.32 / 9.44 | **+1.41** / +1.50 / −1.25 / +2.40 | 78 (18 %); 1 |
| 1.20 | 6.4 % (5.0 / **7.9**) | 4 | 35.6 | 9.19 / 9.42 | +1.36 / +1.43 / −1.38 / +2.37 | 92 (22 %); 5 |
| 1.30 (diagnostic) | 4.2 % (2.7 / 5.9) | 2 | 26.1 | 9.21 / 9.48 | +1.34 / +1.39 / −1.31 / +2.37 | 116 (27 %); 11, 3 all the way |

0 non-finite in every row.

- **The fit songs' gain at 1.20 does not carry to the judge songs.** Fit: 18 → 11 failing vowels (−7); test: 17 → 16
  (−1). The vowel distance on the test songs: 9.44 → 9.42.
- **The declared objective cannot tell 1.15, 1.20 and 1.30 apart.** Median vowel distance, fit songs, 1.15 → 1.20:
  −0.13 dB, 95 % interval −0.43 … 0.00 (bootstrap over the 139 tokens); 1.20 → 1.30: +0.03 (−0.12 … +0.25). It does
  tell the opening from none: off → 1.15 −0.37 (−0.74 … −0.02). The paired mean keeps falling by about 0.1 dB a step
  (1.15 → 1.20: −0.14 ± 0.06 fit, −0.14 ± 0.06 test; 1.20 → 1.30: −0.06 ± 0.06, −0.11 ± 0.06), carried by 8-12 tokens.
  The grid's failing between 1.00 and 1.15 (19 / 24 / 21 / 18 of 222) shows the rate's own noise: about ± 3 vowels.
- **Failing falls all the way, and past the bound** (35 / 27 / 18 of 425): there is no interior optimum to find inside
  what people do.

**What the bound hides: the lock in lines sits deeper than on held vowels, at her top notes too.** Failing by note
and vowel type at k 1.15 / 1.20 / 1.30 (close = iy ih uw uh):

| note | close vowels: n, failing | the others: n, failing |
|---|---|---|
| < 250 Hz | 17: 1 / 1 / 1 | 36: 0 / 0 / 0 |
| 250-300 | 24: 2 / 1 / 2 | 69: 2 / 2 / 2 |
| 300-350 | 35: 3 / 3 / 2 | 93: 2 / 2 / 2 |
| 350-400 | 16: 1 / 0 / 0 | 60: 1 / 1 / 1 |
| **400-450** | 17: **13 / 11 / 5** | 42: 4 / 4 / 0 |
| ≥ 450 | 6: 4 / 1 / 1 | 10: 2 / 1 / 2 |

- At 400-450 Hz (her breath: 11-12.6 cmH2O) the vowels that still fail at k 1.20 stand at F1 / note 1.19-1.25
  (`vowels_wk115_wk120.txt`); at k 1.30, at F1 / note 1.30-1.34, ten of them sing in tune (iy, ih, uw, ow, ey; opened
  0.1-0.4 of the way). So in lines the lock sits near **0.77-0.80 × F1** there; the held map gave 0.88-0.90 at these
  pressures (revision 7's prediction of k 1.10-1.15 came from it), and people sing at about 0.9-1.0 × R1 (Joliveau 2004,
  Henrich 2011). Revision 7 read the bound as the lock *at low pressure*; it is the lock's depth in lines at any of her
  pressures.
- Below 400 Hz k has done its work at 1.15 (close vowels 7 of 92 failing, the others 5 of 258).
- **A second residue that k does not touch** (the same at every k): five vowels (ih / ah at 206-331 Hz), 115-447
  cents sharp, with F1 / note 1.87-2.22 — the note's second harmonic on F1 (`runs/s2b` found the same zone on the men:
  note / F1 0.45-0.55, sharp) — and two ih at 266 / 309 Hz (F1 / note 1.72 / 1.48, 198 / 52 cents sharp).

**The men** (`r7_m0` → k 1.15 / 1.20): 1 / 2 of 488 vowel targets open (JLEE 05 p05 ii at 335 Hz, 0.05 / 0.07 of the
way; VKOW 11 p02 ii at 294 Hz, 0.01); the scoreboard is `r7_m0`'s in every class to two decimals (10.38, gap +2.35;
stops' tokens identical, so the stop edges were not run again); failing 3.0 → 2.7 % (silent 1 → 0), p90 15.9 → 16.3.
Unchanged at either k.

**Her bands by note** (read and report; `balance_women.json` of `s8_wk115`, re 100-500 Hz, ours − the singer, dB;
her own note bands, because `m1.py`'s are the men's and 342 of her 437 tokens fall in its top band):

| note | n | 0.5-1 | 1-2 | 2-3 | 3-5 | 5-8 | 8-12 kHz |
|---|---|---|---|---|---|---|---|
| < 270 Hz | 95 | +4.0 | +7.5 | +5.8 | +5.7 | +1.5 | +3.7 |
| 270-330 | 138 | +1.1 | +3.3 | +3.8 | +4.1 | +2.8 | +3.1 |
| 330-400 | 127 | −2.2 | −2.4 | 0.0 | +0.8 | +4.0 | +0.1 |
| 400-470 | 63 | +1.8 | −2.9 | −1.9 | −1.6 | +5.9 | −0.2 |
| ≥ 470 | 14 | +2.0 | −3.1 | +6.5 | +4.2 | +6.5 | +5.9 |
| slope, dB / octave | | −5.9 | −13.0 | −6.4 | −3.1 | **+6.1** | −2.7 |

All medians inside the women's own spread (p75 of singer 2 − singer 1: 6.8-12.7 dB). 5-8 kHz rises with her note
(re 0.5-2 kHz: +13.6 dB per octave, +6 to +9 dB above 400 Hz): the breath noise at 12-15 cmH2O with `V2_ASP` 9 —
step 4's re-read. Her notes under 270 Hz stand 4-7.5 dB over the singers from 0.5 to 5 kHz: not traced. k 1.20 moves
the cells under 400 Hz by at most 0.7 dB and those above by up to 2 dB (3-5 kHz at 400-470 Hz: −1.6 → +0.5).

## 2. The men's nasal −0.12 / liquid −0.13 (`b3_m0` → `r7_m0`)

The rule compared two class medians. Per token, paired (`paired.txt`):

| class | n | difference of medians (95 %) | paired mean | tokens moved > 0.3 dB | > 1 dB |
|---|---|---|---|---|---|
| vowel | 283 | −0.01 (−0.10 … +0.12) | −0.003 ± 0.007 | 5 | 0 |
| stop | 85 | +0.03 (−0.08 … +0.07) | 0.000 ± 0.003 | 0 | 0 |
| fricative | 112 | −0.02 (−0.20 … +0.07) | −0.002 ± 0.005 | 0 | 0 |
| nasal | 108 | −0.11 (−0.22 … +0.05) | **−0.082 ± 0.015** | 11 (all toward the singer; largest 0.54, on n) | 0 |
| liquid / glide | 87 | −0.13 (−0.13 … +0.07) | **+0.009 ± 0.005** | 0 | 0 |

- **Liquids did not move**: no token by more than 0.3 dB; −0.13 is what a median does when two tokens near the middle
  swap places.
- **Nasals did move, a little**: 0.08 dB on average, 11 of 108 tokens, all closer to the singer. A real effect of the
  repairs (which of the two: not traced), under the rule's ±0.1 when read on the tokens.
- For scale: one opened vowel target (`r7_m0` → `s8_mk115`) moves no class median at all.

## How the predictions fared
- Women at 1.20: ≤ 10 % — held (6.4 %; test songs 7.9); p90 < 50 — held (35.6); her gap ≤ +2.4 — held (+1.36).
- Men unchanged — held at 1.15 and 1.20.
- `r7`'s reading of the two class moves ("the median's noise") — right for the liquids, wrong for the nasals.
- Revision 7's k 1.10-1.15 "because the lock at 9-15 cmH2O sits at 0.86-0.93 × F1" — the value holds by decision, the
  reason missed: in lines the lock is deeper.

## Not done
- The 64-phrase rows at k 1.00-1.10 (only their fit songs exist, `runs/r7_wk100` … `110`).
- Why the lock is deeper in lines than on held vowels (neighbours lowering F1 during the vowel, or the note arriving
  from below): not traced; step 8.
- Which repair moved the men's n; her bright low notes (< 270 Hz).
- No listening: nothing here was heard.

## Sources
- Joliveau, Smith & Wolfe 2004, Nature 427: 116; Henrich, Smith & Wolfe 2011, JASA 129: 1024 (R1 : f0 tuning; as cited
  in `runs/b3/note.md`, not read again).

- Map: none, because 3b has not closed (the lock's depth in lines goes into node 04 with row 4's discovery lines).
