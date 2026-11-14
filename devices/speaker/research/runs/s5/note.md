# s5 — after listening session 5: where the faster closure cuts (Fable, 2026-11-14 15:45)

**Question.** The user on `SPEAKER_VTGT=1` (session 5, `../../listening/s5h.result.md`): "cuts in sound and a bit glitchy
or rather clicky". Is there something to measure that the stop-edge sum and the distances did not show?

**Stage.** Step 4 (stops), the closing path, after the ear. Measuring only; `prototype/s5_probe.py events`.

**Prediction.** None (measuring; the detector is new and not yet validated by known damage).

**Reading.** Rows `runs/s10_e12` → `runs/st4d_m_vt` (men), `runs/st4d_we12` → `runs/st4d_w_vt` (women), 64 phrases each.

| | the singers | without | with the faster closure |
|---|---|---|---|
| men: sudden cuts (> 20 dB within 6 ms, from within 15 dB of the vowels) | 0 | 13 | 13 |
| women: sudden cuts | 3 | 38 | **50** (36 at a vowel's end) |
| men: transients (a 2 ms frame > 12 dB over its neighbours) | 38 | 63 | 58 |
| women: transients | 116 (50 under p t k: their bursts) | 25 (12) | 14 (5) |

- **In her body the faster closure adds cuts and takes bursts**; in the men's it changes neither count. The two women's
  pairs the user heard: 0 → 2 cuts each.
- **Both versions cut where the singers do not** (men 13 against 0, women 38-50 against 3), mostly at the end of a vowel
  going into a closure. Not explained. Candidates: the recordings' room (a tail no dry voice has); the glottis opening
  before a voiceless closure, so that a person's vowel fades before the mouth shuts; the voice running on into the
  closure. A closure that eases into the wall (as built) hid part of it.
- The detector is not validated (no known-damage check); the counts are for direction, not for a rule.

**Decision.** `SPEAKER_VTGT=1` is not made default. The hold (`V2_EXPSEAL=2`, `V2_EXP=12`) is kept for step 4's close.
The cuts are a question of their own (stop point S2 for the closing path): a probe first on which of the three
candidates the singers show, before the closing path is tried again.

- Map: 09 (the faster closure cuts in her body; our vowels end in cuts), 13 (session 5), a discovery line each.
