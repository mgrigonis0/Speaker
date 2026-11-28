# The brain: a learned controller for the physical tract (plan, 2026-11-28)

**Idea (user, 20:34):** "the tract and the coupling is the brain". The tract stays physics (v2.py: the tube, the folds,
the jets, the nose). A second piece of code, the brain, decides what the articulators do: tongue, jaw, lips, velum,
folds, breath. It is trained here on singers' recordings; what ships is the tract + the trained brain (a few MB at
most), as a fixed version. Retraining happens here, then a new version after the user's ear.

**Modelling, not duct tape, as long as:** the brain outputs articulator movements only (never audio); they stay inside
measured physiological limits (speeds, ranges); it is trained against real singers and judged by ear; what it does is
inspectable (plots of the articulators per line).

## Stages
1. **Interface (done, d53).** `score.build` = `body_geometry(build_motor(...))`: the motor plan (MOTOR_FIELDS: the
   articulators' paths x, the velum vp, the folds' adduction, the gesture score, the clock) is the brain's output; the
   body turns it into the tract's shape. `voice.py`: text + notes -> plan -> (brain hook) -> body -> sound; motor plans
   save / load. IPA input (`word{IPA}`, `ipa.py`: exact / near / error). Bit-identical to before on 22 lines.
2. **Speed.** Measured: the tract runs at ~0.75x real time on one core (numba). Training needs no port; a C++ port is
   for the Max for Live device (no Python there), later.
3. **Training ground.** Per articulator: the singers' measured paths by context class (velum: `d53_vtarget.py`,
   NUS + GTSinger men sung, 60-500 Hz and 1-4 kHz level paths at nasal joins, A1-P0 vowel nasality); short sung
   snippets per class (~1.4 s each, ~5000 / hour on 2 cores).
4. **Training, one articulator at a time.** First form: a few numbers per context class (timing offset, movement time,
   partial levels) rewriting the plan's own rules (`d53_vbrain.py`); later forms: a small network from phones + context
   to the same numbers, then to full paths.
5. **Check and ship.** Held-out lines (the 22-line suite: Whisper, smooth clarity, clicks), the measured paths, then
   the user's ear (A/B packs). Nothing becomes default without the user's go.

## Order of articulators
velum (d53) -> consonant timing (closures, releases, clusters) -> vowel postures and transitions -> folds / breath.

## Constraints of this machine
2 cores. Training forms are chosen so a class trains in minutes (coordinate search on a few numbers), and long
unattended runs do the rest.
