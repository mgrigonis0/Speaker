# d21 — "boat" against real sung ow: suction in voiced stops (Opus 5.5, 2026-11-18)

**Question.** The user on d20:
- "the" sounds "w-e"
- the old "row" is better than the new
- "boat" is still weird ("throat opening, mouth widening?")
- "down" better but not fully
- the latest changes made l in "gently" swallowed, its g a bit silent, and put inorganic gaps into the flow

Compare "boat" with real sung ow on everything at once.

**Prediction.** Something in "boat" differs from every real token: its formants, pitch, level, source or tilt.

**Method.**
- `d21_boat.py`: ours (row 4a / 4b, the "boat" vowel) against five long NUS men's ow after a consonant (JLEE d-ow,
  n-ow; JTAN d-ow, g-ow; KENN h-ow). Over the vowel: F0, level, F1-F3, H1-H2, the 2-4 kHz tilt, narrowband
  spectrograms (`boat_vs_real.png`).
- Per glottal cycle through boat's b: F0, flow, MFDR, the oral pressure (trace) (`/tmp/src.py`).
- Isolated a-b-a / a-d-a / a-p-a: mean oral pressure per quarter of the hold, against `V2_EXP` 12 (declared) / 6 /
  3 / 0 (`/tmp/pb.py`).
- `d21_vib.py`: the men's vibrato on 780 long sung vowels.

**Reading.**
1. **Voiced stops suck.** Mean oral pressure during the hold:

   | | quarter 1 | 2 | 3 | 4 (cmH2O) |
   |---|---|---|---|---|
   | a-p-a | +3.0 | +5.6 | +5.8 | +1.6 |
   | a-b-a (EXP 12) | −1.8 | −2.0 | −2.7 | −0.4 |
   | a-d-a (EXP 12) | −1.8 | −2.2 | −2.7 | 0.0 |

   - "boat"'s b: −1.8 → −3.2 cmH2O through the closure.
   - A person's voiced stop builds a smaller, slower-rising positive pressure than its voiceless cognate (Kim 2002;
     Rodgers & Fuchs 2010; Müller & Brown 1980, after Rothenberg's model). It is never below the atmosphere.
   - Ours is an implosion: the active expansion (R39, 12 ml declared at st4d, "held, not fitted", the top of
     Rothenberg's 4-15 ml; 6-8 in speech) is added on top of the plan's own cavity growth. boat's closure grows
     16.9 → 22.4 cm³ as the tongue goes to the vowel.
   - At the release air rushes in, F0 leaps (143 → 180 Hz against a 165 Hz note), and 1.6-2.4 kHz runs 15-20 dB
     above the vowel's for ~80 ms: a bright flash after b. That is the "beAut".
   - Expansion against oral pressure (b / d):

     | | quarters 1-4 (cmH2O) |
     |---|---|
     | EXP 6 | +0.1 → +1.5 |
     | EXP 3 | +1.2 → +3.2 (about half of p's, slow-rising) |
     | EXP 0 | +2.3 → +5.1 (≈ p's; voicing dies) |

2. **The other differences from the real ow:**
   - The men's ow have vibrato (median 5.2 Hz, sd 0.20 st over 780 long vowels). Ours is flat (sd 0.03 st).
   - 4b's mid-glide F2 still moves 63 Hz sd (men 15-62).
3. **The user's other notes, and what changes for them** (corrected set, `renders/d21`):
   - SCHWA off: "the" uses the old 'ah' again. The user liked "A"; the "w" came from the tongue body, which LOCUS now
     fixes.
   - LOCUS without l: the lateral body was the "swallowed" l.
   - XOVER off: the voiceless cluster gaps were the "gaps cutting the flow" and the quieter g of "gently".
   - `SPEAKER_DIPH=3`: aw from the path fit only; ow back to the old targets ("row").

**Renders.** `renders/d21/{row,moon,sells}_5_exp{12,6,3}.wav`. The corrected set (RADKIN 0, AADD 0, EAR_HUMAN, LOCUS
without l, DIPH 3) with the expansion at 12 (as now), 6 (Rothenberg's speech value), or 3 (positive, slow-rising,
about half of p's).

**Next.** The user's choice of expansion. Then the release's F0 leap (143 → 180 Hz at boat's b in all three).
Vibrato (measured: 5.2 Hz, sd 0.20 st) for the typed lines.

- Map: 06 / 04 (aerodynamics: the voiced hold's active expansion overshoots into suction; implosive b / d / g). A
  discovery line.
