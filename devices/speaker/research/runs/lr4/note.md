# lr4: what in the man's tube leaves his 1.6-3.5 kHz short (overnight 2026-12-09)

**Question.** lr1's copy synthesis: no posture of our man's tube reaches a real man's spectrum (floor about 8 dB, real
over ours by up to 7 dB at 2.8-3.5 kHz, ours over real at 0.5-1.6 kHz). Which part of the tube sets that?

**Prediction.** The laryngeal end (epilarynx, lower pharynx, piriform fossae) shapes 2-5 kHz; posture can't.

**Tunnel check.** 1. The man. 2. Per vowel frame the best single posture's shape error (dB rms over the harmonics
0.15-5 kHz, a straight line in log-frequency taken out) and the residual by band. 3. Four real men (VocalSet Row,
male1 / 2 / 3 / 8). 4. Our tube with today's defaults, one anatomy setting changed per codebook (800 postures).
5. "muffled", the missing ring.

**Mechanism.** `floor.py` (a codebook per setting through `lr1/codebook.py`, LR_CB_OUT). New, off by default:
`v2.PIRI_X` per voice, `V2_PIRI_X_M` (the man's piriform fossae's opening height).

**Evidence** (floor dB; residual real minus ours at 2.2-2.8 / 2.8-3.5 / 3.5-5 kHz):

| Setting | Floor | 2.2-2.8 | 2.8-3.5 | 3.5-5 |
|---|---|---|---|---|
| today | 8.54 | +3.8 | +6.9 | −3.7 |
| epilarynx area 0.18 | 10.81 | +4.1 | +10.6 | −4.6 |
| epilarynx length 3.2 | 8.97 | +4.5 | +6.9 | −3.4 |
| larynx raised (0 cm drop) / lowered (1.6) | 8.46 / 8.82 | +4.5 / +3.5 | +5.7 / +6.6 | −3.1 / −3.6 |
| lower pharynx wider (0.45) | 8.55 | +3.8 | +6.8 | −3.7 |
| piriform opening 2.5 / 3.0 / 3.5 / 4.0 cm | 9.36 / 8.50 / 7.97 / 7.74 | +4.3 / +2.9 / −0.1 / +0.9 | −1.3 / −1.0 / +2.2 / +3.2 | −1.1 / −0.5 / 0.0 / −0.7 |

- Only the piriform fossae's opening height moves the 2.2-5 kHz pattern: at 3-3.5 cm the hole at 2.8-3.5 kHz closes and
  the 3.5-5 kHz excess goes. Anatomically they open at the aryepiglottic folds, the top of the laryngeal tube (ours
  2.4 cm long; this anatomy from memory, not checked against a paper tonight), so 2.0 cm sits low; the 2.0 was carried over from an old rounding (d72).
- In the song (Row, men 1 / 10 / 11), his resonance contrast 4.15 (today) → 4.23 (3.0) → 4.28 (3.5), real 4.5; his
  long-term 2.2-3.5 kHz level −7.1 → −8.9 → −7.9 dB (real −8.2): the change is in the shape, not the level.

**Reading.** The tube's piriform fossae, opening too low, carve the man's 2.8-3.5 kHz. Opening them where the anatomy
puts them (about 3-3.5 cm) removes most of the gap the copy synthesis found. The rest (0.5-1.6 kHz too full by 2-5 dB)
is still open.

**Heard.** User 2026-12-09 21:03, blind (`blind4/man_throat_A-D.wav`, key `blind4_key.json`, Row start line,
the man only): "for man throat, I pick B". B = PIRI_X_M 2.5 cm. Made default (V2_PIRI_X_M 2.5 in body.json).
