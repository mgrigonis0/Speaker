# d75: the line's shape: softer line ends, louder high notes (training stage 2)

**Question.** The user's "teh" jumps up at the end of his line (d73: the last ee +1.1 dB at Jaw 0, +5.5 at Jaw 1; after
d74 still +6.2 at Jaw 1 on his notes, the last note a fifth above the rest). How do real men shape a line's loudness,
and what does our brain lack?

**Data.** VocalSet's sung excerpts (CC BY 4.0): "Row row row your boat", "Dona nobis pacem", "Caro mio ben", straight
and vibrato, men 1-8 fit, 10-11 held out (9: countertenor). Scores from the singers' sheet (DataSetVocalises.pdf).

**Prediction.** Men end lines softer (d73's tenor: -1..-1.5 dB) and rise with pitch faster than our breath rule (it
rises only above G3); ours ends lines level or louder.

**Mechanism under test** (`score.line_gain`, SPEAKER_LINE_FINAL / SPEAKER_LINE_HILOUD, 0 = off, the sound unchanged:
gate plan and sound print identical): the breath per note x 2^(dB / 8.5), dB = HILOUD x semitones re the line's
median note - FINAL on the line's last note (the phrase-final and high-loud rules of performance models, Friberg,
Bresin & Sundberg 2006; SPL ~8.5 dB per doubling of the lung pressure, Titze 1994); never under 0.7 x the breath.

**Measurement** (`d75_lines.py`): each take aligned to its score by DTW on the pitch contour; per note the RMS level of
its middle 60 %, dB re the take's median note; per singer a least-squares fit dB ~ semitones + log2 duration + last
(+ stress on Row) + one offset per song. Ours (`d75_model.py`): the same excerpts an octave down at crotchet = 60, each
lyric line its own render, Row with its words, the other two on "la" (one note per syllable, as the device sings).

**Tunnel check** (RULEBOOK tunnel-vision check):
1. Not one part's settings: the brain has no notion of a line's shape at all; this adds it, for every line.
2. Where the loud ending comes from: d73 ruled out the body; d74 removed the Jaw's part (open ee); left: pitch (the
   user's last note is the highest) and no phrase-final softening. Not looked at: the singer's breath running out.
3. A quality version shapes each line as singers do (arch, softer ends, louder peaks); this adds the two rules with the
   largest measured gaps.
4. Every line the device sings.
5. The user heard d74 (the Jaw pair) and approved it; this is the first step on the loudness itself.

**Evidence.**
- Alignment: 145-174 of 176 notes per man found and on their pitch (male10: 84).
- The men's fit (`d75_men.json`, men 1-8, median and IQR): dB per semitone **+0.80** (0.75..0.92; all ten men
  0.60..1.06), log2 duration +0.31 (0.16..0.66), last note of a line **-2.49** (-2.66..-1.47; one man +0.67); on Row,
  stressed +1.11 (0.83..1.88). Held-out men 10 / 11: +0.67 / +0.94 per semitone, last -1.33 / -1.79.
- Ours today (`d75_model_rows_today.json`): +0.66 per semitone, +1.03 per duration doubling, last -1.70; Row's
  stressed +4.3. Our short notes (< 0.3 s) sit 2.3 dB under, the men's not at all. Cause measured: "la" short notes
  -1..-1.5 dB, the same pattern on a bare "ah" none: the l's share of a short note (consonant timing), not the breath.
- Search (`d75_search.json`, 3 chains, 21 points): best LINE_FINAL 0.49 dB, LINE_HILOUD 0.24 dB / semitone -> +0.77
  per semitone, last -2.55 (loss 1.17 -> 0.04). The chain from off found 0.59, a random start found the best.
- Re-check on the held-out men (`d75_check.json`): they end lines less softly (-1.3, -1.8) than the fit men; judged
  with the fit men's spread, today and the candidate miss them equally (0.73 each); with their own (two-man) spread the
  candidate is worse (18.1 vs 1.6). The candidate does not hold.
- The user's line on his pitches (`d75_user.json`, dB re the line's median note; the last note is the highest, a fifth
  over the next): Jaw 0 today last +4.5, candidate +5.8; Jaw 1 cm today +9.5, candidate +11.0. A man at +0.8 dB per
  semitone with a -2.5 line end would sing it at about +5.5 (10 semitones over the median).

**Reading.** Our line shape is already inside the men's range: a little shallow with pitch (0.66 vs 0.80; inside the
range of all ten men, under the fit men's IQR) and a little less soft at line ends (-1.7 vs -2.5, inside the IQR).
The fitted rule moves it to the fit men's middle but does not hold on the held-out men, and it makes the user's high
last note louder still. Kept OFF; nothing to change in the default. The user's loud ending is mostly what a man does on a
note that high (+5.5 predicted, ours +4.5 at Jaw 0); the extra +5 dB at Jaw 1 is the mouth opening (radiation),
physical. Left over, to stage 4 (consonants and glides): short notes lose 1-2 dB to the consonants' share of the note.

**Heard.** Pending (offered, not recommended): `listen/userline_new.wav`, `listen/row_new.wav` (today | candidate).

**Trace.** `d75_lines.py men` -> `d75_men.json`; `d75_model.py` (today: `d75_model_rows_today.json`);
`d75_search.py fit` / `check`.
