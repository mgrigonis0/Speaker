# s9 — stop point S2 after batch st4-a (Fable, 2026-11-12 21:50-): the clock, the path into the wall, the control rate

**Question.** `runs/st4`: contact at the path's peak speed (st4-a) improved the stop edges on the judge songs
(31.5 → 26.5) while the voiced closing edge got louder (d fit +13 → +24 dB) and the vowels moved (−0.13 dB paired).
Three things to decide: is contact at peak speed step 4's design; do finer control frames come first; which pairs go to
the ear. Two readings of the voiced closing were left unrun (a: the contact falls late at 10 ms frames; b: an impact).

**Stage.** Step 4 (stops), stop point S2. Probe `prototype/s9_probe.py`: every variant is patched in memory, nothing in
the body or the bench changes; the rows are the bench's own tools on those renders.

**Found while reading the code, before any row (measured, no prediction):** every caller builds the plan at
`v2.CPS` = 100.227 frames / s (1760 samples) and calls `v2.synth` without `cps`, whose default is 100 (1764 samples per
frame). **The sound runs 0.227 % behind the plan and the singer's labels**: 2.3 ms per second of the render. At the 87
stops of the men's 64 the lag is 3.6 ms in the median, 8.3 at the 90th percentile, 15.7 at most, against stop-edge
windows of 15 ms. `s9_probe.py lag` (one phrase, with and without the frame rate passed): 5.9 ms at 2.5-3.5 s (0.227 %:
5.7-8.0). Since R36 (v2), in the bench, the gate, the atlas and typed text alike.

**Variants** (`s9_probe.py`, environment): `S9_CLOCK=1` the frame rate passed; `S9_VT=1` st4-a as coded; `S9_VT=2` the
same command but the body stops at its target (path share min(e × ext, 1)): identical to st4-a outside the closure,
only the hold's posture differs; `S9_VT=3` as 2 with the gesture time stretched so that the 10-90 % of the path the
body does travel takes the EMA's measured time (min-jerk arithmetic, no new number); `S9_X=4` frames of 2.5 ms.

## Predictions, written before any row ran (2026-11-12 22:20)
1. **Harness:** `s9_m0` (no patch) = `b3c_m` and `s9_v1` (`S9_VT=1`) = `st4a_m`, to the decimal.
2. **The clock** (`s9_c` against `s9_m0`): the voiced closing falls (d, fit songs, +13 → ≤ +10 dB); stop edges, test
   songs, 31.5 → 29.5-31.5; vowels paired within ±0.1 dB. Reason: our closure comes 2-8 ms late into a 15 ms window.
3. **The voiced closing's rise under st4-a is reading (a)**, where the contact falls at 10 ms frames, not an impact and
   not the hold's posture: at 2.5 ms frames with the clock, d's closing (fit) with `S9_VT=1` is within 6 dB of the same
   row without it; the clamp (`S9_VT=2`) moves d's closing by < 3 dB against `S9_VT=1` at equal frames.
4. **The EMA-consistent path** (`S9_VT=3`, clock on) keeps at least half of st4-a's gain on the judge songs (stop edges
   test ≥ 2.5 dB better than `s9_c`), with the vowels paired within ±0.1 dB of `s9_c`.
5. *(added after rows `s9_m0`, `s9_c`, `s9_v1` and before any row with `S9_EXP`)* **The transient at voiced onsets is the
   expansion's switch-on** (a step in the rate of the added pharynx volume, 100 cm³/s in one sample, radiated when the
   mouth is not shut). With the target smoothed (`S9_EXP=1`, probe only) and the clock on: the peak within ±12 ms of
   the onset, re the level before, falls to the men's at dh / v / b / d / g (median ≤ +6 dB; dh tokens over +6 dB: 9 of
   10 → ≤ 3), and st4-a's voiced closing (d, fit) comes back to within ±6 dB of the men.

## Reading (rows rendered 2026-11-12 22:30 – 2026-11-13 00:10; Fable to `s9_c_v3`, then Opus at the user's word: "fable limit ran out, so continue with opus")

Rows (men's 64, `HB_EAR=0`; stop edges by `stop_edges.py`, paired by `s8_probe.py paired`, onset transients by
`s9_probe.py click`):

| row | clock | path | frames | stop edges fit / test / all | d closing fit / test | vowels paired vs row before | all |
|---|---|---|---|---|---|---|---|
| `s9_m0` | off | as built | 10 ms | 40.2 / 31.5 / 34.2 | +13 / +2 | — (= `b3c_m`) | 10.38 |
| `s9_v1` | off | st4-a | 10 ms | 35.3 / 26.5 / 29.9 | +24 / +16 | (= `st4a_m`) | 10.24 |
| `s9_c` | **on** | as built | 10 ms | 36.1 / **29.2** / **28.9** | **−1 / −4** | −0.062 ± 0.025 vs `s9_m0` | 10.36 |
| `s9_c_v1` | on | st4-a | 10 ms | 33.3 / 23.3 / 23.4 | +12 / +14 | −0.106 ± 0.038 vs `s9_c` | 10.25 |
| `s9_c_v2` | on | st4-a, body stops at the wall | 10 ms | 33.4 / **20.9** / **21.8** | +11 / +11 | −0.001 ± 0.003 vs `s9_c_v1` | 10.28 |
| `s9_c_v3` | on | as v2, EMA's 10-90 % kept | 10 ms | 32.6 / 25.3 / 23.4 | +8 / +8 | −0.094 ± 0.033 vs `s9_c` | 10.28 |

1. **Harness: holds.** `s9_m0` = `b3c_m` and `s9_v1` = `st4a_m`, every class and phone to the decimal.
2. **The clock: holds, and it is the largest single gain of step 4 so far.** d's closing (fit) +13 → −1 dB; stop edges
   test 31.5 → 29.2 (predicted 29.5-31.5: 0.3 dB better than the range), all songs 34.2 → 28.9; vowels paired −0.06 ±
   0.03 (inside ±0.1); 0 non-finite. Per token: d closing 11 better / 6 worse by > 3 dB, b 3 / 0. The release edges move
   toward the men too (b, d, g: −2 to −8 dB of error). Not a skill and not a number: a frame rate passed where it was
   not. **Every number since R36 was measured on a sound 0.23 % slow against its own plan.** Where it moves something
   the wrong way: g's closing on the test songs (+1 → −22, 2 tokens) and t's closing (3 better / 9 worse), both now quiet
   where they had sat on the men by being late.
3. **The voiced closing under st4-a is not where the contact falls (reading a), nor the hold's posture.** With the clock
   on, st4-a still lifts d's closing (−1 → +12 fit, −4 → +14 test); the clamp (`S9_VT=2`) moves it ≤ 3 dB (+12 → +11)
   and the vowels not at all (−0.001): the twice-as-far posture inside the closure is not what is heard. The 2.5 ms rows
   (`s9_cx*`) were not finished when written; see item 5 for the cause found instead.
   **The onset transient (`s9_probe.py click`):** the men's b d g show no peak at the label onset (+1.1 dB over the
   level 15-30 ms before, 5 of 30 tokens over +6); ours +3.3 (13 of 30) as built, **+14.5 dB (21 of 30), 1 ms after the
   onset** with st4-a. On 8 phrases with st4-a and the active expansion off (`V2_EXP=0`): +15.5 → **+4.0** dB (10 → 4 of
   12 tokens over +6). The same transient sits on our voiced fricatives with no stop at all (dh +26.3 dB, 9 of 10 tokens;
   z +14.5; v +7.1; the men +1.6 to +6.1): **the active expansion (R39) switches on as a step in its volume rate at the
   label's onset**, and a pressure step at the glottis end of the tract radiates where the lips do not yet seal. st4-a
   makes it louder for b d g because its faster closure leaves the cavity sealed less early (contact +1.7 ms after the
   onset at 10 ms frames) — the step meets an open mouth.
4. **The EMA-consistent path keeps half of st4-a's gain** (`S9_VT=3`: test 29.2 → 25.3, 3.9 dB ≥ 2.5: holds; vowels
   −0.094 ± 0.033: inside ±0.1, just). The clamp alone (`S9_VT=2`) keeps all of it and more (test 20.9: t 32 → 11,
   d 26 → 28, k 23 → 26) but its approach is about twice the measured speed (10-90 % in ~0.28 of the EMA's gesture time:
   lips 22 ms, tip 28 ms against 40-50).
