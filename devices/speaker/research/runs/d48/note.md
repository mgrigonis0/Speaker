# d48 — "its fleece" artifact, "hong hong ong the ring" (2026-11-28 03:24-, Opus 5.5)

**User (01:54, 03:24):** "B is better, but only by a tiny bit. 'it(here's, not a click, but like a fast high pitched
artifact)s fleece was white as snow. still hearing hong hong ong the ring in home men A B" -> "go, be proper about it,
dont be stingy on needed research".

**Question.** (1) What is the fast high-pitched artifact in "its fleece", and which model makes it? (2) Why do "home
home on the range" read as "hong hong ong the ring", measured against the singers?

**Prediction.** (1) A jet tone at the t -> s release (the gap narrowing through every size). (2) The nose model: the
closed mouth's side branch puts the m / n zero in the wrong place, so m and n sound velar.
(1) Wrong place: the artifact is the f, a lip tube ringing near 10 kHz. (2) Partly: the nasal place is heard right
by a phone recognizer; the measured faults are the "o" glide's end, the murmur's spectral balance (sinuses rigid),
the release.

## 1. "its fleece": the f's lip tube (`SPEAKER_LDGEOM`, refit `V2_JLAB`)
- Located (`d48_its.py`, engine traces): not the t, not the s. At the s -> f hand-over a narrow peak sweeps 12.9 ->
  8.8 kHz over ~30 ms; the f itself is bright: 6-11 / 11-16 kHz re its 2-6 kHz +17.5 / +11.7 dB (NUS men +0.1 / -4.0,
  GTSinger +5.7 / +2.3), centroid 10.4 kHz (singers 6.7; Jongman et al. 2000 f mean 5.1 kHz, "flat, no dominating
  peak"). It is identical in D43C ... D47B: an old fault (the user's "harsh short hiss" of d43 / d44).
- Cause: the plan made f by narrowing the whole 1.47 cm lip tube in front of the incisors to 0.1 cm^2 — a 1.2 cm
  narrow channel ringing near 10 kHz. The source is not it: VTL's f source (Birkholz 2014: 6 kHz low-passed noise,
  0.15 cm past the constriction) is ours (SRC_LAB), and VTL's f renders flat (6-11 / 11-16 kHz -1.9 / -12.6 dB,
  centroid 5.1 kHz). VTL's labiodental geometry (JD3 "ll-dental-fricative"): lip protrusion -0.36 / -0.17, jaw back,
  the lip opening 0.16-0.31 cm in front of the incisors, the 0.15 cm^2 constriction ~0.5 cm long at the opening.
- Model: the f / v target also retracts the lips (g_cons, x[8]) so that the lip tube in front of the incisors is
  SPEAKER_LDGEOM cm long (0.5: VTL's constriction length); the gesture's envelope carries it. The shorter channel
  resists less: the lip-edge jet's gain refitted on sung a-f-a (d42_fricfit) to the singers' level: V2_JLAB 3.2 -> 1.5.
- a-C-a (d42_fricfit): f level re singers +8.1 -> +0.7 dB, bands (1-2 ... 11-16 kHz) -4.7..+14.3 -> -3.0..+3.4,
  centroid 10.4 -> 5.6 kHz; fricative-band rms 5.69 -> 4.05. "its fleece": 11-16 kHz re 2-6 kHz +8.5 -> -1.2 dB,
  the 9-20 kHz ring gone. 22 lines (D48F): f -23.2 dB re vowel (singers -24..-25; was -16.6), 6-11 / 11-16 kHz -3.2 /
  -8.7; Whisper 0.645 (D47A 0.655), smooth -2.685 (-2.680), clicks 5 (5): level.
- v: its 2-6 kHz noise now at the singers' (-35.8 dB re vowel; singers -32..-35; was -46) but it was and stays too
  loud overall (-3.9 -> -2.5 dB; singers -7..-14): open.

## 2. "home home on the range": what is measured
(TO BE COMPLETED)
