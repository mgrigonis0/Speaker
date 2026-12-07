# d111: consonants on the Row bench: the late vowel after b / d and the l / m / r (overnight plan B, stage 4)

**Question.** Why does our vowel arrive 35-60 ms late after b / d (d108), and are l / m / r really twice as long?

**Prediction.** The release opens too slowly; l / m / r are held too long.

**Tunnel check.** 1. Both voices. 2. Vowel arrival after b / d / g, l, r, m; l / m / r length. 3. The Row bench (the same
song as 20 real singers) and short screens. 4. "boat", "but", "down", "merrily", "life". 5. "the consonant pronunciation
isnt perfect".

**Mechanism.**
- Per join from the d108 events: 0.7-2.5 kHz arrival (within 3 dB of the held vowel), ours vs real, by the sound before.
- `d110_cscreen.py`: plan events plus a level curve on short lines, for screens.
- New setting `V2_GEO_ONSET_MID` (fp[61], numba only, off): the folds regain their swing in this time when they never
  stopped. The d37 Hopf onset (`V2_GEO_ONSET` 70 ms) is meant for a start from rest, but it also slowed every regrowth
  after a voiced stop's pressure dip.

**Evidence.**
- **Arrival (median, ms).**

  | After | Real | Ours |
  |---|---|---|
  | b | 25 | 64 ("boat" 50, "but" 90) |
  | d | 31 | 62 |
  | l | 0 | 27 |
  | r | 0 | 12 |
  | m | 27 | 22 (fine) |

- Not the tongue's speed: `SPEAKER_VVIN` 0.16 left the arrival after stops unchanged (man 952 Hz 72 → 70 ms) and worsened
  the bench.
- Not the release rates: `V2_REL=0` and `SPEAKER_CVT=0.02` changed nothing.
- `V2_GEO_ONSET_MID=0.01`:
  - screen: woman "but" 104 → 54 ms, "down" 67 → 47 ms; man "but" 24 → 9 ms, "down" 37 → 27 ms;
  - bench: man after b / d 952 Hz 72 → 60 ms (real 40, middle half 32-49); woman 1.5 kHz 75 → 62 ms, 378 Hz 55 → 45 ms;
    outside 134 (55).
- **The l / m / r lengths** stay about 2x real under every setting tried:
  - without the sonorant holds (`SPEAKER_SONHOLD` 0): l 137-150 ms, m 105-122 ms;
  - the deep dip around the l (−30 dB) also widens the landmarks;
  - not yet traced to its cause.

- **Holds tried** (Row bench):
  - `SPEAKER_HOLD_L=0.055 SPEAKER_HOLD_NASAL=0.065` (new test setting; today 0.104 / 0.090, from NUS-48E labels):
    acoustic l 137 → 97 ms (man) and 150 → 115 ms (woman); m 122 → 92 / 105 → 67 ms (real 85 / 77); bench outside
    133 (54).
    But clarity fell: man 0.60 → 0.53, woman 0.35 → 0.00 on non-looped transcripts. Rejected, as d39 found: longer
    sonorants are understood better.
  - `SPEAKER_LAREA=0.45` (wider l channel): l 137 → 132 ms only. Not the cause.

**Reading.**
- Part of the late vowel is the folds' slow regrowth after every voiced-stop dip. A faster regrowth when the folds never
  stopped brings about a third of it back.
- The rest (the lips' / tip's opening, the liquids) is not traced yet.

**Heard.** `listen_regrowth_B.wav` (d110/listen), waiting for the user.

**Trace.** `d110_cscreen.py BODY TAG K=V` (`D110_STOPS` for the line); the join table in this note's Evidence; `d108
cand.sh omid SPEAKER_CORE=numba V2_GEO_ONSET_MID=0.01`.
