# d6 — the "wobble" still heard; finding it by switching parts off (Opus 5.5, 2026-11-18)

**Question.** The user, after d5: "maybe veeeeery slightly better, but still ... that wobbly effect and now another kind
of wobble on top"; boat weird; down heard as /boawn/; "give me" an "alien-like wobble". d5's offset chirps are not the
whole of it. What is?

**Prediction.** Before measuring: fast pitch or loudness modulation inside the vowels, or formant paths going back and
forth at the consonant boundaries.

**Method.** Measurement only.
- `prototype/wobble_probe.py`: inside vowels ≥ 0.2 s, the 3-20 Hz modulation of F0 (cents), level (dB) and F1 / F2
  (Hz); HNR, jitter, shimmer. Men (the bench's cuts) / ours / CHIMERA.
- `prototype/trans_probe.py`: at every vowel ↔ consonant boundary (±60 ms), the largest 5 ms F1 / F2 jump, and the path's
  travel ÷ its net change (1 = a straight glide).
- `nasal_f1.py`; the plan's own formants per frame (`sv_fit.formants4` on the plan's area functions).
- Scoreboards `runs/d6base`, `runs/d6vpt100`, `runs/d6vpt100_k45`.

**Reading.**
- **Inside the vowels ours is not wobblier than the men** (median, d5hum):

  | | F0 3-20 Hz | level | F1 | F2 | HNR | shimmer |
  |---|---|---|---|---|---|---|
  | men | 12.4 cents | 0.45 dB | 9.3 Hz | 23 Hz | 23 dB | 1.9 % |
  | ours | 15.6 cents | 0.40 dB | 12.2 Hz | 25 Hz | 29 dB | 0.65 % |
  | CHIMERA (prescribed pulse) | 3.0 cents | | 1.7 Hz | 7 Hz | | |

  Not the steady part.
- **At the consonant boundaries ours moves about twice as much as the men, and back and forth.** All boundaries:

  | | largest F1 / F2 jump | travel ratio F1 / F2 |
  |---|---|---|
  | men | 130 / 179 Hz | 1.7 / 2.3 |
  | ours | 254-324 / 636 Hz | 2.6-2.7 / 2.8-3.2 |
  | CHIMERA | 79 / 219 Hz | 1.4 / 1.8 |

  - Nasals: F2 jump 513-617 Hz (men 130). Fricatives 830 (332). Stops 786 (397).
  - The plan's own formants (its area functions) move smoothly through "give me the moon" (10 ms steps). So the jumps
    are made between the plan and the sound: the coupling, the sources, or the tracker on our cleaner signal (HNR 29 vs
    23).
- **Nasal coupling is part of it.** The port swings 0 → 1.04 cm² in about 35 ms (VP_TRANS = the tongue's CV_TRANS). A
    slower velum (100 ms) takes the nasal F2 jump from 617 to 372 Hz. A smaller port alone does not help. The other
    boundaries do not change.
- **The vowels' targets:** "the"'s vowel is 'ah' at F1 576 / F2 1023 Hz, a back vowel near [ɔ]. An unstressed "the" is
  a schwa (F2 near 1500). With dh voiceless-quiet, "the" → "wa". "me"'s iy sits at F2 1852 (a man's /i/ ≈ 2200-2300):
  too central.
- **Not found yet: one mechanism behind the "alien wobble".** The measures point to the boundaries, not to one part.
- **So the user's ear is asked to locate it:** `renders/d6/moon_variants.mp3`. The moon line seven times, each after
  1-7 soft beeps:
  1. now (the default)
  2. all noise sources off
  3. the ear off (the body's pitch map only)
  4. a slow velum (100 ms) with a smaller port (× 0.45)
  5. no nose at all (port × 0)
  6. the human-speed ear (d5)
  7. CHIMERA

  The variant where the wobble goes away names its part.

- Map: a discovery line when the part is found.
