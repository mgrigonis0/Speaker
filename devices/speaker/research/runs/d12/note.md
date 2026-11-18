# d12 — the air forces on the folds, and what the runaway follows (Opus 5.5, 2026-11-18)

**Question.** d11: both fold models lose the pitch under a narrowed tract once they stop colliding. Is it our
intraglottal pressure split (IF72's flow-ratio split, scaled to the actual drop), which both models share?

**Prediction / pass marks** (d10): at a lip of 0.1 cm², |ΔF0| ≤ 0.5 st; no mode jump down to 0.03 cm²; dF0 / dPs 2-4
Hz per cmH2O.

**Method.**
- `V2_GPRESS=titze` (probe switch, default `if72`): the folds' forces from Titze 2002's intraglottal pressures (the
  old engine's port, `v2.titze_forces`). These depend only on the two areas and the epilarynx area: the convergent /
  divergent split, separation at 1.2 × the entrance, exit recovery.
- `d10_sens.py` with IF72 and with the body-cover.
- Then the narrowing sweep at a tighter rest adduction (`V2_AADD` 0.02, 0; now 0.05).

**Reading.**
1. **The pressure formula is not the cause.**
   - IF72 + Titze pressures: 2.4 Hz per cmH2O (human-like). Lip 0.2 −1.0 st, 0.1 −2.6 (was −3.7). **0.05 +8.5 st,
     0.03 +6.0** without collision, the same jumps.
   - Body-cover + Titze: 0.5 Hz per cmH2O; 0.1 −2.7; 0.05 **+12.8**.
2. **What the runaway follows: collision.**

   | rest area at full adduction | lip 0.1 cm² | 0.05 cm² | 0.03 cm² |
   |---|---|---|---|
   | 0.05 cm² (now) | −3.7 st, colliding | +8.7, not colliding | +6.3, not colliding |
   | 0.02 cm² | −1.8, colliding | +4.2, not colliding | +6.7, not colliding |
   | 0 cm² | −1.1, colliding | −2.8, colliding | +8.8, not colliding |

   - While the folds slap shut every cycle, the pitch holds to within 1-3 st.
   - The moment they stop, the narrowed tract's first resonance (240-335 Hz, 40-60 Hz wide) captures them and the
     pitch jumps up, like lips on a trumpet.
3. **People do not do this at the same openings.**
   - Phonation through a 2.5 mm straw (0.05 cm²) is routine voice training and the classic semi-occluded task.
   - Ten volunteers kept phonating through it over two octaves (Titze 2009, threshold-pressure study).
   - So the human system keeps either its collision or its pitch where ours loses both.
   - Not yet known: which part of the human system does it. Candidates:
     - the folds' collision held by adduction (people may press more in semi-occlusion)
     - a more damped narrowed-tract resonance (in vivo, the occluded tract's F1 is ~200 Hz, set by the soft tissue,
       Radolf, Laukkanen, Horáček et al., where rigid-wall models give 78 Hz)
     - the fold model's restoring forces once open

`V2_GPRESS` and `V2_FOLD` stay probe switches, defaults unchanged; gate green.

**Next.** The straw case has in-vivo numbers for people: subglottal and oral pressures, F0, closed quotient, the
occluded tract's resonance (Radolf et al. 2013; Horáček et al. 2012-2016; Titze 2009). Rebuild that case in our engine
and compare it number by number. That says which element our body lacks, instead of guessing at fold models.

- Map: 04 (the runaway follows collision; the pressure split is not its cause). A discovery line.
