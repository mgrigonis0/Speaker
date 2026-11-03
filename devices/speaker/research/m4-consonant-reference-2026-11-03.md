# M4 — consonant reference from real recordings (2026-11-03 evening)

_Measurement only: no model change. Step 1 of HANDOFF "Next step". Code: `prototype/m4_consonant_reference.py`
(measure), `prototype/spectro_compare.py` (side-by-side harness), `tools/fetch_nus_all_wavs.py` (data). Data are not in
git: `bash tools/fetch_phase_data.sh && python3 tools/fetch_nus_all_wavs.py`._

## What was measured
Every consonant token of NUS-48E (Duan et al. 2013; 12 singers, sung and read, hand phone labels), all 96 wavs:
**13259 men tokens (fit group), 12868 women tokens (held out, only compared)**.
Per token: duration, level re the neighbouring vowel, closure depth, level above 2 kHz (hf), burst / frication peak and
its position in the token, voicing, spectral moments, peak, five band levels, a 10-point envelope. Conventions (frames,
vowel reference, voicing threshold, moments) are in the script's docstring and in `renders/m4_consonant_reference.json`.

## Correction found on the way: the NUS label clock
The labels of the 44.1 kHz wavs run on a clock 0.227 % off the audio: the offset grows to ~0.4 s over 3 minutes. Measured
by sliding the label vowel mask against the audio level in 10 s windows: slope −0.00227 s/s (IQR −0.00229…−0.00224, 32
files > 60 s, all 12 singers) = 44100 / 44000 − 1; the one 48 kHz wav shows none (+0.0004). Label times are multiplied by
44100 / 44000 before any audio is cut. Without it a token drifts onto the neighbouring sound after a minute (the first
test showed stops louder than their vowels and no voicing in men). After the fix the residual shift per file is
median 0 ms (range -20…10 ms); **2 of 96 files are left out** (ADIZ_sing_09: too short to
correlate; PMAR_sing_08: a genuine −120 ms local drift). **M1 (durations) is unaffected beyond a 0.23 % scale**
(label durations are a hair short; no number changes at its precision).

## Reference: men, sung, all positions (medians; level in dB re the neighbouring vowel's middle 50 %)
`min` = lowest frame of the token (closure depth); `hf` = power above 2 kHz; `voiced` = share of voiced frames;
`pos` = where the hf peak sits in the token (0 start … 1 end). Last column: men / women median duration.

| ph | n | dur s (IQR) | level | min | hf | centroid Hz | peak_hf Hz | voiced | pos | dur m / f |
|---|---|---|---|---|---|---|---|---|---|---|
| p | 96 | 0.131 (0.099–0.160) | -18.1 | -39.8 | -35.6 | 943 | 2498 | 0.66 | 0.83 | 0.131 / 0.117 |
| t | 598 | 0.089 (0.053–0.144) | -14.1 | -30.1 | -22.0 | 2403 | 3671 | 0.45 | 0.62 | 0.089 / 0.079 |
| k | 242 | 0.128 (0.080–0.162) | -16.7 | -38.6 | -25.6 | 1751 | 2466 | 0.44 | 0.69 | 0.128 / 0.106 |
| b | 186 | 0.088 (0.059–0.116) | -12.9 | -26.5 | -33.9 | 617 | 2412 | 0.80 | 1.00 | 0.088 / 0.080 |
| d | 334 | 0.052 (0.029–0.095) | -10.2 | -17.7 | -25.5 | 836 | 2778 | 0.83 | 0.83 | 0.052 / 0.049 |
| g | 133 | 0.087 (0.055–0.114) | -13.6 | -25.9 | -29.5 | 972 | 2455 | 0.67 | 0.86 | 0.087 / 0.080 |
| ch | 40 | 0.169 (0.144–0.186) | -13.4 | -28.7 | -14.9 | 3796 | 3327 | 0.28 | 0.62 | 0.169 / 0.169 |
| jh | 108 | 0.096 (0.070–0.136) | -12.3 | -25.7 | -17.3 | 2983 | 3155 | 0.40 | 0.67 | 0.096 / 0.069 |
| f | 282 | 0.128 (0.102–0.163) | -19.6 | -30.6 | -26.5 | 4931 | 3811 | 0.19 | 0.49 | 0.128 / 0.112 |
| th | 45 | 0.083 (0.066–0.141) | -17.9 | -29.2 | -24.6 | 5510 | 6202 | 0.26 | 0.53 | 0.083 / 0.079 |
| s | 591 | 0.144 (0.115–0.182) | -13.0 | -26.2 | -12.8 | 6596 | 5771 | 0.11 | 0.48 | 0.144 / 0.142 |
| sh | 84 | 0.159 (0.137–0.177) | -9.5 | -17.7 | -8.8 | 4102 | 3112 | 0.09 | 0.53 | 0.159 / 0.176 |
| hh | 285 | 0.083 (0.061–0.110) | -12.0 | -18.2 | -27.5 | 1411 | 2627 | 0.59 | 0.84 | 0.083 / 0.078 |
| v | 247 | 0.080 (0.064–0.101) | -11.6 | -16.2 | -32.0 | 1171 | 2562 | 1.00 | 1.00 | 0.080 / 0.072 |
| dh | 249 | 0.059 (0.040–0.079) | -11.1 | -19.4 | -32.3 | 1076 | 2799 | 1.00 | 1.00 | 0.059 / 0.061 |
| z | 88 | 0.085 (0.074–0.103) | -10.1 | -15.3 | -16.9 | 5707 | 5717 | 0.57 | 0.56 | 0.085 / 0.074 |
| m | 469 | 0.093 (0.073–0.119) | -3.9 | -8.4 | -32.9 | 460 | 2390 | 1.00 | 1.00 | 0.093 / 0.083 |
| n | 893 | 0.101 (0.062–0.167) | -4.5 | -7.8 | -31.9 | 469 | 2541 | 1.00 | 0.46 | 0.101 / 0.084 |
| ng | 194 | 0.120 (0.094–0.158) | -3.5 | -7.2 | -31.2 | 506 | 2412 | 1.00 | 0.00 | 0.120 / 0.091 |
| l | 440 | 0.105 (0.075–0.154) | -3.2 | -7.1 | -29.8 | 504 | 2778 | 1.00 | 1.00 | 0.105 / 0.096 |
| r | 427 | 0.124 (0.077–0.182) | -0.7 | -5.5 | -24.2 | 624 | 2153 | 1.00 | 0.87 | 0.124 / 0.096 |
| w | 469 | 0.125 (0.091–0.164) | -1.5 | -8.0 | -30.3 | 520 | 2584 | 1.00 | 1.00 | 0.125 / 0.112 |
| y | 263 | 0.152 (0.088–0.207) | -0.5 | -4.8 | -16.7 | 605 | 2196 | 1.00 | 0.55 | 0.152 / 0.113 |

Held-out check (7 measures × phone × position): **932 / 1155 men medians fall inside the women's inter-quartile range** (81 %). The misses sit in spectral position, not timing or level: outside the women's IQR are centroid 63 / 165, peak_hf 56,
voiced 34, hf 26, min 26, lev 12, duration only 6. A shorter female tract would raise the spectral positions (e.g. /s/
centroid 6.6 kHz men vs 8.1 women); that reading is untested here. So durations and levels carry across the sexes in this
corpus, spectral positions need the body to scale.

## First side-by-side: our row line vs the men (harness, one render, geo articulation, noise off)
Figures: `research/fig/harness_geo_phones.png` (mean spectra), `harness_geo_line.png` (whole line, ours vs m1 and m10),
`harness_geo_words.png` (by word). Numbers: `renders/harness_geo_compare.json`; 32 / 90 measures inside the men's sung IQR.
**Few tokens per phone (1–5) and one render: these are indications, not statistics. Nobody has listened to this render.**

- **No frication, no burst.** Our /s/ has hf −56 dB re the vowel (men −12.8, IQR −16.7…−9.4) and centroid 1.8 kHz (men
  6.6 kHz): nothing there (noise is off, as decided). In the line figure the men's t / d / dʒ releases and the s of
  "stream" are bright broadband stripes up to 10 kHz; ours are black gaps at the same places.
- **Our closures are much deeper than the men's.** t −54 dB (men −30, IQR −40…−19), d −55 (men −18, IQR −29…−11),
  b −41 (men −26). Real sung stops keep some voice or leak through the closure; ours seal completely. A hypothesis for
  step 2 (what leaks: the glottis, the walls, an incomplete seal), not a finding.
- ~~Our /s/ keeps voicing (voiced share 0.86 vs men 0.11)~~ — **retracted 2026-11-03 evening.** The voiced flag detects
  periodicity at any level; our /s/ hold is ~42 dB below the vowel (total −6 dB vs +36), a faint low-frequency residual the
  flag counted as voiced. The honest comparison is the level (men's /s/ −13 dB re the vowel, ours ~−42 dB). The step-2 probe
  shows the pressure drop over our glottis collapsing to 0.11 cmH₂O during /s/, i.e. the folds stop as they should
  (`physics-hiss-burst-2026-11-03.md` §2, §8). With noise off, the voiced share of a consonant is not a valid measure.
- **Our /m/ is louder than the men's** (+4.1 vs −3.9 dB re the vowel, hf −4 vs −33): one token, check on more.
  n, r are inside the IQR; l is 5 dB high.
- **Durations:** ours d 0.11 s (men 0.052), dh 0.10 (0.059), m 0.14 (0.093). Our holds are class medians; the men's
  differ by phone (b 0.088, d 0.052, g 0.087), so the pooled class hides them.
- The men's vowels carry visibly more energy at 4–9 kHz than ours (line figure), consistent with the earlier 5–9 dB
  dark-vowel finding; not measured here.

## Limits (say them before anyone relies on this)
- Hand labels in singing can be unreliable (NHSS authors); token edges are ±10–20 ms at best.
- Spectral moments follow the Jongman et al. 2000 convention from memory (primary not read).
- Positions are pooled in the table; CV / VC / VCV are in the json.
- Whisper word times for the VocalSet singers are imprecise; the repeated "row" crops (rows 2–3 of the words figure) are
  ~0.1 s windows and say nothing. The line figure and rows boat / gently / down / stream are the usable ones.
- Our tokens use [start − tin/2, end + tout/2] of the score's events (display convention, hand-picked).

## Gate (rerun, noise off, 729 s)
34 checks: **19 pass, 15 fail, 7 regressed vs the old-singer baseline** (stand-in noise on: 19 / 34, 8 regressed). Regressed:
cardinal vowels worst F1–F4 error 17.6 % (baseline 7.8; the /o/ F4), PH 5.7 pitch 23.1 cents (18.3), VC 100 Hz level +18.3
dB (12.7), PH 10 pitch 20.5 cents (8.9), PH 10 clicks 30 (0), PH 10 snap p99 12.2 (6.2), lyric pitch 24.8 cents (23.2).
The whole-phrase snap is no longer a regression with the noise off (14.6 vs baseline 29.9). LT still fails to run (also
in the baseline).

## Numbers declared at birth
- Label clock factor 44100 / 44000 for 44.1 kHz wavs: **measured** (above).
- MAX_SHIFT 30 ms (file gate), voiced threshold 0.5 (autocorrelation, 40 ms window), 20 ms / 5 ms frames, band edges,
  hf edge 2 kHz, minimum 8 tokens per cell: **hand-picked measurement conventions**, not model constants.
- Nothing here sets a model number.

## What this means for step 2 (physics of the hiss and the burst)
The reference now says how loud and how coloured the real thing is (/s/ −13 dB with a 6–8 kHz centroid; /sh/ −10 dB at
~4 kHz; t / k hf −22…−26 dB), when voicing stops (voiced share ≤ 0.26 for voiceless fricatives), and how deep real
closures dip. Any modelled jet or burst must be judged against these curves and the spectrograms, not a single number.
The interactions the data point at (leaky closures, voicing that stops when the pressure behind a constriction rises, one
airflow shared by voice and jet) are the organism-principle questions for step 2; its result is in
`physics-hiss-burst-2026-11-03.md`.
