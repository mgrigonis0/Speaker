# d61 — a sung jaw; the consonants' edge (2026-11-30 21:56-, Opus 5.5)

**Evidence.** User 21:56: "the singing I imagine comes out more open than what Im hearing"; 22:03 "immediately I liked
the singing more" (jaw); 22:06: "all of the pronunciation is made very smooth and buttery. there's no edge on consonant
singing ... english isnt so smooth - it has edge."

**Question.** (1) Does a sung jaw open the sound? (2) Where is the edge missing, against real spoken and sung English?

**Prediction.** (2) The consonants' noise (bursts, hiss) is weak and the vowels return slowly.

## 1. SPEAKER_SINGJAW (score.py, cm, off by default)
Each vowel's posture lowered by _jaw (tongue body / blade / tip down d, lips part d / 2), on top of the note-driven opening.
F1 (Hz) at 0 / 0.5 / 1.0 cm: aa 630 / 673 / 711, eh 560 / 614 / 662, ii 318 / 431 / 506, ow1 382 / 468 / 533. Close
vowels move most (ii toward ih): the tongue should rise against the jaw (next). Stanza 1 of the user's poem at 0 / 0.5 /
1.0: renders/poem/jaw0, jaw05, jaw10.

## 2. The edge (`d61_edge.py`), men, V C V, medians
dip = level minimum in the consonant re the vowels; rise / fall = steepest level change, dB per 10 ms, at the
consonant's end / start; hf = 2-8 kHz peak in the consonant re the vowels' 2-8 kHz.
| class | GT speech | GT sung | ours (D59C) |
|---|---|---|---|
| p t k: dip / rise / hf | -30 / 8.2 / +7.0 | -27 / 12.2 / -1.4 | **-86** / **22.7** / **-9.4** |
| b d g | -23 / 8.1 / +3.5 | -23 / 6.4 / -0.8 | -19 / 8.5 / **-16.9** |
| s sh f th h | -20 / 15.0 / +11.0 | -26 / 17.1 / -1.0 | -22 / **7.7** / **+12.5** |
| z zh v dh | -10 / 4.5 / +0.1 | -10 / 4.0 / -2.7 | -7 / 2.9 / **-6.1** |
| m n ng, l r w y | like the singers | | like the singers |
(n ours 8-21 per class, singers 400-850.)

**Mechanism.** The edge of English consonants is their noise and their sudden returns:
- b d g have no burst (16 dB short), p t k 8 dB short (d57), z v dh hiss 3-4 dB short.
- After s / f / h the voice comes back at half the singers' speed (7.7 vs 17 dB / 10 ms): the buttery joins.
- Our closures are dead silent (-86 dB; singers -27: a voice bar, the room) and then jump (22.7): a click, not an edge.
- Our voiceless hiss peaks 13 dB over the singers' re the vowel: the harsh s.
- Speech vs singing: speech's consonants are 8-12 dB stronger against the vowels than sung ones (diction).

**Tunnel check.**
1. The whole consonant inventory measured against speech and singing, not one setting.
2. Places: the release (bursts: d57, k / p unsolved), the folds' return after voiceless sounds (d57 glottal brain), the
   closure's silence (no voice bar, no wall radiation in a closure), the hiss source level (JETG 0.19, never re-fitted
   in v2). Not yet: the timing of the consonants (durations).
3. Complete: release noise from the air through the opening contact; the folds' return; a closure's own sound.
4. Every consonant, every line.
5. The user hears the jaw stanza; the edge is a finding, nothing changed.

**Reading.** (1) The jaw opens the sound: the user liked it at once. (2) Prediction right: the missing edge is weak or
missing release noise (voiced stops most), a slow return after voiceless fricatives, and silent closures; the voiceless
hiss is too loud instead.

**Heard.** Jaw: "immediately I liked the singing more" (22:03; which depth not yet said).

**Trace.** The edge is measured on the renders themselves (2 ms steps); the per-sample trace of a d, a b and an s->V
return is the next look.
