# d80: her high-note vowel rule (female step 2), interim: the jaw rule cannot sing the women's tuning

**Question.** d78: her close vowels over-open; the high-note rule (score.jaw_posture) is the men's (d74). What do
VocalSet's women do with their vowels as the pitch rises, and can the one-jaw rule do it on her body?

**Data.** d78_singers.json (VocalSet women 1-7 fit, 8-9 held out; CC BY 4.0): change of F1 / F2 (log) from each
woman's lowest common notes (MIDI 60-64) up to F#5 (78).

**Prediction.** Women tune F1 to the note (R1 ~ F0; Joliveau, Smith & Wolfe 2004): a smaller OPEN_K than the men's and
no "sing over F1" cut-off.

**Mechanism under test.** score.jaw_posture's numbers on V2_BODY=female (with d79's folds): OPEN_K, OPEN_JAW_MAX,
OPEN_ABOVE; round 2 adds SPEAKER_JAWC_N (new, off by default: the tongue's compensation for the note's extra jaw only;
the knob's jaw keeps JAWC_T). Nothing default.

**Tunnel check.** 1. Her vowels on every note above C4. 2. d78 named it; the tract (step 3) not looked at. 3. A woman's
vowel modification as measured. 4. Every female high note. 5. The user: "a womanly man's voice".

**Evidence.**
- The women (`d80_search.py curves`): i and u F1 nearly double from C4 to F#5 (+0.81 / +0.87 log), i's F2 falls
  (-0.27), u's rises (+0.44: the lips open); a / e / o change little below D5 (|F1| < 0.16), o opens above (+0.25).
- Round 1 (OPEN_K, OPEN_JAW_MAX, OPEN_ABOVE; `search_r1_partial.log`, stopped): today 6.9 -> 5.75 plateau.
- Round 2 (+ JAWC_N; `d80_search.json`): best **5.07** (OPEN_K 1.60, jaw max 2.5 cm (the bound), OPEN_ABOVE 1.80,
  JAWC_N 0.30). Worst notes: u at 74-78 F1 +0.14..+0.29 vs women's +0.66..+0.87 (no rise: the lips stay rounded), i at
  76-78 +0.22..+0.26 vs +0.77..+0.81, o at 70-72 over-opens (+0.33..+0.43 vs +0.01..+0.07).
- Hand-placed probes of the published law (F1 follows the note: OPEN_K 1.0-1.1, no cut-off, jaw max 2.5): i tracks
  (+0.63 vs +0.81 at 78) but u still does not (+0.25 vs +0.87); loss 5.6-6.1.
- Caveat: above ~500 Hz F0 the formant tracker sits on harmonics on both sides (the same measure both sides, but noisy).

**Reading.** The women modify their vowels in ways a jaw alone (with the tongue following and the lips closing back)
cannot make: u opens its lips and moves toward o, i opens its tongue. The rule needs a richer movement than the jaw,
or the search a different target. Interim: nothing changed; the user decides the next step.

**Heard.** Nothing yet.

**Trace.** `d80_search.py fit` (round 1 partial log, round 2 json); probes run inline (printed values above).
