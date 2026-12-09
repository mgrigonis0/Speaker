# Morning report, 2026-12-10 (overnight from 2026-12-09)

Nothing became a default overnight. Four blind ladders wait for your ear. In each, one letter is today and three are
steps toward the real singers, in random order; the keys are in the repo and I'll open them after your answer. All
four use the Row start line.

## What to listen to (one line each: which letter, and does any sound wrong?)

1. **The man's throat** (`lr4/blind4/man_throat_A-D.wav`, the man). *The likely big one.*
   - I found what in our model empties his 2.5-3.5 kHz: the side pockets of the throat beside the larynx (the
     piriform fossae) join the tube too low.
   - Moved up to where the anatomy puts them, the gap the copy synthesis found mostly closes (2.8-3.5 kHz: real men
     +7 dB over ours → about −1 to +2), and his mids get a bit clearer.
2. **Her vowels, learned from real women** (`lr5/blind5/woman_vowels_A-D.wav`, the woman).
   - Each of her vowels follows the path the 9 real women's vowels take, learned from them and smooth (not the jumpy
     copy).
   - On a woman the learning never saw, it lands closer to her than today's rules in 7 of 9 women.
3. **The man's voice changing from note to note** (`lr3/blind3/man_variation_A-D.wav`, the man).
   - Real men's voice quality varies more between vowels than ours. This makes his folds close a little more or
     less on each note.
   - Small effect measured; may be subtle.
4. (From yesterday, already default: overshoot 0.1, preparation 0.07, the man's clarity 1.0, his breath x3.)

## What came out

- **His muddy, ring-less sound is in the throat model, not the steering.**
  - Learning his vowels from 11 real men gains nothing (9.7 → 9.5 dB).
  - Moving the piriform fossae is the first change in weeks that reaches his 2.5-3.5 kHz.
  - Still open: his 0.5-1.6 kHz is 2-5 dB too full.
- **Her limit is the steering, and data helps.**
  - From both lines of Row: held-out 8.4 → 7.7 dB.
  - With more sung material (other songs, the pop sets), this can become a general learned steering for her
    (the plan's stage D at full size).
- **Breath pressure alone changes loudness but not voice quality in our folds.** For note-to-note variation only the
  fold closeness works, and only partly.

## Suggested next (your call after the ladders)

- If the throat step helps: make it default, then look at his too-full 0.5-1.6 kHz the same way.
- If her learned vowels help: gather more sung lines (VocalSet's other English material, the pop sets) and learn a
  general version, including the vowel-to-consonant joins.

Details: `research/runs/lr3` to `lr5` (`note.md` each).
