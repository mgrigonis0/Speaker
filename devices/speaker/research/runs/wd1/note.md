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
