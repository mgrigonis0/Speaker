# d22 — the rapid jumping in the moon line: the velum flapping between nasals (Opus 5.5, 2026-11-18)

**Question.** The user on d21: row with expansion 3 is best (and "the" with it). In the moon line the rapid jumping is
still there. "cold" k sounds like "ts". l in "gently" is good now; its g is still covered by something.

**Prediction.** If the jumping is the folds, single-cycle period spikes sit in the moon line's vowels away from
consonants, and switching off the part that causes them removes them.

**Method.**
- `/tmp/jumps.py`, `/tmp/spk.py`: per glottal cycle through the moon line (d21 set, expansion 3). Pitch and flow
  amplitude steps, and single-cycle period spikes (> 6 % and back) at least 60 ms from any consonant.
- Spikes counted with aspiration off / jet off / ear off / no nose / no sinuses / the old nose.
- The plan's velum port through "moon and".
- k of "cold": burst band shares (0.5-1 / 1-2 / 2-4 / 4-8 kHz) against 63 NUS men's k before back vowels, and with
  each noise source off.

**Reading.**
1. **The jumping is the velum flapping.**
   - Single-cycle spikes away from consonants sit at 1.49, 1.56 and 1.82 s, inside "moon and". With the nose off they
     go; with the noise, the ear, the sinuses or the old nose they stay.
   - Through "moon and", the port went open (m) → shut (1.50-1.55, mid-uw) → open (n) → shut (1.85, the vowel of
     "and") → open (n), each swing in 35 ms.
   - The rule shut each nasal's port 40-75 ms after it and opened the next ~75 ms before. A vowel between two nasals
     was left oral in its middle. The folds' cycles jumped at every swing (nasal coupling switching under them).
   - People keep the velum lowered through a vowel between nasals: its lowering runs through vowels and it rises for
     obstruents (Bell-Berti 1976; already the seal's reference, D3).
   - `SPEAKER_NVN=1`: between two nasals with no obstruent between, the port stays at the smaller of their openings.
     "moon and" then holds 1.04-1.09 cm² from m to "and"'s n, and shuts for d. Spikes away from consonants 6 → 2
     (2.86 and 3.16 s; not nasal).
2. **k → "ts": the burst's spectrum is upside down.**

   | burst band share | 0.5-1 | 1-2 | 2-4 | 4-8 kHz |
   |---|---|---|---|---|
   | men's k before back vowels | −1.5 | −6.4 | −15.0 | −21.4 dB |
   | ours | −17.9 | −9.0 | −10.0 | **−1.2** dB |

   - Over the release (±10 ms) our level is highest at 6-11 kHz. Aspiration is most of it: off, the burst drops
     90 → 67 dB. The jet and lip-edge sources add nothing there.
   - This is the stops' burst design (plan step C4, "pops for all stops"), still open: a design step of its own, like
     the fricative source.
3. **g in "gently"** (dʒ after "boat"'s t): not changed here. With XOVER off the gap no longer devoices it. The port
   opens at the dʒ's release (seal rule) toward the n of "gent", so its vowel is nasal from its start. A candidate for
   "covered", to be measured against the men's.

**Renders.** `renders/d22/{moon,row,sells}_6_nvn.wav`: d21's set with expansion 3, plus `SPEAKER_NVN=1`.

**Next.**
- The user's ear on 6_nvn.
- Then make the set default: RADKIN 0, AADD 0, EAR_HUMAN, LOCUS (no l), DIPH 3, EXP 3, NVN. Gate re-recorded.
- C4: the burst (k "ts").

- Map: 05 (coarticulation: the velum through N V N), 07 (stop bursts: aspiration-dominated, upside-down spectrum). A
  discovery line.
