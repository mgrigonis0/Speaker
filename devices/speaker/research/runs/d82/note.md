# d82: her breath by her own size (female step 3a)

**Question.** d81: her breath rule's reference note is 203 Hz (her folds' tension note, the man's 195 nearly), so on
her notes she pushes 8-15 cmH2O where a woman uses ~6-8 (Titze 1992). How much of d78's "too bright, too clean" was the
pressure, and does d79's fold choice still hold under the right breath?

**Prediction.** The steeper tilt comes partly from the lower pressure; d79's chink stays needed for the breath noise.

**Mechanism under test.** `SPEAKER_BREATH_FLEN=1` (new; off by default): the female end of the voice axis takes the
length rule's reference (F_REF / FOLD_L = 312 Hz), blended by VOICE_T; the man unchanged (gate all pass with it on).
Her pressure at C4 / G4 / C5 / F5: 9.2-11.7 -> 6.0-7.7 cmH2O (smoothed frames).

**Measurement.** d79's targets and loss (VocalSet women's H1-H2, H1-A3, CPP on a / e / o; fit women 1-7, held 8-9).

**Tunnel check.** 1. Her whole voice source's driving pressure, every note. 2. d81 named it (a November debt). 3. A
woman's pressure for her notes, by her size. 4. Every female note. 5. The user chose d79's folds by ear an hour ago.

**Evidence** (`d82_breath.json`; loss fit / held-out, lower is closer):
- Her folds B (d79): old breath 1.15 / 1.68 -> new breath 1.18 / **1.33**.
- Her old folds (d36): old breath 3.57 / 5.86 -> new breath 2.96 / 5.07.
- With B, the tilt (H1-A3) steepens toward the women everywhere (a low 15.0 -> 16.5, e low 8.7 -> 11.6, e high 7.7 ->
  10.0, o high 17.3 -> 21.8; women 14.9 / 16.7 / 14.2 / 18.2); the breath noise (CPP) does not change (~20.6 low); H1-H2
  moves up ~1 dB toward the women. The line renders 4 dB quieter before the take's normalisation.

**Reading.** The pressure was a real but smaller part of the brightness; her folds were the larger. With her own-size
breath the B folds hold better on the women the fit never saw (1.68 -> 1.33) and the tilt comes closer; the breath noise
is the folds' (still ~3 dB cleaner than the women at low notes). Physically the right pressure for her size: proposed
as her default, after the ear.

**Heard.** User 2026-12-05 07:38 on `listen/her_breath.wav` (today | her breath by her size): "B is better": her default
(body.json SPEAKER_BREATH_FLEN 1; the man unchanged).

**Trace.** `d82_breath.py` -> `d82_breath.json`; `d82_listen.py`.
