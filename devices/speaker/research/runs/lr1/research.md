# What makes a synthetic singing voice sound human

## The evidence

### Pitch movement matters most

Listeners judge a sung voice's naturalness mostly by how its pitch moves, and the movements at note changes weigh
most. When real singers' F0 contours were resynthesised with one fluctuation removed at a time, every removal lowered
rated naturalness, and removing the overshoot (the pitch passing beyond the new note just after a change) cost the
most; a contour smoothed of all fluctuations was rated far below the rest
([Saitou 2005](https://doi.org/10.1016/j.specom.2005.01.010)). The same group later morphed amateur singers toward
their trained selves and found the pitch side moved ratings more than the spectral side, with vibrato, then the
singing formant, then overshoot, then preparation as the order of single-feature gains
([Saitou 2009](https://doi.org/10.21437/interspeech.2009-65)). Their measured sizes give targets: vibrato about
5-6 Hz and 40-65 cents, overshoot 11-18 % of the interval peaking 130-220 ms after the change, preparation about 10 %,
and fine fluctuation above 10 Hz of about 20 cents on average.

### A spectrum that moves with the voice

A vibrato is more than a moving pitch: as the partials sweep across fixed resonances, each one's level rises and
falls, and removing that spectrum modulation made synthetic vibrato sound thin and whistly, while random variation of
the vibrato's own rate and depth made no audible difference
([Maher 1990](https://doi.org/10.1016/0003-682x%2890%2990045-v)). In our physical model this modulation comes for free
from the tube, which is one reason a physical model is worth keeping.

### Breath and irregularity in the source

Aspiration noise was the cue listeners used most for voice quality, ahead of the first harmonic's level, and natural
voices change their quality over an utterance; a voice with no such change sounded less natural
([Klatt 1990](https://doi.org/10.1121/1.398894)). Women's H1-H2 measured about 6 dB above men's there. Adding both
jitter and shimmer made synthesised vowels pass as human more often than either alone or neither
([Yamasaki 2017](https://doi.org/10.1016/j.jvoice.2016.09.020)) (not read in full). In speech synthesis, putting
breaths between phrases raised preference ([Székely 2020](https://doi.org/10.1109/icassp40776.2020.9054107)) (not read
in full).

## Our singer against real singers

Measured the same way on VocalSet's "Row, row" (11 men, 9 women) and on ours (`factors.txt`):

| Factor | Real men | Ours | Real women | Ours | Evidence of effect |
|---|---|---|---|---|---|
| Overshoot (cents) | 56 | 31 | 52 | 27 | largest single effect (Saitou 2005) |
| Overshoot peak (ms) | 133 | 170 | 145 | 160 | |
| Preparation (cents) | 32 | 15 | 36 | 16 | smaller effect |
| Fine fluctuation > 10 Hz (cents) | 5.0 | 3.5 | 6.3 | 3.4 | significant (Saitou 2005) |
| Voice quality change across vowels (H1-H2 sd, dB) | 5.1 | 3.2 | 8.3 | 8.8 | Klatt 1990 |
| Spectral tilt change across vowels (sd, dB) | 8.9 | 8.2 | 7.7 | 6.3 | |
| Loudness range over the line (dB) | 8.9 | 7.6 | 8.3 | 9.6 | |
| Breath in vowels | sp2: the man was 5 dB too clean (now breath x3) | | | | most important cue (Klatt 1990) |

## Ranked for testing

1. Overshoot: the largest gap (half the real size, both voices) on the factor with the largest proven effect.
2. Fine fluctuation: ours is about 40 % too smooth in both voices.
3. Preparation: half the real size in the vowel before a change (ours falls in the consonant).
4. The man's voice quality hardly changes from vowel to vowel.
5. Vibrato's spectrum modulation: our tube makes it already; to be checked on vibrato takes.

Coverage: The Saitou 2005, Saitou 2009, Maher 1990 and Klatt 1990 papers came to me as an automatic summary of their full text, not the text itself (Klatt 1990: only the first half, which holds the measurements and the stated result), so check an exact number against the paper before you reuse it.
