# s1 — stop point S1 (Fable, 2026-11-11 02:40): is the women's pitch ceiling the folds or the vowel?

**Question.** P3 saw the woman's folds fall silent above ~330 Hz. Is that the fold model (IF72 + Q), or the pitch meeting the vowel's F1?

Decision and step 3b: `../../plan-2026-11-11.md` revision 2. Data: `f_p8.jsonl`, `f_p12.jsonl`, `f_p12_sing0.jsonl`, `f_p20.jsonl`, `m_p12.jsonl` (`prototype/f1_lock.py`).

## Revision 2 (Fable, stop point S1, 2026-11-11 02:40) — the fold decision and where "muffled" goes
**Decided: keep IF72 + Q through steps 4-6; no fold-model port now. A new step 3b (breath, pitch map, vowel opening;
all in `score`) runs before step 4.** Thresholds are proposals: the user may change them.

**What P3 could not tell apart.** P3 named a ceiling of the folds near 300-350 Hz. Its own map already had the woman's
/a/ at 464 Hz (10 cmH2O, Q 3.2, the last Q tried), so the limit is per vowel. One probe before deciding (held vowels,
the woman's body, Q 1.0-5.3, 0.85 s; "voiced" = pitch found and level within 10 dB of the row's loudest; script in the
appendix; run from a scratch folder, nothing in the repo changed).

**Prediction** (written first): 1. her /a/ voices to ≥ 480 Hz; 2. /i/ /u/ /o/ stop within ±15 % of the shape's own F1 at
both pressures; 3. opening them toward /a/ raises the top note with F1 (≥ 60 % of the F1 rise); 4. the speech larynx
posture moves the ceiling < 10 %.

| shape (woman) | F1, Hz | top voiced note, 8 cmH2O | 12 cmH2O | top / F1 at 12 |
|---|---|---|---|---|
| aa | 689 | 525 | 646 | 0.94 |
| eh | 565 | 500 | 553 | 0.98 |
| ow0 / ow1 | 506 / 458 | 445 / 394 | 478 / 432 | 0.94 |
| uu | 431 | 381 | 409 | 0.95 |
| ii | 366 | 299 | 320 | 0.87 |
| ii moved 30 % / 60 % toward aa | 560 / 678 | 488 / 527 | 540 / 650 | 0.96 |
| uu moved 30 % / 60 % toward aa | 560 / 646 | 495 / 526 | 545 / 621 | 0.97 / 0.96 |
| ow1 moved 50 % toward aa | 630 | 518 | 605 | 0.96 |

- Speech posture (`V2_SING=0`, 12 cmH2O): aa 687 (F1 732), ii 347 (393), uu 410 (431), ow1 438 (458): the same ratio.
- 20 cmH2O: ii climbs to 371 Hz, then **jumps to 660-814**; uu 426 → 669-872. No note in between.
- The man (12 cmH2O): aa 528 (F1 630), ii 296 (350), uu 368 (404); ii half opened 544 (598).
- All four predictions met (2: 6-13 % below F1 at 12 cmH2O, 12-18 % at 8).

**Reading.** The folds themselves reach 525 Hz at 8 cmH2O and 646 at 12: above every note P3 lost (330-430 Hz). What
stops them is **the pitch meeting the vowel's first resonance**: F0 locks just under F1 and cannot cross (the tract
load; Titze's level-2 interaction, map 04). Her silent notes are close vowels sung above their F1. More pressure does
not cross it (P3: 10 silent of 54 at 10 cmH2O), opening the vowel does, one for one.

**Why the fold model stays.**
- The step-3 criterion fails as written (22 % failing), but it measured the tract load, not the folds' range. My
  criterion assumed a failure would be the folds'; it was not.
- A body-cover port is not shown to cure a lock that comes from the load, and the archive's own body-cover folds topped
  at 333 Hz on /a/ (map 04, S3c). It would cost sessions and reset every calibration under steps 4-6.
- **Debt, declared:** people do sing through F1 (with jumps when careless); ours cannot at 8-12 cmH2O and leaves a wide
  forbidden band (371 → 660 Hz). The fold-tract coupling is stronger than in people, or the two-mass folds are captured
  too easily. It limits notes above ~650 Hz and close vowels sung unmodified. It reopens with registers (step 8), or
  earlier at S3 if the opening rule below ends at its bound.

**Where "muffled" goes: the singer's breath, in the plan.** Lung pressure is control (kind b), not a body constant and
not a bench switch (`HB_P0` is bench only: typed text would get none of it). It must be set **before step 4**: the
pressure behind every closure sets the burst, the hiss and the breath after the release, so stops fitted at 5.7 cmH2O
would be fitted twice.

