# d100: darts, round by round (preference search by ear on the unmeasured numbers)

**Question.** The body is now built from measurements (d95-d99); two numbers are not measured: her larynx lowering for
singing (V2_LARDROP_F, new: 0 .. the men's 0.8 cm; the user on d96: "a tiny bit over the top") and the larynx lowering
per cm of lip protrusion (SPEAKER_RNDLAR, 0.5-2, both voices). Which values does the ear prefer?

**Prediction.** Her larynx a little lower than 0 (d96's comment); RNDLAR near 1.

**Mechanism.** `d100_darts.py` (the user's darts, 2026-12-05): each round today + four random tries inside the ranges
(round 1: one per quarter of each range; later: 1-2 numbers moved around the pick, spread x0.6 per round; fixed seeds);
man | woman on the same notes; the user names the best; `darts.json` keeps every round. g_tract: V2_LARDROP_F as the same
continuous stretch of the lower tube as d98 (her 0 / 0.4 / 0.8: a 14.89 / 15.29 / 15.69 cm).

**Tunnel check.** 1. Her size in singing, rounding in both. 2. Only the unmeasured numbers. 3. By ear within physics.
4. All sounds. 5. "a tiny bit over the top".

**Evidence.** Round 1 (`darts.json`): today {0, 1.0}; dart1 {0.118, 0.917}, dart2 {0.25, 0.795}, dart3 {0.432, 1.723},
dart4 {0.721, 1.317}.

**Reading.** Both numbers are inaudible across their whole physical ranges at these notes: they stay at today's (0, 1.0). Darts need numbers the ear can hear, and one A / B pair per round, not five files.

**Heard.** User 05:34 on round 1: "too little difference to say." 05:35: "also, 4 comparisons is too much for me to remember".

**Trace.** `d100_darts.py new` / `pick K`.
