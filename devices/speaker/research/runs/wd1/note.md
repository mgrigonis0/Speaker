# wd1: words on lines never tuned on (2026-12-22)

**Question.** How understandable are today's defaults on new lines, and which sounds are lost?

**Prediction.** Worse than Row; the voiced stops lost most.

**Tunnel check.** 1. Man and woman. 2. Words (Whisper small.en) and phonemes (wav2vec2 espeak, no word knowledge). 3. Real: the
Row line of 20 VocalSet singers (11 men, 9 women). 4. Today's defaults (2026-12-10a). 5. "pronunciation could be more human-like overall".

**Mechanism.** `newlines.py` (8 lines, judging only), `render.py`, `words.py`, `phones.py`.

**Evidence.** Words right on the 8 new lines: `words.json`. Man: 3 lines perfect, median 0.73. Woman: none perfect, median 0.44. Line n7
("big dogs dig deep holes behind the barn") fails in both.

Phonemes heard right:

| | man, new | woman, new | ours, Row | real men, Row | real women, Row |
|---|---|---|---|---|---|
| b d g | 61 % | 43 % | 50 % | 82 % | 100 % |
| p t k | 68 | 64 | 33 | 79 | 85 |
| **ch j** | **0** (5) | **0** (5) | 0 (2) | 73 (11) | 100 (9) |
| fricatives | 58 | 42 | 75 | 73 | 89 |
| nasals | 71 | 75 | 67 | 94 | 100 |

By sound (man / woman): p 6/6, 6/6; b 7/8, 6/8; k 3/4, 4/4; but **d 6/10, 1/10; t 6/12, 4/12; ch 0/4, 0/4; dh 5/11, 2/11**. d and t are
heard as p / b, dh as v, ch as s / sh.

**Reading.** The prediction half held: the split is by place, not by voicing. Sounds made with the lips or the tongue's back come
through; those made with the **tongue tip** (t d ch j th) are heard as lip sounds or lose their closure. The new lines have no
real singer, so the real columns are a different line. The recogniser reads sung vowels poorly even in real singers (18-32 %):
its vowel numbers say nothing here. Its Row word scores swing between renders of the same take.

**Heard.** Nothing sent.

**Trace.** `/home/claude/data/wd1/`; `phones.json`, `words.json`.

## The tongue tip: cause and a candidate

**Cause.** Two settings of the tip consonants' posture. `SPEAKER_CBODY` -1 holds the tongue's body back under t d n l s z th dh, and
the tip closes at 0.6 cm (behind the teeth) rather than on the ridge (d65: 1.2-1.5). d67 had measured it: next to back and mid
vowels the reals' F2 rises toward t d n, ours hardly. A low F2 beside a closure is what a lip sound has: hence d -> b, t -> p, dh -> v.

**Trying lines** (`devlines.py`, six lines, never counted as new; `cand.sh`, `score.py`), man / woman:

| candidate | t d | th dh | words |
|---|---|---|---|
| today | 11/32, 9/32 | 0/10, 1/10 | 0.43 / 0.31 |
| body neutral (CBODY 0) | 16, 14 | 8, 4 | 0.61 / 0.62 |
| tip on the ridge (ALVPLACE 1.4) | 19, 13 | 4, 0 | 0.59 / 0.35 |
| **both** | **24, 16** | **8, 3** | **0.81 / 0.63** |
| both + d68's locus weights | 23, 17 | 7, 1 | 0.77 / 0.57 |

The weights add nothing, so the candidate is the two settings alone.

**New lines** (not used to choose), today -> candidate:

| | t d | th dh | n l | words (mean) |
|---|---|---|---|---|
| man | 12 -> 17 of 22 | 5 -> 11 of 12 | 20 -> 20 of 22 | 0.64 -> 0.72 |
| woman | 5 -> 11 of 22 | 2 -> 5 of 12 | 20 -> 17 of 22 | 0.41 -> 0.45 |

**Against it.** CBODY -1 was chosen by ear (d65, 2026-12-01: "waaaay more understandable"), and d68's combined sets with this place were
turned down (they also carried a release change that swallowed sounds). Her n and l lose a little. Hence a ladder, not a default.

**Ladder.** `ladder.py`: today / one third (0.87, -0.67) / two thirds (1.13, -0.33) / full (1.4, 0); the man's three lines, then the woman's
(n4, d2, n7). Clicks: full 9, today 12, the middle steps 17-21. **Heard:** pending, key `blind_key.json`.

**ch and j are a separate fault** (0 of 5 on the new lines with every candidate). Against the singers' "gently": our silence before the hiss
20-48 ms (theirs 75), the hiss 158-170 ms (115-125), level and colour within reach. The closure is too short. Next.

## ch and j: a longer closure (`SPEAKER_AFFR_CK`, new, off = 1)

`SPEAKER_AFFR_CK` multiplies the closure's share of the pair. At 1.8 with `SPEAKER_AFFRJ` 1 (on top of the tongue-tip candidate) ours meets the
singers: silence 75 / 70 ms (theirs 75), hiss 110 / 130 ms (115 / 125). Trying lines: ch j heard right 1 -> 5 of 10 (man), 3 -> 6
(woman). **New lines (n5, n6): 0 -> 0 of 5 (man), 0 -> 1 of 5 (woman).** It does not carry over, so by the plan's rule it does not go to
the ear. The short closure is at most part of the fault. Next suspect: the man's sh itself, read as s in "shared", "cherries" and
"kitchen" (`SPEAKER_FRONT_K` 1 did not change it). Gate: all pass, sound unchanged with the switch off.
