# d15 — "boat gently down": the consonants' pitch leaps, and the vowel of "down" (Opus 5.5, 2026-11-18)

**Question.** The user: listen to "boat", "gently", "down"; compare with real recordings by spectrum. The wobble sounds
like a really fast octave up and down on consonants, worst in "Give me ...". d14 (note glides) was not it.

**Prediction.** If the leap is the folds' runaway (d10-d13) at partly parted folds, our voiced frames inside voiceless
consonants sit well above the vowel's pitch, and the men's do not.

**Method.**
- `d15_cluster.py`: narrow- and wideband spectrograms of our "boat gently down the" (`renders/d14/row_1_fixed_steps`,
  d13's fixes on), the plan's narrowest oral area and Praat F0 over it, against real sung "down" (KENN, SAMF),
  "...ent..." (JLEE) and "b-ow" (ZHIY) from NUS (no "boat" or "gently" in NUS). Plot: `boat_gently_down.png`.
- `d15_vl.py`: on the fast bench (`d13rka`), per voiceless consonant (p t k s sh f th hh), the voiced share and the
  highest F0 re the next vowel. Men vs ours vs CHIMERA.
- Praat F1 / F2 through the vowel of "down" and "boat" (10-90 %), ours vs the men.

**Reading.**
1. **The leap is real and measured.**
   - In "gent-ly", the 20 ms t between n and l is voiced, and its F0 climbs from 165 to ~300 Hz (about +10 st) and
     back within ~60 ms.
   - After "boat"'s t, F0 runs 185-195 Hz into the gap.
   - The real singers' harmonics run smoothly through their consonants, with vibrato.
   - On the bench, inside voiceless consonants:

     | | voiced share (median) | highest F0 re next vowel (median / p90) | tokens above +3 st |
     |---|---|---|---|
     | men | 0.17 | +0.6 / +2.4 st | 6 % |
     | ours | 0.04 | +2.4 / +5.3 st | **40 %** |
     | CHIMERA | 0.00 | +1.4 / +10.2 st | 25 % |

   - When our folds sound inside a voiceless consonant, they leap upward: the user's "fast octave up and down on
     consonants".
   - Mechanism (d10-d13): folds partly parted (the voiceless abduction) under a narrowed mouth stop colliding and are
     captured by the tract's resonance. d13's fixes removed the jumps under a narrowing with closed-resting folds, but
     not with parted ones (d13 sweep: addu 0.7 → +4.4 st, 25 % jitter).
2. **"down" has the wrong vowel path.**
   - Men's aw: F2 starts at 1460-1710 Hz after the d and falls to 740-1160; F1 650-810 → 450-660.
   - Ours: F2 1009 → 1103, flat and back from the start (F1 629-686 → 462).
   - No front onset, no glide: heard as "deun / dawn".
   - "boat": ours F2 ~940 through the ow (men 1110-1190, rising to 1350 at the end for KENN).
3. **Small vowels between consonants.** Inside "boat gently" and "gently" the plan reopens the mouth between t → d
   (70 ms, to 0.36 cm²) and t → l (69 ms, to 0.43 cm²), and between t → r of "stream" (50 ms, 0.61 cm²).

**Next.**
1. The leap: the folds must stop or hold their pitch as they part, not flip upward. Measure our phonation threshold
   against the glottal gap, against Titze 1988's threshold law and measured threshold pressures, then fix the cause.
2. The diphthong aw (and ow): targets and path from the men's formant paths.
3. The cluster gaps: no reopening between consonants of one cluster.

- Map: 04 (folds: upward leap in parted folds, measured in lines), 03 (aw path), 03 / 05 (cluster gaps). A discovery
  line.
