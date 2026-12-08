# sp3: the man's folds that never meet (2026-12-08)

**Question.** User 12:54 "do what you planned, then we go to consonants. also keep the method of showing me varying
degrees". d114 stage B found the man's glottis never closes (least area 0.015 cm² in a held vowel) and that the leak
drains his 1-2.8 kHz. What keeps it open, and what does closing it in steps do to his ring?

**Prediction.** Smaller rest gaps let the folds meet for part of the cycle; the 2.2-3.5 kHz band rises toward the real
men's (d114: about 9 dB short in every vowel).

**Tunnel check.** 1. The man only (hers unchanged, checked). 2. Held "saw" at G3 (196 Hz), 0.6-1.25 s: least glottal
area, the share of samples with the glottis shut (< 0.002 cm²), the band levels 1-2.8 kHz and 2.2-3.5 kHz re
0.2-1 kHz. 3. d114: the real men's ring gap about 9 dB. 4. Today's defaults (breath x3 included). 5. "muffled".

**Mechanism.**
- The fold model's rest gaps (Birkholz 2019, published male: 0.3 / 0.6 mm lower / upper edge; the man sits halfway on
  the length scale) keep the edges apart all cycle: least area 0.015 cm², closed 0 %.
- The chink is not the cause: `V2_GEO_CHINK=0` leaves 0.006 cm² and the bands unchanged (−14.9 / −19.0 dB).
- `v2.xr_m` (V2_GEO_XRS_M, 1 by default): scales the man's rest gaps only, along the voice axis.

**Evidence.**

| Rest gaps | Least area (cm²) | Closed share | 1-2.8 kHz | 2.2-3.5 kHz |
|---|---|---|---|---|
| today (x1) | 0.0153 | 0 | −14.7 | −20.1 |
| x0.67 | 0.0089 | 0 | −14.6 | −17.2 (+2.9) |
| x0.33 | 0.0037 | 0 | −12.8 | −12.7 (+7.4) |
| x0 | 0 | 0.67 | −11.9 | −11.5 (+8.6) |
| her (today and with the man's x0) | 0.0251 | 0 | −5.3 | −24.2 |

- Against the real men's ring gap (about 9 dB): x0.67 ≈ 1/3, x0.33 ≈ 4/5, x0 ≈ all of it. Real male singers in chest
  voice close about half of each cycle (EGG closed quotient, from memory, not checked here); x0 closes 67 %, probably a
  little pressed.

**Reading.** The man's missing ring was the source, not the tube: his folds never met. Closing them brings back 3-9 dB
at 2.2-3.5 kHz, the band no posture or anatomy number reached (d114). Her folds also never close (0.025 cm²), but her
excess there points the other way; not touched.

**Heard.** User 13:06 on x0.67 / x0.33 / x0: "33 gets buzzy. 67 Is a bit too much, but somewhere there". Finer
ladder x0.91 / 0.83 / 0.75 (least area 0.0134 / 0.0117 / 0.0101 cm², ring band +0.5 / +1.2 / +1.9 dB): 13:14 "go with
83". V2_GEO_XRS_M=0.83 is now the default. So the ear takes only a small part of the measured gap: the ring gap stays
(about 8 dB), and a fuller ring needs closure without the buzz (open: what makes x0.33 buzzy; the abrupt closing slope
or the breath noise through a near-closed glottis).

**Trace.** `/tmp/glot.py` held-vowel probe (copied here as `glot_probe.py`); `v2.xr_m`.
