# d47 — moving between notes: carry-over fitted to the singers (2026-11-27 17:02-, Opus 5.5)

**User (17:02):** "go B, and yes, go build that." B: the organic attacks off (default, e03c199). "That": replace the
random scoop with the voice carrying over from the previous note at the singers' measured speed, fresh starts (first
note / after a pause) with their own small attack, fitted by step class to NUS + GTSinger; one model owns transitions.

**Question.** Fitted per step class to the singers' note changes, does a carry-over model match their timing, speed and
overshoot, and does the voice stay as clear?

**Prediction.** Timing and 10-90 % speed can be matched within 10 ms; the overshoot follows from the damping; clarity
unchanged (pitch moves inside the consonant, mostly).
(Timing and speed: right. Overshoot of falls: short of the singers. Clarity: smooth meter unchanged, Whisper down.)

## 1. The singers (`d47_trans.py`; men, sung, consecutive vowels >= 0.15 s, gap <= 0.4 s, |step| >= 50 c)
NUS 1 944 changes, GTSinger tenor 3 330. The 50 % point re the second vowel's onset: **falls ~110 ms before** it (in
the consonant / end of the previous vowel), **rises at the onset** (-4 ms). 10-90 % time: falls 45-55 ms, rises
110-180 ms (bigger rises slower). Overshoot (share of the step): falls 0.11-0.18, rises 0.03-0.13; small steps more.
Fresh starts (NUS 1 252 / GT 2 012): onset median -16 / -13 c (q10 -247 / -170, q90 +66 / +54), settle 40 ms.
Today (d38's F0SHAPE): falls 50 % at -16..-38 ms (too late), 10-90 55-78 ms, overshoot 0.30-0.35 (too much); rises at
-32..-39 ms (too early) and 45-52 ms (too fast).

## 2. The model (`SPEAKER_F0SHAPE2`, `SPEAKER_F0FRESH`; score.note_f0_2)
Per change a 2nd-order step response: damping from the class's overshoot, natural frequency iterated to its 10-90 %
time, 50 % placed at the class's time re the vowel onset (never before the previous vowel's first 50 ms); d38's
measured preparation kept. Fresh starts: an offset drawn from the singers' deciles, relaxing with tau 40 ms. Three
render-measure passes (`d47_fit.py`) corrected the engine's placement / speed (`adj.json`, SPEAKER_F0SHAPE2_ADJ).

| 150-400 c | t50 singers / ours | 10-90 singers / ours | overshoot singers / ours |
|---|---|---|---|
| falls 150-250 | -0.106 / -0.107 | 0.045 / 0.045 | 0.14-0.18 / 0.058 |
| falls 250-400 | -0.115 / -0.113 | 0.050 / 0.050 | 0.11-0.15 / 0.046 |
| rises 150-250 | -0.004 / -0.004 | 0.11-0.135 / 0.120 | 0.10-0.13 / 0.093 |
| rises 250-400 | -0.004 / -0.006 | 0.16-0.18 / 0.187 | 0.03-0.11 / 0.091 |
Falls' overshoot comes out below its input (the tube / glottis smooths a 45 ms move): open, the input needs raising
by a measured factor. 50-150 c classes: 3-6 of ours, unfitted.
Bug found and fixed: the fresh-start draw used one seed for every line (all 22 lines started +85 c sharp); now per
line and note: onset median +17 c (q10 -54, q90 +103) vs singers -15 (n = 22: the deep flat starts are rare draws).

## 3. The 22 lines (men)
| | D47A today | D47B carry-over + fresh |
|---|---|---|
| vowel middles > 50 c off the note | 0 % | 0 % |
| median tuning error / middle spread | 5.0 / 33 c | 5.0 / 38 c |
| worst excursion > 300 c | 2 % | 8 % |
| note holding (2nd half within +-30 c) | 0.94 | 0.83 |
| smooth clarity, nats (better / worse lines) | -2.680 | -2.688 (4 / 3) |
| Whisper word accuracy | 0.655 | 0.584 |
| click events | 5 | 6 |
Whisper's drop sits on four lines in both B renders (before and after the seed fix): n2 "Amazing grace" 1.0 -> 0.33,
m2 "Old MacDonald", m3 "Clementine", m5 "Home on the range"; m4 "Swing low" improved 0.2 -> 0.7. The smooth meter
does not move. Hold drops because the singers' overshoot and late rises now reach into the vowel.

**Reading.** The singers move down early (inside the consonant) and fast, and up at the vowel and slowly; d38's shaping
had both the wrong way. The fitted model matches their timing and speed per class; the falls still undershoot the
singers' overshoot. Whisper hears four lines worse while the smoother clarity meter is level: not yet explained (a
pitch move inside a vowel onset is a candidate). Not for default before the ear and that check.

## 4. Listening
`renders/listen_d47/{home,mary,happy,twinkle,clementine}_men_A_B.mp3`: A today (attacks off, d38's note changes) | B
the carry-over model + fresh starts (SPEAKER_F0SHAPE2 1, SPEAKER_F0FRESH 1, SPEAKER_F0SHAPE2_ADJ = adj.json).
Defaults unchanged until the user's ear.
