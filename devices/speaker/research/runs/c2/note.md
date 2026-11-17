# c2 — C2: the noise sources' gating (plan revision 12; Opus 5.5, 2026-11-17)

**Question.** Does gating the noise sources the way VTL and CHIMERA do remove the clicks C1 (`runs/clk`) found?

**Prediction.** (The pass mark from revision 12.)
- Clicks ≤ 1.0 / s on the fast bench (as built 2.30, the men 0.73).
- No stop, nasal or fricative more than 1 dB worse.
- The ear: cleaner, not softer.

**Method.** `v2.py`, all behind `V2_GATE` (default 0 = as before; gate's sound print unchanged, 0.00 dB).
- **V2_GATE=1:**
  - the jet speed from the outgoing flow only, and the same-sample sign gate removed
  - the upper area gate a raised cosine (same 0.3 / 0.5 cm² ends)
  - VTL's onset limit (√amplitude rises with 3 ms, falls at once) on the jet and on the breath noise
- **Two variants:**
  - `V2_GATE_LO=0.15`: VTL's lower taper (jet gain linear to 0 below 0.15 cm²)
  - `V2_GATE=2`: the limit only while the gap closes
- **Tags:**
  - clicks (`clk_probe.py trace`): `trace_c2_gate`, `trace_c2_lo15`, `trace_c2_g2` (in `runs/clk`)
  - bench (`HB_EAR=0`, against `cx_ours`): `runs/c2_gate`, `runs/c2_lo15`, `runs/c2_g2`
- **Listening:** `renders/cx/c2_listen.mp3`. Four lines (row, sells, moon, "Fresh fish she sells by the sea"), each
  as built, then GATE=1, then GATE=1 + LO 0.15, loudness-matched.

**Reading.**

| variant | bench clicks / s | typed lines / s | bench vs as built (dB, + = worse) | worse > 1 dB |
|---|---|---|---|---|
| as built | 2.30 (81) | 2.71 | — | — |
| GATE=1 | 1.68 (60) | 2.17 | all +0.14, stops +0.66, fric +0.06, nasal −0.13 | k +3.1 |
| GATE=1 + LO 0.15 | 1.46 (52) | 1.84 | all +0.29, stops +0.56, fric +0.93 | k +2.6, s +1.7, f +1.3 |
| GATE=2 | 2.16 (77) | — | all +0.10, stops +0.61 | k +3.0 |

- **The pass mark is not met.** Best 1.46 / s against ≤ 1.0, and k gets 2.6-3.1 dB worse in every variant.
- **What it did:** the clicks at vowel ends into a closure mostly went (ih / ao / ah / ay `:end` 26 → 9). Those were
  the implosion bursts C1 named.
- **What is left:** of the 52 clicks with LO 0.15:
  - 37 fall with the voice running on both sides; 24 come in trains of clicks less than 8.5 ms apart, i.e. at the
    pitch period.
  - The narrowest gap is 0.1-0.3 cm²: the jet noise during a voiced closing or opening, chopped by each glottal pulse.
    Its speed follows the flow pulses (the 500 Hz smoothing passes F0), and the v³ law makes each pulse's peak a burst.
- **The limit while closing only (GATE=2) brings most clicks back.** Many of the clicks the limit removed were at
  openings: vowel starts and releases.
- **k's +3 dB comes from the speed or gate change, not the limit** (GATE=2 has it too). Not found yet.
- **The lower taper costs s and f 1.3-1.7 dB** (s's gap, 0.05 cm², gets a third of the gain). Levels are C3's job,
  but as it stands it makes them softer.

**What this means.** Gating alone does not remove the clicks. The rest is in the source law and the closing itself:
- **(a) the law:** the noise per glottal pulse. A jet law with a critical Reynolds number (Flanagan; CHIMERA and our
  own aspiration use Re² − Re_c²) gates each pulse smoothly instead of cubing it. It belongs to C3's source design.
- **(b) the timing:** our closings may sit too long at 0.1-0.3 cm². That belongs to step 5 (the joins).
- Not tuned further here: that would be fitting the switch to the counter. The decision goes to the user.

- Map: 11 (gating halves the implosion clicks; the rest are pitch-pulsed jet noise in voiced closings; k worse with
  the outgoing-flow speed), a discovery line.
