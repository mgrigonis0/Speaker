# s2b — stop point S2 after 3b-2 (Fable, 2026-11-11 19:15-20:30): the pitch map and the breath rule

Decision record: `../../plan-2026-11-11.md`, revision 5 (errors, decisions, what Opus runs next). Probe:
`prototype/s2_probe.py full A B C D` (renders in memory; nothing in the body changed). This note keeps the numbers
next to the runs.

**Question.** `b2` missed its prediction (map + one pass 8.7 % failing) and the breath rule moved the stop edges by
14 dB. Accept the map or spend a batch on the in-line scatter; does the breath go in before step 4?

**Prediction.** None written for the 64-phrase rows (a decision probe at a stop point). One for the held check
(written first): through the inverse, held vowels read > +30 cents within 8 % of F1 / 2 and < 15 elsewhere —
half met (uu / eh +20 to +40 at 0.46-0.50, but up to 25 elsewhere; ii within 14 throughout).

**A probe before deciding** (`s2_probe.py`; 64 men's phrases, 368 vowels, rendered in memory from a scratch folder,
nothing in the repo changed; gate green before and after). The harness reproduces `b2` to the decimal (rows 1, 2, 4).

| row | command / ear passes / breath | failing | p90, cents | silent | stop edges, fit / test songs |
|---|---|---|---|---|---|
| A0 | map / 0 / 5.7 | 35.9 % | 131 | 1 | — |
| A1 (`b2_map1`) | map / 1 / 5.7 | 8.7 % | 45 | 1 | 38.9 / 29.1 dB |
| A2 | map / 2 / 5.7 | 4.3 % | 17 | 5 | 40.5 / 32.4 |
| B1 (`b2_map1_br`) | map / 1 / rule as coded | 7.1 % | 41 | 1 | 49.7 / **43.2** |
| C1 | as B1, expansion guard read from the breath's envelope | 7.9 % | 41 | 1 | 40.2 / 32.3 |
| D1 | as C1, pressure rising only above the reference note | 7.3 % | 39 | 1 | 38.8 / **28.9** |
| **D2** | as D1, two passes | **3.0 %** | **16** | 1 | 40.3 / 32.1 |

D2 by song: fit 4.9 %, test 1.1 %. By note: 250-300 Hz 33 % (A1) → 19 % (A2) → 8 % (D2); under 250 Hz ≤ 2.6 %.

**Reading.**
1. **The breath did not cost the stops; a guard did.** `v2.synth` gives a voiced stop its pharynx expansion (R39) only
   if the lung pressure at the hold's start is ≥ 0.9 × the phrase's **highest** pressure — written for a constant
   breath to mean "the breath is up". With the pressure following the notes, every b d g v on a note below the
   phrase's top lost its expansion and its hold went dead (d: closing −33 → −57, hold level −22 → −48 dB). Shown three
   ways: constant pressures 5.1 to 6.3 cmH2O leave the same d within 2 dB; the rule's pressure with the 5.7 command
   does the damage alone; with the guard read from the breath's own onset / release envelope the edges return
   (C1), and with the floor below they are the map's own (D1: 28.9 against 29.1). p t k never moved.
2. **The rule as coded goes under our folds' threshold on low notes.** It gave 2.9-3.9 cmH2O on the lowest 5 % of
   vowels (our onset threshold 3.88; the map's lowest row 4.5): notes under 150 Hz failing 2.5 → 7.5 %, drifting flat.
   A woman's 200 Hz note would get 3.7. Rising only above the reference note: p5 5.7, median 5.8, p95 7.8, max 9.7.
3. **What is left after one pass has a name.** Failing by note / F1 of the vowel (A1): under 0.45: 2.4 % (6 of 251);
   **0.45-0.55: 18 %, sharp** (the second harmonic on the first resonance; without a pass 23 of 38 fail there, median
   +45 cents; held uu / eh through the inverse read +20 to +40 cents at 0.46-0.50 and under ±15 beside it); 0.65-0.75:
   56 %, flat; above 0.75: 5 of 5, flat (the lock under F1, S1's debt). The map's grid (11 tensions, 5 vowels) is too
   coarse to carry the crossing; the ear's second pass removes it (6 %).
4. **After two passes with the breath, 11 vowels fail:** 3 of the 5 sung above 0.75 F1 (3b-3's job) and 9 of the 59
   shorter than 150 ms (0 of 148 at 150-300 ms): transitions, the joins' job (step 7). Without the breath a second
   pass pushes four more notes into silence (silent 1 → 5): the pass and the breath belong together.
5. **The second pass moves the stop edges +3 dB on the test songs** (29 → 32, with or without the breath; +1.5 on the
   fit songs), on the releases of b and g (five tokens). Step 4 fits on it; noted there, nothing done now.

→ Decisions in revision 5: the map accepted, the ear's correction in `score` with two passes, the breath rising only
above the reference note before step 4, the expansion guard read from the breath's envelope.

- Map: none here, because no part changed (a decision probe); the discovery lines (the 2 F0 = F1 crossing in node 04,
  the breath's floor in node 03) go in when 3b closes.
