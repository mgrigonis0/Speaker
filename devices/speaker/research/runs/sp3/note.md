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

## sp5: what makes closing buzzy (user go 2026-12-09 04:27)

**Mechanism / Evidence** (`buzz_probe.py`, held "saw" G3; `h1h2.py`, Row):

| Rest gaps | Least area | Ring band | H1-H2 | Noise (ap, dB) | Closing speed |
|---|---|---|---|---|---|
| x1 | 0.0153 | −20.1 | −1.9 | −21.9 | 4.9 |
| x0.83 (default) | 0.0117 | −18.9 | −3.7 | −24.3 | 5.3 |
| x0.5 | 0.0063 | −14.8 | −7.2 | −26.0 | 6.7 |
| x0.33 ("buzzy") | 0.0037 | −12.7 | −8.4 | −26.0 | 7.9 |

- Closing more makes the voice *cleaner* (less noise) and thins the fundamental: H1 falls 6.5 dB under H2. The breath
  gain changes nothing here (x0.33 with breath x1: identical); neither the vibration amplitude (V2_GEO_AK 0.5 → 1.0)
  nor the pulse skew (0.4 → 0) brings H1 back (−8.3 every time).
- In the song, H1-H2 (uncorrected, vowels' middle half): real men −0.5 [−0.9 2.1], real women 2.4 [2.0 6.8]; ours man
  today −2.6 (already under the real range), woman 2.5.

**Reading.** The "buzz" is a pressed, thin source: brighter overtones everywhere (not a 2.2-3.5 kHz cluster) and a
weak fundamental, with no breath. A real singer's ring is a resonance cluster in the tube on top of a source that
keeps its fundamental; ours can only brighten the source, because no posture or anatomy number made the cluster
(d114). So more closure alone will always buzz; the ring has to come from the tube (posture and epilarynx fitted
together, which d114 did not try) — and the man's H1 is already a little weak.
