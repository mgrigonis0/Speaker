# d11 — candidate (a): the body-cover fold against d10's pass marks (Opus 5.5, 2026-11-18)

**Question.** Does a body mass under the cover (Story & Titze 1995, with Titze & Story 2002's values) make the pitch
hold through a narrowed tract and a parted glottis?

**Prediction / pass marks** (d10):
- dF0 / dPs 2-4 Hz per cmH2O
- a lip of 0.1 cm²: |ΔF0| ≤ 0.5 st; no mode jump down to 0.03 cm²
- per-cycle pitch in a-s-a / a-t-a / a-z-a within ±1.5 st from 30 ms after the release

**Method.**
- v2's fold is now a parameter array passed to `run` (`fold_arr()`); the default IF72 is unchanged (gate's sound print
  0.00 dB).
- `V2_FOLD=bc` adds a body mass with its own spring and damper under the two cover masses (Story & Titze 1995's
  equations of motion). Values: the rules at a modal male posture (a_CT 0.2, a_TA 0.2, a_LC 0.5): m 0.060 / 0.090 /
  0.090 g, k 91 / 137 / 166 kdyn/cm, kc 6.1 k; damping 0.1 / 0.6 / 0.1; thicknesses 0.12 / 0.18; L 1.57 cm.
- The air forces are v2's own (IF72 pressures), and the pitch command scales masses and springs by Q as before.
- Then `d10_sens.py` and `d9_cycles.py`.
- Side probe: the narrowing sweep with the tract walls' resistance at VTL's 5000 (ours 1375), with the tract's own F1
  and bandwidth from `nose_tf.solve`.

**Reading.**
1. **The body-cover fails.** Pressure 1.2 Hz per cmH2O (below the human range). Narrowing: lip 0.2 −1.3 st, 0.1
   **+4.8 st**, 0.05 **+13.7 st** (no collision), worse than IF72. Gap: 0.8 → −0.8 st, then it stops, as IF72 does.
2. Per cycle:
   - a-t-a: −3.8 → 0 st over 30 ms, better than IF72's −6 to −8.
   - a-s-a: voicing returns 44 ms after the release at −5.8 st and glides up over 50 ms, smoother than IF72's −13 / +4
     alternation but still 6 st.
   - a-z-a: the same −2.5 st sag as IF72.
   - The s offset jumps +10 st.
3. **Common to both folds:** the pitch runs away when the folds stop colliding under a narrowed tract (lip ≤ 0.1 cm²).
   The tract's F1 is still 300-400 Hz there, well above F0, so this is not a simple F1-F0 lock.
4. **Wall damping helps but does not cure it.** VTL's wall resistance 5000 (with mass 1.5) raises the narrowed
   tract's F1 bandwidth 40 → 130 Hz. Lip 0.1: −3.7 → +0.2 st; but 0.05 / 0.03 still +2.6 / +3.4 st without collision.
5. **So the cause is not the fold's mass structure.** The fold model was candidate (a); candidate (b) (IF72 with
   heavier tissue) is the same physics scaled and is not expected to differ. Open, to be tested on the same sweeps:
   - the glottal air forces in the non-colliding regime (IF72's pressure split versus Titze 2002's pressures)
   - the tract's yielding walls (damping: Ishizaka et al. 1975 measured 800-2320 dyn s/cm³ for the cheeks and neck;
     VTL fitted 5000)
   - whether the men's voice returns only after the mouth has opened past ~0.2 cm² (articulatory timing, not physics)

`V2_FOLD` stays a probe switch, default `if72`. Gate green.

- Map: 04 (the folds: a body-cover does not cure the narrowed-tract runaway; non-colliding folds under a narrow tract
  lose the pitch in both models). A discovery line.
