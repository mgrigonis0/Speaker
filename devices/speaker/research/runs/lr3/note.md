# lr3: the man's voice quality from vowel to vowel (overnight 2026-12-09)

**Question.** Real men's voice quality changes from vowel to vowel more than ours (lr1 factors: H1-H2 sd across a Row
line's vowels 5.1 [4.9 6.1] dB real, ours 3.2; loudness range 8.9 vs 7.6 dB). Klatt and Klatt 1990: a voice whose
quality never changes over an utterance sounds less natural. Can a note-to-note change be added, and is it heard?

**Prediction.** Breath pressure varying from note to note (as a singer's does) moves loudness and voice quality
together.

**Tunnel check.** 1. The man. 2. H1-H2 sd across the line's vowels, loudness range (lr1 `factors.py`). 3. VocalSet Row
(11 men). 4. Ours, Row subset (men 1, 10, 11). 5. "un-organic".

**Mechanism.** Two new switches, both off by default:
- `SPEAKER_PLVAR` / `SPEAKER_PLVAR_M`: each note's breath pressure x a random draw (sd in dB of level), glided 60 ms.
- `SPEAKER_ADDVAR_M`: each note's fold adduction for the man + a random draw (sd; clipped −0.3 .. +0.15), only where
  the folds are adducted, glided 60 ms.

**Evidence** (men, H1-H2 spread / loudness range, dB; real 5.1 / 8.9):

| Setting | H1-H2 spread | Loudness range |
|---|---|---|
| today | 3.4 | 7.3 |
| pressure sd 2 / 4 / 6 dB | 3.5 / 3.5 / 3.5 | 9.3 / 11.7 / 13.9 |
| adduction sd 0.1 / 0.2 | 3.9 / 4.1 | 10.7 / 12.9 |

- Pressure moves only loudness in our model, not voice quality: the prediction failed.
- Adduction moves voice quality, but half as much as needed, and loudness too much with it.

**Reading.** Our folds' voice quality responds weakly to both levers; the real men's 5 dB spread is out of reach without
overshooting loudness. A small adduction variation is the only candidate.

**Heard.** User 2026-12-09 21:03, blind (`blind3/man_variation_A-D.wav`, key `blind3_key.json`, Row start line,
the man only): "for variation, only D doesnt have weird whisper-like singing, so I pick D". D = today. Varying
adduction makes notes breathy (whisper-like) at every step tried, so ADDVAR_M stays off.
