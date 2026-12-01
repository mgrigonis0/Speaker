# d70 — the s's front of mouth (2026-12-02 00:16-, Opus 5.5)

**Evidence.** User 19:46 (12-01): "the Ss are hissy"; d69: our s's peak narrow (-6 dB 2.8 kHz vs 3.7 / 5.5), 8-10 kHz
6-10 dB weak, the top slow (darker source top made default, 20:14). 00:16: "go ahead".

**Question.** What sets our s's peak and its narrowness?

**Prediction.** The space in front of the groove (its length, the blade under the channel).

## Probe (`d70_shold.py`: "a sa sa", the s's middle halves; peak, -6 dB width, bands re 4-8 kHz)
| | peak Hz | width Hz | 2-4k | 8-10k | 10-12k | 12-16k | 16-20k |
|---|---|---|---|---|---|---|---|
| default | 6675 | 1421 | -13.7 | -11.2 | -15.3 | -15.4 | -19.1 |
| groove 0.3 cm (0.6) | 6675 | 1206 | -13.6 | -7.9 | -13.8 | -14.7 | -17.7 |
| groove 0.9 cm | 6675 | 991 | -13.0 | -12.6 | -11.7 | -14.0 | -18.6 |
| blade 0.8 / 1.2 cm under (0.4) | 6675 | 1507 / 1550 | -14.5 / -14.7 | -9.2 / -8.3 | -15.9 | -14.9 | -18.5 |
| GT tenor / NUS men | 8300 / 5900 | 3700 / 5500 | -20.9 / -15.0 | -1.1 / -4.7 | -10.7 / -10.0 | -15.0 / -14.5 | -19.8 / -27.2 |
The peak does not move with the tongue: SPEAKER_FRONT (default since C3) replaces the s's front with the Dresden man's
measured s (Birkholz et al. 2020: the constriction's end 1.5 cm behind the lip opening, the incisor spaces 0.2-0.5 cm^2,
the lip cavity ~1.6 cm^2). The 6.7 kHz peak is that front's resonance; it sits between the two references.
The narrow teeth spaces already take the slit viscous rule (V2_SLIT).

**Mechanism.** The s's peak is a measured man's front in a 1-D tube: right in place, too sharp. In a real mouth the
front radiates and leaks through the gaps between the teeth and around the lips (3-D paths a 1-D tube does not have),
which broadens it. Probe switches removed (no effect under FRONT).

**Tunnel check.**
1. The probe showed the tongue is not the lever: the measured front is.
2. Places: the front's 1-D representation (a parallel leak through the teeth gaps), its losses, the source's place in it.
3. Complete: the front as measured plus the leak paths the 3-D mouth has, each from anatomy.
4. Every s z (sh zh have their own measured front).
5. Reported; the user decides whether to build the leak path or move on.

**Reading.** Prediction wrong: the s's peak is set by the measured front of mouth, not the tongue. Its narrowness is the
1-D tube's, not a wrong number.

**Heard.** -

**Trace.** Static held s; the plan's front (score FRONT) read.
