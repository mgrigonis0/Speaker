# M6 — the velum as a vibrating membrane (closure voice bar), 2026-11-03 night

_User: "yes, if it is not against our conventions" (the conventions check and the reasons the paper's electrical table could not be
used are in `m5-release-voicebar-2026-11-03.md` §7-8). Code: `phys_glottis.simulate_bcm_chunk` (optional element `mem`),
`singer.VEL_MEM` (default OFF; `SPEAKER_VEL=1` turns it on), check `prototype/m6_velum_check.py`, figure
`research/fig/m6_velum_stops.png`. **Nobody has listened to this.** Files: `renders/judge_harness_velOFF.mp3` / `..._velON.mp3`._

## What was built
One element joining the velum section (oral side) to the first nasal section: a mass-spring-damper whose own volume flow moves air
from one side to the other (Dang et al. 2016: "velar vibration is a core mechanism for transvelar coupling"; the nostril-radiated
voice bar goes through the vibrating velum, not through an air leak). In volume-velocity form L = M / A^2, R = Rm / A^2,
C = A^2 / K, state (flow, displaced volume) per element. No other part of the network changed; with no element the kernel is
identical to before.

## Numbers declared at birth (all published, none fitted here)
Read in the paper itself (PDF, pp. 448-451), three men, MRI:
- velar area A = 8.77 cm^2 (Table I mean of 8.77 / 8.20 / 9.33); thickness 0.634 cm; density 1.06 g/cm^3 (Birch & Srodon 2009) ->
  total mass M = 5.894 g (two layers of 2.95 g, Sec. IV A);
- stiffness per layer Km = E' Ac / L = 2.38e4 dyn/cm (E' = 25370 dyn/cm^2, Birch & Srodon 2009, Cheng et al. 2011; Table II);
  we use K = 2 Km (two layers on springs in parallel);
- damping per layer Rm = 61.96 dyn s/cm (from E'' = 9070 dyn/cm^2 and relaxation time 0.01145 s, Kim et al. 1999; Table II);
  we use R = 2 Rm.
Resulting L = 0.0766 dyn s^2/cm^5, R = 1.611 dyn s/cm^5, C = 1.616e-3 cm^5/dyn (mechanical resonance ~14 Hz: mass-controlled
at voice-bar frequencies).
**Declared simplifications (not numbers):** the two layers move together (the authors' layer coupling Km0 / Rm0 was fitted and is
not given in mechanical form, so the 2.5 kHz peak of their fitted model is not there); one subject-averaged velum, male only (no
sex scaling yet). **Not used:** the paper's fitted electrical Table III (its La is printed 10x off m/A, its Ca0 exponent
contradicts the text, the values were fitted to three subjects).

## Results (row line, one render each, noise off; indications, not statistics)
Closure depth (lowest 10 ms frame of the token, dB re the neighbouring vowel; men sung median, IQR from M4):
| ph | OFF | ON | men median [IQR] |
|---|---|---|---|
| t ("boat", voiceless) | -54.3 | -35.5 | -30.1 [-40...-19] |
| b ("row-boat") | -40.8 | **-9.9** | -26.5 [-36.8...-18.2] |
| d ("down") | -55.1 | -27.0 | -17.7 [-29...-11] |
| s ("stream") | -56.4 | -47.9 | -26.2 |
One token each. d and t are inside the men's range; **b is now ~16 dB louder than the men's median (8 dB above the upper
quartile)**; the level trace in the figure puts the b closure at about -11 dB re the vowel. The voiceless /t/ closure itself
stays at about -52 dB in the figure (the folds are abducted there): the voice bar appears only where the score keeps voicing,
as it should. Whole-render level +0.58 dB (the nose now carries a little of every vowel).
Spectrograms (figure): a low-frequency voice bar (below ~1 kHz, harmonics to ~1.5 kHz) fills the /b/, /d/ and /dʒ/ closures; the
vowels look unchanged. No spectrogram of the real men's /b/ was put next to it yet.

**Validation of the element against what the paper measured (not fitted):** nasal / oral pressure across the membrane
(NP / OP) in our closures: -19.5...-21 dB at 60-300 Hz (paper: about 20 dB below 1 kHz), -20...-32 dB at 300-1000 Hz,
-34...-43 dB at 1-2 kHz, -39...-46 dB at 2-3 kHz (paper: slightly more than 30 dB near 2.5 kHz, where the fitted model has the
second-layer peak that ours lacks). So the voice-bar band matches the measurement; above ~1 kHz ours is 5-15 dB too small, as
declared (no second layer).

## Pitch side effect
The per-note pitch errors changed with the nose coupled (cents, OFF -> ON): note 5 10.0 -> 6.2, note 7 -20.7 -> 5.9, note 8 0.2 -> -2.6,
note 10 6.4 -> 1.2; snap max 59 -> 68.7. One render each: part of this may be the folds' sensitivity, not the velum.

## What this does NOT settle
- b is too loud while d is right: with n = 1 per phone nothing says whether this is the velum, the token edges, or how our folds
  keep sounding with the oral pressure rising (real voice bars fade as the pressure behind the closure grows). **Needs more
  tokens (more test lines) and a look at the folds' amplitude during our closures.**
- The laryngeal-wall path (dominant for word-medial stops in the authors' earlier data, 69 %) is still not modelled and has no data.
- Gate (velum ON, 34 checks): see below.

## Gate
Velum ON (`SPEAKER_VEL=1`, 525 s): **19 pass / 15 fail / 6 regressed** vs the baseline (velum OFF, noise off: 19 / 15 / 7; the old
OFF run is kept as `renders/gate_last_velOFF.json`, the ON run is `renders/gate_last.json`). Checks that moved by more than 5 %
(OFF -> ON): PH 5.7 max |cents| 23.1 -> 20.4; PH 5.7 clicks 3 -> 2; **PH 10 max |cents| 20.5 -> 15.1; PH 10 clicks 30 -> 7; PH 10 snap p99
12.2 -> 8.2** (those three were regressions, now passing the baseline comparison or close); lyric max |cents| 24.8 -> 23.3; lyric snap
p99 14.6 -> 13.4; **worse:** lyric clicks 91 -> 99; vowel bands outside the singers' IQR +-3 dB 11 -> 12. Every other row is within 5 %.
Reading: the nose adds a pressure relief during closures (fewer clicks and snaps at the stop releases) and shifts no vowel formants
measurably; nothing the gate measures got clearly worse. One render per check: indications.

## Addendum 2026-11-04: consonant "cuts + clicks" (not a fix yet)
- Grid-cell flip at the oral/lip tube boundary was real (one cell jumped 0.5 -> 4.7 cm^2 for a 0.5 % parameter change). Fix behind `SPEAKER_AREA=harm` (series-inertance mean per cell, continuous, default OFF). Result: strong HF impulses 12 -> 12, steps >10 dB/5 ms 3 -> 2: **not the main cause**.
- Chunk rate (SPEAKER_CPS=200) and slower gestures (SPEAKER_CVT 0.07 / 0.10) did not help either.
- Waveform look (0.5 ms HF envelope): at a voiceless stop the vowel's last cycles decay in ~3 ms into digital silence (HF 0.0002); the voiced "d" closure before the release is exactly 0.0000, then the release is a 1-2 ms HF burst out of nothing. So the "cut" = the closure is silent (no voice bar when voicing is off, no leak/breath), and the "click" = the release arriving out of silence. Real closures are never at -inf (voice bar, breath, nostril radiation).
- Open: which body part supplies the real closure floor (wall radiation / closure tissue: no data), and a release burst of real level (~12-16 dB low).
