# 02 Ear and reflexes

## Human
- Singers correct pitch from what they hear: involuntary reflex ~100-150 ms, voluntary 250-600 ms (Hain et al. 2000).
- Loudness is regulated by breath; the ear tracks the planned swell.

## Data we hold
| What | Numbers | Where | Status |
|---|---|---|---|
| Pitch reflex latency | 130 ms delay used | `singer.py` DELAY | summary (Hain et al. 2000) |
| Loudness loop | 157 ms delay, 11.7 dB per pressure doubling | `singer.py` L_DELAY, SPL_PER_DOUBLING | summary (Titze & Sundberg 1992: 8-9 dB per doubling of excess pressure) |

## Our model
- `singer.py`: pitch reflex on CT (gated ±150 c, integrator TI 0.2 s), loudness loop on breath; both integrate only on
  consonant-free stretches (a voiced constriction lowers F0 by itself ~−130 c; correcting it overshot the next vowel).
- Per-note feed-forward of CT from a learned pitch map; compensation for pressure-driven pitch.

## Discoveries
- 2026-11-02 Stage A: loudness reference taken after the phrase onset settles; before, it wound up and cut the voice.
- 2026-11-02 Stage B: correction carried across notes wound up on quiet /u/ → reset per note.
- 2026-11-02: articulated vowel glides swing pitch ±130 c → feed-forward over the articulated shape (`FF_ART`).

## Couplings
- Reads the whole sound (all nodes). Drives 03 (breath) and 04 (CT).

## Open questions
- Singers' real correction behaviour on consonants (do they correct intrinsic F0 dips?): not measured.
