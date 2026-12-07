# d112: the man's missing 2.5 kHz ring, traced (2026-12-07)

**Question.** The user 18:18: "compared to female, male sounds muffled". After the d110 defaults, where do the man's
partials sit against the 11 real men singing the same song, and what in our tube makes the gap?

**Prediction.** He lacks the 2.5 kHz ring. Reason: his F3-F5 do not cluster, or his tube is too long.

**Tunnel check.** 1. The man (and the woman for contrast). 2. Partial levels by band; resonances F1-F5. 3. The Row bench
(VocalSet straight takes). 4. All held vowels, and "row" alone. 5. "male sounds muffled".

**Mechanism.**
- The Row bench rendered with today's defaults (`d108 cand.sh now110`), read through d110_timbre.
- Resonances from the tube's impulse response.
- Screens:
  - `d110_ow.py` (held "row" against the real men's OW);
  - `d110_screen.py` (held see / saw / so).
- New test settings, both off by default: `V2_HYPO_W` and `V2_HYPO_LEN` (the hypopharynx widening and its length).

**Evidence.**
- **Man, ours minus real, all vowels, the same song:**

  | Band | 635 Hz | 1.3 kHz | 2.5 kHz | 3.2 kHz | 4-5 kHz |
  |---|---|---|---|---|---|
  | dB | −6 | +4 | −13 | −3 | +6 |

  - In "row" (OW): −20 at 2.5 kHz and −15 at 3.2 kHz. In "ee" and "ah" the 2.5 kHz band is within about 6 dB.
  - So he lacks the 2.5 kHz presence and has a little too much at 4-5 kHz: energy in the wrong place, not too little
    overall.
- **Woman:** +10 dB at 2-2.5 kHz and −9 at 3.2 kHz. Her ring sits too low.
- **His resonances (today):**

  | Vowel | F3 | F4 | F5 |
  |---|---|---|---|
  | ee | 2423 | 2985 | 3880 |
  | eh | 2302 | 3168 | 4047 |
  | ah | 2384 | 3140 | 3940 |
  | oh | 2175 | 3253 | 3782 |

  F3 to F5 are spread over about 1.5 kHz. A singer's ring needs them gathered near 2.5-3 kHz. His tube is 18.6 cm
  (ee / ah), 19.1 (row), 21.1 (sue).
- **Nothing tried moves "row" at 2.5 kHz by more than 6 dB:**
  - hypopharynx x2 over 2 cm: +3;
  - plus a longer epilarynx: worse;
  - larynx drop 0.8 → 0.4 or 0: 0 to +6;
  - rounding without the larynx drop: 0;
  - his o refitted toward F3 2450 Hz with an open throat: the tube reaches only 2347-2374 Hz;
  - earlier (d110): epilarynx area, side branches, wall mass, losses.

**Reading.** His muffled sound is a missing ring at 2.5 kHz, worst in o. Its cause: his upper resonances (F3-F5) do not
gather. In the tube as built, no single posture setting gathers them while keeping the vowel. The textbook singer's ring
(Sundberg) needs two things at once: a narrow epilarynx exit (under 1/6 of the pharynx just above it) and a wide lower
pharynx. Our o vowels have the pharynx pinched to 0.3 cm², so that ratio never forms.

**Heard.** Not a listening item yet.

**Trace.** Bench `now110`; `d110_ow.py male ...`; `d110_screen.py male ...`; the resonance probe `/tmp/fm.py` (as in d109).
