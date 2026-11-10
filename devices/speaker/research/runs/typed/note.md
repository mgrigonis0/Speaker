# typed — step 1c of `plan-2026-11-11.md`: the 8 fast phrases from typed text, own timing (tracked only, 2026-11-11)

**Question.** What does the product path — typed words, one note per syllable, the plan's own timing (`score.timeline`,
none of the bench's mapping: no `REL_FRAC`, no pitch correction) — do with the bench's 8 fast lines, and where does
its timing differ from the men's? Tracked, not fitted (plan: "tracked only"; optimised in step 7).

**How** (`prototype/typed.py`). The words were transcribed from the men's phone labels (e.g. "She's wondering what",
"I dreamed I held you in my arms", "how can we stay forever"); CMU dictionary pronunciation, no overrides. One note per
syllable from the man: his median pitch over each vowel, rounded to a semitone, a syllable from his vowel onset to the
next. Where the dictionary's syllables differ from his sung vowels (3 lines: "wondering" 3 vs 2; a melisma in "I
dreamed…" 8 vs 11), the notes are spread over his vowels in proportion. Renders: `renders/ty_*_typed.wav`.

**Prediction (before the table, written with the script).** Stops too long (the plan has none of stage 1's release
timing, which lives in the bench) by ≥ 1.3× the men's closures; other classes within 0.7-1.4×.

**Reading** (`typed.json`; durations of the same phones matched in order; for stops the man's closure = label ×
`REL_FRAC`):

| class | n | ours | man | ours / man (p10-p90) |
|---|---|---|---|---|
| stop (closure) | 21 | 61 ms | 42 ms | 0.99 (0.35-2.71) |
| fricative | 20 | 89 | 119 | 0.86 (0.51-1.36) |
| nasal | 15 | 109 | 107 | 0.81 (0.45-2.19) |
| **liquid / glide** | 16 | **48** | **138** | **0.34 (0.00-0.81)** |

- **Missed for stops** in the median (0.99, not ≥ 1.3): the typed path's stop closures are the right size on average
  but spread over a factor 8 — the hold table (`score.HOLD`) and the cluster compression set them per class, not per
  context.
- **Glides and liquids get a third of the men's time**, some none (p10 0.00: the event is squeezed to nothing on short
  notes by `MAX_CONS`). This adds to the w found too deep in the gap table (−29.5 dB): on the typed path w r l would be
  both too short and too weak. For step 5 (glides) and step 7 (own timing).
- Not listened to; nothing changed. Next: these renders are the "before" of step 7.
