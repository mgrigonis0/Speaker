# d28 — set I as default; "sweet" heard as "sleet" (Opus 5.5, 2026-11-19)

**Question.** Set I is approved by ear (made the default, HANDOFF 51). In it "sweet" still sounds like "sleet", while the
w alone measures like the men's (d27). What is wrong in the s -> w of "sweet"?

**Prediction.** (SESSION_2026-11-18_19 §7) the s -> w transition: the tongue blade's path from s into w (an l-like front
channel while the body goes back) and / or the w's duration after the s.

**Reading.**
- Plan trace (`scratch/sw_path.py`): in "sells sweet wine" the w after s kept a 0.1-0.2 cm^2 channel 1.8 cm behind the
  lips (lips 0.62) through its whole hold and ~30 ms into the vowel; the w of "wine" has 0.6 there. The tongue had left the
  s: the channel was C3's measured sibilant front (`SPEAKER_FRONT`), pressed onto the area function after the tongue plan
  with the s envelope's own weight, whose ~120 ms opening tail no later gesture could take over. The l shape behind
  rounded lips that d27 named for "sleet" was back, by coarticulation.
  Fix `SPEAKER_FRONT_SHARE=1` (off): the front's weight is the s gesture's share left after the later gestures take over,
  as in the tongue plan (fixed order, each later gesture pulls by its own weight); sibilants with the same front (z s)
  add. The w keeps 0.6 cm^2 at the front; the z -> s hold is unchanged. Formants barely move (w F3 +50-90 Hz).
- Men (library, `d28_sw.py men`, `d28_wexit.py men`, `d28_sround.py men`; LibriSpeech spoken, NUS sung by hand):
  s + w spoken n 51: w label 80 ms after an s of 140; voice onset 28 ms into the w (IQR 12-46); voiced w (voice onset to
  F2 half-way to the vowel) 46 ms (33-78); F2 out of the w, minimum -> 80 %: 45 ms (32-60), all w 50 ms. NUS sung men
  "sweet" / s-w: w 49-168 ms, voiced w 80-114 ms.
  Ours (set I): voiced w 40-78 ms, exit 50-94 ms: duration and exit speed are not the fault (spoken); the sung w may be
  short on short notes (the coda + onset compression `MAX_CONS` shrinks w as much as s: 48 -> 21 ms in "sells sweet").
  The boundary dip (lowest level +-30 ms re the s's middle) is human too: men -25 dB, ours -7 to -30.
- Lip rounding through the s: the men's s before w starts 540 Hz lower than before an unrounded vowel (centroid
  1.5-7.5 kHz, first 40 ms 4586 vs 5123 Hz) and falls 1060 Hz to its end (before a vowel 460; n 52 / 133). Ours fell
  100-360 Hz (the lips start with the w's own 79 ms gesture). Spectrograms (NUS SAMF, JTAN sung) show the s's noise
  gliding down over its last ~100 ms; ours stays flat at 4-8 kHz.
  `SPEAKER_LIPAHEAD=1` (off): look-ahead rounding (Henke 1966; Daniloff & Moll 1968): the w's lip opening starts moving
  at the onset of the first consonant of its cluster that does not use the lips and reaches the w's lips at the w's hold.
  With FRONT_SHARE: drop 410-640 Hz (men 1060), s middle level unchanged (-14.9 vs -14.3 dB re the vowel), last 30 ms
  ~9 dB quieter as the lips close.
- Not done, with cause: protrusion (x[8], w 0.23 cm) is part of the rounding but lengthens the tract; the s channel then
  resamples 0.071 -> 0.08 cm^2, a palatal cell (0.074, 6 cm back) becomes the engine's single narrowest cell, the jet moves
  there, out of the teeth's 4.5 cm window, and the s falls 35 dB. The engine's jet should come from the constriction
  region nearest the teeth, not one cell; an engine change for every sound, left open. Half the men's centroid drop is
  likely this missing protrusion.
- Data: `tools/fetch_word_library.sh` now URL-quotes GTSinger paths (names with spaces stopped the fetch) and lists files
  by the paginated tree. GTSinger men (EN-Tenor-1) were still downloading during the run: sung s + w numbers above are
  NUS only (3 tokens).
- Renders (renders/d28): `{sw,sells,coat,wr}_{I,FL}.wav`; I = defaults (set I), FS = I + FRONT_SHARE (sw, sells),
  FL = I + FRONT_SHARE + LIPAHEAD. "sw" = "sweet swans swim in sweet wine" (new check line). Gate passes with both off.
- Map: none, because the body's defaults are unchanged (two new switches, off); recorded here and in HANDOFF 52.
