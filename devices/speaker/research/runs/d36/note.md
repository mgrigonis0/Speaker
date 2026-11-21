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

Part 3 — what drags the folds (`d36_glide.py`: her "to you" held, FIXED command, no ear, fixed lung pressure; dev = the
largest F0 change through the y glide; a tissue-controlled fold moves < ~100 c).
- As built, E5 (659 Hz) with the jaw tuning (u's F1 646): **F0 = F1 within 2 %** from 663 down to 388 Hz as the y
  lowers F1, then a flip to 772 (`/tmp` trace in this run; the soprano's "to" bend). dev 500-800 c at Pl 10-15.
- `V2_DIAG=2` (folds feel a 20 Hz low-passed Pt): dev 91 c. New `V2_DIAG=5` (slow Pt only while the glottis is open):
  91 c; `V2_DIAG=4` (only while shut): 808 c. **The drag is the open phase.**
- Not the fix (dev at E5, Pl 15, unless noted): IF72's own mass pressures from Ps and the flow only (`V2_GPQS=1`, new;
  Pt then acts through the flow): 474-1091 c. Wall losses at Hanna 2016's measured widths (`V2_BL` 2.25, runs/m2) 683 c,
  3.0: 520 c. Epilarynx 0.6 / 1.2 / 2.0 cm^2: 617-919 c. Upper-mass damping 0.2 / 0.1 (`V2_Z2O`, probe): 465 / 443 c.
  Constant mass (`V2_QB=0`): silent at 15, 347-375 c at 25. Body-cover (`V2_FOLD=bc`): 399-682 c. Folds 2x / 4x
  heavier and stiffer at the same F0 (`V2_FSZX`, probe) with 2x / 4x the pressure, B4: 415 -> 381 -> 248 c, voicing
  0.99 -> 0.61 -> 0.40. Every lumped fold we have is resonance-controlled near F1; the published Titze-type coupling,
  stronger than the singers show (Wade et al. 2017: 8 sopranos, few instabilities when R1 could move; heed stable at
  300-500 Hz for most).
- Magnitudes: her E5 at Pl 15: Pt swings 28 cmH2O peak-to-peak, Ps 12, glottal area max 0.07 cm^2, flow AC 147 cm^3/s.

Part 4 — where the folds are stable: by the F0 / F1 ratio, not by the fold law. Same test, her u's closed F1 ~380-390:
| note | tuned (as built, jaw: F1 ~ note) | sung over (vowel kept closed) |
|---|---|---|
| G4 392 | 213 c | 80 c but stuck at 340 (locked under F1) |
| A4 440 | 340 c | stuck at 354 |
| B4 494 | 415 c | 412 c |
| C5 523 | 496 c | **31 c** |
| D5 587 | 663 c | **26 c** |
| E5 659 | 500-800 c | **4-32 c**, F0 on the command |
**F0 >= ~1.35 x the vowel's closed F1 is stable; F0 within ~0.85-1.3 x F1 is not, tuned or not.** Two singer
strategies tried on the line ("Happy birthday", soprano, ear on; worst 10 ms jump per shift 0 / +5 / +10, was 448 / 492
/ 396 c):
- `SPEAKER_SON_OPEN` (new, off): y / w / r get the vowels' jaw opening so their F1 stays >= k x the note. k 1.0: the "to"
  bend at +5 -147 -> -6 c, +10 -611 -> +121 c, the last "you" jump 492 -> 26 c; worst jumps 448 / 304 / 303. But the
  y is gone: high-note suite (`SUITE_SHIFT=20`, 8 glide lines) clipped 0.403 -> 0.272, "Happy birthday to you" ->
  "Happy New Year". Rejected.
- `SPEAKER_OPEN_ABOVE` 1.35 (d34's switch: sing over a closed vowel once the note >= 1.35 x its F1): +10 both u's
  clean (20-23 c jumps, +35 / +51 c), but +5 ("to" on G4, "you" on B4: the unstable band) flips +870 / -484 c. Not
  adopted alone.
Soprano suite (+15, this container's baseline; Whisper here reads 0.629 where d35 logged 0.564 for the same defaults —
library / version drift, compare within a run only): SON_OPEN 1.0 0.605 (only n7 changed).

**Where this leaves §5.** The muscle-rule fold is not a drop-in: the rules' soft body sets F0 (in-phase body mode),
it is silent above ~450 Hz, and its cover alone does not oscillate. No fold-law or loss change we have removes the
drag; the band 0.85-1.3 x F1 is the problem for every lumped fold here. Open choices (for the user): (a) a fold that is
not a lumped two / three-mass model (a continuum cover: more modes, the medial surface's pressure distribution) — a
large build; (b) the singers' avoidance done properly: per note, either tune F1 well above the note or keep the vowel
closed when the note is >= 1.35 x F1, and move the notes in the band's way (vowel modification) — cheap, costs some
vowel identity; (c) both.
