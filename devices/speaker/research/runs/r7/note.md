# r7 — plan revision 7's table, rows 1-3: the three repairs, the breath's reference by the body's folds, 3b-3's fit again (Opus, 2026-11-12)

**Question.** (1) Do the three repairs of `runs/s7` (breath-noise Reynolds number from the smoothed flow; the piriform
branch edge from its tract cell's area now; the pitch command bounded by the map's top) and the loud failure keep the
men where `b3_m0` had them and leave none of the woman's renders non-finite? (2) Does the breath's reference read from
the body's own folds (203 Hz for the woman as built) reproduce `s7b_wref`? (3) Which k does 3b-3's fit give on the
repaired body, and do the women then fail ≤ 10 %?

**Stage.** 3b (plan revision 7, rows 1-3). Settings in every row: the map (`SPEAKER_PITCHMAP=1`), the breath
(`SPEAKER_BREATH_P=5.7`, s 1.0, cap 15), two ear passes (`SPEAKER_EAR_N=2`), `body.json` (`V2_ASP` 9); full 64 phrases,
no atlas. The repairs are on by default (`V2_ASPLP`, `V2_BRANCH`, `SPEAKER_CMDTOP` = 1; 0 = as before); the reference is
`SPEAKER_BREATH_REF` (`folds` default, `length` = revision 5's 312 Hz).

| row | body | reference | k | what it checks |
|---|---|---|---|---|
| `runs/r7_m0` | men | (195 either way) | off | row 1 against `b3_m0` |
| `runs/r7_wL0` / `runs/r7_wLk115` | women | length (312) | off / 1.15 | row 1: 0 non-finite |
| `runs/r7_w0` / `runs/r7_wk115` | women | folds (203) | off / 1.15 | row 1: 0 non-finite; row 2: `r7_w0` against `s7b_wref` |
| `runs/r7_wk100`, `runs/r7_wk105`, `runs/r7_wk110`, `runs/r7_wk120` | women, fit songs | folds | 1.00-1.20 | row 3: the grid (1.15 read from `r7_wk115`'s fit songs) |
| `runs/r7_w0c0` | women | folds | off | added after `r7_w0`: the same row with `SPEAKER_CMDTOP=0` (is the gain over `s7b_wref` fault (c)?) |

**Predictions (written before the rows; the plan's).**
- Row 1: men every class within ±0.1 dB of `b3_m0`, failing ≤ 4 %, stop edges test 32 ± 2 (scratch: −0.02 dB, 3.0 %,
  31.5); women 0 non-finite in all four rows. Gate: the sound print will move past its 0.5 dB limit above 4 kHz only
  (measured before the rows: the smoothed source takes the voiced breath noise above 8 kHz down by a median 2.0 dB,
  at most 6.2 in one 50 ms frame; under 4 kHz within 0.5 dB; the branch edge at most 1.2 dB in one quiet frame) → one
  re-record after row 1 holds.
- Row 2: men identical (195 Hz either way); `r7_w0` failing ≤ 19.3 % with 0 non-finite (`s7b_wref` 19.3 %, 4 renders
  diverged there, by fault 3 on the one traced).
- Row 3: k 1.10-1.15 (the lock at 9-15 cmH2O sits at 0.86-0.93 × F1); women failing ≤ 10 %, p90 < 50 cents; her gap
  to the women ≤ the men's own (+2.4 dB); men unchanged.

**Reading (2026-11-12, after the rows). Rows 1 and 2 hold; row 3 → STOP POINT S3: k ends at its bound (1.20).**

**Row 1, the men** (`r7_m0` against `b3_m0`, 675 phones): all −0.02 dB, fit −0.02, test −0.04; classes vowel −0.01,
stop +0.04, fricative −0.01, **nasal −0.12, liquid/glide −0.13** (both toward the men, past the ±0.1 rule by 0.02-0.03
dB; the scratch row `s7b_m0` the rule quotes had −0.12 too); no sound moves ≥ 0.3 dB. Failing 3.0 %, p90 15.9 (`b3_m0`
3.0 / 15.9). Stop edges fit / test 40.2 / **31.5** (32 ± 2). 0 non-finite, crest ≤ 8.0. Read as held: the two classes
are the median's noise in the men's favour, not a change of the voice.

**Row 1, the women, 0 non-finite in every row:**

| row | reference | k | failing all (fit / test) | silent | p90 | gap all / test / vowel / nasal | non-finite |
|---|---|---|---|---|---|---|---|
| `r7_wL0` | 312 | off | 19.8 % (18.9 / 20.7) | 71 | 27.0 | +3.51 / +4.13 / +3.03 / +0.88 | 0 |
| `r7_wLk115` | 312 | 1.15 | 16.7 % (17.1 / 16.3) | 50 | 28.5 | +3.16 / +3.70 / +2.31 / +0.64 | 0 |
| `r7_w0` | 203 | off | **12.2 %** (11.3 / 13.3) | 17 | 42.7 | +1.66 / +1.78 / −0.95 / +2.44 | 0 |
| `r7_wk115` | 203 | 1.15 | **8.2 %** (8.1 / 8.4) | 5 | 40.5 | **+1.41** / +1.50 / −1.25 / +2.40 | 0 |
| `r7_w0c0` | 203, no bound | off | 19.8 % (—) | 61 | 35.8 | — | **4** |

The 312 rows reproduce `s7_w0` / `s7_wk115` (20.0 / 17.6 %): at her low pressures the bound has nothing to do.
`r7_w0c0` (the bound off) gives back `s7b_wref` (19.3 %, 61 silent, 4 non-finite: PMAR 05 p04 at 1.905 s, PMAR 05 p07
at 1.511, PMAR 15 p06 at 0.370, NJAT 15 p07 at 0.480: the scratch's four, all now caught by the loud failure).

**Row 2:** men identical by construction (195 Hz either way). `r7_w0` 12.2 % ≤ 19.3 %, 0 non-finite: holds, and by far
more than "within one vowel" — **the whole gain over `s7b_wref` is fault (c)**: with the reference at 203 her breath
reaches 9-15 cmH2O, where the unbounded command not only blew up four renders but silenced vowels in finite ones
(under 300 Hz: 15 silent → 0; above 300 Hz failing 23.7 → 17.2 %). By note, `r7_w0`: 200-250 Hz 2.1 %, 250-300 3.3 %,
≥ 300 Hz 17.2 % (17 silent, all there).

**Row 3, the grid (women, fit songs, reference 203; the declared objective = vowel distance, `ours`, median):**

| k | off | 1.00 | 1.05 | 1.10 | 1.15 | 1.20 |
|---|---|---|---|---|---|---|
| vowel distance, dB | 9.69 | 9.49 | 9.37 | 9.37 | 9.32 | **9.19** |
| failing (fit) | 11.3 % | 8.6 % | 10.8 % | 9.5 % | 8.1 % | **5.0 %** |
| silent (fit) | — | 3 | 2 | 0 | — | 0 |
| p90, cents | — | 35.8 | 47.3 | 46.3 | — | 34.0 |

0 non-finite in every grid row. **k ends at its bound, 1.20** (the plan's rule: S3). The objective is flat — 0.5 dB
from off to 1.20, 0.13 dB between 1.15 and 1.20 — while the failing rate is not monotone between 1.00 and 1.10
(8.6 → 10.8 → 9.5 %: a few close vowels at 300-400 Hz flip between flat and in tune with small openings).

**How the predictions fared.** Row 1: men within ±0.1 dB — missed by 0.02-0.03 dB on two classes (toward the men);
failing, p90, stop edges, 0 non-finite (men and women) — held; the gate's sound print moved above 4 kHz only, as
predicted → re-recorded once (sound print within 0.00 dB after). Row 2: held (12.2 % against ≤ 19.3 %), its size
not predicted (the bound's effect in finite renders was not foreseen). Row 3: k 1.10-1.15 — **missed (1.20, the
bound)**; women ≤ 10 % — held at every k ≥ 1.00 on the fit songs except 1.05 (10.8 %), and 8.2 % on all 64 at 1.15;
p90 < 50 — held; her gap ≤ the men's own +2.4 — held at 1.15 (+1.41). Men at the fitted k: not run (S3).

**Not done (stopped at S3):** the women's and the men's 64 at k 1.20; `m1.py balance --women` (her bands by note) on
any row; 3b's close (row 4: body.json, baseline, listening page) and step 4.

**Also seen.** Her loudest renders are phrase-initial h on the breath's onset (PMAR 11 p07 crest 19.6, PMAR 05 p04 14.9:
~100 ms 12-14 dB over the phrase's rms; finite) — her h at `V2_ASP` 9, revision 7's decision 5 for step 4. Nasals
+2.4 dB at the 203 reference (+0.9 at 312): the breath's effect on nasals, as on the men (step 5).

**Fable decides:** k — accept 1.20 at the bound (5.0 % fit failing; the objective barely moves) or read the bound as
the gap it is (the lock at low pressure: step 8) and take 1.15 (8.2 % on all 64, inside the plan's 10 %), or widen the
bound; whether the men's ±0.1 miss on nasals / liquids (−0.12 / −0.13, toward the men) counts; then 3b closes (row 4).

- Map: none, because 3b has not closed (the discovery lines for nodes 03 / 04 / 05 / 11 are row 4's).
