# cx1 — CHIMERA beside v2, on our own yardsticks (Opus 5.5, 2026-11-17)

**Question.** Where does CHIMERA (jamesondh/chimera-vocal-synth, MIT, Rust; a physics voice like ours, with a
prescribed glottal pulse) beat v2 and where does v2 beat it? Does it hold numbers or methods we keep missing?

**Prediction.** (Written before the rows, from reading its code.)
- Its fricatives fall with frequency where ours rise. Its sibilant peaks are low: its log has s at 4.7 kHz against 7.4
  for its women.
- Its vowels are no better than ours.
- Our stops are better alone (it has no breath model behind its stops).
- Nothing else predicted.

**Method.**
- **How CHIMERA was driven.** CHIMERA sings through `cxrun`, a 60-line runner outside both repos
  (`/home/claude/cx/cxrun`). It uses CHIMERA's own song planner with each phone's duration and each note's pitch
  given, and writes the planned phone times. Probe: `prototype/cx_probe.py`.
- **Checks on the probe:**
  - Phone durations match the given ones (median 0.000 s, p90 0.001 s, 135 phones).
  - Pitch matches the notes (252 / 255 / 267 Hz against 251 / 253 / 268).
  - Our man-side features reproduce the bench's numbers exactly (sh 10.90 = 10.90, jh, r, iy).
  - The band probe gives the men's M4 centroids: s 6513 Hz (M4 6596), sh 4102 (4102), f 4908 (4931). Its levels sit a
    near-constant ~7 dB above st3's band table: a different vowel reference, the same shapes.
- **Both engines on the same yardsticks:**
  - **Fast bench:** 8 phrases, 100 phones matched in both. Mel 0.1-8 kHz distance to the man, against man-vs-man.
    Ours as built (`runs/cx_ours`, `HB_EAR=0`). CHIMERA with the man's phone durations and his median pitch per vowel,
    no vibrato.
  - **Atlas:** a-C-a, i-C-i, u-C-u and vowels alone against the six men (`atlas.py refs` rebuilt, p90s equal to
    st3's). Ours re-rendered at the current body (`ATLAS_TAG=cxo`).
  - **Clicks:** the R29 broadband counter (`archive/click_probe.py`).
- **Listening:** four typed lines (row, sells, moon, and "Fresh fish she sells by the sea"), each engine with its
  own timing. `renders/cx/cx_listen_pairs.mp3`: ours then CHIMERA per line, loudness-matched.
- **Not run:** the phone recognizer (HB_EAR=0).

**Reading.**

*Fast bench (lines), mean distance to the man, dB (gap = minus man-vs-man):*

| class | n | ours | CHIMERA | man-man | gap ours | gap CHIMERA |
|---|---|---|---|---|---|---|
| all | 100 | 11.0 | 10.3 | 8.3 | +2.8 | +2.1 |
| vowel | 32 | 10.2 | 10.0 | 8.6 | +1.6 | +1.4 |
| stop | 16 | 12.0 | 12.7 | 8.0 | +4.0 | +4.7 |
| fricative | 22 | 10.8 | 10.5 | 7.5 | +3.4 | +3.0 |
| nasal | 13 | 11.1 | 8.7 | 8.3 | +2.8 | +0.4 |
| liquid / glide | 17 | 12.0 | 9.7 | 8.8 | +3.1 | +0.8 |

Per phone (n ≥ 3):

| phone | ours | CHIMERA | man-man |
|---|---|---|---|
| l | 15.2 | 8.4 | 8.8 |
| w | 13.7 | 10.7 | 9.3 |
| n | 11.4 | 9.5 | 8.4 |
| d | 12.8 | 11.3 | 7.8 |
| b | 9.7 | 8.2 | 7.0 |
| eh | 7.9 | 10.3 | 8.6 |
| k | 15.5 | 20.0 | 9.0 |
| t | 11.3 | 13.9 | 9.2 |
| hh | 14.0 | 14.0 | 7.5 |
| s | 10.9 | 11.2 | 8.8 |
| f | 8.0 | 7.8 | 4.5 |

*Atlas (sounds alone), median distance; pass = at or under the men's p90.*

Both pass 28 of 38. Class means (ours / CHIMERA / men p90):

| class | ours | CHIMERA | men p90 |
|---|---|---|---|
| vowels | 6.3 | 6.9 | 9.3 |
| stops | 7.1 | 10.3 | 11.5 |
| fricatives | 10.2 | 9.9 | 9.5 |
| nasals | 10.1 | 6.2 | 9.6 |
| liquids | 7.1 | 8.1 | 10.1 |

- **Ours alone, fails:** ch, hh, jh, m, ng, sh, th, uh, v, z.
- **CHIMERA alone, fails:** ch, d, g, hh, jh, oy, s, sh, t, y.
- **Levels re the vowel** (men / ours / CHIMERA):

| phone | men | ours | CHIMERA |
|---|---|---|---|
| k | −40 | −29 | −51 |
| g | −33 | −26 | −44 |
| hh | −30 | −26 | −44 |
| sh | −28 | −24 | −35 |
| s | −34 | −39 | −32 |

So CHIMERA's stops and h are too quiet, and ours too loud. Full table: `atlas_compare.txt`.

*Fricative bands, dB re the vowel (this probe's reference), 1-4 / 4-8 / 8-12 / 12-20 kHz, and centroid 1-10 kHz (a-C-a):*

| | men | ours | CHIMERA |
|---|---|---|---|
| s | −30.5 / −15.8 / −19.5 / −29.6, 6.5 kHz | −29.6 / −22.6 / −11.4 / −5.5, 8.2 | −21.5 / −16.3 / −26.0 / −26.9, 5.2 |
| sh | −11.3 / −14.7 / −26.0 / −36.0, 4.1 | −14.0 / −7.6 / +3.5 / +2.0, 8.9 | −19.0 / −25.4 / −28.0 / −29.2, 3.3 |
| f | −30.9 / −33.4 / −31.7 / −36.1, 4.9 | −38.6 / −23.3 / −19.1 / −20.9, 8.2 | −34.5 / −27.8 / −28.0 / −28.9, 6.4 |
| th | −32.4 / −29.7 / −31.8 / −38.0, 5.7 | −26.7 / −22.6 / −15.4 / −12.9, 7.1 | −46.0 / −39.7 / −29.3 / −34.2, 8.6 |
| z | −32.6 / −19.7 / −24.0 / −36.1, 6.3 | −36.9 / −44.6 / −33.7 / −26.8, 4.5 | −25.8 / −22.3 / −30.2 / −31.7, 5.0 |
| v | −31.3 / −39.6 / −41.0 / −44.3, 2.9 | −44.9 / −50.2 / −46.0 / −48.2, 5.1 | −23.5 / −32.2 / −32.7 / −37.0, 2.2 |

*Clicks (broadband counter), per second:*

| | ours | CHIMERA | men |
|---|---|---|---|
| bench phrases | 2.30 (82 in 35.7 s) | 0.88 | 0.73 (their own consonants) |
| typed lines | 2.71 | 0.83 | |

- Ours: 46 of 82 fall within 20 ms of a phone's end, mostly at the ends of vowels (ih 14, ah 11, ao 6, ay 5). That is
  c1's vowel-to-consonant cut and the closures.
- CHIMERA's sit on s, k and d.

**Prediction check.**
- Fricative shapes: as predicted.
- Its sibilant peaks low: as predicted (s 5.2 kHz, sh 3.3).
- Vowels: about equal, as predicted.
- Stops alone better in ours: as predicted.
- Not predicted: its nasals and liquids are much better in lines, and our clicks run at 3× the men's rate while it
  sits at the men's.

## What ours does better
- **Stops** alone (closures, bursts, levels) and t / k in lines.
- **Vowels** alone, slightly.
- **The voice source is a body, not a prescription.** CHIMERA's exact pitch is not a skill.

## What CHIMERA does better, and what we take from it (each with its step)

| # | Finding | Its method (provenance) | Take | Step |
|---|---|---|---|---|
| 1 | Fricatives fall above a corner | white noise → 1st-order high-pass → 2nd-order low-pass per source (teeth 1.2-5 kHz, constriction 0.35-2.6 kHz); hill-climbed corners | Confirms st3b's low-passed source. Its corners are too low (s 5.2 kHz): keep st3b's Strouhal corner, not its numbers. | 3 (st3b) |
| 2 | 3× fewer clicks, at the men's rate | (a) momentum form, state Φ = L·U, so the flow goes to 0 as a branch closes, with no stale momentum; (b) the exact quadratic for the kinetic loss each sample (they hit a period-2 instability with the lagged \|U\|); (c) every source weight is a smooth function of geometry | **Test (a) and (b) in v2.** v2 carries U with the current L and a lagged \|U\| (`v2.run`). Our old engine's contact element used the momentum form (M14). Two switches, gate + bench + clicks. | new, before 4 |
| 3 | Nasals pass alone and in lines (atlas 6.2 vs 10.1; bench gap +0.4 vs +2.8) | nose 11.4 cm with its own area profile, viscous loss × 2.5 (undeclared), one maxillary sinus 14 cm³, velum port as a kinetic port | Look here first in step 4: velum timing and port, nasal losses. Our nose has more detail (3 sinus pairs, measured perimeter), so the cause is not "more organs". | 4 |
| 4 | Liquids and glides right in lines (l 8.4 vs 15.2, w 10.7 vs 13.7); alone both pass | critically damped 2nd-order articulators at physiological speeds; vowel gestures span the consonants (Öhman), consonant gestures overlay with higher strength | A working model for the joins: the gesture dynamics, not the targets | 5 |
| 5 | sh's front cavity | narrower area law ahead of the tongue tip (exp. 11) → sh 3.3 kHz | Already st3b part 2 | 3 |

## Numbers it does not answer
- **Aspiration (our × 9):** CHIMERA's h fails too (−44 dB, men −30). Its glottal noise is the same Re² pressure law as
  its frication, injected just above the glottis (the map's open item "one law including the glottis"), with a
  hill-climbed gain. No level to borrow.
- **Walls:** it uses Ishizaka et al. 1975 (m 1.5, r 1600, k 3e5). We tested those in `runs/wl`; not default (they miss
  the closed-tract resonance and the static give). No change.
- **Gains in general:** its noise gains are hill-climbed on speech (glottis 3.2e-6, constriction 2.2e-6, teeth 3.0e-6),
  the same kind as ours.

## Caveats
- CHIMERA sang the bench with its own coarticulation and one pitch per vowel. Ours with the full singer (breath, ear,
  pitch map).
- Its voice is a prescribed glottal pulse: its vowels' steadiness says nothing about folds.
- The yardstick stops at 8 kHz (mel) except the band table.
- The atlas numbers are medians over three contexts.
- The recognizer was not run.

- Map: 11 (CHIMERA's fricative shape and its corners), 06 / 09 (momentum form and exact kinetic solve as the click
  lead), 10 (its nasals), 01 (its gesture dynamics for the joins); a discovery line each when the steps use them.
