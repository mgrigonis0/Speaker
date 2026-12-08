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

## Stage D: models (running)

`sp_train.py`: duration (bi-GRU over phones; best validation log-duration error 0.155, so about ±40 % per phone) and
acoustic (dilated 1-D convolutions over frames), one model for both sexes with a 16-number embedding per speaker; the
voice at synthesis is the mean embedding of the men or of the women.
