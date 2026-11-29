# d54 — whole-line judging and the consonant brain (2026-11-29 02:35-, Opus 5.5)

**User (02:35):** "no hand fixes. make c default and go on next training step".

**Question.** Does a whole-line judge (our render of a singer's own sung phrase, scored by how readily Whisper hears its
words) rank brain versions as the held-out 22 lines do, and can the consonants' timing be trained on it?

**Prediction.** The judge ranks the known velum versions in the held-out order; per-group hold and movement-time
scales find a few small gains that also hold on the 22 lines.

## 0. C is the default
SPEAKER_VBADJ = runs/d53/vbadj_keep.json (the learned velum corrections); renders sample-identical to D53K; gate
re-recorded (ab5a0f9).

## 1. The judge (`d54_lines.py`)
289 phrases of the GTSinger tenor (EN-Tenor-1, Control_Group; 36 pop songs, none of the 22): split at breaths, one
note per syllable (a melisma: its first note held), dictionary words only. Score: Whisper's mean log-probability per
token of the phrase's words on our render of its words and notes (asr_lp's smooth clarity).
First 40 phrases, the known velum versions: rules -3.356, C (kept corrections) -3.357, v3 all -3.399, v1 -3.533 nats
/ token: the held-out order (22 lines: -2.574, -2.578, -2.662, ~-2.80). ~250 s per setting on 2 cores.

## 2. The consonant brain (`score.CB`, SPEAKER_CBRAIN; `d54_cbrain.py`)
Residual on the rules: per consonant group (voiceless stops, voiced stops, sibilants, other fricatives, nasals, l / r,
w / y, h) a scale of the hold and of the movement time in / out; {} or all 1 = the rules exactly (checked, 22 plans).
