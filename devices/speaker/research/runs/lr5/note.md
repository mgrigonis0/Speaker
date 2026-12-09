# lr5: her vowels learned from the real women (overnight 2026-12-09)

**Question.** lr1 showed her tube can follow a real woman (copy 4.7-5.8 dB vs today's rules 6.7-8.9): her limit is the
rules. Does steering her vowels by what the real women do, learned from them, bring her closer?

**Prediction.** Each vowel's posture course, taken from 9 women's copied postures, beats the rule's single target on
a woman left out.

**Tunnel check.** 1. The woman. 2. Shape error at the sung harmonics (lr1 `diag.py`'s measure). 3. VocalSet Row, the
first line, 9 women (CC BY 4.0). 4. Her tube with today's defaults. 5. "un-organic timbre", "more human".

**Mechanism.**
- `learn.py`: each vowel's posture over its own course (8 points), the median over all its instances in the 9 women's
  copied postures (lr1 `invert.py`).
- New, off by default: `SPEAKER_LEARNV` (the file) and `SPEAKER_LEARNV_K` (0 = the rules' posture, 1 = the learned
  course), only where no consonant holds the tract, faded at the edges, the woman only (`score.learned_vowels`).
  Unlike the copy (frame by frame, which jumped: "tons of artifacts"), the course is a smooth median.

**Evidence.** One woman left out at a time, the course learned from the other 8 (shape error, median over her vowel
frames): learned beats the rule for 7 of 9 women; median over women 8.40 → 7.53 dB.

**Reading.** Learned from the real women, her vowels come closer to a woman the course never saw. The data is one line
of one song (9 lines, 10 vowels each), so this is her vowels for these words, not yet a general steering: a general one
needs more sung lines (VocalSet's other excerpts, the pop sets) — the plan's stage D at full size.

**Heard.** User 2026-12-09 21:03, blind (`blind5/woman_vowels_A-D.wav`, key `blind5_key.json`, Row start line,
the woman only): "for women wovels, there's little silence artifacts, so can't pick any letter". No verdict; LEARNV
stays off. The dropouts must be found before this ladder can be judged again.

Note: the first render of "today" had the learned course on (the setting was exported for the whole ladder); caught
by comparing the files (identical to K 1.0) and rendered again without it.

**The man, the same way** (`LR_SEX=male learn.py`, 11 men): learned 9.54 vs rule 9.68 dB (median over men; better for
6 of 11). No gain worth a ladder: his limit is the tube (lr1, lr4), not the steering. `his_vowels.pkl` kept.

The learned files are kept here (`her_vowels.pkl`, `his_vowels.pkl`); SPEAKER_LEARNV takes a path.

**More data: the song's second line** (`LR_LINE=2` in lr1 `prep.py`; "merrily x4, life is but a dream", 17 vowels per
woman, copied the same way): both lines together give 8 vowels (ee 63 instances, ah 63, eh 45, o 36, ...). Held out,
one woman at a time: rule 8.40 → learned 7.72 dB (median), better for 6 of 9.
- Files: `her_vowels_l1.pkl` (line 1 only: the one the blind ladder used) and `her_vowels.pkl` (both lines).
