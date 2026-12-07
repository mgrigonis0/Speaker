# d109: the vowel faults traced in the tube (overnight Aim 3, 2026-12-07)

**Question.** Overnight Aim 3: why does the woman's ring sit low and weak (d107: 2.0-2.9 kHz; real women 3.0-3.4 kHz),
and why does the man's oo carry nothing at 2.2-4.5 kHz?

**Prediction.** Both come from the vowel postures (the tube), not the source.

**Tunnel check.** 1. The woman's ee; the man's oo. 2. Resonances and their bandwidths from the tube. 3. Published men's
and women's formants. 4. The held vowels. 5. "trace the cause first".

**Mechanism.**
- Closed-glottis impulse response of the held vowel's frame (`v2.impulse`, `gate.resonances`): resonance frequencies and
  bandwidths, both voices.
- Loss terms switched off one at a time.
- `d109_fit.py`: d97's fitter with an F3 term for the man's uu (target 2240 Hz).

**Evidence.**
- **Her ee.**
  - Resonances 440 / 2357 / 2745 / 3690 Hz, with bandwidths 58 / 566 / 554 / 608 Hz. His ee: 32 / 39 / 159 / 102 Hz.
  - Her narrowest point is 0.10 cm² (his 0.42), with a second narrowing of 0.21 cm² further back.
  - With the boundary-layer loss off (`V2_BL` 0), her F2 / F3 bandwidths fall to 190 / 254 Hz. So the over-narrow
    posture is what damps her ring.
  - Her F2 is 2357 Hz, against a published female /i/ of about 2700 Hz with F3 about 3420 Hz (PMC3972630 table 2).
- **His oo.**
  - Resonances 287 / 983 / 1569 / 2233 / 3791 Hz. Men's /u/ F3 is about 2240-2250 Hz (Cook 1999; PMC3972630). Ours has
    an extra low third resonance at about 1570 Hz, and the 2.2 kHz one acts as its fourth.
  - The tube holds two narrowings (0.29 and 0.11 cm²) and a large front cavity behind a long protruded lip tube.
  - `d109_fit.py` (F1-F3, three passes): the fitter's own tube model reached only 1911 Hz for F3, and the engine 1651 Hz.
    oo at 2.2-4.5 kHz moved from −23 to −20 dB re the men's median. Not enough to be a candidate.

**Reading.**
- **Her ee is too narrow.** About 0.10 cm² at the palate. Its losses widen F2-F4 to about 550-600 Hz, so her ring is
  weak and low. The fix is a refit of her front vowels with a floor on the narrowest area (as SPEAKER_VOPEN did for the
  o vowels), aiming at her published F2 / F3. Not a loss tweak: that would be duct tape.
- **His oo has a third resonance that men's /u/ does not.** The fitter's own tube and the engine disagree there
  (1911 vs 1651 Hz), so the oo needs the engine in the fit loop for F3, or a look at which cavity makes the 1.6 kHz
  resonance.
- Neither is a listening candidate yet.

**Heard.** Not a listening item.

**Trace.** `d109_fit.py` (with SPEAKER_RNDLAR=1, D97_PASSES=3); the resonance probes are in the morning report.
