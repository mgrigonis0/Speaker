# d91: her voiced stops lose their voicing (the clarity fault)

**Question.** d89: b d g heard as p / br ("but a dream" -> "perp a brim"). Do her voiced closures keep voicing?

**Prediction.** Less than the man's: her folds stop in the closure.

**Mechanism.** `d91_voicing.py`: the share of each b d g closure with voicing (Praat pitch), four lines, her body vs the
man's (an octave down). V2_EXP_F (new, v2; unset = the man's 3 ml): her give-way volume in voiced holds, along the
voice axis.

**Tunnel check.** 1. Her voiced stops. 2. Expansion, breath, folds. 3. A voiced hold as people make it. 4. Every b d g.
5. The bench's errors.

**Evidence.** Voiced share: her 0.30, the man 0.74; her EXP_F 6: 0.50, 10: 0.69. Clarity (d89): EXP_F 10 0.269
(today 0.308): b d now heard as "br" ("boat" -> "broke", "down" -> "brown"): voicing back, but the hold sounds wrong.
EXP_F 6: 0.252, EXP_F 10 + V2_EXPSEAL 3: 0.287: none better than today (Whisper noise ~+-0.05).
- **But the real women devoice too** (`d91_women.py`): the longest unvoiced gap around boat / down / but / dream is
  75 / 45 / 100 / 65 ms (medians, 9 women); ours are of the same order. Voicing is not what separates her from them.
- **The release is** (`d91_burst.py`; first 15 ms after the release, centroid 1-10 kHz, level re the vowel): women d in
  down / dream 5431 / 4062 Hz, -21 / -16 dB; b in boat / but 1996 / 2213 Hz, -21 dB. Hers: d 1970 / 1987 Hz, -32 / -27 dB;
  b 1913 Hz, -27 dB. **Her d has a b's spectrum** (and is 6-11 dB weak): "dream" -> "bream / brim", "down" -> "brown /
  pound". The man (same notes, an octave down): d 1391 / 1424 Hz at -12 / -11 dB, b 1844 Hz: his d is also b-like in
  spectrum (a shared engine fault, the November debt "the b d g burst 5-15 dB short"); hers is also weak.

**Reading.** The first named cause (voicing) was wrong: the women devoice as much; V2_EXP_F stays off. The real fault is
the d release's spectrum (alveolar burst without its 4-5 kHz front-cavity peak), shared with the man, weaker in her.

**Heard.** Not yet.

**Trace.** `d91_voicing.py 0 / -12`; d89 bench tags exp10, exp6, exp10s3.
