# p2 — step 2, probe P2 of `plan-2026-11-11.md`: what makes the voice "muffled"? (2026-11-11 03:40-03:55)

**Question.** The ear says "muffled" on 8 of 25 phrases; the vowel spectrum re 100-500 Hz is, ours − man, +3.6 dB at
0.5-1 kHz, −1.5 at 3-5 kHz, −1.3 at 8-12 kHz (64 phrases; fast set: +3.3 / −3.5 / −2.3). Which factor moves the
3-5 kHz band by ≥ 2 dB (plan criterion)?

**Factors scanned** (fast set, one switch each against the baseline `s1_c2_asp9`; `bench.py run p2_* --fast`, balance
by `yardsticks.py run`; switches added: `HB_P0` lung pressure of bench renders, `V2_SING=0` speech posture of the
tract; both default to the old behaviour, gate green). **Predictions (before):** lung pressure 10 cmH2O: 3-5 kHz ≥ +2;
wall boundary-layer loss off: ≈ +1; singer's larynx off: −1 to −2 (the ring); aspiration 1× vs 9×: 3-5 ≈ 0,
8-12 ≈ +3 at 9×.

**Reading** (runs `runs/p2_asp1`, `runs/p2_p0_10`, `runs/p2_p0_15`, `runs/p2_bl0`, `runs/p2_sing0`; change vs the baseline, dB;
vowel spectrum re 100-500 Hz):

| switch | 0.5-1 | 1-2 | 2-3 | **3-5** | 5-8 | 8-12 | fast bench gap | vowel / fric / nasal gap |
|---|---|---|---|---|---|---|---|---|
| baseline (5.7 cmH2O, asp 9×) | — | — | — | — | — | — | +2.75 | +2.2 / +4.8 / +2.2 |
| aspiration 1× | 0.0 | 0.0 | −0.1 | −0.1 | −1.8 | **−7.4** | +2.94 | +2.2 / +5.6 / +2.3 |
| **lung pressure 10 cmH2O** | +0.5 | +4.2 | +6.2 | **+8.1** | +11.1 | +15.0 | **+2.56** | **+0.8** / +3.4 / **+4.6** |
| lung pressure 15 cmH2O | +0.5 | +4.5 | +8.4 | +11.1 | +14.9 | +19.3 | +2.96 | +1.2 / +2.9 / +6.1 |
| boundary-layer loss off | +0.9 | +2.3 | +0.7 | +2.3 | +6.6 | +3.9 | +3.02 | +2.1 / +5.3 / +3.0 |
| singer's larynx off | +0.9 | +1.3 | +0.7 | +0.5 | +0.8 | +2.1 | +2.76 | +1.2 / +5.1 / +2.1 |

- **Named cause: the lung pressure.** 5.7 cmH2O is a speech level; at 10 the 3-5 kHz band moves **+8.1 dB** (from −3.5
  to +4.6 re the man: past him) and the whole upper spectrum with it (the source's spectral slope flattens with pressure:
  map 03 / 04). About 7-8 cmH2O would put 3-5 kHz on the men. The vowels' distance drops +2.2 → +0.8; fricatives
  improve; **nasals get worse** (+2.2 → +4.6): the nasal murmur grows with the voice and the men's does not as much.
- Aspiration acts where revision 1 §5 guessed: 8-12 kHz (−7.4 dB at 1×), not 3-5.
- Boundary-layer loss off also passes 2 dB (+2.3) but overshoots 5-8 kHz (+6.6) and is published physics (Hanna 2016):
  not a candidate.
- The singer's lowered larynx / widened hypopharynx (Mainka 2015) barely moves 3-5 kHz (+0.5 with it off) — but the
  vowels get **closer** with it off (+2.2 → +1.2): the NUS singers are pop singers; the posture comes from MRI of
  13 (classically trained) singers. Worth a question for the fold / technique decision.
- **0.5-1 kHz (+3.3) does not move** with any factor (≤ +0.9): a second cause, not the source level. Candidates: F1
  bandwidth / damping, the piriform or nasal coupling, or the vowel targets' F1. This is where the plan's source × tract
  cross (measured sung source; Dresden tract) would help; not run (data not fetched; the pressure scan answered the
  3-5 kHz question first).
- Nothing changed in the defaults. Where the fix goes (lung pressure as part of the singer's skill — the plan's
  `score`, per phrase or per loudness — vs a body constant) is Fable's at stop point S1.
