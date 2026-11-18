# d20 — diphthongs fitted as paths (Opus 5.5, 2026-11-18)

**Question.** The user on d19 version 3: "row" → "roaeuw", "boat" still "beAut". d19 fitted ow / aw's start and end
separately, so what does the line between those two tongue postures pass through?

**Prediction.** The mid-glide shape passes another vowel. If so, the plan's path shows a bump the men's lacks.

**Method.**
- Plan formants by `nose_tf` at 10-90 % of the second "row", "boat" and "down" (`/tmp/vpath2.py`), three ways:
  - old targets (VocalSet row glide; aa → uh)
  - d19's separate fits
  - `d20_path.py`: the end fitted so that the posture line from the kept start (d19's 25 % fit) follows the NUS men's
    sung path at 50 / 75 / 90 % (posture shares 0.5 / 0.82 / 1.0, the build's min-jerk hand-over over 20-80 %), with
    the vowel fits' cost terms
- A joint 18-parameter fit of both ends was too slow (>25 min) and was stopped.

**Reading.**
1. **d19's mid-glide passed another vowel.** boat: F1 490 → 500 → **555** → 420, F2 1105 → 1110 → **1165** → 1070. An
   opener, fronter vowel in the middle of the glide; "row" the same. That is the "ae" in "roaeuw".
2. **Path fit (`SPEAKER_DIPH=2`):**

   | at 25 / 50 / 75 / 90 % | ours (path fit) | men |
   |---|---|---|
   | ow | 522 / 1093, 506 / 1109, 474 / 1044, 431 / 996 | 521 / 1109, 501 / 1041, 475 / 1012, 430 / 1038 |
   | aw | 668 / 1314, 651 / 1222, 598 / 1163, 544 / 1136 | 701 / 1350, 669 / 1245, 607 / 1146, 536 / 1152 |

   - In the line: boat 490 / 1105 → 500 / 1110 → 495 / 1135 → 425 / 1020 (the F1 bump is gone; F2 +30 Hz at
     mid-glide). down 620 / 1405 → 675 / 1330 → 655 / 1250 → 540 / 1160.
3. **The old "row" / "boat":** 470 / 930 held flat, then a late flip to 430 / 920. A darker, static [ɔ] than the men's
   ow (F2 1100-1200 → ~1000, gliding).

**Renders.** `renders/d20/{row,moon,sells}_{4a_old_vowels,4b_path_vowels}.wav`. Both have RADKIN 0, AADD 0,
EAR_HUMAN 1, SCHWA, LOCUS (d19 bodies), XOVER. 4b adds `SPEAKER_DIPH=2`. Gate green.

- Map: 03 (vowel targets: diphthongs fitted as paths). A discovery line.
