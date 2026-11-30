# d60 — "home home on the range" (2026-11-30 20:20-, Opus 5.5)

**Evidence.** User 20:05: everything more or less intelligible except "home home on the range". Whisper: D57A "FOMO
MUNGER INTRO THE BEAR ON THE ANTALOPEL", D59C "Fononongva intweva birongva antelope".

**Question.** Which part of the body loses the words in this line?

**Prediction.** (after the fine trace) the second h is made through the m's opening lips: a lip-slit jet, an f.

## Tools
- `d60_trace.py LINE T0 T1 [ms]`: the solver's own per-sample trace (v2.TRACE; + col 10 = glottal area): narrowest
  area and cell, lips, velum, glottal area, glottal flow, Ps, 2-8 kHz and 0.1-1 kHz.
- `d60_rf3.py`: the r's F3 dip (LPC). `d60_hh.py`: the h after a nasal vs elsewhere.

## Trace of m5 (D59C, default)
- 2nd "home" (m -> h at 0.63 s): the lips open from contact 0.002 -> 1.1 cm^2 over 60 ms, across the whole h, with
  glottal flow 280-390 cm^3/s: the jet sits at the lips (cell 46) while they are 0.02-0.23 cm^2. The velum is still
  open (0.9 -> 0.1) through the h. 2-8 kHz 10 dB above the first h.
- r of "range" and of "where": labelled 0 and 10 ms (score.py HOLD r = 0.0: the r is a passing gesture). Its shape is
  reached (pharynx 0.4, palate 0.6, lips 0.4 cm^2) for ~30 ms.
- j of "range" (n d zh -> w): the zh is devoiced for ~40 ms (glottal area 0.05 -> 0.14, 0.1-1 kHz -22 dB).
- 1st "home": the breath before the line already flows (glottis 0.66 cm^2, 400 cm^3/s, 2-8 kHz 61-70 dB); the h itself
  is weak.

## Measured against the sung men
| | singers | ours |
|---|---|---|
| h after a nasal, 2-8 kHz re vowel / centroid | GT -10.4 dB / 2212 Hz (n 39) | m5 -8.3 / 1739 |
| h elsewhere | GT -6.8 / 2109, NUS -8.6 / 1942 | -13.3 / 1562 (n 10; m5's 1st h -15.8) |
| r: F3 min re the vowel / held within 150 Hz | GT -451 Hz / 50 ms, NUS -562 / 50 | -393 / 45 (n 19) |
The meters do not show the complaint: the 2nd h matches the singers' h after a nasal (prediction not confirmed), the
r's F3 dip is near theirs (meter rough: LPC F3 floors near 1.3 kHz). Ours: h's in general 5-7 dB weak and darker.

**Mechanism.** Not found yet. Candidates: weak, dark h's (all lines); the devoiced j; the r's shortness.

**Tunnel check.**
1. Traced the whole chain on the named line (plan, tract, folds, velum, sound), not one part's settings.
2. Places looked at: lips, tongue, velum, glottis, sound bands. Not looked at: the vowels of this line (aa of "on",
   ey of "range", eh of "where": formants vs the singers), pitch (the line's melody is the default melody).
3. A complete version: each word's sounds checked against the singers' same words; here no meter shows the fault yet.
4. h and r findings concern every line.
5. Ask the user which words fail, normal and slow (whole lines).

**Reading.** Prediction wrong: the lip-slit h is the singers' kind of h. No cause found in an hour; the meters do not
reproduce the complaint, so none of them may steer a change.

**Heard.** Pending: the user asked which words fail (homeontherange_now / _now_slow).

**Trace.** Above; the 10 ms plan frames hid nothing here, the per-sample trace agreed with them.
