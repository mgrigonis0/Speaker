# d113: her ring, traced (2026-12-07)

**Question.** User go 20:21 (her ring next). On the Row bench, against the 9 real women, she is +10 dB at 2-2.5 kHz and
−9 at 3.2 kHz. Which of her resonances sit wrong, and why?

**Prediction.** Her F3 is too low (about 2.7-2.9 kHz, where the real women's ring is about 3.0-3.2 kHz), and her F4 is
damped away.

**Tunnel check.** 1. The woman. 2. Resonances F1-F5 and partial levels by band. 3. The 9 real VocalSet women (the Row
bench) and published women's formants. 4. Her held ee / eh / ah / oh / oo and "row". 5. "her ring".

**Mechanism.**
- Tube impulse responses (resonances and widths) under single changes.
- Refits in her anatomy (d37_ffit):
  - `d110_fee.py` with a 0.5 cm² floor on everything above the epilarynx;
  - `d113_f3.py`: the same F1 / F2 with F3 raised 10 %.
- Screens `d110_ow.py female` and `d110_screen.py female`.

**Evidence.**
- **Her resonances (today):**

  | Vowel | F2 | F3 | F4 |
  |---|---|---|---|
  | ee | 2336 | 3074 (merged with F4, width 2366 Hz) | |
  | eh | 1733 | 2828 | 3967 (width 949) |
  | ah | 1246 | 2872 | 3770 (width 823) |
  | oh | 1146 | 2680 | 3836 (width 332) |
  | oo | 1103 | 2057 | 3691 |

  Her tract is 15.0 cm (ee, ah) and 15.7 cm (row).
- **Her F4 is damped to 300-2400 Hz wide in every setting tried:**
  - air friction back at 1.25;
  - a wider epilarynx (0.5);
  - no piriform side branches;
  - no sinus walls, nasal coupling, leak or lateral channel.
  - It is not a loss term. Most likely F4 lies next to an antiresonance or is simply weak in her tube's shape.
- **Her throat in "row" and "saw"** is pinched to 0.12-0.25 cm² just above the epilarynx. Refitting with a 0.5 cm² floor
  (same F1 / F2) lowers F3 by 150-450 Hz: the ring goes the wrong way. Not offered.
- **F3 raised 10 % at the same F1 / F2** (her fitter): tube F3 +6-9 %. In the engine, "row" F3 2680 → 2754 Hz only.
  - The screens got worse: "row" mean abs 4.6 → 5.8 dB (2-2.5 kHz still +8-10, 3.2 kHz −9 → −6).
  - Held vowels: mean abs 3.6 → 5.4. Not offered.
- A shorter pharynx (`V2_FEM_Y` 0.78 / 0.74) raises F3 (ah 2872 → 2943 / 2998), but also raises F2, which brightens
  1.2-1.8 kHz where her o was already strong.

**Reading.**
- Her ring problem is not one resonance in the wrong place. In o / a / e her F3 makes a strong peak at 2.6-2.9 kHz,
  where the real women's envelope is empty (−35 to −40 dB), and nothing gathers at 3.0-3.2 kHz.
- Her vowels were fitted to F1 / F2 only (d84-d97), so everything above F2 is whatever the posture happens to give.
- The next step is a fit to the whole envelope: posture parameters chosen so that her tube's predicted partial
  envelope (F1 to about 4 kHz) matches the real women's envelope for each vowel, not just two numbers.

**Heard.** Not a listening item (nothing offered).

**Trace.** `d110_fee.py`, `d113_f3.py`, the resonance probe `/tmp/fm.py`, `d110_ow.py female`, `d110_screen.py female`;
`fem_vowels_d113.json` (the F3 refit, not in use).
