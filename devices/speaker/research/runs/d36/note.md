# d36 — the folds' pitch control, F0 crossing F1 (2026-11-21 evening, Opus 5.5)

**Question.** The folds lock under the vowel's F1 and then flip (d34-d35; the soprano's "to" in "Happy birthday", her
high notes breaking). Does a physiological fold (Titze & Story 2002 muscle rules: cricothyroid / thyroarytenoid instead of
IF72's single Q) stop the lock, and what does "no flip" mean in numbers for real singers?

**Prediction.** (NEXT_CHAT §5) Real singers pass F0 > F1 on /i/ /u/ and y / w glides with few jumps; the Titze-Story fold
(constant cover mass, stiffness ~f^2) is dragged less by the tract's acoustic pressure, so the lock band shrinks.

**Reading.**

Part 1 — the target in numbers (`d36_f1cross.py refs F|M`; library sung tokens, 5 ms ac pitch track; jump = share of
10 ms steps over 100 cents; any = share of segments with at least one; maxj = the largest 10 ms step; NUS + the
GTSinger altos downloaded so far):

| | n | jump | any | maxj p90 | sd |
|---|---|---|---|---|---|
| women iy uw ih uh, midi 67-76 | 250 | 0.008 | 0.10 | 100 c | 9.9 c |
| women y + vowel | 61 | 0.008 | 0.23 | 144 c | 12.8 c |
| women w + vowel | 83 | 0.007 | 0.20 | 132 c | 8.9 c |
| men iy uw ih uh, midi 62-70 | 250 | 0.003 | 0.15 | 115 c | 8.1 c |
| men y + vowel | 111 | 0.010 | 0.23 | 158 c | 8.7 c |
| men w + vowel | 206 | 0.010 | 0.26 | 156 c | 9.0 c |

Reals keep their melismas (real note changes inside a vowel), so these are upper bounds for a clean voice.
Ours as built (`d36_f1cross.py ours`, words me / you / to you / we / see / who held 0.6 s at the same notes, the ear on):
soprano vowels any **0.78**, maxj p90 **269 c**; glides any **1.00**, 257 c; men vowels any 0.33, maxj p90 210 c, glides
0.25 / 288 c. Pitch error at the vowel middles is small (median 3-4 c): the ear holds the note, the jumps are in the
transitions. "Happy birthday" soprano (`d36_f1cross.py hb F`, shifts 0 / +5 / +10 st): largest 10 ms jump 448 / 492 /
396 c; the "to" vowel at +10 ends -611 c below its middle (-104 c off the note).
**Target:** maxj p90 <= ~150 c and "any" <= ~0.25 on these words, the Happy birthday ladders without a > 150 c step.

Part 2 — the Titze-Story fold (`V2_FOLD=ts`, new switch, off). `v2.ts_table()`: the rules
(`archive/phys_glottis.ts_rules`) along CT 0 -> 1 with TA falling `V2_TS_TA0` -> `V2_TS_TA1` (0.3 -> 0.1, hand-picked
register line), LC 0.5; Q indexes the posture by the cover's natural frequency sqrt((k1+k2)/(m1+m2)) re CT 0.2; per
sample in `v2.run`: three masses, springs, coupling, length, the two thicknesses (table on a ln Q grid, argument `tst`).
Held "me" (`d34_folds.py`, man, command -> F0):
- IF72 (as built) Pl 8: 150->160, 250->243, 300->269, 350->286 (locked under F1), 400->414 (jumped), 500->264 / 529.
- ts Pl 8: 150..300 -> 157..185 (flat), 350->220, 400->263, 500+ silent; Pl 15 the same, silent from 500.
  The flat part is the body's in-phase mode sqrt(K / (m + M)) (~163 Hz at CT 0.2, TA 0.4): with the rules' soft body
  the cover and body move together and the pitch does not follow CT. TA 0.4 -> 0.0: same. Glottal area swing 0.3-0.75
  cm^2 (IF72 0.12-0.35): the rules' fold is far too compliant in amplitude.
- ts with a rigid body (`V2_TS_BODY=0`): no oscillation at all (the rules' k2 > k1 and weak coupling give no
  out-of-phase mode without the body).
- `V2_FOLD=bc` (the fixed body-cover, scaled by Q) for reference: 150->137 ... 300->262, 350 locked 282, 400-500 silent.
