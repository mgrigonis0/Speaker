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
