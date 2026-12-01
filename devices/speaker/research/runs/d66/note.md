# d66 — the l as a lateral; the r-coloured vowel of "words" (2026-12-01 06:54-, Opus 5.5)

**Evidence.** User 06:27: "words sounds like woods ... R is not pronounced enough"; 06:42: "l in alone still too soft,
so model might not be tuned correctly?"; 06:53: "can you actually model that without duct taping?" -> go.

**Question.** (1) Is our l missing the lateral's acoustics? (2) Why is the r of "words" weak?

**Prediction.** (1) The real l has a spectral zero at 2-3 kHz from the dead-end cavity over the tongue (Zhang &
Espy-Wilson 2004); ours, one central slit, has none. (2) The er posture is under-r-coloured.

## 1. The real l (`d66_lref.py`; middle third, 1/3-oct bands re 0.1-1 kHz; F by LPC)
| | n | F1/F2/F3 | 1.0 1.26 1.59 2.0 2.52 3.17 4.0 kHz |
|---|---|---|---|
| GT sung onset | 286 | 411/1335/2664 | -22 -19 -28 **-34** -27 -30 -45 |
| NUS sung onset | 62 | 395/1315/2708 | -22 -21 -34 **-35** -31 -36 -40 |
| GT speech onset | 270 | 346/1333/2409 | -30 -28 -37 -36 -42 -39 -48 |
| ours (289 phrases) onset | 60 | 446/1376/2361 | -20 -19 -27 **-23** -31 -31 -31 |
The reals dip at 2-2.5 kHz and recover at 2.5-3.2; ours peaks there instead. Codas: the same dip, F2 1064-1167.

## 2. The lateral in the engine (V2_LATERAL, off by default)
v2.build hangs a dead-end pocket (dynamic cells after the tract) off the cell where the lateral channels split; in an l's
span (voice.py: LAT_SPANS) the tract from the split to the contact's front carries the channels' combined area LAT_A and
the space over the tongue moves to the pocket, closed at the seal. The kernel updates the pocket cells with the tract's;
the release model reads the tract cells only. Finite; the gate's sound print unchanged (off).
Fit within the literature's ranges (`d66_lfit.py`, "a la lee", against the GT sung onset bands 1-5 kHz):
none 6.4 dB; A 0.3-2.0 x LP 2-5.2: best A 0.5 cm^2 (0.25 a side; Narayanan 0.1-0.5), LP 4.0 cm (Narayanan's channels
4-5.7 cm from the lips) 4.5 dB, F 389 / 1336 / 2584 (reals 411 / 1335 / 2664). Bands: -24 -22 -30 -38 -33 -33 -34.
Still: our l is 8-11 dB too strong at 4-5 kHz with or without it (the whole voice's balance, d58 / d62).

## 3. The er of "words" (`d66_er.py`; SPEAKER_ERFIT=d66, off by default)
d37 fitted er to an LPC F3 of 2013 Hz: in a rhotic F2 and F3 lie close and LPC merges them (the same LPC gives every
singer's er F3 2051-2354, a dip of 300-400 Hz below their vowels). Published men's er / ah: F3 1710 / 2550 (Hillenbrand
et al. 1995; Peterson & Barney 1952: 1690), a ratio of 0.67; ours was 0.88. Refitted (g_vowels prior + limits, least
change from d37): 431 / 1384 / 1620 (target 436 / 1423 / 1538). In "words" F3 2000 -> 1650-1714 Hz.

**Mechanism.** (1) Missing: the lateral's side cavity (a 1-D slit cannot make the l's zero). (2) A fit to a mis-measured
target (merged formants), not a missing mechanism.

**Tunnel check.**
1. A missing piece of the body (the side cavity) from anatomy and MRI, its two numbers fitted inside the measured
   ranges and scored on the reals' spectra; the er fit's target corrected from published data.
2. Places left: the l's two gestures and their timing by syllable position (Sproat & Fujimura 1993: next); the
   pocket's split point is one cell per render (the median l) — an l far from it is served approximately; the 4-5 kHz
   excess (whole voice).
3. Complete: the l = tip + dorsum gestures timed by position, its acoustics from the lateral geometry each frame.
4. Every l; every er.
5. User hears s1_lat and s1_er66 (stanza 1).

**Reading.** (1) Prediction right: the reals' l has a 2-2.5 kHz dip, ours had none; the lateral makes it and keeps F1-F3
on the reals'. (2) The er was fitted to an LPC artefact; refitted to published ratios.

**Heard.** User 07:18: s1_er66 "thats it. thats how r in words is supposed to sound"; s1_lat: "the l comes out a bit
softer than in the previous generation".

**Trace.** Static ("a la lee") renders for the fit; the per-sample engine runs the pocket (finite).
