# d14 — the "alien intonation": what the pitch does through a typed line (Opus 5.5, 2026-11-18)

**Question.** The user (on `renders/d13/*_2_fixed`): the pitch still jumps quickly ("boat, gently, down, the");
clarity improved, the alien intonation did not. d9-d13 measured the folds under a constant pitch target and on the
men's phrases (the bench sings the men's own pitch), never the typed lines' pitch. What does the pitch do there?

**Prediction.** If it is note-to-note movement, the named words sit at note changes, and the unchanged notes ("row row
row") do not draw the complaint.

**Method.**
- `d14_line_f0.py`: per-cycle F0 (v2's flow) through the row line, re the note, ear on and off
  (`f0_row_fixed.png`, `V2_RADKIN=0 V2_AADD=0`).
- The time of each note change (10-90 %) against the fastest pitch change people can make (Xu & Sun 2002: rise
  89.6 + 8.7 d ms, fall 100 + 5.8 d ms for d semitones).
- A diagnosis test (not a fix): `D14_GLIDE=1` replaces each note step by a raised-cosine glide of that human
  duration.

**Reading.**
1. **The named words are the note changes.** The row line's notes: row row row (48 48 48) your (50) boat (52) gent
   (52) ly (50) down (52) the (53) stream (55). Every word the user named starts or carries a note change; "row row
   row" (no change) was not named.
2. **Our note changes are faster than a person can move:**

   | step | ours (10-90 %) | human fastest |
   |---|---|---|
   | 48 → 50 | 45 ms | 107 ms |
   | 50 → 52 | 0 ms (one cycle) | 107 ms |
   | 52 → 50 | 93 ms | 112 ms |
   | 50 → 52 | 88 ms | 107 ms |
   | 52 → 53 | 23 ms | 98 ms |
   | 53 → 55 | 0 ms (one cycle) | 107 ms |

   Inside a note the pitch is ruler-flat (no vibrato, no drift; the plan's target is a step function).
3. **Single-cycle outliers of 1.5-3.5 st** at consonant edges (r, b, t, s) and short wobbles of ±1 st inside "your" and
   "gent". The ear makes them more frequent: 98 cycle steps > 0.5 st with the ear on, 76 with it off.
4. Renders for the ear: `renders/d14/{row,moon,sells}_{1_fixed_steps,2_fixed_human_glides}.wav` (both with d13's
   fixes). The glide is a diagnosis test of reading 2, not the design.

**Next, by the user's ear.**
- If the glides remove the "alien" jumps: the pitch plan needs a singer's F0 model (transitions, overshoot,
  preparation, vibrato, fine fluctuation: Saitou, Unoki & Akagi 2005's structure), with its numbers measured on the
  NUS men.
- If not: the single-cycle outliers at consonant edges (reading 3) and the ear's part in them.

- Map: 03 / 04 (the pitch plan: step notes and flat holds, faster than a human can move). A discovery line.
