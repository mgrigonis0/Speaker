# m2 — step 3b of `plan-2026-11-11.md` (revision 4): the one body batch on "muffled" (opened 2026-11-11 14:45)

**Question.** With the tract's wall loss at the in-vivo value, does the singer's adduction put 2-5 kHz on the men
without raising 0.5-2 kHz?

**Parts.**
- (a) `V2_BL` (visco-thermal factor of the walls), kind c, calibrated on Hanna 2016 Table II, men, closed glottis
  (45 ± 5 / 60 ± 15 / 65 ± 20 / 75 ± 25 Hz), **with our lip radiation lossless** (their lips were sealed on the
  impedance head). Grid 2.0 / 2.25 / 2.5 / 2.75 / 3.0, bounds 2-3. Checks not fitted on: ii B1 70 ± 15 (Fujimura &
  Lindqvist 1971); voiced B1 / B2 (`m1.py bw`) against Hanna's phonating 85 ± 30 / 90 ± 25; gate `tube` unchanged.
- (b) `A_ADD` (rest glottal area at full adduction), kind b, fitted with (a) fixed: grid 0.045 / 0.035 / 0.028 /
  0.022 on the 32 fit phrases (songs 05 / 11), target the vowel medians of 2-3 and 3-5 kHz re 100-500 Hz (ours −
  man); bounds 0.015-0.05. Judged on songs 15 / 20 and the women un-refitted.

**Prediction (written first, revision 4).** `V2_BL` 2.5; `A_ADD` 0.028-0.035. Test songs' vowels, ours − man re
100-500 Hz: 2-3 and 3-5 kHz within ±2 dB (now −0.9 / −2.6); 1-2 kHz +3.0 → +1.5…+3.0; 0.5-1 kHz +4.1 → +3.0…+3.6
(not cured); A1−A3 +4.6 → ≤ +2.5; H1−H2 within ±2. 5-8 kHz +1.1 → −3…−6 and 8-12 kHz −7.5 → −14…−18 (worse: breath
noise, `V2_ASP`'s debt, untouched).

**Kept when.** (a) on its own criteria. (b) when the 2-5 and 1-2 kHz lines hold on the test songs, the test songs' gap
is not worse and the women's gap not wider by > 0.3 dB. The ear has the last word on both (two pair sets on the 3b
page). (b) failing or at a bound: `A_ADD` back to 0.05.

**Reading (2026-11-11 15:00-16:05; `m2_fit.py`, `closed_bw.json`, `bw_*`, `fit.json`, `judge.json`, `women.json`,
`women_board.json`; scoreboards `runs/m2_base` (= `s1_c2_asp9`, change 0.00) and `runs/m2_bl`).
(a) met its own criteria; (b) missed: the adduction is not identified by the men, and tightening it lifts 1-2 kHz
with 2-5. Prediction missed on both numbers (`V2_BL` 2.25, not 2.5; `A_ADD` best near 0.045, not 0.028-0.035).
No default changed: (a) waits for the ear (its scoreboard is not better), `A_ADD` stays 0.05. "Muffled" → step 8.**

(a) Closed glottis, lips lossless (Hanna's condition), B1 / B2 / B3 / B4, Hz:

| `V2_BL` | ah (neutral: Hanna's vowel) | aa | ii | uu |
|---|---|---|---|---|
| 1.25 | 30 / 34 / 16 / 40 | 27 / 27 / 18 / 41 | 50 / 32 / 29 / 50 | 34 / 49 / 27 / 32 |
| 2.0 | 42 / 52 / 26 / 64 | 39 / 42 / 29 / 66 | 67 / 50 / 45 / 80 | 45 / 76 / 43 / 50 |
| **2.25** | **46 / 58 / 29 / 72** | 43 / 47 / 32 / 74 | 72 / 56 / 51 / 90 | 49 / 85 / 48 / 56 |
| 2.5 | 50 / 64 / 32 / 80 | 47 / 52 / 36 / 83 | 77 / 63 / 56 / 100 | 52 / 94 / 54 / 63 |
| 3.0 | 58 / 77 / 38 / 97 | 54 / 62 / 43 / 100 | 87 / 76 / 68 / 122 | 59 / 113 / 64 / 75 |

- **2.25** on the neutral shape: 46 / 58 / 72 against 45 ± 5 / 60 ± 15 / 75 ± 25; ii B1 72 (F & L ~70, not fitted).
  B3 29 against 65 ± 20 at every value that keeps B1 (one factor on the √f law cannot give Hanna's flat widths): debt.
- Voiced (`m1.py bw`, with radiation): 1.25 → 2.25: aa B1 / B2 50 / 70 → 70 / 90, ii 80 / 70 → 90 / 100, uu 60 / 80 →
  80 / 110: inside Hanna's phonating 85 ± 30 / 90 ± 25. Gate `tube` unchanged (its radiation path is untouched).

(b) Vowel balance, ours − man re 100-500 Hz, median over vowel tokens (fit songs 05 / 11, 184 tokens):

| tag | `V2_BL` / `A_ADD` | 0.5-1 | 1-2 | 2-3 | 3-5 | 5-8 | 8-12 | obj (2-3² + 3-5²) |
|---|---|---|---|---|---|---|---|---|
| m2_base | 1.25 / 0.05 | +4.8 | +4.5 | −0.4 | −0.6 | +1.2 | −7.0 | **0.5** |
| m2_bl | 2.25 / 0.05 | +4.0 | +3.0 | −1.5 | −2.6 | −2.9 | −10.8 | 9.2 |
| m2_a045 | 2.25 / 0.045 | +4.2 | +3.6 | −0.6 | −1.6 | −2.5 | −11.1 | 2.8 |
| m2_a035 | 2.25 / 0.035 | +4.3 | +5.2 | +1.8 | +0.9 | −0.1 | −9.2 | 4.1 |
| m2_a028 | 2.25 / 0.028 | +4.3 | +5.7 | +3.5 | +3.0 | +0.3 | −7.9 | 21.1 |
| m2_a022 | 2.25 / 0.022 | +4.3 | +5.7 | +4.9 | +4.9 | +1.7 | −3.7 | 47.9 |

Test songs 15 / 20 (196 tokens), same measure:

| tag | 0.5-1 | 1-2 | 2-3 | 3-5 | 5-8 | 8-12 |
|---|---|---|---|---|---|---|
| m2_base | +2.6 | +1.9 | −1.4 | **−4.1** | +0.8 | −7.8 |
| m2_bl | +1.8 | +0.7 | −2.1 | −6.2 | −3.3 | −11.7 |
| m2_a045 | +2.1 | +1.1 | −1.4 | −5.6 | −2.6 | −10.9 |

- **The 2-5 kHz target is not one number.** On the fit songs the baseline sits on the men at 2-5 kHz (−0.4 / −0.6);
  on the test songs it is 4 dB short at 3-5. `m1`'s −0.9 / −2.6 over all 64 phrases was the average of the two. The
  references disagree by more than the effect being fitted (b1 already: two men 8-9 dB apart above 2 kHz).
- Tightening the adduction lifts 1-2 kHz as much as 2-5 (+2.7 dB at 1-2 from 0.045 to 0.028): it cannot take the
  0.5-2 kHz offset down. The question's answer is **no**.
- The fit's best point with (a) is between 0.045 and 0.035 (~0.04), next to the default 0.05 and above the predicted
  range; it gains nothing over the baseline anywhere. **(b) fails: `A_ADD` stays 0.05.**

Scoreboard, men, 64 phrases (`bench.py diff s1_c2_asp9 m2_bl`), (a) alone:
- all +2.6 → +2.6; fit songs −0.06; **test songs +0.06 (worse)**; vowels +0.17 worse (iy +0.6, l +1.5), nasals −0.50
  better (ng −1.3, n −0.5), uw −0.6, r −0.5.
- **Stop edges** (`stop_edges.py`, full): test songs **28.8 → 32.9 dB**, fit 37.7 → 39.6 (worse: the lower glottal flow
  and the extra loss take breath noise out after p t k).
- Women un-refitted (`V2_BODY=female`, 64 phrases): gap +3.02 → +3.18 (+0.16, inside 0.3); vowels +1.95 → +2.43,
  liquids +4.18 → +4.90 worse; nasals +1.63 → +1.29 better. Balance moves the same way as the men's (all bands −1.1 to −2.4).

**What it means.**
1. **The wall loss ×1.8 is the measured physics** (Hanna's widths with their lips sealed, F & L's close vowel, the
   phonating widths), but the bench does not reward it: it takes 0.5-2 kHz ~1 dB toward the men and 2-12 kHz 2-4 dB
   away, and costs the stop edges 4 dB at unchanged gains. Revision 4 said (a) is kept on its own criteria; the plan's
   general rule ("kept only if it improves the held-out men and the test songs") says not. **Not made default:** the
   switch is set in the 3b listening page as one pair set (old vs `V2_BL` 2.25); the ear decides. If the ear takes it,
   `V2_ASP` / jet gains are re-read on it in steps 4 / 6 as planned.
2. **The adduction is the slope's control** (s3) but the men cannot set it: their 2-5 kHz depends on the song set by
   4 dB. It returns with styles (effort, pressed / breathy) in step 8, against a measured flow (EGG / flow masks), not
   against a balance.
3. **The cap holds:** this was the one body batch after `m1`; it missed. "Muffled" (the +2.6…+4.8 dB at 0.5-1 kHz, the
   pulse closing ×1.9 fast) waits for step 8 with the fold question. Next: 3b-2 → 3b-3 → listening page → step 4.

- Code: `v2.py` gains `V2_AADD` (default 0.05: no change) and `impulse(rad=False)` (lossless radiation, measurement
  only); `prototype/m2_fit.py`, `prototype/s3_probe.py`. Gate green, nothing recorded.
- Map: overview none, because no part's model changed (defaults unchanged) · nodes 04 (rest gap sets the slope; not
  identified by the men), 06 (wall loss ×1.8 matches Hanna with lips sealed; B3 short; not default) · parameters / DATA
  none, because no number in force changed
