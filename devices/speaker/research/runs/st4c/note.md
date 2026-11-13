# st4c — step 4, the voiced hold: the expansion under way at the seal (plan revision 9, decision 3, second batch; Opus, 2026-11-13)

> **Reviewed (Fable, 2026-11-13, `runs/s10`, plan revision 10):** "the dead voice bar is mostly what leaves the body"
> does not hold: the hold's level follows how much the cavity gives way (12 ml: the men's level and voiced share in d g).

**Question.** `runs/st4b`: without the step, our passive walls hold voicing ~15 ms (tense walls). If the expansion's
S-shaped rise starts before the seal (Westbury 1983: tongue root advancement begins before full closure), so that its
rate peaks as the cavity seals, do the b d g holds keep voicing without the onset transient?

**Stage.** Step 4 (stops), "d hold voicing", second and last batch on this question (two-batch rule). Baseline
`runs/s9_base`.

**The change** (`V2_EXPSEAL=2`): st4-b's rise (two one-pole stages of `EXPT` / 2) started `EXPT` / 2 = 40 ms before the
plan's seal (its rate peaks at t = τ). No new number.

**Prediction** (written before the row): probe (`st4b_probe.py`, 12 holds): glottal AC at 15-30 ms ≥ 0.40 of the vowels'
(as built 0.48, st4-b 0.05). Men's 64: onset peak b d g ≤ +6 dB and dh ≤ +6 (median); b d g voiced share ≥ 0.25 (now
0.14); d's hold within 10 dB of the men (now −19 / −10); stop edges test ≤ 29.2; vowels paired ±0.1. Reason: the volume
sink is at its full rate at the seal, as the step's was, without a step. If it misses: the expansion's timing is not
enough; the walls' compliance is next (a design question, stop point S2).

**Reading** (row `runs/st4c_m`, men's 64 with `V2_EXPSEAL=2`, against `runs/s9_base`; probe `runs/st4b/hold_probe_expseal2.json`).
**Missed → the two-batch rule: stop (Routine 2 / stop point S2).**
- Probe: glottal AC in the hold 0.38 / 0.22 of the vowels' at 15-30 / 30-50 ms (predicted ≥ 0.40 at 15-30: missed
  narrowly; as built 0.48 / 0.30; st4-b 0.05): the folds move again.
- Onset peak b d g −0.7 dB, 3 of 30 tokens over +6 (the men 5): **held**. dh / v / z no longer carry the step.
- The sound of the hold does not come back: b d g voiced share not re-measured here; d's hold −29 / −17 dB re the men
  (fit / test; ≥ 10 dB short: **missed**); hold level −13 / −15; stop edges test 29.2 → 38.8 (**missed**); stop class
  +0.67 ± 0.14 dB paired (worse), vowels +0.045 ± 0.021 (within ±0.1).
- **What the two batches say together.** (1) The onset transient is the expansion's step and goes when the rise is
  smooth (held twice). (2) As built, the folds already vibrate in the hold at 0.3-0.5 of the vowels' swing, yet the hold
  radiates 8-12 dB under the men: **the dead voice bar is mostly what leaves the body, not whether the folds move.**
  (3) The stop-edge measure rewarded the transient: as built, d's closing "matched" the men (−1 dB) because the step's
  ringing filled the first 15 ms; with the step gone ours is −60 there against the men's −44. Every closing-edge number
  on voiced stops since R39 holds that artefact.
- Not made default: `V2_EXPSEAL` stays 0 (the code keeps 1 and 2 for the next question). The expansion's step stays in
  the body as a known fault until the voice bar's radiation is understood: removing it alone makes the holds worse.

**For the next decision.** Where the voice bar leaves the body: our walls radiate (R37, `V2_WRAD`) and yield (Stage A:
mass 3, 30 Hz); Westbury's tense / lax walls (~10 ms against ~80 ms of closure voicing) and the voice bar's level
through the neck and cheeks are the data to compare with. A probe first (no body change): the share of the hold's
radiated sound from the walls against the lips and nostrils, and the walls' compliance against Ishizaka et al. 1975's
measured impedances. That touches node 07 and the vowels' bandwidths: a design decision.
