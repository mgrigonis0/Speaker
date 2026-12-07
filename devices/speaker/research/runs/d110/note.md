# d110: the timbre over time on the Row bench, and its main cause (overnight plan B, stages 1-2)

**Question.** The user 08:26: "the un-organic sounding timbre (the frequency construction that the track gives)". On the
same song as 20 real singers, how does ours differ partial by partial over time, and what causes the largest difference?

**Prediction.** Our resonances are too sharp (narrow), and our partials too steady from moment to moment.

**Tunnel check.** 1. Both voices. 2. Each partial's level, its flicker, and its following of the vibrato. 3. VocalSet
"Row, row, row your boat", straight and vibrato takes, 20 singers. 4. Every held vowel of 0.35 s or more. 5. "the frequency
construction".

**Mechanism.**
- `d110_timbre.py`: per held vowel (middle 60 %), every 10 ms (2048-point window), partials 1-25 below 8 kHz. Per
  partial:
  - level re the note's strongest partial;
  - coupling (dB per 100 cents, regression on the vibrato part of the pitch);
  - flicker (frame-to-frame spread after a quadratic trend and the vibrato part).
- `d110_rank.py`: per singer medians by 1/3 octave, ours against the real singers' middle half and range (`rank_today.txt`).
- Screens: `d110_screen.py` (held see / saw / so), `d110_ow.py` (held "row" against the real singers' OW on the same song).
- Two new settings, both off by default:
  - `V2_GEO_SHIM`: per-cycle shimmer of the geometric folds, numba kernel only (the C++ core ignores it).
  - `V2_EPI_L`: epilarynx length.
- Also `SPEAKER_VOPEN_FILE`: another o-vowel refit file.

**Evidence.**
- **Flicker: a confound caught.** The vibrato takes inflate real flicker about 2x (0.4 → 1.0 dB at 800 Hz). Ours has
  little vibrato (32 cents peak to peak, like the straight takes' 26), so flicker is compared with the straight takes
  only:
  - man: ours 0.4-0.75 of real (0.06 vs 0.15 dB at 400 Hz; 0.55 vs 1.29 at 4 kHz);
  - woman: inside the range or slightly above.
  - Not the top fault. Shimmer (numba, 10 %) moved the man's ratio only from 0.36 to 0.47 on held vowels; 4x jitter even
    less.
- **Coupling** (a sharp resonance makes a partial follow the vibrato strongly):
  - man: too strong at 635 Hz (4.8 vs 1.5 dB/100 cents, outside every singer) and at 1.6-2.5 kHz (7.4 vs 1.6);
  - woman: too strong at 2-2.5 kHz (5.8 vs 2.4) and 5-6.4 kHz.
- **Level by band on the same song, by vowel.** OW ("row" x3, "boat") carries most of it:
  - man's OW: −21 dB at 2.5 kHz, −16 dB at 3.2 kHz;
  - woman's OW: +15 at 1.6 kHz, +12 at 2.5 kHz, −8 at 3.2 kHz.
  - The held-"row" screen reproduces this (man −24 / −19, woman +14 / +12).
- **Cause (man).** His "row" has the pharynx at 0.30-0.40 cm², the floor that SPEAKER_VOPEN allowed (d37). The
  epilarynx (0.30) runs straight into an equally narrow pharynx, so no ring can form:
  - a longer epilarynx (2.4 → 3.0 / 3.6 cm) changes nothing;
  - rounding without the lowered larynx (`SPEAKER_RNDLAR` 0), without the d31 o-glide (`SPEAKER_OWN` 0) or without
    VOPEN changes 0-5 dB.
  - Real singers widen the pharynx; the o's narrow pharynx is the fitter's choice, not anatomy.

**Reading.** The unorganic "frequency construction" is mostly in the o vowels: our man's o has no ring because its
pharynx is pinched to the fitter's floor, and the woman's o carries its second resonance too high (1.3 kHz) and too
strong. Flicker and vibrato coupling are secondary.

**Heard.** The user 2026-12-07 17:56 on listen_A_today(_start) vs listen_all_(start|end)_B (all five candidates): "B is better". Split next (go 17:59): listen_three_(start|end) = losses + her sung o + her open ee only, against all of B. User 18:18: "B still a bit better, the pronunciation I like more"; "compared to female, male sounds muffled, you've made the female a bit more organic now compared to male." All five made defaults (shimmer and regrowth ported to the C++ core; cpp_check worst -303 dB with them on).

**Trace.** `d110_timbre.py`; `d110_rank.py`; `d110_screen.py BODY TAG K=V`; `d110_ow.py BODY TAG K=V`.

## Stage 3: timbre candidates (each benched on the full Row bench; nothing is a default)

Measures outside the real middle half are out of 224. Today: 135 (53 outside every singer).

| Candidate | What it does | Measured | Bench outside |
|---|---|---|---|
| **Losses** `V2_BL=2.5` (was 1.25) | Air-friction loss raised so the resonances are as wide as measured in people. | Closed-glottis widths of F1-F3: men median 37 → 63 Hz, women 48 → about 88 Hz. Hanna et al. 2016 measured about 50-90 Hz (men) and 70-90 Hz (women). Formant frequencies unchanged. Man's coupling at 635 Hz 4.75 → 3.02. | 139 (63) |
| **Shimmer** `V2_GEO_SHIM_M=0.03`, `_F=0.015` (numba) | Each fold cycle's swing varies a little. | Praat shimmer on the song: man 1.30 → 2.46 % (real 2.23, range 1.34-3.66); woman 1.10 → 1.41 % (real 1.53, range 1.25-2.55). Today both are below every real singer. | 139 (61) |
| **Her sung o** `SPEAKER_FEMV84=fem_vowels_d110o.json` | Her "row" o fitted to sung o (560 / 966, 460 / 930), not the man's posture scaled. | Woman 800 Hz −17.5 → −11.7 (real −11.7); 1.6 kHz −18.3 → −27.3 (real −32.2). OW at 1.6 kHz +15 → +3. | 137 (58) |
| **Her open ee** `fem_vowels_d110e.json` (ii) | Palatal channel 0.093 → 0.319 cm², same F1 / F2. | F2 width 566 → 50 Hz; F3 2632 → 2939 Hz (toward the real women's ring at about 3.0-3.2 kHz). | not benched alone |
| Walls `V2_WALL_M=1.5` | Lighter walls. | Widens F1 but moves it +8 % (vowels would need refitting). | Rejected: 136 (66) |
| Wider o pharynx (`d110_ofit.py`, floors 1.0) | | Could not raise his o's F3 to 2.5 kHz; his missing ring stays. | Not offered |
| Epilarynx length, shimmer jitter x4, side branches off | | No effect on his o ring. | Not offered |

**Clarity (Whisper).** Too noisy to rank these: the same render can loop ("roll roll roll ..."). The mean of non-looped
transcripts stays within 0.59-0.66 (man) and 0.34-0.50 (woman) for every candidate.

**Audibility check.** Long-term spectra of the A/B lines differ by at most 1-2 dB for losses and her open ee. Her sung o
changes the o's themselves by 8-15 dB at 1.6 kHz. A combined B (all of them) is benched for a clearly audible
comparison.
