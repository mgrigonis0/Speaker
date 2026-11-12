# s9 — stop point S2 after batch st4-a: the clock, the path into the wall, the control rate (2026-11-12 21:50 – 2026-11-13 01:30)

Started by Fable 5.2 at stop point S2; finished by Opus 5.5 at the user's word (2026-11-13 00:13: "fable limit ran out,
so continue with opus"): rows from `s9_c_e` on, the reading, and plan revision 9 were written by Opus.

**Question.** `runs/st4`: contact at the path's peak speed (st4-a) improved the stop edges on the judge songs
(31.5 → 26.5) while the voiced closing edge got louder (d fit +13 → +24 dB) and the vowels moved (−0.13 dB paired).
Three things to decide: is contact at peak speed step 4's design; do finer control frames come first; which pairs go to
the ear. Two readings of the voiced closing were left unrun (a: the contact falls late at 10 ms frames; b: an impact).

**Stage.** Step 4 (stops), stop point S2. Probe `prototype/s9_probe.py`: every variant is patched in memory; the rows
are the bench's own tools on those renders (`HB_EAR=0`: the recognizer, newly installed by setup, is not part of any
row compared here).

**Found while reading the code, before any row (measured, no prediction):** every caller builds the plan at
`v2.CPS` = 100.227 frames / s (1760 samples) and called `v2.synth` without `cps`, whose default was 100 (1764 samples per
frame). **The sound ran 0.227 % behind the plan and the singer's labels**: 2.3 ms per second of render. At the 87 stops of
the men's 64 the lag is 3.6 ms in the median, 8.3 at the 90th percentile, 15.7 at most, against 15 ms stop-edge windows.
`s9_probe.py lag` (one phrase, with and without the rate passed): 5.9 ms at 2.5-3.5 s. Since R36 (v2), in the bench, the
gate, the atlas and typed text alike.

**Variants** (`s9_probe.py`, environment): `S9_CLOCK=1` the frame rate passed; `S9_VT=1` st4-a as coded; `S9_VT=2` the
same command but the body stops at its target (path share min(e × ext, 1)); `S9_VT=3` as 2 with the gesture time
stretched so that the 10-90 % of the path the body does travel takes the EMA's measured time (min-jerk arithmetic, no
new number); `S9_X=4` frames of 2.5 ms; `S9_EXP=1` the active expansion's target smoothed by a 20 ms raised cosine
(probe only: 20 ms is hand-picked to test a cause, not a design).

**Prediction** (written before any row ran, 2026-11-12 22:20; item 5 added after rows `s9_m0`, `s9_c`, `s9_v1` and
before any `S9_EXP` row):
1. Harness: `s9_m0` (no patch) = `b3c_m` and `s9_v1` = `st4a_m`, to the decimal.
2. The clock (`s9_c` against `s9_m0`): the voiced closing falls (d, fit, +13 → ≤ +10 dB); stop edges, test songs,
   31.5 → 29.5-31.5; vowels paired within ±0.1 dB.
3. The voiced closing's rise under st4-a is reading (a), not an impact and not the hold's posture: at 2.5 ms frames
   with the clock, d's closing (fit) with `S9_VT=1` within 6 dB of the same row without it; the clamp (`S9_VT=2`) moves
   d's closing by < 3 dB against `S9_VT=1` at equal frames.
4. The EMA-consistent path (`S9_VT=3`, clock on) keeps at least half of st4-a's gain on the judge songs (stop edges test
   ≥ 2.5 dB better than `s9_c`), vowels paired within ±0.1 dB of `s9_c`.
5. The transient at voiced onsets is the expansion's switch-on: with the target smoothed (`S9_EXP=1`) and the clock on,
   the onset peak falls to the men's at dh / v / b / d / g (median ≤ +6 dB; dh tokens over +6: 9 of 10 → ≤ 3), and
   st4-a's voiced closing (d, fit) comes back within ±6 dB of the men.

**Reading.**

Rows, men's 64 (`runs/s9_m0`, `runs/s9_v1`, `runs/s9_c`, `runs/s9_c_v1`, `runs/s9_c_v2`, `runs/s9_c_v3`, `runs/s9_c_e`,
`runs/s9_c_v2e`, `runs/s9_cx`) and women's 64 (`runs/s9_wc`, `runs/s9_wc_v3`); `runs/s9_base` = the men's 64 from the
code after the fix, no patch (the new baseline):

| row | clock | path | expansion | frames | stop edges fit / test / all | d closing fit / test | vowels paired vs | failing vowels |
|---|---|---|---|---|---|---|---|---|
| `s9_m0` | off | as built | step | 10 ms | 40.2 / 31.5 / 34.2 | +13 / +2 | (= `b3c_m`) | 2.7 % |
| `s9_v1` | off | st4-a | step | 10 | 35.3 / 26.5 / 29.9 | +24 / +16 | (= `st4a_m`) | |
| `s9_c` | **on** | as built | step | 10 | 36.1 / **29.2** / **28.9** | **−1 / −4** | −0.062 ± 0.025 vs `s9_m0` | **1.9 %** |
| `s9_c_v1` | on | st4-a | step | 10 | 33.3 / 23.3 / 23.4 | +12 / +14 | −0.106 ± 0.038 vs `s9_c` | |
| `s9_c_v2` | on | st4-a, stops at the wall | step | 10 | 33.4 / 20.9 / 21.8 | +11 / +11 | −0.001 ± 0.003 vs `s9_c_v1` | |
| `s9_c_v3` | on | as v2, EMA's times | step | 10 | 32.6 / 25.3 / 23.4 | +8 / +8 | −0.094 ± 0.033 vs `s9_c` | 1.6 % |
| `s9_cx` | on | as built | step | **2.5** | 36.5 / 28.0 / 30.8 | −4 / −11 | +0.003 ± 0.031 vs `s9_c` | 1.6 % |
| `s9_c_e` | on | as built | **smooth** | 10 | 44.5 / 38.7 / 40.1 | −16 / −15 | | |
| `s9_c_v2e` | on | as v2 | smooth | 10 | 37.3 / 24.5 / 24.8 | −5 / +1 | | |
| women `b3c_w` | off | as built | step | 10 | 32.7 / 34.3 / 29.1 | | | 8.2 % |
| women `s9_wc` | on | as built | step | 10 | 31.2 / 32.9 / 32.2 | −10 / −10 | −0.148 ± 0.029 vs `b3c_w` | 6.8 % |
| women `s9_wc_v3` | on | as v2, EMA's times | step | 10 | 32.8 / 29.2 / 27.5 | −10 / +2 | −0.059 ± 0.018 vs `s9_wc` | 7.1 % |

1. **Harness: holds.** `s9_m0` = `b3c_m` and `s9_v1` = `st4a_m`, every class and phone to the decimal.
2. **The clock: holds** (test 29.2 is 0.3 dB better than the range), **and it is step 4's largest gain so far**, in both
   bodies and in pitch: men stop edges all 34.2 → 28.9, d's closing (fit) +13 → −1 (11 tokens better / 6 worse by > 3 dB),
   release edges of b d g 2-8 dB closer, vowels −0.06 dB paired, all classes ±0.06, failing vowels 2.7 → 1.9 % (the ear's
   two passes now listen where the note is); women: her gap +1.41 → +1.31, every class paired better or within ±0.04,
   stop edges fit / test 32.7 / 34.3 → 31.2 / 32.9, failing 8.2 → 6.8 %, 0 non-finite. Where it moves the wrong way: g's
   closing on the men's test songs (+1 → −22, two tokens) and t's closing (3 better / 9 worse): quiet now where they had
   sat on the men by being late. **Every number since R36 was measured on a sound 0.23 % slow against its own plan.**
3. **Reading (a) is not it; neither is the posture.** With the clock on, st4-a still lifts d's closing (−1 → +12 fit);
   the clamp (`S9_VT=2`) moves it ≤ 1 dB and the vowels by −0.001 ± 0.003: the twice-as-far posture inside the
   closure is not heard. The 2.5 ms row with st4-a was dropped (the session's environment restarted once) once item 5
   named the cause. Clamp half: holds; frames half: not run.
4. **The EMA-consistent path keeps more than half of st4-a's gain on the men: holds** (test 29.2 → 25.3, all 28.9 →
   23.4; vowels −0.094 ± 0.033, inside ±0.1 just; failing 1.6 %). The clamp alone keeps all of it (test 20.9) with an
   approach about twice the measured speed. **The women:** test 32.9 → 29.2, all 32.2 → 27.5, her d on the judge songs
   34 → 7 dB of error; but fit 31.2 → 32.8, b's fit closing +38 (two tokens: item 5's transient) and her t worse
   (40 → 50 test: her hold and release are already +8 to +12 dB too loud — her breath noise at her pressures, the step-8
   debt in `runs/b3c`). Stop class paired +0.11 ± 0.20: no change outside the noise; her gap +1.32 (unchanged).
5. **The transient: holds — and it was propping up dead holds.** Onset peak within ±12 ms re the level 15-30 ms before
   (`s9_probe.py click`), median over tokens: the men +1.1 (b d g), +1.6 / +2.8 / +6.1 (v / dh / z); ours, step
   expansion, +3.3 (b d g as built), **+14.5** (st4-a), dh **+26.3** (9 of 10 over +6), z +14.5, v +7.1; smoothed:
   b d g −0.3 / +3.4 (st4-a), dh +2.0 (1 of 10), z +2.3, v −10.8; d's closing under st4-a +11 → −5 (fit) / +1 (test).
   On 8 phrases with the expansion off (`V2_EXP=0`, st4-a): +15.5 → +4.0. **The active expansion (R39) switches on as a
   step in its volume rate at the label's onset**, before or as the cavity seals, and the pressure step radiates through
   the not-yet-sealed mouth. But with the step smoothed **the voiced holds die**: d's hold (fit) −17 → −30 dB re the men,
   hold level −11 → −16, the stop edges worse (test 29.2 → 38.7). Voiced share of b d g holds (Praat, 2 ms): **the men
   0.75 (14 of 30 holds voiced > 80 %); ours 0.14 (5 of 30)**; st4-a's clamp 0.43; smoothed expansion 0.14 with voicing
   ending sooner (30 against 69 ms). Our voiced holds were already 10-16 dB short of the men's (hold level −29 against
   −17); the step's ringing filled part of it. The voiced closing and the dead hold are one subsystem: the expansion
   keyed to the label, not to the seal, with no onset dynamics.
6. **Finer control frames do not come first.** With the clock on, 2.5 ms frames move nothing outside the noise
   (vowels +0.003 ± 0.031 paired, stop edges test 29.2 → 28.0, fit 36.1 → 36.5, failing 1.9 → 1.6 %): the 3 ms early
   release the plan probe saw at 10 ms frames does not reach the 15 ms windows. They stay with step 7 as planned.

**My errors.**
- Fable's first plan job was a foreground loop over eight plan tables (~3 min each, more at 2.5 ms); it hit the tool's
  limit and was stopped; the first queue ran the newly installed recognizer on every table and was restarted without it.
- The 2.5 ms rows ran after the environment restarted; `s9_cx` holds 27 renders from before the restart (same patch,
  same code) and 37 after.
- The `S9_EXP` smoothing is centred on the step (it starts 10 ms early): it answers "is the step the transient", not
  "what should the expansion's onset be".

**Records.** Probe `prototype/s9_probe.py` (`lag`, `plan`, `run`, `render`, `edge`, `click`, `tokens`); `runs/s9/lag.json`,
`plan_c1_v*_x*.json` (plan tables per variant), `edge_*.json`; pitch in `runs/b2/eval.json` (`s9_c`, `s9_c_v3`, `s9_cx`,
`s9_wc_women`, `s9_wc_v3_women`). The clock fix is in `v2.synth` (default `cps` = `CPS`); gate re-recorded once (sound
print only). Decision: plan revision 9.

- Map: 09 (the closure's path, the dead voiced holds), 07 (the expansion's step), 12 (the clock), each a discovery line.
