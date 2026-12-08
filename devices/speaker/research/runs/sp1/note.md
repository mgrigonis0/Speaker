# sp1: a believable spoken man and woman, learned from data (2026-12-08)

**Question.** User go 04:18 (plan `research/plans/speech_plan_2026-12-08.md`): from spoken recordings alone, and not
with our singing model, can an average man and woman be made to say a test text believably? Which numbers make it
believable?

**Prediction.** A small statistical model (text → durations, pitch, spectral envelope, noise; WORLD vocoder) trained on
many speakers gives clearly human prosody and voices, but sounds buzzy or muffled. The global-variance (GV) postfilter
should take away part of the muffle.

**Tunnel check.** 1. A man and a woman (averages of 38 men and 42 women). 2. Every 5 ms: f0, spectral envelope,
aperiodicity; per phone: duration. 3. LibriTTS-R train-clean-100 (CC BY 4.0, audiobook readers). 4. Read speech;
test text "Joy measured the thick beige rug with a yellow ruler, then she pushed it toward the window. Could you bring
the cheap vase, or should I wait in the garage? Pat's fresh hot soup was nearly finished by noon." (every English
consonant and vowel at least once; a yes / no question). 5. "believable".

## Stages A-B: data (done)

- 6 of the 18 train-clean-100 shards, at most about 200 s per speaker: **2778 utterances, 80 speakers (38 men, 42
  women), 4.3 h.** Sex by the speaker's median f0 (men under 150 Hz, women over 170; between: left out). Raw audio
  deleted after features.
- Phones from the CMU dictionary (stress taken from the dictionary; `lyrics.pron` drops it), words and punctuation from
  the text; times by CTC forced alignment (wav2vec2 espeak phonemes, as d105, **20 ms steps**); pauses split off by
  energy. Utterances with a word outside the dictionary are skipped.
- WORLD at 24 kHz, 5 ms: harvest f0, 60-dim coded envelope, coded aperiodicity.

## Stage C: what real speech does (`sp_analyse.py`, points.txt; median across speakers [q1 q3])

| # | Point | Men | Women |
|---|---|---|---|
| 1 | Pitch level / range (5-95 %) | 117 Hz / 13.5 st | 197 Hz / 13.2 st |
| 2 | Declination over a phrase | −1.4 st/s | −1.6 st/s |
| 3 | Phrase ends (last stressed vowel → end) | ',' +0.9 st, '.' −2.0 st | ',' +0.1, '.' −2.1 |
| 4 | Stressed vs unstressed vowels | +1.0 st | +0.7 st |
| 5 | Micro-pitch wobble in vowels (around a 50 ms smooth) | 13 cents | 15 cents |
| 6 | Rate; phrase-final vowel lengthening | 11.2 phones/s; ×1.32 | 11.7; ×1.33 |
| 7 | Pauses (detected) | about 60-65 ms | same |
| 8 | Vowel aperiodicity (low band) | −4.8 dB | −7.1 dB |
| 9 | Vowel tilt (2-4 kHz vs 0.5-1 kHz) | −16.7 dB | −20.6 dB |
| 10 | Envelope movement per 5 ms: inside vowels / at joins | 0.05 / 0.06 | 0.07 / 0.08 |

- Durations come in 20 ms steps (the aligner's frame), so per-class durations are coarse (vowels about 100 ms, stops
  about 60 ms, glides 40 ms).
- Question endings in audiobooks are mostly wh-questions (fall or flat: median +1.1 st men, 0 women), so a yes / no
  question is marked as its own input.
- Pause detection is conservative (short pauses only); sentence ends are mostly utterance ends.

## Stage D: models (done)

`sp_train.py`, CPU only: duration (bi-GRU over phones; best validation log-duration error 0.155, about ±40 % per
phone) and acoustic (dilated 1-D convolutions over frames, 4 M weights), one model for both sexes with a 16-number
embedding per speaker; the voice at synthesis is the mean embedding of the men or of the women.

- The acoustic model overfits fast: validation is best after about 1200 steps (half an epoch's worth of crops); a
  smaller model with dropout (`_v3`) was no better (validation, normalised: envelope 0.896 vs 0.912, f0 0.581 vs
  0.587). Kept: run 2's best.
- **The spectral envelope is the hard part:** the model explains the low cepstral terms (overall shape, tilt) but
  only about 10 % of the finer detail across speakers. Pitch and duration it learns much better.

## Stage E: synthesis, measured on the same points (done)

Three versions per voice (`listen/`):
- **raw**: the networks alone;
- **plain**: + the GV postfilter on the envelope;
- **tuned**: + each point set to the real speakers' median, one at a time, each with a stated reason (`sp_synth.py`):
  pitch level and range (1), declination (2), accent size (4: only the slow part of the f0's movement; phrase levels
  spread instead, which is where the real range comes from), f0 frame noise smoothed (5: the network's f0 wobbled 43
  cents, real 13), rate and final lengthening (6), vowel tilt (9), and the envelope's movement inside vowels
  (10: the fast part scaled up, away from the joins).

| Point | Man: real | plain | tuned | Woman: real | plain | tuned |
|---|---|---|---|---|---|---|
| pitch level (st re 1 Hz) | 82.45 | 84.72 | 82.45 | 91.57 | 86.79 | 91.57 |
| pitch range, st | 13.48 | 7.28 | 11.29 | 13.23 | 8.27 | 13.15 |
| declination, st/s | -1.38 | -0.87 | -1.38 | -1.56 | -1.66 | -1.40 |
| accent, st | 1.01 | 1.57 | 0.96 | 0.66 | 1.64 | 0.67 |
| micro-pitch, cents | 13.01 | 7.63 | 10.95 | 15.04 | 7.68 | 9.72 |
| rate, phones/s | 11.19 | 9.66 | 11.65 | 11.67 | 9.51 | 12.20 |
| final lengthening | 1.32 | 1.63 | 1.32 | 1.33 | 1.68 | 1.35 |
| fall at '.', st | -1.98 | -3.76 | -3.27 | -2.14 | -3.28 | -2.18 |
| vowel noise, dB | -4.78 | -6.83 | -6.45 | -7.10 | -7.09 | -7.09 |
| vowel tilt, dB | -16.65 | -16.16 | -17.09 | -20.61 | -16.15 | -19.34 |
| envelope movement in vowels | 0.05 | 0.01 | 0.04 | 0.07 | 0.01 | 0.04 |
| envelope movement at joins | 0.06 | 0.06 | 0.06 | 0.08 | 0.06 | 0.06 |

- What the raw model gets wrong is exactly the classic "average voice": everything too flat and too still (range 7-8 st
  vs 13; envelope movement in vowels 0.01 vs 0.05-0.07), too slow (9.5-9.7 phones/s vs 11-12), final syllables
  stretched (×1.6-1.7 vs ×1.3), and her pitch too low (150 Hz vs 197) because the mean of the women's embeddings is not
  the mean woman.
- Still off after tuning: the man's vowels are 1.7 dB less noisy (breathier in real men), phrase-final falls a bit
  deep for him, the yes / no question does not rise (only a handful in the audiobooks).
- **Words** (Whisper, `clarity.txt`): raw 0.69 / 0.74, plain 0.77 / 0.77, tuned 0.79 / 0.72 (man / woman). Most
  sentences come through; the misses are consonant clusters and word edges ("Joy" → "He", "beige rug", "noon").

## Stage F: listening files

`listen/raw_*.wav`, `plain_*.wav`, `tuned_*.wav` (man, woman). The text: "Joy measured the thick beige rug with a
yellow ruler, then she pushed it toward the window. Could you bring the cheap vase, or should I wait in the garage?
Pat's fresh hot soup was nearly finished by noon."

**Reading.** From 4.3 h of read speech and two small CPU networks, the voices are intelligible and clearly human in
rhythm and melody, but buzzy (WORLD) and smoothed. The numbers that separate believable from not, in this data:
pitch range made by phrase levels (not by big accents), small accents (+0.7-1 st), real declination (−1.4-1.6 st/s),
micro-pitch of 13-15 cents, 11-12 phones per second with ×1.3 final lengthening, and an envelope that never stands
still inside a vowel (0.05-0.07 per 5 ms). Each is now a number our singer can be held to.

**Heard.** User 2026-12-08 11:28: "Its not fully understandable, because It has this this buzz, at the lower end, and Its not fully flushed. BUT plain and tuned both have a feeling of a real human. Tuned even more so. It sounds like a human just through a broken speaker." So the measured points (prosody, timing, envelope movement) carry the humanness; the buzz and the missing fullness are the vocoder and the smoothed fine spectrum.
