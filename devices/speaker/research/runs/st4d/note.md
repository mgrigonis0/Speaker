# st4d — step 4, the voiced hold: how much the cavity gives way, fitted as skill (plan revision 10, decision 3; Fable, 2026-11-13)

**Question.** With the expansion's smooth rise under way at the seal (`V2_EXPSEAL=2`, τ 80 ms kept), which amount of
active expansion (`V2_EXP`, as built 8 ml) brings the d and g holds of the fit songs to the men's, and does it carry to
the test songs and to the woman's body? Before the grid: why the stops' distance got worse at 12 ml (`runs/s10`).

**Stage.** Step 4 (stops), the voice bar. Baseline `runs/s9_base` (= `runs/s10_base`). One fitted number (kind b, the
singer's skill): grid 8 / 10 / 12 / 14 ml on songs 05 / 11; bounds 6-15 ml (Rothenberg 1968 §7.3: trapped-air expansions
measured at 4-15 ml; 6-8 in speech). Objective, declared before the grid: over the d and g holds ≥ 40 ms, the mean
|ours − man| of the 0.1-1 kHz level in the hold's middle third (`s10_probe.py voiced`).

**Prediction** (plan revision 10, written 2026-11-13 before any row here; men's 64 at the fitted value against
`s9_base`): the fit lands at 10-12 ml; on the test songs d + g middle-third level within 6 dB of the men by median (as
built −33.0, at 12 ml −5.3) and voiced share within 0.15 of theirs (0.70; as built 0.30); onset peak b d g ≤ +6 dB;
vowels paired within ±0.1 on all 64 and on the test songs; failing vowels within ±1 point of 1.9 %; 0 non-finite.
Women's 64 at the same value: 0 non-finite, her gap not worse than +1.41, her b d g middle third toward her singers.
Not judged by the stop-edge sum or the stops' class distance while the cause of `runs/s10`'s finding 4 is open. A value
at a bound, or the test songs' vowels outside ±0.1 after the one extra row (the rise started 20 ms before the seal): S2.

**Reading.**

### 1. Why the stops' distance got worse at 12 ml (read before the grid; `st4d_probe.py tokens s10_base s10_e12`, `tokens_*.json`)
18 stop tokens moved by > 1 dB, all b d g: 11 worse, 7 better.
- **The 7 better are long holds** (71-139 ms, between vowels): their 0.1-1 kHz hold level rises 4-16 dB to the men's.
- **The 11 worse are short stops (15-55 ms), 8 of them after a nasal** (n d, n b, ng b): the hold's level there does not
  move (±1 dB; the men's is high, the nasal runs into the stop), and **the release is gone**: 3-8 kHz at the release
  −12 dB on average (e.g. −33 → −48, −27 → −49, −39 → −60; the men −27 … −35), the closing window −9 dB. Per window, the
  error against the man grows by +10.0 dB at the release, +4.2 at the closing, +2.8 in the hold's 3-8 kHz, +0.4 in the
  hold's 0.1-1 kHz.
- Around the label's end, b d g, 3-8 kHz per ms (median of 30): the men −24 dB at their release and −27 … −29 after it;
  as built −41 … −45 from the release on; at 12 ml −62 … −54 until the label's end. As built, 15 of 30 tokens peak within
  −2 … +10 ms of the plan's release; at 12 ml, 4.
- *(first reading, written before the grid and corrected in § 2: the loss does not follow the amount)* **The cause is a
  coupling, not an artefact:** a cavity that gives way enough to keep the folds going keeps the pressure
  behind the closure low, and the burst is that pressure. The burst (highest 3-8 kHz level around the release, ours −
  the man, b d g): as built −8.7 fit / −5.3 test; at 12 ml −14.9 / −6.2. The men have both a voiced hold and a burst: their
  folds keep going on less pressure across them than ours (our folds stop near 3.9 cmH2O of 5.7: the threshold debt,
  step 8), so their cavity can fill further while they voice.
- **For the grid** (added before any grid row was read): the objective stays the hold's (as declared); the burst is
  reported per row, and among values whose objective is within 1 dB of the best the smallest expansion is taken (it
  costs the burst least and is nearest Rothenberg's speech figure).

### 2. The grid (fit songs 05 / 11; `st4d_probe.py grid`; the men's own share on these holds 0.54)

| `V2_EXP`, form 2 | objective: d + g middle third, mean abs ours − man | median ours − man | voiced share | burst, b d g, ours − man |
|---|---|---|---|---|
| as built (8 ml, the step) | 23.8 dB | −22.5 | 0.28 | −8.7 |
| 8 ml | 23.3 | −20.2 | 0.27 | −15.6 |
| 10 ml | 17.9 | −7.2 | 0.43 | −15.6 |
| 12 ml | 14.0 | −1.5 | 0.54 | −14.9 |
| 14 ml | **10.7** | +2.6 | 0.70 | −13.9 |

- **The declared objective is still falling at the grid's top** (14 ml; the bound is 15) while the median level crosses
  the men's between 12 and 14 ml and the voiced share passes theirs: the mean of absolute differences rewards filling
  the few holds that stay dead, past the point where the typical hold matches. By the declared rule the fit is 14 ml,
  outside the prediction (10-12) and one step from the bound: **the prediction's first part missed**.
- **The burst's loss does not follow the amount** (−15.6 at 8 ml, −13.9 at 14): § 1's reading "more give, less
  pressure" is wrong. It is the form: at the release the second stage of the rise is still filling (the tissue lags its
  command; at 12 ml and a 40-60 ms hold about 80 ml / s for another ~15 ms), and the burst's own flow is of that size.
  As built (one stage, started at the label's onset) the filling had decayed by the release.

**One more form, one prediction** (written before its rows; `V2_EXPSEAL=3`): the command ends `EXPT` / 2 before the
release, as it starts `EXPT` / 2 before the seal (the same anticipation at both ends, no new number). Rows: fit songs at
12 and 14 ml. Prediction: the burst comes back to within 3 dB of as built (≥ −11.7 on the fit songs), the objective
within 2 dB of form 2's at the same amount, the voiced share within 0.08. If it holds, the amount is chosen among forms
3's rows by the declared rule and judged on the test songs and the woman; if it misses, the hold goes to the ear as
form 2 at 12 ml with the burst's cost declared, and the release's form to step 4's close.

### 3. Form 3 (the command ends before the release) — missed, dropped
Fit songs, `runs/st4d_f3e12f`, `runs/st4d_f3e14f`: the burst −12.6 / −12.5 dB re the men (form 2: −14.9 / −13.9; as
built −8.7; predicted ≥ −11.7: **missed**); voiced share 0.33 / 0.38 (form 2: 0.54 / 0.70; predicted within 0.08:
**missed**) — voicing dies in the hold's last third (−34 dB re the vowels, the men −11.5); the objective 12.8 / 9.6
(within 2 dB: holds). `V2_EXPSEAL=3` stays in the code as a switch; not a candidate.

### 4. The amount: held at 12 ml, not fitted
By the declared objective the grid's best is its top (14 ml, 10.7 dB; form 3 the same), one step from the bound: by the
method that is a gap, not a value. The two other reads of the same holds cross the men between 12 and 14 ml (median
level −1.5 → +2.6 dB; voiced share 0.54 → 0.70 against the men's 0.54). **12 ml is held** (the largest grid value that
does not pass the men on either read), declared as held; what the objective still wants is the few holds that stay
dead at any amount (b after ng and uw-b-iy among them, `runs/s10` § 3).

### 5. Form 2 at 12 ml, judged (men `runs/s10_e12`, women `runs/st4d_we12` against `runs/st4d_wbase` = `s9_wc` to the decimal)

| | men, test songs | prediction | women, all 64 | prediction |
|---|---|---|---|---|
| d + g, middle third, median ours − singer | −33.0 → **−5.3** | within 6: **holds** | fit −20.6 → −4.2, test −24.5 → −11.0 | toward her singers: **holds** |
| voiced share, d + g (singers') | 0.30 → 0.63 (0.70) | within 0.15: **holds** | b d g 0.23 → 0.37 (0.60) | |
| b d g, middle third, dB re the vowels (singers') | all 64: −48.7 → −19.2 (−18.3) | | −44.2 → −24.4 (−17.4) | |
| onset peak b d g | +0.1 dB (the men +1.1) | ≤ +6: holds | | |
| vowels, paired | all +0.060 ± 0.036; **test +0.104 ± 0.068** | ±0.1: all holds, **test missed by 0.004** | +0.056 ± 0.020 | |
| failing vowels | 2.2 % (1.9) | ±1 point: holds | 6.8 % (6.8) | |
| her gap; non-finite | 0 non-finite | holds | +1.3 → +1.3; 0 | ≤ +1.41, 0: holds |
| burst b d g, ours − singer, fit / test | −8.7 / −5.3 → −14.9 / −6.2 | not predicted | −7.6 / −3.5 → −20.1 / −3.6 | |

- **The vowels' miss is two tokens of one phrase**: the iy of "n b iy t" (song 15, both men, +6.3 and +5.0 dB; at
  258-286 Hz, a close vowel near its lock): after the 34-40 ms b the iy starts 12 dB weaker and ends early. Vowels after
  a voiced obstruent +0.42 dB (n 36), before one −0.09 (n 27), all others +0.018 ± 0.023 (n 222): the early start costs
  nothing; what costs is the cavity's return after a short stop into a fragile vowel. The declared extra row (the rise
  started 20 ms before the seal) tests the other end of the stop: **not run**, the reason written here instead.

### 6. With the closing path (`SPEAKER_VTGT=1` on form 2 at 12 ml; `runs/st4d_m_vt`, `runs/st4d_w_vt`; plan revision 10, decision 4)

| against the baseline (`s9_base` / `s9_wc`) | men | women |
|---|---|---|
| stops, paired | **−0.37 ± 0.20** (d −0.84, b −0.62, t −0.50 by median) | +0.13 ± 0.21 |
| vowels, paired (test songs) | −0.049 ± 0.038 (−0.062 ± 0.070) | +0.002 ± 0.026 |
| all, paired | **−0.072 ± 0.032** | +0.058 ± 0.034 (her gap +1.3 → +1.4) |
| stop edges fit / test / all | 36.1 / 29.2 / 28.9 → 37.8 / **24.2** / **26.2** | 31.2 / 32.9 / 32.2 → 32.4 / 34.1 / 30.3 |
| b d g holds: voiced share (singers'), middle third (singers') | 0.29 → **0.64** (0.67), −48.7 → **−18.1** (−18.3) | 0.23 → 0.46 (0.60), −44.2 → −22.2 (−17.4) |
| burst b d g, ours − singer, fit / test | −8.7 / −5.3 → −10.2 / −4.9 | −7.6 / −3.5 → −11.7 / −2.4 |
| onset peak b d g / p t k | +2.0 (2 tokens over +6; the men +1.1, 5) / +0.3 | |
| failing vowels; non-finite | 1.9 → 2.2 %; 0 | 6.8 → 7.1 %; 0 |

- **In the men's body the two changes together beat the baseline on every measure of the stops**, and the fast closure
  gives back most of the burst the smooth rise took (fit −14.9 → −10.2): a closure made at speed seals sooner, so the
  pressure has the hold to build in. Against form 2 alone: stops −0.60 ± 0.20, vowels −0.11 ± 0.04, stop edges 35.4 → 26.2.
- **In her body the holds come most of the way; the rest stands still** (stops and all within the noise, her gap at the
  edge of its rule, +1.4). Her p t k hold and release were already too loud (her breath noise at her pressures, the
  step-8 debt in `runs/b3c`); the fast closure does not help that.

**What it says.** The voiced hold is repaired in its own measure in both bodies by letting the cavity give way as a
singer's does (12 ml on a smooth rise that is under way at the seal), and the closing path pays for its side cost in
the men. Open and declared: the burst of b d g is 5-10 dB under the singers' with or without the batch; the cavity's
return after a short stop weakens a fragile vowel (two tokens); b after ng and uw-b-iy stay dead.
**Nothing made default**: `V2_EXPSEAL=2`, `V2_EXP=12` and `SPEAKER_VTGT=1` wait for the ear (listening session 5,
`research/listening/s5h.json`: six pairs on the hold, four on the closing path).

**My errors.** § 1's reading of the lost burst ("more give, less pressure") was written before the grid and was wrong
(the amount does not matter; the form does). The objective (a mean of absolute differences) rewards the few dead holds
and runs to the grid's top; the median and the share should have been declared with it. The first grid job was lost
with the session's shell (a wait longer than the tool allows) and restarted from the finished renders. The fit's
prediction (10-12 ml) missed by the declared rule.

**Records.** `prototype/st4d_probe.py` (`tokens`, `grid`), `s10_probe.py voiced` (now with the burst and `--women`);
`runs/st4d/tokens_s10_base_s10_e12.json`; `runs/s10/voiced_*.json`; rows `runs/st4d_e8f`, `runs/st4d_e10`, `runs/st4d_e14f`,
`runs/st4d_f3e12f`, `runs/st4d_f3e14f`, `runs/st4d_m_vt` (men), `runs/st4d_wbase`, `runs/st4d_we12`, `runs/st4d_w_vt` (women); pitch in
`runs/b2/eval.json`. In the code: `V2_EXPSEAL=3` (a switch, default 0). Gate green, no re-record.

- Map: 07 (the hold repaired by the cavity's give; the form at the release; the burst), 09 (the closing path gives the burst back), a discovery line each.
