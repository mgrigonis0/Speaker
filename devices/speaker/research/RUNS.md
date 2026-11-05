# Speaker — run log (live, from 2026-11-05)

Rule (`PLAN.md` §3, user 2026-11-05): every render, measurement or test is entered here **before** it runs. Newest last.
Earlier runs are recorded in their notes (`notes/INDEX.md`).

Template:
```
## R<n> — <date> — <short name>
- Iteration / component: I? / C? (PLAN §5) · Body parts / map nodes: …
- Kind: modelling | measurement | research
- Data: D? (DATA.md) / research needed: …
- Prediction (before): <numbers and why>; course change if: <…>
- Command / tool: …
- Result (after): <numbers vs prediction>; heard by the user: <…>
- Updates: map nodes / DATA / parameters / commit
```

## R1 — 2026-11-05 — iteration 0 baseline scorecard
- Iteration / component: I0 / all (C1-C8 unchanged) · Body parts / map nodes: the whole body as on `stage-b` (defaults)
- Kind: measurement (no model change)
- Data: D1 (NUS men: m4 / m16 references), D2 (VocalSet: singers' row word score 1.00), D11 (Whisper)
- Prediction (before): row line words 0.33 and 9 of 26 boundaries above the singers' p90 (same body and seed as M16's
  `nocontact`, renders are deterministic); fresh lines words ≤ 0.4 with roughly a third of their boundaries above p90
  (same consonant machinery); worst pitch error ≤ ~15 cents on the row line (11-04: 13.6). Course change if: the row line
  differs from 0.33 / 9-of-26 → the default body is not what the docs say; find why before iteration 1.
- Command / tool: `python3 scorecard.py i0` (new: `prototype/scorecard.py`, existing measures only); then `python3 gate.py`
- Result (after): **row 0.33** ("For all your broken sense, he bound the stream."), **9 / 26** edges over p90 — as predicted, the
  body is what the docs say. **Fresh lines: words 0.00 and 0.00** ("Q7, Q1, Q7!"; "I think we've all run apart for life.") —
  worse than predicted: the row line's 0.33 leans on Whisper knowing the song; on unseen text the words are not heard at
  all. Edges over p90: 7 / 22, 8 / 28 (≈ a third, as predicted). Worst note pitch error 52 / 70 / 29 cents (short notes; the
  gate's lyric check 13.6). Render ~46-74 s per second of audio. Gate: 23 pass / 11 fail, identical to 11-04.
  Standouts in the phone table: /s/ of "sells" +27 dB re vowel (singers −16..−10), /g/ of "moon" +30 dB (singers −17..−11),
  nasals m / n 10-20 dB too bright above 2 kHz, /l/ / /w/ / /y/ voicing low, /t/ /k/ voiced 0.8-1.0 (singers 0.24-0.75).
  **Measure fault found:** our token windows include half of each 0.19 / 0.24 s gesture, so every token reads 0.25-0.33 s
  (singers 0.05-0.15) and its level is diluted by the vowels → R2 corrects the window before iteration 1.
- Updates: scorecard baseline `renders/scorecard_i0.json`, `renders/sc_i0_*.mp3` (sent to the user); listening log pending.

## R2 — 2026-11-05 — scorecard phone window (measurement fix, before iteration 1)
- Iteration / component: I0 / scorecard · Body parts: none
- Kind: measurement (the measure, not the body)
- Data: D1 (M4 reference: hand-labelled consonant intervals)
- Prediction (before): with the token = the score's consonant interval [t_on, t_off] (the hold, which is what a labeller
  marks for stops, fricatives, nasals; /r/ keeps the half-transitions: it has no hold), durations fall to ~0.05-0.18 s,
  inside or near the singers'; levels of stops and fricatives fall by several dB (less vowel in the window). The
  /s/ and /g/ outliers stay outliers if they are real (body), shrink if they were window artefacts.
- Command / tool: `python3 scorecard.py i0 --rephone` (recompute from the saved wavs, no render)
- Result (after): durations now 0.02-0.18 s (mostly inside the singers'), as predicted; inside-IQR 25 / 72, 27 / 63, 24 / 63.
  The outliers are real (body), not window artefacts: **/s/ of "sells" +24 dB re vowel** (singers −16..−10: ~35 dB too
  loud), **/g/ of "moon" +24 dB** (−17..−11), **m / n +1..+3 dB and 10-20 dB too bright above 2 kHz**, /l/ of "gently"
  −37 dB (closed: a stop, not a lateral), /w/ −17 dB, /t/ voiced 0.88-0.96 (singers 0.24-0.75), /dh/ /t/ centroids low
  (no noise). Iteration 0 baseline = these numbers (`renders/scorecard_i0.json`).
- Updates: `prototype/scorecard.py` (phone window = hold); iteration-1 list (PLAN §5) unchanged; new facts for C4 (/s/),
  C3 (/g/ release), C6 (nasal brightness), C2 / C3 (/l/ closed).

## R3 — 2026-11-05 — singers' syllable timing (data for C1)
- Iteration / component: I1 / C1 (lyrics → default score) · Body parts: control (map 01)
- Kind: measurement (real singers)
- Data: D1 (NUS-48E, the 6 men's sung files, hand phone labels, label clock fix M4)
- Prediction (before): sung syllable period (vowel onset to next vowel onset inside a phrase, no pause > 0.25 s between)
  median 0.30-0.50 s (pop songs, 1-2 syllables per beat at ~70-140 bpm); phrase-final syllables longer (≥ 1.5 ×).
  Course change if: the spread is so wide (IQR > 2 × median) that one default duration is meaningless → use per-position values.
- Command / tool: inline script: NUS men's `*_sing_*.txt`, phrases split at sil / sp ≥ 0.25 s, vowel onsets (×1.0023 label
  clock, M4)
- Result (after): syllable period median **0.347 s** [IQR 0.254-0.468], n 4071 — inside the prediction; phrase-final
  syllable (last vowel onset → phrase end) median **0.69 s** [0.43-1.38], n 733 (2.0 ×). IQR < 2 × median: one default
  holds. → C1 defaults: 0.347 s per syllable, 0.69 s for the last (measured, D1).

## R4 — 2026-11-05 — C1: default score from text alone
- Iteration / component: I1 / C1 · Body parts: control (01)
- Kind: modelling of the control layer (no physics change)
- Data: D1 (R3 timing); CMU dict (pronunciation, already in use)
- Prediction (before): `lyrics.default_notes(text)` gives one note per dictionary syllable at MIDI 50, 0.347 s each and
  0.69 s for the last; the three scorecard lines parse with no hand edits. Sound: fresh lines get shorter syllables than
  iteration 0's 0.45 s (−23 %) and a long final one; word scores stay ~0 (timing alone does not make the consonants
  heard; course change if they fall further it is the shorter vowels).
- Command / tool: `lyrics.py` (new function), `scorecard.py` fresh lines use it from iteration 1 on
- Result (after): `lyrics.default_notes` / `parse_text` built; the three lines parse with no hand edits (6, 8, 10 syllables)
  — the check passes. Sound effect measured at the iteration-1 scorecard (with the other changes).
