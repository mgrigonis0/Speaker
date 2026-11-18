# d18 — "the" sounds like "wa": the vowel and the tongue body of coronals (Opus 5.5, 2026-11-18)

**Question.** The user on `renders/d17/moon_variants`:
- no nose (2) improved it; a slow velum (4) touched some of the wobble
- the most distinct remaining wobble is "the" in "the cold night"
- "the" still sounds like "wa"

What is wrong in our "the", measured against real sung "the"?

**Prediction.** If "wa" is a /w/-like F2 rise, our F2 at the vowel onset after dh sits well below the singers', and the
vowel itself is too back.

**Method.**
- Real sung "the":
  - GTSinger's tenor: 100 tokens; vowel median F1 409, F2 1468 Hz; 100 ms; dh ~50 ms.
  - NUS men, dh + vowel: n 134; F1-F4 536 / 1430 / 2570 / 3618; F2 at the vowel's onset 1492 Hz, flat to the middle
    1443.
- Ours, frame by frame through "and the" (`/tmp/andthe.py`): plan areas, true formants by `nose_tf`.
- The men's F2 locus equations per place (`d18_locus.py`, NUS sung, n 164-528 per group; `locus_men.json`):

  | | slope | intercept | locus |
  |---|---|---|---|
  | dental | 0.52 | 752 | 1558 Hz |
  | alveolar stop | 0.48 | 957 | 1826 |
  | alveolar nasal | 0.41 | 1059 | 1780 |
  | s z | 0.50 | 839 | 1670 |
  | l | 0.52 | 657 | 1360 |
  | labial | 0.73 | 252 | 938 |
  | velar | 0.89 | 380 | — |

- Ours: the same equations from the atlas plans in 6 vowel contexts (`d18_ours_locus.py`).

**Reading.**
1. **The vowel.** Every AH, stressed or not, used one target 'ah': F1 576, F2 1023, a back [ɔ]-like vowel mapped from
   MRI formants. The singers' unstressed "the" is a central schwa (F2 1430-1470).
   - New target 'ax' (`d18_schwa.py`, the archive's fitter and posture prior) fitted to the NUS men's 536 / 1430 /
     2570 / 3618: gives 538 / 1421 / 2460 / 3418.
   - `SPEAKER_SCHWA=1`: the parser keeps CMU's AH0 apart as AX (also "and", "a", ...).
2. **The tongue body of coronals: the "w".**
   - A coronal (th dh, t d, n, s z, l) moved only its tip and blade, so the tongue body stayed the vowel's. A front
     constriction then lowers F2 like a lip closure.
   - Through "the" our F2 ran 1175 → 1445 Hz: a rising, /w/-like transition. The men's runs flat at ~1490.
   - Fix by locus theory: the onset mixes the vowel's posture and a fixed consonant posture with weight 1 − slope.
     Per group, one tongue body is fitted once whose release (0.15 cm²) gives F2 = the men's locus (`d18_dental.py`,
     `g_cons.json` 'locus_body'). The coronal's body moves 1 − slope toward it (`SPEAKER_LOCUS=1`).
   - Through "the" now: F2 1435-1560 → 1450, like the men's.
3. **Our locus equations against the men's** (median |onset − men's equation|):

   | | before | after |
   |---|---|---|
   | dh | 284 Hz | **27** |
   | d | 198 | **78** |
   | s | 369 | **136** |
   | l | 86 | 62 |

   - n can't be read this way: the port is still open 10 ms after the hold.
   - b / g unchanged (not coronal).
4. **Bench (`d18` vs `d16`):** all −0.11, fricatives −1.15, ah −0.33. Worse: d +1.06, t +1.41, iy +1.03 (n = 3-4
   each). The bench's band features are not a transition measure.
5. **Not found: a separate resonance near 1 kHz.** Praat reads F1 700-1280 Hz through the d → dh → release of
   "and the", where the plan's true F1 is 275-465. Two checks show nothing there:
   - v2's own transfer (pitch-glide estimate on frozen frames)
   - the same render with noise off
   It is a tracker artifact on weak-F1 frames.

**Renders.** `renders/d18/{moon,row,sells}_{1_before,2_schwa_locus}.wav`. Both have RADKIN 0, AADD 0, EAR_HUMAN 1;
2 adds SCHWA and LOCUS. Switches default off; gate green.

**Next.**
- The nose's dynamics (the user's 2 and 4): the velum's speed and the nasal resonances' widths (d8, d17).
- The cluster gaps (d15); the aw / ow paths (d15); the fricative noise-level re-fit (d13).

- Map: 03 (vowel targets: schwa) and 05 (coarticulation: coronal tongue body by the men's locus equations). A
  discovery line.
