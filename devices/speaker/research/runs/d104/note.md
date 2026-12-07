# d104: the standard analysis, first use: same phrase, aligned sound by sound, compared over time (2026-12-07)

**Question.** The user 2026-12-07: "you need to see how the spectrum changes over time" on the same material. How do ours and a real singer differ moment by moment on the same phrase?

**Prediction.** The averaged d103 gaps (late vowels, weak consonants, weak top) show up at named moments.

**Tunnel check.** 1. Both voices. 2. The spectrum over time, every sound. 3. Real singers singing words. 4. One phrase each, 1M and 4F. 5. "make this the standard procedure".

User: "averages dont really tell you anything ... you need to see how the spectrum changes over time"; "make this the
standard procedure when analysing. this must be used throughout all the training, modeling."

**Mechanism.** Real: LM-SSD close-mic takes, one phrase each (1M: SSD002 27.9-36.8 s; 4F: SSD056 49.55-56.6 s).
- Both real and ours are aligned letter by letter to the same text (`ctc_align.py`, wav2vec2-large-960h-lv60-self,
  Apache-2.0).
- Ours sings the same words with the real syllable lengths and the real pitch line. It is re-rendered until the syllable
  lengths match (median error 3-20 ms).
- Ours is then mapped onto real time piecewise between matching letters.
- Spectra are 1/12 octave every 5 ms, each relative to its phrase level. The figure shows real, ours and ours − real.
- Per sound, `*_diffs.txt` lists the bands at least 1/3 octave wide that differ by 6 dB or more.
- Files: `d104_words.py` (Whisper word times, used only to find the phrases), `d104_render.py`, `d104_compare.py`,
  `d104_fig.py`, `m1M_fig.png`, `w4F_fig.png`, `*_pair.wav` (real | ours).

**Evidence.** What it shows: (today's defaults):**
1. **Man, held vowels (ee, ih).** Ours is 10-20 dB stronger at 0.6-4 kHz than the real man, and 5-10 dB weaker at
   100-300 Hz. The real man's ee has a deep valley between 0.6 and 2 kHz, then a narrow ring at about 2.3-2.8 kHz.
   Ours fills that valley.
   - This is the opposite of the pooled d103 finding ("his top is weak"): pooling across different material misled.
2. **Woman, held vowels.** Ours is 5-10 dB weaker at 150-300 Hz (the lowest partials). Ours is stronger at 2-2.5 kHz
   in ay and ih, and weaker at 3-5 kHz in places.
3. **Woman, the j in "just".** Ours is a 250 ms loud hiss (+20 dB, 1-10 kHz) where the real singer is nearly silent:
   a short, quiet j.
4. **Phrase timing limits of this method.** The real man takes a breath before "with you" (about 0.3 s of silence).
   Ours has no rest there yet. Note ends differ too: the real voices fade from the top partials down.

**Caveat.** Levels are relative to each phrase's level, so the shape of a difference (for example, mids high against
lows low) is firmer than its absolute size.

**Reading.** See the points / findings above.

**Heard.** The user 2026-12-07 00:55: "the consonants just became a jumbled mess" with the copied timing and pitch line; ordinary even notes sent for comparison (`*_ours_normal_notes.wav`).

**Trace.** `d104_words.py`, `d104_render.py`, `d104_compare.py NAME`, `d104_fig.py NAME`; `ctc_align.py`.
