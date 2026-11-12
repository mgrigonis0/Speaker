# st4b — step 4, the voiced hold: the active expansion keyed to the seal (plan revision 9, decision 3; Opus, 2026-11-13)

**Question.** Is our voiced hold dead (b d g voiced 14 % of the hold against the men's 75 %) because the active
expansion (R39) starts at the label's onset as a step in its volume rate — before or as the cavity seals — or is it
the walls / tract compliance?

**Stage.** Step 4 (stops), "d hold voicing". Baseline `runs/s9_base` (clocked).

**The change** (`V2_EXPSEAL=1`, `v2.synth`; default 0): each voiced obstruent's expansion starts at the plan's own seal
— the first moment inside the label whose narrowest oral cell (aopen, cells 1..) is ≤ 0.01 cm² (`score.A_CONTACT`),
linear between frames; the label onset when the hold never seals (fricatives) — and follows its target through two
one-pole stages of `EXPT` / 2 each in place of one of `EXPT` (no step in rate; the conventions' S-shape). Rothenberg
1968: the expansion begins with the closure. No new number.

**Prediction** (men's 64, written before the row): onset peak (within ±12 ms of the label onset re the level 15-30 ms
before, median) at b d g ≤ +6 dB (now +3.3) and at dh ≤ +6 (now +26.3), z ≤ +6 (now +14.5); b d g voiced share of the
hold ≥ 0.40 (now 0.14); d's hold (3-8 kHz) within 10 dB of the men (now −19 fit / −10 test); stop edges test ≤ 29.2;
vowels paired within ±0.1 dB. Reason: the step radiated before the seal; started at the seal, the expansion's first
tens of ms (when transglottal pressure falls fastest) are no longer spent on an open mouth.
**S2** if the onset peaks fall and the holds stay dead (the cause is then the walls, not the expansion's timing).

**Reading** (row `runs/st4b_m`, men's 64 with `V2_EXPSEAL=1`, against `runs/s9_base`; probe `prototype/st4b_probe.py`,
12 b d g holds, `hold_probe_base.json` / `hold_probe_expseal.json`). **Missed: stop point S2 as written (the onset
peaks fell, the holds stayed dead).**
- The seal falls at the label onset at nearly every hold (contact is anchored there; one v 59 ms in), so the row tests
  the S-shaped rise.
- Onset peaks: b d g −0.7 dB (the men +1.1; was +3.3), d 4 of 21 tokens over +6 (the men 4): **held**.
- Voiced share of b d g holds 0.14 → 0.11 (≥ 0.40: **missed**); d's hold −30 / −19 dB re the men (fit / test; was −19 /
  −10: **missed**); stop edges test 29.2 → 41.4, all 28.9 → 42.4 (**missed**); stop class +0.97 dB, b +2.3, d +1.0;
  vowels −0.01 (held).
- **Why** (the probe): as built the folds keep vibrating in the hold (glottal AC 0.48 of the vowels' at 15-30 ms, 0.30
  at 30-50; 3-4 of 12 holds under 0.2) while 0.1-5 kHz leaves at −21 to −26 dB re the vowels; with the S-shaped rise the
  folds stop within 15 ms (AC 0.05; 10 of 12 under 0.2; −44 dB). **The step was doing the expansion's work at the seal**;
  without it our passive walls hold voicing as tense walls do. Westbury 1983 (via Coretta; Haskins HL1489): tongue root
  advancement starts before full closure; in Rothenberg's model tense walls give ~10 ms of closure voicing, lax walls
  80 ms or more, active enlargement "virtually indefinitely".
- So the expansion must be under way at the seal. Next (second and last batch on this question, `runs/st4c`): the same
  S-shaped rise started EXPT / 2 = 40 ms before the seal, so its rate peaks at the seal (two one-pole stages of τ peak
  at t = τ). If that misses too: the walls' compliance (node 07), which moves vowel bandwidths too — a design question.
