# Speech exercise: report (2026-12-08)

Your task: from spoken recordings alone, not our singing model, make a believable man and woman, and show in numbers
what "believable" means. Details: `research/runs/sp1/note.md`.

## What to listen to

`research/runs/sp1/listen/`, each in a man's and a woman's version (`_man`, `_woman`):
- `raw`: what the learned model says on its own;
- `plain`: + a standard fix for over-smoothed voices;
- `tuned`: + every measured "believability" number set to the real speakers' median.

The text uses every English consonant and vowel: "Joy measured the thick beige rug with a yellow ruler, then she
pushed it toward the window. Could you bring the cheap vase, or should I wait in the garage? Pat's fresh hot soup was
nearly finished by noon."

## What I built

- **Data:** 80 audiobook readers (38 men, 42 women), 4.3 hours (LibriTTS-R, CC BY 4.0, safe to use commercially).
- **Representation:** pitch, the spectrum's shape and how noisy each band is, every 5 ms; phone by phone, aligned to
  the text.
- **Model:** two small networks, trained on the CPU here. One learns how long each sound lasts; the other learns the
  pitch and spectrum over time. The voice is the average of all men or all women, so it is nobody in particular.

## What came out

1. **Intelligible, but buzzy and smoothed.** A speech recogniser gets about 70-80 % of the words. The misses are
   consonants and word edges ("Joy" → "He", "noon").
2. **The raw model sounds like the classic "average voice", and the numbers show why:**
   - pitch range about half the real one (7-8 vs 13 semitones);
   - the spectrum stands almost still inside vowels (5x less movement than real speech);
   - too slow (9.5 vs 11-12 sounds per second), with the last syllable of each phrase stretched too much;
   - her pitch too low (150 vs 197 Hz).
3. **The "believable" numbers, measured on real speakers:**

| What | Men | Women |
|---|---|---|
| Pitch level | 117 Hz | 197 Hz |
| Pitch range in an utterance | 13.5 semitones | 13.2 |
| Pitch drift down over a phrase | −1.4 semitones/s | −1.6 |
| Stressed vs unstressed syllables | +1.0 semitone | +0.7 |
| Tiny pitch wobble within a vowel | 13 cents | 15 |
| Speaking rate | 11.2 sounds/s | 11.7 |
| Last syllable of a phrase | ×1.32 longer | ×1.33 |
| Spectrum movement inside a vowel (per 5 ms) | 0.05 | 0.07 |

   - The real range comes from whole phrases sitting at different levels, not from big accents on single syllables.
     Our model did the opposite.
4. **Tuned matches these numbers.** Each change has a reason in the note. Whether it sounds more believable is your
   call.

## What it means for the singer

These numbers are a checklist our model can be held to, especially the spectrum's movement inside vowels, and the
pitch wobble and drift. The ear test decides which of them matter.

## Limits

CPU only, 4.3 h of data, and timing aligned to 20 ms. The spectrum's fine detail is the weakest part: the model learns
only about 10 % of it. A neural vocoder would sound far better, but it would teach us nothing, which is why I didn't
use one.
