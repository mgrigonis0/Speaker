# d9 — the quick pitch chirp after consonants (Opus 5.5, 2026-11-18)

**Question.** The user hears the remaining wobble as a quick pitch / "formant pitch shift" right after consonants, an
alien texture. What do pitch and the formants do in the first 250 ms of a vowel after a consonant, ours vs the men's? And
where does it come from: the folds, the ear (pitch correction), or the plan's shapes?

**Prediction.** If it is the ear (d6's offset chirps), the folds alone (no ear) hold the pitch through a-C-a.

**Method.**
- `after_probe.py` (fast bench `d8nose`, the men's own phrases): Praat F0 and F1-F3 every 5 ms after each
  consonant → vowel boundary, re the settled vowel. Measures: largest deviation in 150 ms, reversals, the median
  5 ms step. Plot: `after_d8nose.png`.
- `d9_cycles.py`: pitch per glottal cycle from v2's own glottal flow (no tracker) through the atlas a-C-a. Constant
  pitch target, no ear.
- The same with the abduction removed (addu 1), and with the vowel's tract held through the consonant (only the
  abduction left).

**Reading.**
1. **After fricatives our pitch chirps; the men's does not.** Praat medians:

   | | F0 dev | F1 dev | F2 dev | F1 reversals |
   |---|---|---|---|---|
   | men | 0.7 st | 70 Hz | 229 Hz | 0 |
   | ours | 3.5 st | 693 Hz | 1108 Hz | 4 |
   | CHIMERA | 0.3 st | 431 Hz | 415 Hz | 1 |

   - Ours runs −1.7 → +3.5 st in the first 30 ms and settles by 50 ms. Its formants read 500 Hz high for 30-50 ms.
   - After stops: F0 1.5 st (men 0.9), F2 513 Hz (265), F3 620 Hz (192).
2. **The folds do it themselves; the ear is not needed for it.** Per cycle, a-s-a, constant target:
   - the pitch is exact while the folds collide each cycle
   - from the moment they stop touching, it sags 3-5 st (vowel → s) and comes back through irregular cycles (−13 / +4 /
     −13 / −8 / −4 st) over ~50 ms after the release
   - a-t-a: −8 st cycles at the release
   - a-z-a / a-v-a: a slow sag to −3 st through the hold
3. **Two causes, each about half:**
   - **The narrowed tract:** the oral pressure lowers the drop across the folds, and the narrow tract loads them. With
     no abduction: s and z −3 to −4 st through the hold, t −8 st at the release.
   - **The abduction:** the folds stop colliding, and IF72's pitch leans on the collision force. With the vowel's
     tract: s −6 then +10 st at the onset, t −4.5 st.
4. **Plausible and not yet measured:** the human larynx holds its pitch through both, since tension sets it. Human
   values from the literature, to be confirmed as pass marks: dF0 / dPs a few Hz per cmH2O (Titze 1989); F0 after
   voiceless consonants raised ~0.5-1 st (Hombert, Ohala & Ewan 1979). Our two-mass folds (IF72: 0.125 g, 80 kN/m,
   contact at 3k) are light and soft against the air and acoustic forces.

**Also in this step.** The measured nose is the default (`body.json` V2_NOSE=dang; the user's ear: "maybe a tiny bit
better"). Gate re-recorded.

**Next (plan step 6, the folds).**
1. Measure our folds' pitch sensitivities against the human ones: to pressure, to the glottal gap, and to a narrowed
   tract. The human values become the pass marks.
2. Then fix the folds at the cause, by whichever fails: tissue-like mass and stiffness, or a body-cover fold
   (Story & Titze 1995, with Titze & Story 2002's muscle rules), so that tension sets the pitch.

- Map: 04 (the folds: pitch leans on collision and on the tract load; the chirp after consonants is the folds'). A
  discovery line.
