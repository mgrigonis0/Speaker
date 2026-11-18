# d19 — "boat", "down", "thE", and boat → gently (Opus 5.5, 2026-11-18)

**Question.** The user on d18:
- "boat" and "down" are still pronounced very inorganically; compare the vowels
- "the" is better but now "thE", not "thA"
- boat → gently has a weird transition

**Prediction.** If these come from the plan, the vowel paths differ from the singers' sung paths, the dental onset is
[i]-like (d18 fitted the tongue body on F2 alone), and the t → dʒ gap is voiced and open.

**Method.**
- `d19_diph.py`: sung ow / aw paths (F1 / F2 at 10 25 50 75 90 %), NUS men and GTSinger's tenor (`diph_men.json`):

  | | 10 % | 25 % | 50 % | 75 % | 90 % |
  |---|---|---|---|---|---|
  | NUS men ow (n 419) | 512 / 1200 | 521 / 1109 | 501 / 1041 | 475 / 1012 | 430 / 1038 |
  | NUS men aw (n 109) | 701 / 1399 | 701 / 1350 | 669 / 1245 | 607 / 1146 | 536 / 1152 |
  | NUS men aw after d / t / n (n 17) | 620 / 1621 | | | | 546 / 1244 |
  | tenor "down" (n 10) | 572 / 1569 | | | | 671 / 1219 |

- Ours: the plan's true formants by `nose_tf` through "boat" and "down" (row line).
- The men's onsets before 'ah' (NUS, F1 / F2 at +5 ms):

  | | F1 / F2 |
  |---|---|
  | dh | 463 / 1491 |
  | d t | 453 / 1599 |
  | n | 461 / 1473 |
  | s z | 473 / 1489 |
  | l | 546 / 1385 |

- The plan's opening and adduction through boat's t → gently's dʒ (`/tmp/gap.py`).

**Reading and changes** (all behind switches, default off):
1. **ow and aw** (`SPEAKER_DIPH=1`, `d19_fit.py`).
   - ow used the VocalSet "row" glide, measured after r: F2 ~911, 200-300 Hz back of the men's ow after b / d / t.
   - aw was aa → uh: F2 1083 → 1040, where the men's runs 1350-1620 → 1150-1240.
   - New targets fitted to the NUS men's paths (25 % → 90 %): ow0m 522 / 1093 → ow1m 425 / 1039; aw0 673 / 1314 →
     aw1 533 / 1147.
   - Diphthongs now glide through the vowel (second target at 50 %, hand-over across 20-80 %) instead of a held start
     and a 35 ms flip.
   - Plan paths:

     | | before (d18) | after |
     |---|---|---|
     | boat F2 | 930 flat | 1105 → 1165 → 1070 (men 1216 → 1017 → 986) |
     | down F2 | 1245 → 1100 → 1075 | 1405 → 1330 → 1270 → 1170 (men after d 1621 → 1274 → 1244) |

2. **The locus bodies refitted on F1 and F2** (`d19_body.py`, overwrites `g_cons.json` 'locus_body').
   - d18's F2-only fit raised the tongue (F1 205 at release), and 48 % of it made "the" start [i]-like: "thE".
   - Now each body is fitted so that its blend with the schwa gives the men's onset F1 and F2 before 'ah' (at a
     0.2 cm² opening).
   - Onsets: dental 441 / 1427 (men 463 / 1491), alveolar stop 404 / 1427 (453 / 1599), lateral 458 / 1244 (546 / 1385).
     The posture prior holds F2 below the target.
3. **The cluster gap** (`SPEAKER_XOVER=1`).
   - boat's t released 70 ms before gently's d (the release rule for stops in clusters). The glottis re-adducted in
     that gap while the tract stood at 0.36 cm², which voiced a short vowel: "boat-uh-gently".
   - A voiceless stop released into another consonant now stays voiceless until that consonant: the glottis
     re-adducts into the next onset (adduction 0.35-0.48 through 3.86-3.89 s, was 0.41 → 0.95).
   - Crossing the two tongue envelopes was tried and did nothing: partial pulls toward two closures leave it open.
     Not kept.
4. **Bench (`d19` vs `d18`):** all −0.06, vowels −0.23, d −0.60, ih −0.35. Fricatives +0.90 (s +0.75, hh +2.1, k +1.2,
   n = 3-10).
5. Gate green (switches off).

**Renders.** `renders/d19/{moon,row,sells}_3_vowels_cluster.wav`: d18's version 2 plus `SPEAKER_DIPH=1
SPEAKER_XOVER=1` and the refitted bodies.

- Map: 03 (vowel targets: ow / aw from the men's paths, glides), 05 (coarticulation: locus bodies on F1 + F2; voiceless
  cluster gaps). A discovery line.
