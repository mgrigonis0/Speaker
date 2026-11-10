# Stage 0 — foundation (2026-11-10)

**Question.** Can the work move to one scoreboard, a gate, batches and a listening page without changing a sound?

**Prediction (before).** The restructured code gives the same plan (hash) for the three test lines and the same
per-phone distances as the stored R41 / R43 tables to within 0.01 dB; a fast bench run takes under 5 minutes.

**Reading.**
- Plan: the three lines' hashes are identical before and after the move (`4f1e0f6cce1c` moon, `6041f06df06b` sells,
  `1f5b82d59115` row).
- Sound: fast run of the default body (`runs/s0_default`) against R41's stored table: 111 phones in 8 phrases, every
  class **+0.00 dB**, recognizer 37 % → 37 %. With R43's two switches (`runs/s0_r43`) against R43's stored table: also
  **+0.00 dB** in every class, recognizer 40 % → 40 %. A fast run takes about 2 minutes (8 phrases rendered in ~1 minute on 2 cores).
- **Found by the new gate:** `v2.py tube` and `v2.py bw` (the engine's known-case checks: uniform tube, loss
  bandwidths) had printed no resonances since R40. Their test puff only got through the glottis because the old
  rectangular collision force threw the folds open; with the triangular glottis nothing came through, and nobody
  looked. The test now excites the tube by a small wall step above the shut glottis; the engine itself is unchanged
  (sound print identical). Tube 477 / 1434 / 2394 / 3359 Hz (c / 4L: 477 / 1432 / 2387 / 3342), bandwidths 36.5 / 37.2 Hz
  as R37 measured.
- Baseline for what follows: the default body = `r41` (R43's shapes are still switches, waiting for the ear).
- Listening session 1 (answered 16:14; `listening/calib1.result.json`): **the scoreboard does not follow the ear.** Bench
  distance vs closeness rho +0.20 (rule: −0.6 or stronger), recognizer −0.62 (wrong sign); two measures declared before
  looking also fail (consonant-edge error +0.13, pitch error −0.04). The ratings were compressed (ten 3s), so phrase-level
  ranking was a weak test; the notes carry the information and name events (hiss at consonants, cuts, missing p / t,
  wrong notes). R43: no preference by ear → stays off. **Consequence: the distance decides nothing on its own; listening
  moves to short sound-level items, and the scoreboard gets event measures that match what the ear names (stop_edges.py).**
