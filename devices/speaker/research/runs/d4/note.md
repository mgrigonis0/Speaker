# d4 — what the user still hears: wobble, "the" → "wa", wine → vine, sweet's missing w (Opus 5.5, 2026-11-18)

**Question.** The user, after d3: "give me ..." still wobbly; down, boat, by "that weird wobble" ("the vowel intonation
wobble or something"); "the" sounds like "wa"; "wine" like "vine"; the w of "sweet" is not pronounced. What causes each?
Measurement only.

**Prediction.** (Before measuring.) The wobble is the diphthongs' formant paths; "wine" → "vine" is the C3 lip-jet gain;
sweet's w is cut by the cluster timing.

**Method.** The typed-line renders (`renders/cx/listen_*_ours.wav`, the current default):
- Praat (parselmouth 0.4.7) for F1 / F2 (Burg, 5 kHz) and F0 (70-400 Hz), 10-20 ms steps.
- The plan's area functions at each consonant's middle.
- The 4-8 kHz level in w with `V2_JAQ` 1.9 (now) and 0.8 (before C3).

**Reading.**
1. **The "wobble" is mostly pitch, at the ends of voiced stretches.** F0 jumps up as the voicing stops before a voiceless
   consonant:
   - "boat" before its t: 164 → 192 Hz (+270 cents) in its last 30 ms
   - "gent-ly" before t: 165 → 306 Hz (+1070 cents)
   - "by the" before dh: 146 → 166

   Inside the vowels F0 is steady (row line: 8-37 cents range). The first "give" starts with a scoop
   (167 → 144 Hz).
   - The folds rise in pitch while they stop as the glottis opens. That is the same fold-offset behaviour as c1's
     "cuts" (step 6 in revision 12), heard as an intonation wobble on every word ending in a voiceless consonant.
   - The formant paths are a smaller part: "down"'s offglide goes a → u, then F1 rises again (641 → 525 → 685 → 441 Hz)
     just as the velum opens for its n, a nasal formant jump with our large port (1.04-1.09 cm²; CHIMERA's 0.45).
   - "by"'s and "night"'s glides are smooth. The prediction (diphthongs) is mostly wrong.
2. **"wine" → "vine":** the w is too open and not back enough. F1 400 / F2 990 Hz during it, where a man's w sits near
   F1 300 / F2 700-800 (to be measured on NUS), lips 0.25 cm². Its 4-8 kHz noise is −39 dB re the vowel (−42 with the
   pre-C3 gain), which is about the men's v level (−39.6). The C3 gain added 3 dB; the main cause is the w's target
   (a labiodental-like F2 plus friction). The area gate makes noise at any lip opening under 0.3 cm², however slow the
   air.
3. **Sweet's w is swallowed.** The plan gives it 20 ms (1.08-1.10 s) after the s. During it the s's measured front
   (`SPEAKER_FRONT`, C3) still holds the lips at s's 1.6 cm² and the obstacle at 0.4 cm (teeth = 0.40 through the w).
   F2 never dips (1500-1980 Hz). Two design faults:
   - (a) the cluster timing squeezes the glide
   - (b) the measured front follows the s's envelope and is not given up to the next gesture
4. **"the" → "wa":** dh's shape varies by context:

   | context | narrowest | where | lips |
   |---|---|---|---|
   | "me the" | 0.13 cm² | 1.2 cm behind the lips | 4.6 |
   | "and the" | 0.014 | 2.0 cm | 5.0 |
   | "down the" | 0.000 (a closure: n's held into it) | | |

   It has no noise (the voiced fricatives' starved mean flow, runs/d2). F1 694-834 Hz at the "me the" dh: an open
   approximant. Without frication and with an open, labial-ish entry, it is heard as w.

**What this changes.** Revision 12's order is changed by what the user hears, with the causes named:
- **(1) the folds' offset pitch rise:** the wobble on every voiceless ending. This was step 6; it comes first now. Pass
  mark against the men's F0 at vowel → voiceless offsets (NUS).
- **(2) the glides:**
  - w's target from measured values
  - the measured front given up to the next gesture
  - the cluster's glide time
- **(3) the voiced fricatives' mean flow** (d2), with dh's shape.
- **(4) the nasal port's size,** from data.
- **(5) C4, the pops.**

The seal (d3) is now the default (`SPEAKER_SEAL=1`; the user: "the intelligibility is improving").

- Map: 02 (folds: offset pitch rise heard as wobble), 01 (glide targets; overlays not handing over), 10 (port size), a
  discovery line each.
