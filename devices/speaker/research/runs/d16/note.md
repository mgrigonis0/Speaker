# d16 — the leap's cause: the fast ear (Opus 5.5, 2026-11-18)

**Question.** d15: our pitch leaps upward on consonants (40 % of voiceless consonants above +3 st, men 6 %; "gent-ly"
165 → ~300 Hz). Is it the folds (d10-d13's runaway) or the pitch-correction ear?

**Prediction / pass marks** (written first): the fix brings the bench's leaps inside voiceless consonants to the men's
(≤ 10 % above +3 st) without losing the ear's purpose (vowel accuracy within ~2× of the declared ear's p90).

**Method.**
- Per cycle (v2's flow) and per sample (trace) through "gent-ly" of the row line (`d13`'s fixes on), ear on vs off.
- `d16_ear.py`: per typed line, the cycles > +2 st above the note within 80 ms of a consonant, and the vowels' median
  / p90 |cents|. Ear off / as declared (2 passes, 50 ms, clip 1.25 per pass) / `SPEAKER_EAR_HUMAN=1` (d5: ignores
  what it hears within 100 ms of an unvoiced frame, 150 ms window) / + a new `SPEAKER_EAR_MED` (median-filtered ratio).
- Fast bench `d16` (RADKIN 0, AADD 0, EAR_HUMAN 1) with `d15_vl.py`.

**Reading.**
1. **The ear makes the leap; the folds do not.**
   - With the ear off, "gent-ly" stays at 166-177 Hz through n → t → l. Voicing stops for 56 ms in the t and returns
     at 174 Hz.
   - With the declared ear, the same n climbs 158 → 224 Hz and the vowel after the t starts at 246 Hz (+6 st), falling
     back over 20 ms.
   - The tracker misreads pitch in murmurs and at voicing edges. The ear turns each misreading into a command spike
     (up to 1.25 per pass, two passes, over 50 ms).
2. **Per line:**

   | | moon: leaps / highest | moon vowel accuracy (median / p90) | row: leaps | row vowel accuracy |
   |---|---|---|---|---|
   | ear off | 2 / +3.0 st | 58 / 91 cents | 51* | 18 / 195 |
   | ear as declared | **24 / +14.5** | 3 / 49 | 43 | 1 / 12 |
   | ear human | **2 / +2.9** | 11 / 49 | **9** | 1 / 22 |
   | ear human + median | 2 / +2.8 | 11 / 47 | 8 | 1 / 22 |

   *Row with the ear off: mostly the last note held +2 st sharp (no correction), not leaps. The median filter adds
   nothing; `SPEAKER_EAR_MED` stays a switch, default off.
3. **Bench (`d16` vs `d8nose`):**
   - All −0.61 dB, stops −2.47, vowels −0.80, liquids −1.17. Fricatives +1.39 (d13's noise-level debt).
   - Inside voiceless consonants, above +3 st: ours 40 % → **5 %** (men 6 %, CHIMERA 25 %); highest p90 +5.3 →
     +1.2 st (men +2.4).
4. **Pass mark met.** Leaps at the men's level; vowel p90 22 / 49 cents against the declared ear's 12 / 49.
   d5 had found the same ear fault but was heard with the nose and the double loss still in.

**Renders.** `renders/d16/{moon,row,sells}_{1_fixes,2_fixes_slow_ear}.wav` (both with RADKIN 0, AADD 0). Picture:
`before_after.png` (the "gent-ly" fan of harmonics at 4.4 s is gone).

**Next.** By the user's ear: make RADKIN 0, AADD 0, EAR_HUMAN 1 default together. Then re-fit the fricative noise levels
(d13 debt), the aw / ow paths (d15), the cluster gaps (d15).

- Map: 03 / 04 (the ear: the fast correction made the consonant leaps; a human-speed ear removes them). A discovery
  line.
