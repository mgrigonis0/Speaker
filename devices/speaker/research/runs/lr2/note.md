# lr2: "the mids are muddy on ours" (2026-12-09)

**Question.** User 13:14 on the copy-synthesis files: "the mids are muddy on ours [...] the real singers have way more
spectrum clarity." What in the spectrum is muddy, and what in the model makes it so?

**Prediction.** The resonance peaks are smeared (too wide), filling the valleys between them at 0.5-2 kHz.

**Tunnel check.** 1. Man and woman. 2. Long-term spectrum of the sung vowels (1/6 octave) and the vowels' resonance
contrast: per 5 ms frame the WORLD envelope's peak-to-valley spread over 0.3-3 kHz (sd after a straight line in
log-frequency is taken out). 3. VocalSet Row (11 men, 9 women). 4. Ours on the Row bench (today3). 5. "muddy",
"spectrum clarity".

**Mechanism.** `ltas.py`, `fig_ltas.png`; `calib.sh` (4 singers).

**Evidence.**
- Contrast: men real 4.5 [3.9 4.7] dB, ours 3.5; women real 2.5 [1.7 2.7], ours 2.9 (in range). His valleys between
  the resonances are filled (fig_ltas a: real dips near 0.7, 0.9 and 1.2 kHz, ours flat).
- The resonance width setting (V2_BL, 2.5 since d110, widths per Hanna 2016) is the lever: his contrast 3.5 (2.5) →
  4.0 (1.5) → 4.15 (1.0); hers unchanged (2.95). Closing his glottis more (V2_GEO_XRS_M 0.5) does not raise it (3.4).

**Reading.** His muddy mids are resonances that are too wide. The width setting was part of the five changes the user
chose together in d110 ("B is better"); on its own it now costs him clarity.

**Heard.** User 2026-12-09 13:56 on `blind2/man_clarity_A-D.wav` (A today 2.5, B 1.8, D 1.3, C 1.0; the Row start
line, the man only): "I'd say C". His width is now its own setting, `V2_BL_M` = 1.0 by default; hers stays 2.5.
