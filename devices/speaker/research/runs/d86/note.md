# d86: her opening ratio (the hollowness): F1 kept at the note, as women do

**Question.** Why "hollow"? d78_model on today's default (her own vowels, d84): at C4-D4 her i is F1 448 Hz and u
408-494 where VocalSet's women sing 296 / 290: the men's high-note rule (F1 >= 1.43 x the note) opens her close vowels
on every note from C4 up, toward "ih" / "uh".

**Prediction.** With her own ratio at the published law (R1 ~ F0: Joliveau, Smith & Wolfe 2004) her i / u stay close
at C4 and open gradually with the note, as the women's do (d80: F1 nearly doubles C4 -> F#5).

**Mechanism.** `score.jaw_posture`: SPEAKER_OPEN_K_F (new, unset = the men's 1.426) = her opening ratio along the voice
axis; the man unchanged. 1.0: the law, no fit.

**Tunnel check.** 1. Her close vowels on every note. 2. Opening rule, postures, F3 (d85). 3. Her own vowel modification.
4. Every female note. 5. "a bit more hollow".

**Evidence.** F1 Hz at MIDI 60 / 62 / 65 / 69 (d78_model): today i 448 / 452 / 377 / -, u 408 / 494 / 428 / -; ratio
1.0: i 280 / 309 / 359 / 448, u 282 / 297 / 350 / 448 (women at C4: i 296, u 290). 1.15: i 295 / 348 / 377 / 448.
a e o unchanged (their F1 is above the note).

**Reading.** The hollowness has a named cause: the men's opening rule on her close vowels. Ratio 1.0 follows the women.

**Heard.** User 08:27 on her_open.wav: "who knew becomes very unpronouced, so A Is better. but the overall sound B might be better". Not adopted alone; cause of "who knew": her u's lips (d87).

**Trace.** `d78_model.py 60,62,65,69 5500` with SPEAKER_OPEN_K_F=1.0 / 1.15 (printed above); `d86_listen.py`.
