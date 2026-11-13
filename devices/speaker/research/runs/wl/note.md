# wl — walls batch: Ishizaka's wall values in the body (experiment, switch off by default; Opus, 2026-11-13)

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
