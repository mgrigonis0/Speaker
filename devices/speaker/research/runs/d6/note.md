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

## The user's ear on the variants (2026-11-18), and the time-by-spectrum comparison with CHIMERA
**The ear.**
- "from second 22 that one loses a lot of it, but it gets dissected from the consonants". Second 22 is **variant 5,
  no nose**: the wobble is mostly the nasal coupling.
- "the" still sounds like "wa".
- "chimera still best, no others come close".
- Asked: "spectrum analysis comparison per time compared to chimera".

**Spectrograms, phone-aligned** (`moon_spectrograms.png`: each phone stretched to one unit; ours now / ours with no nose
/ CHIMERA with our phones and durations):
- Ours carries slowly moving resonance bands that cross each other through the vowels and nasals (2-5 kHz): the
  "formants swapping". CHIMERA's bands are flat in each vowel, with short transitions.
- **The engine is not making them on its own.** A frozen iy (one area function, constant pitch and breath, 1.2 s;
  `static_probe.py`, `static_now.png`) is perfectly steady. The glottal source alone (dU/dt, `source_vs_sound.png`) has
  flat harmonics.
- So the moving bands are the tract moving: the plan's transitions are long and overlapping, and the nose's coupling
  moves with the velum.

**Band levels per phone, ours − CHIMERA (dB)**, the same phones and durations, re each file's loudest vowel band:

| band | 0-0.5 | 0.5-1 | 1-2 | 2-3 | 3-4 | 4-5.5 kHz |
|---|---|---|---|---|---|---|
| mean \|difference\| | 8.4 | 11.9 | 13.5 | 16.1 | 15.9 | 14.6 |

1. **The voiced obstruents are nearly silent in ours.** CHIMERA keeps a voice bar through them; ours stops voicing, so
   the line is chopped into pieces ("dissected"):
   - "and the" (n d → dh): d −5 to −32 dB; dh −6 to −26
   - "give"'s g at the line start: −30 to −42
   - v −3 to −32
   - "cold"'s d: −9 to −48

   This is d2's starved airflow and abrupt devoicing in voiced obstruents, now heard as the loss of connection.
2. **The nasals are too bright at 1-2 kHz:** m +8.5 to +11.6 dB, n +2 to +11. A nasal murmur is dark: strong low,
   falling above about 1 kHz, an antiresonance in the middle. Ours rings like a vowel. That is the nose's coupling and
   its losses, the "wobble" part of variant 5.
3. **iy:** +14 dB at 1-2 kHz. Its F2 is too low (1852 Hz; CHIMERA and a man's /i/ higher), so "me" is dull.
4. **"the"'s vowel ('ah'):** +10 dB at 2-3 kHz and too back (F1 576 / F2 1023). With a silent dh, "the" → "wa".

**Next, in order of what the ear named:**
- (1) voicing through voiced obstruents: the glottis and mean flow, the cavity's give; pass mark from the men's voice
  bar
- (2) the nasal murmur's spectrum: the nose's losses and antiresonances from measured nasal bandwidths, and the
  velum's speed
- (3) the vowel targets of iy and of unstressed "the" (schwa)
