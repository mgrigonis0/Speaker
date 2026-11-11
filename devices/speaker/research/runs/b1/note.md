# b1 — step 3b-1 of `plan-2026-11-11.md` (revision 2): the singer's breath per note (opened 2026-11-11 03:05)

**Question.** Lung pressure per note, P = P_ref × 2^(s × octaves above 195 Hz) (`score.breath`, `SPEAKER_BREATH_P` /
`_S`): which P_ref and s put our vowels' upper spectrum on the men's, fitted on songs 05 / 11 and judged on 15 / 20 and
on the women un-refitted?

**Prediction (before).** P_ref 7-8 cmH2O (P2: 5.7 → 10 moved 3-5 kHz +8 dB; −3.5 on the fast set → ~7.5). s poorly
identified by the men's 0.8-octave range (p10-p90 147-258 Hz): the grid's s rows differ by < 1 dB in the objective, so
s = 1.0 is declared (published "roughly double per octave"). Test songs: 3-5 kHz vowel balance within ±2 dB of the men;
vowel gap +2.2 → ≤ +1.2 (fast) ; nasals worse by ≤ 1.2 dB.

**Batch.** Grid P_ref {6.5, 7.5, 8.5, 10} × s {0, 1.0}, 32 phrases of the fit songs (full set, songs 05 / 11),
objective = sum over 2-3, 3-5, 5-8 kHz of (median ours − man)² of the vowel balance (`yardsticks.balance`); then the
chosen pair on all 64 men's phrases and the 64 women's.

**Reading (2026-11-11 03:45; `grid.json`; the grid stopped after 5 of 9 points: **prediction missed → stop point S2**).**
Vowel balance re 100-500 Hz, ours − man, median over the 32 fit-song phrases (dB):

| P_ref, s | 0.5-1 | 1-2 | 2-3 | **3-5** | 5-8 | 8-12 | objective (2-8 kHz) |
|---|---|---|---|---|---|---|---|
| off (5.7 constant) | +4.9 | +5.1 | +1.4 | **+1.4** | +2.7 | −2.9 | **11.2** |
| 6.5, 0 | +5.0 | +5.7 | +3.1 | +3.3 | +6.5 | +2.4 | 62.4 |
| 7.5, 0 | +5.1 | +6.1 | +4.7 | +4.4 | +9.4 | +6.5 | 130.7 |
| 8.5, 0 | +5.2 | +6.3 | +6.0 | +5.9 | +11.3 | +9.7 | 197.8 |

- **On the fit songs the 2-8 kHz band is not short: it is already +1.4 dB past the men at 5.7 cmH2O**, and every added
  cmH2O moves it further. The best point is the old constant. P2's −3.5 dB at 3-5 kHz came from the 8-phrase fast set
  (its fit phrases here: +1.4 as well; the full baseline: −1.5), so P2's premise was a small sample.
- **The two men differ more than any setting moves us.** 3-5 kHz at 5.7 cmH2O: vs JLEE −3.1 / −5.1 (songs 05 / 11), vs
  VKOW +5.7 / +2.3 — an 8-9 dB spread between the references (the men's own phrase-to-phrase spread in this band is
  6.1 dB, `y1/tol.json`). One breath setting cannot match both; a per-singer effort is not in the plan.
- What does stand out on every singer and setting: **0.5-2 kHz +3.5 to +7.8 dB** — the band P2 found unmoved (+3.3),
  untouched by pressure here too.
- The ear's 11 "muffled" notes (`listening/s2.answers.json`, `calib1.answers.json`): 5 are about consonants ("s too
  dull and muffled", "m's, n and t are muffled", "p … d … t not produced; overall muffled"), 6 about the whole phrase.
  None names brightness at high pitch.
- So **"muffled" is not the lung pressure** on the data that fits; the candidates left are the 0.5-2 kHz excess (F1 /
  F2 region: damping, piriform / nasal coupling, targets) and the consonants. That is a re-plan of 3b-1, not a fit.
- Code kept, default off (gate green): `score.breath` (`SPEAKER_BREATH_P` 0 = the old 5.7 constant; bench / typed /
  atlas go through it), `b1_fit.py`. `pitch_map2.py` (3b-2) is written and **not run**.
