# b2 — step 3b-2 of `plan-2026-11-11.md` (revisions 2-4): the pitch command through the body's own map (opened 2026-11-11 15:45)

**Question.** v2 commands pitch with Q = f0 / `V2_F0Q1` (one note's calibration); the bench corrects it open-loop
(`HB_PITCHFIX`, one pass ×0.8-1.25). If the command goes through the body's own measured map F0(Q, lung pressure, F1
of the vowel), inverted per frame, do the men's notes land with at most one correction pass?

**Build.** `pitch_map2.py build` (male body, defaults in force): held ii / uu / ow1 / eh / aa, lung pressure 4.5 /
5.7 / 7.5 / 10 / 12.5 / 15 cmH2O (the range the breath rule gives, revision 3), Q 0.6-5.0; a point counts while it
voices and stays under the vowel's F1. Measured on the model, nothing fitted. `score.pitch_command` inverts it per
frame with the frame's F1 (every 5th frame, smoothed 100 ms) and the frame's breath pressure; switch
`SPEAKER_PITCHMAP` (0 = the old linear command).

**Rows** (64 men's phrases each; pitch per vowel against the singer's own track, `pitch_eval`'s measure, failing =
> 50 cents or silent):
- `b2_lin0` linear command, no correction pass (what the body does alone today);
- `b2_map0` map, no correction pass; `b2_map1` map, one pass;
- `b2_map1_br` map + the breath rising with pitch (s = 1.0, 5.7 cmH2O at the reference note), one pass;
- the baseline `m2_base` (linear, one pass) for the old numbers.

**Prediction (written first; plan revision 2).** `b2_map1`: men failing vowels ≤ 5 %, p90 ≤ 35 cents (P3's fast set:
31 % / 90 with one pass). `b2_map0` already ≤ 15 % failing (the map does most of what three passes did). `b2_map1_br`:
pitch as `b2_map1` ± 2 % failing; every vowel band median within ±1 dB of breath off; test songs' gap not worse.
Reason: P3 showed the error is the linear map's shape (sublinear, vowel- and pressure-dependent), and three passes
converged to 5 %.

**Reading (2026-11-11 15:45-17:05; `pitch_map2.py build` → `renders/pitch_map_male.json`, `b2_eval.py` →
`eval.json`, `balance.json`; scoreboards `runs/b2_*`). Prediction missed: the map with one pass gives 8.7 % failing /
p90 45 (predicted ≤ 5 % / ≤ 35); without a pass 35.9 % (predicted ≤ 15 %). The map is a large gain over today's
command (26.9 % → 8.7 %), and the breath row costs the stops 14 dB at unchanged gains. → STOP POINT S2. No default
changed (`SPEAKER_PITCHMAP`, `SPEAKER_BREATH_P` stay 0).**

The map (male, defaults in force; usable top before voicing stops or F0 meets F1), Hz:

| vowel (F1) | 4.5 | 5.7 | 7.5 | 10 | 12.5 | 15 cmH2O |
|---|---|---|---|---|---|---|
| ii (350) | 201 | 244 | 274 | 293 | 297 | 299 |
| uu (404) | 251 | 298 | 328 | 357 | 370 | 379 |
| ow1 (436) | 239 | 294 | 326 | 364 | 373 | 383 |
| eh (533) | 271 | 330 | 436 | 481 | 498 | 509 |
| aa (630) | 268 | 328 | 442 | 507 | 540 | 549 |

Held-vowel check of the inverse at 5.7 cmH2O (target → got): aa 130 → −4 c, aa 220 → +18, ii 150 → −3, ii 230 → +15,
uu 260 → +38, eh 180 → −11 cents; the linear command misses the same notes by +48 … −357.

Pitch per vowel, 64 men's phrases (368 vowels the singer voices; ours − his own track):

| row | command / passes / breath | median | \|.\| median | p90 | > 50 c | silent | **failing** | fit / test songs failing |
|---|---|---|---|---|---|---|---|---|
| `m2_base` | linear / 1 / 5.7 | −17 | 20 | 93 | 26.9 % | 0 | **26.9 %** | 24.2 / 29.6 % |
| `b2_lin0` | linear / 0 / 5.7 | −127 | 127 | 266 | 81.5 % | 0 | 81.5 % | — |
| `b2_map0` | map / 0 / 5.7 | +10 | 27 | 131 | 35.7 % | 1 | 35.9 % | 35.2 / 36.6 % |
| `b2_map1` | map / 1 / 5.7 | +3 | 7 | 45 | 8.4 % | 1 | **8.7 %** | 11.0 / 6.5 % |
| `b2_map1_br` | map / 1 / s = 1.0 | +2 | 9 | 41 | 6.8 % | 1 | **7.1 %** | 7.1 / 7.0 % |

By the singer's note (failing %, `b2_map0` → `b2_map1`; n): < 150 Hz 45 → 2 (40), 150-200 28 → 3 (152), 200-250 38 → 10
(136), 250-300 53 → 33 (36), > 300 25 → 25 (4). Today's command (`m2_base`) fails 42 % / 72 % on the 200-300 Hz notes.

- **Without a pass the map is unbiased but scattered** (median +10, p90 131, low notes as bad as high ones): the static
  held-vowel map does not hold in lines. Candidates, not tested: the F1 read from the line's frames (interpolated
  across closures, clipped to the map's range), the folds' response to a moving tract and pressure, the onset of each
  note. With one pass the residual sits on the 250-300 Hz notes (33 %), where the map's ii / uu rows end at 5.7 cmH2O
  (244 / 298 Hz) and the inverse extrapolates.
- **The breath rule helps exactly there** (250-300 Hz 33 → 19 %, fit songs 11.0 → 7.1 %): it lifts the rows' tops.

The breath rule (`b2_map1` → `b2_map1_br`, same pass), the revision 3 check:
- Vowel bands re 100-500 Hz (median over 380 tokens): +0.6 / +0.3 / +0.4 / +1.0 / +0.9 / −0.8 dB (0.5-1 … 8-12):
  within ±1 dB (prediction met).
- Scoreboard: all −0.06; fit songs −0.28; **test songs +0.18 (worse)**; vowels −0.21, nasals −0.75, liquids −0.57
  better; **stops +1.03 worse**. Stop edges, test songs **29.1 → 43.2 dB** (fit 38.9 → 49.7): the pressure behind
  every closure rises with the note, and `V2_ASP` / the release timing were fitted at 5.7 (revision 2 said so).
- The map alone (`b2_map1` vs the baseline): test songs +0.09, vowels +0.16, stop edges 28.8 → 29.1; bands −0.3 … −0.9
  (in tune, the vowels' 2-5 kHz sits 0.6-0.9 dB lower).

**What it means (for Fable at S2).**
1. The map is the right structure: it takes the men from 27 % to 9 % failing with the same one pass, and from 81 % to
   36 % with none. It misses the 5 % line on the 250-300 Hz notes and on the no-pass scatter.
2. The breath rule earns its pitch share (7 %) and is neutral on the vowels, but moves the stop edges by 14 dB at
   unchanged gains. Whether the breath goes in before step 4 (stops refitted on it) or waits is a plan decision.
3. Questions for S2: accept 8.7 % / 7.1 % (and the one pass, which the plan allowed) and move to 3b-3, or one batch on
   the in-line scatter first; breath on or off for step 4.

- Scoreboards of the rows: `runs/b2_lin0`, `runs/b2_map0`, `runs/b2_map1`, `runs/b2_map1_br`.
- Code (defaults unchanged, gate green): `score.pitch_command` / `score.breath_frames` (`SPEAKER_PITCHMAP`),
  `human_bench.render` calls it, `pitch_map2.py` pressures 4.5-15, `b2_eval.py`; map `renders/pitch_map_male.json`.
- Map: overview none, because no part's model changed (defaults off) · nodes 04 (the body's pitch map measured; in-line
  scatter) · parameters / DATA none, because no number in force changed
