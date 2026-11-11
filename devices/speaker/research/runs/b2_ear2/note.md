# b2_ear2 — plan revision 5, row 2 (Opus, 2026-11-11): the map, the breath and two ear passes, as coded

**Question.** Does the code of revision 5's row 1 (guard on the breath's envelope, breath with floor and cap, the ear in
`score`, two passes) give on the bench what the S2 probe's row D2 gave in memory?

**Stage.** 3b (before 3b-3 and step 4, which fit on these settings).

**Settings.** `bench.py run b2_ear2 --set SPEAKER_PITCHMAP=1 --set SPEAKER_BREATH_P=5.7 --set SPEAKER_EAR_N=2 --no-atlas`
(64 men's phrases); then `b2_eval.py b2_ear2`, `stop_edges.py b2_ear2 full`, `bench.py diff b2_map1 b2_ear2`.

**Prediction (revision 5, written before the run).** Vowels failing ≤ 4 %, p90 ≤ 25 cents (probe D2: 3.0 % / 16); stop
edges on the test songs 32 ± 2 dB (D2: 32.1); every vowel band within ±1 dB of `b2_map1`; stops' class within +0.3 dB;
test songs' gap within +0.1 dB. Reason: the code is the probe's D2 moved into `score` / `v2` unchanged.
Stop point S2 if the stop edges on the test songs are > 35 dB or failing > 5 %.

**Reading (2026-11-11 21:10-21:45).** Four of five parts hold; the vowel bands miss. No stop (revision 5's stop rule:
stop edges > 35 or failing > 5 %, neither met). The code reproduces the probe's rows D1 / D2 to the decimal.

| row | passes | failing | p90 | silent | fit / test failing | stop edges fit / test | vowel bands re 100-500 Hz, ours − man (0.5-1, 1-2, 2-3, 3-5, 5-8, 8-12 kHz) |
|---|---|---|---|---|---|---|---|
| `b2_map1` (stored) | 1, 5.7 const | 8.7 % | 45 | 1 | 11.0 / 6.5 % | 38.9 / 29.1 | +3.7 +2.7 −1.5 −3.5 +0.5 −7.9 |
| `b2_map1_br` (stored) | 1, rule as in b2 | 7.1 % | 41 | 1 | 7.1 / 7.0 % | 49.7 / 43.2 | +4.3 +3.0 −1.1 −2.5 +1.4 −8.7 |
| `b2_ear1` (check) | 1, revision 5 | 7.3 % | 39 | 1 | — | 38.8 / 28.9 | +4.3 +3.7 +0.5 −1.2 +3.7 −2.4 |
| **`b2_ear2`** | **2, revision 5** | **3.0 %** | **16** | 1 | 4.9 / 1.1 % | **40.3 / 32.1** | +4.1 +3.8 +0.3 −1.3 +3.4 −2.1 |

- Pitch: 3.0 % / p90 16 (predicted ≤ 4 % / ≤ 25) — holds. By note: 250-300 Hz 33 → 8 %; above 300 Hz 25 % (unchanged:
  3b-3's notes above F1).
- Stop edges, test songs: 32.1 (32 ± 2) — holds. Stops' class +0.10 dB against `b2_map1` (≤ +0.3), test songs' gap
  +0.0 (≤ +0.1) — hold. Scoreboard against `b2_map1`: all −0.35 dB, vowels −0.44, liquids −0.55.
- **Vowel bands: missed** (predicted ±1 dB of `b2_map1`): +0.4 / +1.1 / +1.7 / +2.2 / +2.9 / +5.8 dB from 0.5 to 12 kHz.
  **The cause is the breath, not the second pass**: `b2_ear1` (one pass) sits within 0.3 dB of `b2_ear2` in every band.
  In `b2_map1_br` the rule's fall on low notes (2.9-3.9 cmH2O) darkened them and offset the brightening on high notes, so
  its median stayed within ±1; with the floor only the rise is left (P2: pressure moves 3-5 kHz strongly). My
  prediction carried `b2`'s "bands within ±1 dB" over without seeing that the floor removes that offset. Not checked
  per token: `b2_map1`'s renders are not on disk in this container (stored numbers only).
  Against the men the move is mostly toward them (2-3 kHz −1.5 → +0.3, 3-5 −3.5 → −1.3, 8-12 −7.9 → −2.1); away from
  them at 1-2 kHz (+2.7 → +3.8) and 5-8 (+0.5 → +3.4). Revision 4's declared debts (+3 dB at 0.5-1 kHz; 5-12 kHz short
  from the breath noise) are both touched: the second partly paid by the breath.
- The check row's scoreboard is `runs/b2_ear1` (same settings, `SPEAKER_EAR_N=1`; run to attribute the band move).
- Watch: **ng** +5.8 dB (9 tokens; with one pass +5.6, with b2's rule +2.2: the breath); nasals as a class +0.05.
  Read per token at the stop point (plan revision 6, reading 6; `runs/s6`): the number is a median over 9 tokens
  (mean +2.1); two ng are silent in every row; not a breath problem → step 5.

- Map: none here (no part's understanding changed; the breath's effect on the bands is P2's); the discovery lines go in
  when 3b closes, with s2b's.
