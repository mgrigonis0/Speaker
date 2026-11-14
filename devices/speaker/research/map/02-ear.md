# 02 Ear and reflexes

Synced through: R27 (2026-11-08) — no run changed the reflexes; checked R1-R27 (the pitch finding below is the only one that reaches this node).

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
- 2026-11-05 R1 / R7 (scorecard, fresh lines with the default 0.347 s syllables): **worst note pitch error 52 / 70 / 29 cents
  on short notes** (row 13.6 c in the gate's lyric check); after R7 the 3rd note of "She sells sweet…" ("sweet") is **127 cents
  off** (i0: 59) — the /s/ + /w/ cluster before it (−43 c in Stage B) on a 0.35 s note leaves the reflexes (130 ms delay,
  consonant-free windows only) little room. Not touched by any run since; listed as a scorecard / iteration item.
- 2026-11-14 a2 (`runs/a2`): the ear's first pass also hears the voice onset (`SPEAKER_ONSET=2`, off) and moves the breath's
  rise once by the difference. Vowel-initial phrases land (onset −66 → −6 ms re the label, the 100 ms before it −5 → −60
  dB); the rest do not, because the voice does not move one for one with the rise (glides −26 ms, after an h +46 ms).

## Couplings
- 2026-11-14 a3 (`runs/a3`): the ear's onset move runs in both passes (`SPEAKER_ONSET=3`, in `body.json` since step 4's
  close): the first pass hears right, the second takes the remainder (±11-22 ms), at no extra render.
- Reads the whole sound (all nodes). Drives 03 (breath) and 04 (CT).

## Open questions
- Singers' real correction behaviour on consonants (do they correct intrinsic F0 dips?): not measured.

## Full history (from `../notes/engine-architecture.md`, read in full 2026-11-04)
- S2c (11-01): pitch map from the engine's own F0 vs CT; feed-forward per note; pitch-shift reflex (latency 0.13 s:
  Burnett 1998, Hain 2001, Larson 2000; integral 0.2 s, Larson 2001); "natural but not musical" was tuning 29-45 c off and
  creep, fixed (±2 c). Within-note spread narrower than VocalSet (30-73 c).
- S2f: **loudness-shift reflex** (latency 157 ms, Bauer et al. 2006) on lung pressure; per-note equal-loudness pressure;
  voice-range limit (low notes quieter, as in voice range profiles); pitch-pressure compensation 2 Hz/cmH₂O.
- S2g: note changes cross-fade over 70 ms (trained singers execute intervals in ~60-70 ms) — removed note-change clicks.
- Stage A: the loudness reference captured inside the 0.45 s onset sat ~15 dB low → the loop drove pressure down 22 dB on
  /o/ → /u/; the pitch reflex then hunted. Fixed (reference after onset). Same bug was latent on main.
- Stage B: ears integrate only on consonant-free windows (window + 20 ms); corrections restart per note; voiced sonorants
  planned on pitch; anti-windup L_MAX 4 dB.
