# Plan: a believable spoken man and woman, learned from data (2026-12-08)

User 04:18: find spoken audio, analyse it, and build as believable a man and a woman speaking as possible, **not from
our model**, to show numerically what "believable" means. Text: something that covers all the consonants and vowels.
Time: up to 12 h. No comparison with our singer yet. "go".

## The approach: statistical parametric speech, learned from many speakers

- **Representation (readable numbers):** WORLD analysis (pyworld): pitch f0, spectral envelope over time, and
  aperiodicity (noise vs voicing per band), every 5 ms. These are the same quantities our model makes, so whatever is
  learned can be carried over.
- **Learned from data:** a small network per sex maps the text (phones, stress, position in word / phrase / sentence,
  neighbours) to:
  - each phone's duration;
  - the frame-by-frame f0, envelope (mel-cepstrum) and aperiodicity.
- **Generic voices:** trained on many speakers per sex (LibriTTS-R train-clean-100, CC BY 4.0), speaker-normalised,
  so the voice is an average man and an average woman, not any real reader.
- **Against over-smoothing** (the classic reason averaged voices sound muffled and robotic): global-variance and
  modulation checks against real speech, measured and reported.
- **Not used:** neural vocoders or pretrained TTS / voice models (a black box teaches us nothing), and copying real
  recordings.

## Stages and time (about 10 h)

| Stage | What | Time |
|---|---|---|
| A | Data: LibriTTS-R shards, kept as features only (disk); text to phones (espeak via the d105 phoneme set) | 1.5 h |
| B | Alignment: phone boundaries (wav2vec2 phoneme CTC, as d105) | 1.5 h |
| C | Analysis: WORLD features; numbered points per sex (durations, f0 shapes, envelopes over time, noise, onsets) | 1.5 h |
| D | Models: duration and acoustic networks per sex, CPU | 3 h |
| E | Synthesis of the test text, both voices; over-smoothing checks; fixes | 2 h |
| F | Listening files and report (repo and project) | 0.5 h |

## The test text

A few sentences that use every English consonant and vowel (checked by phone count), plus a question, so that the
rising pitch is tested too.

## Stop rules

- Nothing touches the singing model or its defaults.
- No downloads beyond the commercially safe sets; disk kept under its limit (raw audio deleted after features).
- If a stage clearly fails (for example, alignment is unusable), stop and report rather than patch around it.
