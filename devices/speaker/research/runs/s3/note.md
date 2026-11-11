# s3 — stop point S3 after `m1` (Fable, 2026-11-11 14:20-14:50): which loss, which source fault, the one body batch

Decision record: `../../plan-2026-11-11.md`, revision 4 (full tables, reading and the `m2` plan). Probe:
`prototype/s3_probe.py` (held vowels; nothing in the body changed). This note keeps the numbers next to the runs.

**Question.** `m1` named two body faults (resonances too sharp; flow too steep above 1 kHz). Which loss is missing,
what makes the slope, and which does the one allowed body batch take?

**Prediction.** None written (a decision probe at a stop point, run before deciding).

**Reading (vowel bands re 100-500 Hz, change vs baseline, mean of aa / ii / uu at 130 Hz, 5.7 cmH2O).**

| setting | closed B1 / B2 aa, ii, uu (Hz, with lip radiation) | 0.5-1 | 1-2 | 2-3 | 3-5 | 5-8 | 8-12 | flow slope 0.5-4 kHz (5.7 / 7.76) |
|---|---|---|---|---|---|---|---|---|
| baseline (`V2_BL` 1.25, `A_ADD` 0.05) | 30 / 38, 51 / 41, 35 / 49 | — | — | — | — | — | — | −16.0 / −15.4 |
| `V2_BL` 2.5 | 49 / 63, 77 / 72, 53 / 94 | −1.0 | −1.9 | −1.1 | −1.5 | −5.8 | −7.4 | −16.4 / −15.0 |
| `V2_BL` 5 | 88 / 115, 124 / 142, 87 / 206 | −4.1 | −5.7 | −3.6 | −7.4 | −14.7 | −15.4 | −16.3 / −15.0 |
| `WALL_R` 2750 | 38 / 40, 71 / 42, 50 / 53 | −0.4 | −0.4 | −0.3 | +0.9 | −0.5 | −2.7 | — |
| `A_ADD` 0.03 | as baseline | +0.2 | +1.7 | +4.2 | +3.8 | −0.1 | −6.4 | −14.8 / −13.8 |
| `A_ADD` 0.015 | as baseline | −0.1 | +3.8 | +8.0 | +9.6 | +6.4 | +0.2 | −13.1 / −12.0 |
| `V2_BL` 2.5 + `A_ADD` 0.035 | as row 2 | −0.9 | −1.1 | +1.6 | +0.3 | −7.5 | −10.0 | −15.7 / −14.0 |
| `V2_BL` 2.5 + `A_ADD` 0.025 | as row 2 | −0.9 | −0.2 | +4.3 | +3.2 | −4.0 | −8.0 | −14.3 / −13.0 |

- The woman's F0-F1 lock (`f1_lock.py`, 8 cmH2O), `V2_BL` 1.25 → 2.5: ii top / F1 0.82 → 0.78, uu 0.88 → 0.87, aa
  0.76 → 0.75: wider resonances do not loosen it.
- **Hanna 2016 re-read** (reprint): the lips were sealed on the impedance head, so their widths hold no lip radiation.
  With ours lossless (radiation resistance × 1e6, scratch copy), closed B1 / B2 / B3 / B4 on aa: `V2_BL` 1.25
  27 / 27 / 18 / 41; **2.5 47 / 52 / 36 / 83**; 3.0 54 / 62 / 43 / 100; 4.0 70 / 82 / 57 / 135 (Hanna men 45 ± 5 /
  60 ± 15 / 65 ± 20 / 75 ± 25). B3 is short at every value that keeps B1.

**What it means.** The missing loss is the walls' visco-thermal loss, ×2; it is a quarter of the 0.5-2 kHz offset.
The slope is the adduction (rest gap), the singer's control. ~+3 dB at 0.5-1 kHz is neither: the pulse closes ×1.9
fast for its size (MFDR / AC 2.05 vs the one human's 1.07 per ms), declared debt for step 8. → batch `m2`.

- Map: none here, because no part changed (a decision probe); the discovery lines go in with `m2`.
