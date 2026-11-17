# clk — C1: the cause of every click (plan revision 12; Opus 5.5, 2026-11-17)

**Question.** What makes our clicks? We get 2.30 / s on the fast bench; the men 0.73, CHIMERA 0.88 (`runs/cx1`).
Measurement only, no change to the body.

**Prediction.** (The pass mark, written in revision 12.) ≥ 80 % of our clicks get a named cause. The count per cause
decides C2. My expectation, written with it: the folds' stop at a vowel's end (c1) and closures carry most of them.

**Method.** `prototype/clk_probe.py`.
- **The detector:** the R29 broadband counter (`archive/click_probe.py`): a 2 ms frame whose 6-20 kHz level is
  > 12 dB over its ±25 ms median.
- **The physics at each click:** v2.synth is wrapped, so each click is read against the same render's own physics
  within ±6 ms:
  - folds: the vibration changes by > 10 dB
  - closure: the narrowest cell crosses 0.02 cm² or moves × 3
  - noise: the jet gate's areas are crossed, or the exit jumps a cell
  - velum: moves > 0.05 cm²
- **Switch-off renders:** the same 8 phrases, `HB_EAR=0`, body as in `body.json`:
  - the jet noise off: `V2_JET=0 V2_JAQ=0`
  - all noise off: also `V2_ASP=0`

**Reading.**

| render | clicks (8 phrases) |
|---|---|
| as built (`trace_clk.json`) | 81 |
| jet noise off (`trace_clk_nojet.json`) | 21 |
| jet + aspiration off (`trace_clk_nonoise.json`) | 2 |

- **79 of 81 clicks (98 %) are made by the noise sources:** 60 by the jet source, 19 by the aspiration source. The
  pass mark (≥ 80 % named) is met.
- **The flow solve, the closures themselves, the folds and the velum make 2.** The prediction was wrong: the folds'
  stop and the closures are not click sources on their own.
- **Where the jet clicks sit:**
  - **49 of 81** fall while the narrowest cell is 0.02-0.15 cm², i.e. while a stop is closing or opening.
  - 25 at 0.15-0.5 cm², 7 below 0.02.
  - By phone, they sit at vowel ends going into a closure (ih / ao / ah / ay / ow `:end` 26) and inside stops (t, d, b).
  - This is the jet source firing at full gain during the implosion. v2's gate is full below 0.3 cm², and the
    speed runs up to the lungs' Bernoulli limit through the closing gap. VTL removes exactly this in
    `TdsModel.cpp`:
    - a linear taper of the gain to 0 below 0.15 cm²
    - a 3 ms rise limit on the √amplitude ("prevents strong frication noise during the implosion")
    - noise only for outgoing flow

    CHIMERA does the same with smooth weights everywhere.
- **The aspiration clicks** (19 with the jet off) sit at the edges of s, k, t, p: the breath noise switches on and
  off abruptly as the glottis opens and closes.

**What this changes.**
- **C2 is the noise sources' gating, not the flow solve.** CHIMERA's momentum form and exact kinetic solve are
  correct physics, but they are not implicated in the clicks: not taken now.
- **C2 is part 4 of `runs/st3b`** (taper below 0.15 cm², √-amplitude rise limit 3 ms, outgoing flow only, smooth gates),
  applied to the aspiration source too. It is built first and measured alone by clicks, then C3 (st3b parts 1-3:
  place, spectrum, levels).
- **The folds' cut (c1) stays a separate fault:** heard as a cut, not counted here as a click. Step 6.
- **The detector counts sudden high-frequency bursts.** A burst of noise 2 ms long is heard as a tick. The men's own
  0.73 / s are real consonants. The count is a relative measure; the ear decides.

- Map: 11 (the jet fires during implosions: gate and rise limit missing; aspiration gating), 09 (closures are not click
  sources on their own), a discovery line each.
