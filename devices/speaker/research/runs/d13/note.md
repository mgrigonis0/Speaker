# d13 — the straw case rebuilt: a double-counted loss at the lips, and the folds' rest gap (Opus 5.5, 2026-11-18)

**Question.** People phonate through a 2.5 mm straw at their pitch, with their folds closing; ours lose closure and
jump (d12). Rebuild the measured straw case and compare it number by number: which element differs?

**Prediction.** If our body is right, the straw at the measured lung pressure gives the measured oral and transglottal
pressures; a difference there names the element before the folds are blamed.

**Method.**
- `straw_probe.py`: the plan's held uw with a 12.7 cm tube of 0.049 cm² appended at the lips, against Radolf,
  Laukkanen, Horáček et al. 2013 (one female trainer; F0 / pressures / EGG closed quotient):
  - [u:]: Psub 710 Pa → F0 162, CQ 0.38
  - straw: Psub 1580 Pa → Poral 670, Ptrans 910, F0 153, CQ 0.46
- The oral pressure is now read from the engine (trace column 4: the drop across the narrowest constriction); d10's
  Bernoulli estimate is retired.
- Then d10's sweeps, d9's per-cycle pitch, and the fast bench.

**Reading.**
1. **Our straw passed half the flow at twice the oral pressure:** Poral 1418 Pa (people 670), Ptrans 162 (910), no
   collision, F0 jumps. Two causes in the flow resistance:
   - **A double count (a bug).** Every contraction along the tract charges 0.5 ρ u² (1/A_b² − 1/A_a²), and these
     telescope to the exit's full 0.5 ρ (U / A_exit)². The radiation edge then charged 0.5 ρ (U / A_exit)² again, so
     the pressure behind any lip (or nostril) constriction was about twice its physics.
   - The slit rule is right for the lips but wrong for a round straw. That matters only in this test; the tract keeps
     it.
2. **With the exit charged once (`V2_RADKIN=0`) and a round straw, the flow obeys Poiseuille + one exit loss**
   (Poral 1298 Pa at 205 cm³/s, physics 1500). But the folds were still blown open (no collision): our glottis passed
   205 cm³/s at 282 Pa.
3. **The rest gap.** Our folds rest 0.05 cm² apart at full adduction (IF72's "normal", never checked against flow;
   m2's spectral fit preferred ~0.045). With the folds resting closed (`V2_AADD=0`), the straw matches the people:

   | | F0 re command | Poral | Ptrans | CQ | flow |
   |---|---|---|---|---|---|
   | people | −1.0 st re [u:] | 670 Pa | 910 Pa | 0.46 (up from 0.38) | ~120 cm³/s (Poiseuille at 670 Pa) |
   | ours, fixed | −0.25 st re [u:] | 536 | 1044 | 0.34 (0.40 in [u:]) | 125 |

   The body-cover still blows open (Ptrans 263).
4. **d10's sweeps (IF72):**

   | | dF0 / dPs | lip 0.1 cm² | 0.05 | 0.03 |
   |---|---|---|---|---|
   | now | 3.9 | −3.7 st | +8.7 | +6.3 |
   | exit loss once | 3.9 | −1.8 | +1.1 (open) | +4.3 (open) |
   | exit once + rest closed | 2.1 | **−0.8** | **−2.0** | **−4.7** (oral 3.2 cmH2O), all colliding, **no jumps** |

5. **Per cycle (`d9_cycles`), exit once + rest closed:** after the release s −1.7 / −1.5 st, t +0.4 → 0, z −1 then −2.4
   in the next vowel's first cycles, v −2.3. The vowel → s offset still has wild low-amplitude cycles (+17.5 st) as
   the folds part.
6. **Fast bench vs `d8nose`:**

   | | all | vowels | stops | liquids | fricatives | f |
   |---|---|---|---|---|---|---|
   | exit loss once alone (`d13rk`) | +0.13 dB | | | | | +4.6 |
   | + rest closed (`d13rka`) | **−0.63** | −0.89 | −2.46 | −1.14 | **+1.44** | **+7.5** |

   - With both (`d13rka`), iy improves −12.2 (n = 3), l −8.4, d −4.5, w −3.8, b −3.0.
   - Fricatives get worse because their noise levels were fitted (st3 / C3) with the double-counted pressure; f sits
     at the lips, where the count was double.
   - After fricatives (Praat, `after_probe`): F0 dev 3.5 → 2.6 st (men 0.7), formant deviations unchanged (~670 Hz;
     likely the noise tail read as formants).
7. Pass marks (d10): lip 0.1 cm² ≤ 0.5 st, missed (−0.8); no jumps to 0.03, met. a-s-a / a-t-a within ±1.5 st from
   30 ms, met; a-z-a / a-v-a, missed by ~1 st (men's own voiced-obstruent dip not yet measured). Bench after-fricative
   F0 ≤ 1.5 st, missed (2.6).

**State.** Both are switches, default off: `V2_RADKIN` (1 = as before) and `V2_AADD` (0.05). Renders for the ear:
`renders/d13/{moon,row,sells}_{1_now,2_fixed}.wav` (fixed = `V2_RADKIN=0 V2_AADD=0`). Gate green.

**Next, if the ear agrees.**
- Make both default and re-fit the fricative noise levels to the men's bands under the corrected pressure (the C3
  measure, not a new number).
- Measure the men's F0 through voiced obstruents, to set a pass mark for z / v.
- The vowel → voiceless offsets (the folds parting).

- Map: 06 / 07 (flow resistance: the exit kinetic loss was charged twice) and 04 (the folds' rest gap: closed at
  full adduction matches the straw case). A discovery line.
