# wl — walls batch: Ishizaka's wall values in the body (experiment, switch off by default; Opus, 2026-11-13)

> **Reviewed (Fable, 2026-11-13, `runs/s10`, plan revision 10):** not default. Stage A's walls meet the closed-tract
> resonance, its width and the static give measured on people; these values miss all three. The rows stand as measurements;
> "measured human walls" below reads "the cheek's and the neck's tissue values spread over the whole tract".

**Question.** With the tract and nose walls at Ishizaka et al.'s measured middles (m 1.5 g/cm², C 2e-5 cm³/dyn per cm²,
r 1375 kept) in place of Stage A's (m 3.0, C 0.94e-5), do the vowels come closer to the singers (B1 wider, toward
Hanna's and Fujimura & Lindqvist's closed-glottis widths; batch m1's "resonances too sharp"), at what cost (F1 +35-40 Hz
on held vowels), and what happens to pitch, stops and the woman?

**Stage.** Step 4's voice-bar question led here (`runs/wp`); the walls are Stage A physics, so this is a body batch run
as an experiment: `V2_WALL_M=1.5 V2_WALL_C=2e-5`, default unchanged. **The decision to make it default is not taken
here**: it goes to Fable's review and the ear (user's instruction, 2026-11-13 14:50). No number fitted.

**Rows.** `runs/wl_m` (men's 64) against `runs/s9_base`; `runs/wl_w` (women's 64) against `runs/s9_wc` (the clocked
women; the code now renders the same). Bench, `HB_EAR=0`, `--no-atlas`.

**Prediction** (written before any row):
1. Men: vowels paired toward the singer, class mean ≤ −0.10 dB; the 0.5-1 kHz band (m1: our excess +4 dB) falls by
   ≥ 1 dB in the balance (`m1.py balance`), 2-5 kHz within ±1 dB.
2. Men: failing vowels within ±1 point of 1.9 %; stop edges test ≤ 30.2 (not more than 1 dB worse than 29.2); nasals
   paired within ±0.2 dB.
3. Women: her gap to the women not worse than +1.31 by more than 0.1 dB; failing ≤ 7.8 % (s9_wc 6.8); 0 non-finite.
   Revision 4 found wider resonances do not loosen the F0-F1 lock: no gain in pitch expected.
Risk named: the F1 rise (+35-40 Hz held) may move vowels away where our F1 already sits above the singers'.

**Reading** (`runs/wl_m` against `runs/s9_base`; `runs/wl_w` against `runs/s9_wc`; paired by `s8_probe.py paired`).

| | men before → walls | women before → walls |
|---|---|---|
| all, paired | −0.084 ± 0.028 dB (169 of 303 moved better) | **−0.288 ± 0.043** (242 of 377); her gap +1.31 → **+0.9** |
| vowels, paired | −0.077 ± 0.046 | **−0.266 ± 0.054** |
| stops, paired | **−0.382 ± 0.070** (b −1.7, d −1.2 by median) | −0.239 ± 0.071 |
| fricatives | −0.119 ± 0.035 | −0.57 (median) |
| nasals, paired | **+0.188 ± 0.053** (worse) | **+0.548 ± 0.076** (worse; 28 tokens by > 1 dB) |
| liquids / glides | −0.109 ± 0.109 (w −1.6) | |
| stop edges fit / test / all | 36.1 / 29.2 / 28.9 → 34.4 / **28.9** / **26.2** | 31.2 / 32.9 / 32.2 → 28.8 / **29.1** / 29.6 |
| failing vowels, p90 | 1.9 % / 13.7 → **1.4 % / 10.4** | 6.8 % → 7.8 %, p90 40.0 → 37.8, 6 silent |
| non-finite | 0 | 0 |
| men's bands re 100-500 Hz (0.5-1 / 1-2 / 2-3 / 3-5 / 5-8 / 8-12 kHz) | +4.2 +3.7 +0.3 −1.3 +2.8 −4.9 → +4.7 +3.7 +1.2 −0.6 +3.0 −4.9 | |

1. Men: vowels toward the singer ≤ −0.10: **missed narrowly** (−0.08 ± 0.05); 0.5-1 kHz falls ≥ 1 dB: **missed, the
   other way** (+0.5: F1 moved up into the band, as the held vowels warned); 2-5 kHz within ±1: holds.
2. Men: failing within ±1 point: holds (better, 1.4 %); stop edges test ≤ 30.2: holds (28.9); nasals within ±0.2:
   holds at the edge (+0.19).
3. Women: gap not worse: **holds, better** (+0.9); failing ≤ 7.8 %: holds at the edge (7.8); 0 non-finite: holds.

**What it says.** Measured human walls bring both bodies closer to the singers overall, most for the woman (her gap
shrinks by a third) and most in the stops (the voice bar louder: b, d) — with the expansion's step still in. **The cost
is the nasals, in both bodies** (walls in the nose widen its resonances: a nasal murmur then sits lower and duller; not
traced), the men's 0.5-1 kHz excess +0.5 dB, and one point of her pitch. Not made default: Fable's review and the ear
decide (user's instruction). The listening pairs for it: walls off / on, two men's and two women's phrases rich in
b d and vowels, plus one with nasals, so the cost is heard too.
