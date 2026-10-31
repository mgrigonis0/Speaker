# Performance dynamics: what moves in a real singing voice, and what ours lacks

_2026-10-31. Step 1 of "data-driven performance controls" (see `HANDOFF.md`)._

Two analyses, both numpy/scipy only:
- `prototype/perf_analysis.py`: note-level loudness, brightness, pitch. Output `renders/perf_analysis.json`, figure `renders/perf_level_vs_brightness.png` (`perf_figure.py`).
- `prototype/harm_analysis.py`: harmonic by harmonic. Output `renders/harm_analysis.json`, figure `renders/harm_real_vs_ours.png` (`harm_figure.py`).

Ours = tube v2 **dry renders** (`out/tube2_*.npy`, re-rendered here with `tube_ab2.py`). The A/B mp3 has −14 dB reverb, and the reverb **faked harmonic flicker** in ours (e.g. baritone 0–1 kHz: 0.83 dB through the mp3, 0.12 dB dry). Never measure renders through reverb. Both scripts still report the mp3 versions, labelled `(wet mp3)`, for that reason.

## Short version

| What | Real voice | Ours | Verdict |
|---|---|---|---|
| Pitch wobble (vibrato, drift, fine pitch jitter) | 5.8–6.6 Hz, 16–53 c, drift 5–9 c | 5.6–6.0 Hz, 37–51 c, drift 4.6 c | fine |
| **Harmonic mini instabilities (10–20 Hz level flicker), 0–2 kHz** | 0.2–0.95 dB | **0.12–0.39 dB** | **missing (2–8× too small)** |
| ...and does each harmonic flicker on its own? | mostly (coherence ≈ 0–0.3; pop 0–1 kHz 0.8) | more together (0.3–0.6 below 2 kHz) | ours flickers more as one block |
| **Harmonics pulsing with vibrato, 2–8 kHz** | 1.1–3.4 dB | 0.9–2.0 dB | too small |
| **Body moving with pitch** (pulse out of step with pitch, 0 = fixed body), 0–2 kHz | 0.29–0.95 | 0.03–0.36 | **ours ≈ fixed filter** |
| **Notes swell** | ±1–3 dB swells inside held notes | dead flat (±0.0–0.2 dB), then a fade | **missing** |
| **Brighter when louder** | classical +1.4 dB per dB; pop ≈ 0 | ≈ 0 | missing (style-dependent) |
| Clean lines between harmonics, 2–8 kHz | soprano 19 dB, male 18–25 dB, pop 6–15 dB | 6–14 dB | ours fuzzier (known issue) |

## A. Note level: loudness, brightness, pitch (`perf_analysis.py`)

**Method.** 10 ms frames. F0 by YIN with octave-error folding. Level = 80 Hz–8 kHz band, dB. **Brightness (tilt)** = 2–5 kHz level minus 0–1 kHz level. Flux = mean |change| of 1/3-octave bands between consecutive voiced frames. **Steady notes** = stretches where the vibrato-free pitch moves slower than 250 cents/s for ≥ 300 ms. Swells = 3 Hz lowpass inside a note.

| | real soprano | real female (pop) | real male (Carnatic) | tube v2 woman (dry) | tube v2 baritone (dry) |
|---|---|---|---|---|---|
| envelope flux, dB | 1.69 | 1.27 | 1.48 | 1.63 | **1.03** |
| level movement in the held part of notes (std, dB) | 0.23 | 0.4–0.8 | (no steady notes) | 0.01 (one note dead flat), 0.8 | 0.75 (incl. fade start) |
| brightness per dB of level, inside notes | **+1.44** | −0.06 | n/a | +0.09 | −0.02 |
| level↔brightness corr, whole clip | +0.71 | −0.13 | +0.38 | +0.32 | +0.20 |
| vibrato rate / extent | 6.6 Hz / 53 c | 5.8 Hz / 16 c | (ornaments) | 6.0 Hz / 51 c | 5.6 Hz / 37 c |
| vibrato cycle-to-cycle variation, rate / extent | 4% / 18% | 11% / 69% | | 12% / 42% | 26% / 35% |
| F0 drift <3 Hz / fine >12 Hz | 9.4 c / 3.8 c | 5.1 c / 1.0 c | – / 2.8 c | 4.6 c / 2.3 c | 4.6 c / 2.3 c |

1. **Pitch movement is fine.** Don't add more pitch wobble.
2. **Notes never swell.** Real held notes move in small swells (±1–3 dB). Ours are flat to within 0.2 dB, then fall in the final fade. Cause: `AV` is one flat step per syllable (`voice_engine2.build_segments2`, `vp = dict(AV=g, ...)`); only the 1.4 s final fade and vowel changes move the level.
3. **Brightness doesn't follow loudness.** Classical soprano +1.4 dB brighter per dB louder; ours ≈ 0. The pop clip is ≈ 0 too, so how strong this should be is a style choice. Cause: `Rd`/`OQ`/`TILT` change only through a per-syllable `loud` flag.
4. **The baritone has the lowest flux** of all (1.03 vs real 1.27–1.69).

## B. Harmonic by harmonic (`harm_analysis.py`)

**Method.** For each steady note, a pitch-synchronous FFT (Hann, 6 periods, 5 ms hop, 8× zero-pad) tracks every harmonic below 8 kHz (frequency and level, parabolic peak). The "gap" = mean power between harmonics ((k+0.35)–(k+0.65)·F0).

**Control.** Each real clip gets an **ideal copy**: the same pitch track, sample-accurate, through a fixed body (the clip's average envelope), with no noise and no source change. The copy shows what vibrato through a fixed body plus the analysis itself produce. Real minus ideal is genuine instability. The checks pass: the ideal copies give slope ratio 1.0 ± 0.2 and phase offset ≤ 0.06 (0.3 for the male at 4–8 kHz), as a fixed body should.

Per harmonic-frequency band, 0–1 / 1–2 / 2–4 / 4–8 kHz:

| | flicker 10–20 Hz, dB | pulsing with vibrato, dB | out of step with pitch (0–1) | gap depth, dB |
|---|---|---|---|---|
| real soprano | 0.95 / 0.67 / 0.74 / 1.27 | 1.02 / 0.64 / 1.74 / 3.43 | 0.29 / 0.40 / 0.16 / 0.07 | 30 / 27 / 19 / 19 |
| real female | 0.20 / 0.70 / 1.00 / 1.39 | 0.65 / 0.82 / 1.06 / 1.77 | 0.60 / 0.86 / 0.09 / 0.44 | 35 / 18 / 15 / 6 |
| real male | 0.95 / 0.86 / 0.99 / 1.40 | 1.22 / 3.76 / 3.05 / 3.05 | 0.92 / 0.95 / 0.85 / 0.54 | 32 / 27 / 25 / 18 |
| ideal copies (range) | 0.01–0.02 / 0.03–0.18 / 0.11–0.16 / 0.11–0.50 | 0.06–0.10 / 0.07–0.98 / 0.29–0.68 / 0.30–1.84 | ≤ 0.03 / ≤ 0.04 / ≤ 0.16 / ≤ 0.30 | 34–37 / 34–36 / 30–36 / 29–36 |
| **tube v2 woman (dry)** | 0.39 / 0.35 / 0.55 / 1.46 | 0.49 / 0.77 / 0.87 / 2.00 | 0.03 / 0.36 / 0.15 / 0.08 | 32 / 24 / 14 / 6 |
| **tube v2 baritone (dry)** | 0.12 / 0.24 / 0.62 / 1.02 | 0.66 / 0.33 / 0.99 / 1.44 | 0.19 / 0.20 / 0.22 / 0.07 | 27 / 20 / 13 / 8 |

Also measured: how far the vibrato-swept slope of each harmonic's level differs from the fixed-body slope (`slope_ratio`; 1 = fixed body). Real 0.04–6.8 (far from 1, few harmonics, noisy); ours baritone 0.85–1.08 at 1–8 kHz, i.e. a fixed filter.

5. **Mini instabilities are missing below 4 kHz.** Every real voice flickers about 0.7–1 dB per harmonic at 10–20 Hz, and each harmonic flickers on its own (coherence ≈ 0–0.3). Ours flickers 0.1–0.4 dB below 2 kHz, and its harmonics move more together (0.3–0.6 below 2 kHz). **Cause in code:** `synth_tube2` draws period, amplitude and pulse-shape (`Rd`) perturbations as **independent random numbers per glottal pulse (white)**. White per-pulse noise spreads its energy up to F0/2 and averages out over a few cycles, so little of it reaches the 10–20 Hz range the ear hears as "alive". Shimmer scales the whole pulse, so all harmonics move together.
6. **The body doesn't move with pitch.** In real singing, the harmonics' pulsing with vibrato is out of step with the pitch (0.3–0.95 below 2 kHz). That means the resonances and/or the source shape move with a lag as pitch moves, not a fixed filter being swept. Real high harmonics also pulse much more than a fixed body explains (soprano 4–8 kHz 3.4 dB vs 1.8 ideal; male 3 dB vs 0.3). Ours is close to a fixed filter (out-of-step ≤ 0.36, baritone slope ratio ≈ 1). We do move the pharynx ±10% with vibrato, but in phase and only there.
7. **Between the harmonics, ours is fuzzier at 2–8 kHz** (6–14 dB vs soprano 19, male 18–25). The pop clip is as fuzzy (6–15), so this is partly style, but for the baritone it confirms the known "fuzzy highs" issue.

**Not measured:** how the body changes with note height *across* notes. Different notes carry different vowels here, so pitch and vowel can't be separated. That needs a recording of one vowel sung at several pitches.

## What the literature says

**Per-cycle fluctuations are 1/f, not white.**
- In sustained vowels, the cycle-to-cycle sequences of peak amplitude and pitch period follow a 1/f power law. In listening tests, the frequency character of these sequences changed the perceived voice quality, and 1/f sequences sounded more natural than white, 1/f² or 1/f³ ([Aoki & Ifukube 1999, JASA](https://eprints.lib.hokudai.ac.jp/dspace/handle/2115/5589); [Aoki thesis 2000](https://eprints.lib.hokudai.ac.jp/repo/huscap/all/28112/thesis2000.pdf)).
- Their fractal-modelling paper reports that vowels synthesised with no fluctuation sounded buzzer-like; white fluctuations sounded noise-like rather than natural; and 1/f^β fluctuations of both period and waveform shape mattered for naturalness ([Aoki & Ifukube, IEICE E81-A](https://global.ieice.org/en_transactions/Keyword/keyword=SPE/PageNo/102)).
- This matches finding 5 directly: ours is white per pulse.

**Loudness and brightness are one control (effort).**
- SPL rises roughly 8–9 dB per doubling of lung pressure above threshold, and singers roughly double pressure per octave ([Titze & Sundberg 1992](https://iro.uiowa.edu/esploro/outputs/journalArticle/Vocal-intensity-in-speakers-and-singers/9984719570502771); [Sundberg, Titze & Scherer 1993](https://iro.uiowa.edu/esploro/outputs/journalArticle/Phonatory-control-in-male-singing-A/9984719747402771)).
- More effort flattens the spectral slope (about −12 to −3 dB/oct), and slope change raises perceived loudness more than tuning a harmonic to a formant ([Titze 2019](https://iro.uiowa.edu/esploro/outputs/abstract/Control-of-vocal-loudness-in-singing/9984719736602771)). With variable adduction, flow amplitude trades against slope ([Titze 2023](https://iro.uiowa.edu/esploro/outputs/journalArticle/Simulation-of-Vocal-Loudness-Regulation-with/9984719746802771)).
- The LF shape parameter Rd spans about 0.3 (pressed) to 2.7 (breathy) and tracks perceived effort ([EUSIPCO 2014](https://new.eurasip.org/Proceedings/Eusipco/Eusipco2014/HTML/papers/1569917253.pdf); [arXiv 2307.04702](https://arxiv.org/pdf/2307.04702)).

**Notes and phrases are shaped.**
- In Sundberg's analysis-by-synthesis, most notes had their own small crescendo-decrescendo, with a longer gesture over each pair of bars ([Sundberg, "Synthesis of singing"](https://publicera.kb.se/stm-sjm/article/download/40963/29824/86866); KTH rules: [Friberg, Bresin & Sundberg 2006](https://doaj.org/article/b9777deda14d4bfd918b6112f9f21c85)).
- In messa di voce, highly trained singers shorten the decrescendo ([Titze et al. 1999](https://iro.uiowa.edu/esploro/outputs/journalArticle/Messa-di-voce--An-investigation/9984719748502771)). Spectral balance follows level symmetrically, rising or falling, and depends on F0 ([Collyer et al. 2007](https://labs.sonicfield.org/library/sound-pressure-level-and-spectral-balance-linearity-and-symmetry-in-the-imessa-d); [2009](https://labs.sonicfield.org/library/fundamental-frequency-influences-the-relationship-between-sound-p)).

**Vibrato and the body.**
- Vibrato is frequency, amplitude and spectral-envelope modulation together, and partial-specific AM from FM interacting with resonances is a key part of the percept ([McGill thesis summarising McAdams, Maher & Beauchamp and others](https://escholarship.mcgill.ca/downloads/np193f72t)).
- In listening tests, including the spectrum modulation clearly improved synthetic vibrato; random variation of vibrato rate and depth did not ([Maher & Beauchamp 1990, CCRMA summary](https://ccrma.stanford.edu/wiki/Vibrato)).
- F1 can co-modulate with F0 in vibrato (about 5–6% in one example), through larynx height ([ICPhS 1995](https://www.coli.uni-saarland.de/Phonetics/icphs/ICPhS1995/13_ICPhS_1995_Vol_1/p13.1_230.pdf)). Laryngeal-level AM in vibrato appears tied more to vocal effort than to the singer ([Dromey et al. 2009](https://scholarsarchive.byu.edu/facpub/7264)).
- Rates of ten singers sat at 5.5–6.7 Hz, extents about ±60 c, with the rate rising in the last cycles of long notes ([Prame 1994](https://www.mmdigest.com/archives/Digests/199910/1999.10.13.09.html)).
- Saitou's F0 model (overshoot, vibrato, preparation, fine fluctuation) is already in our engine ([Saitou et al. 2007](https://staff.aist.go.jp/m.goto/PAPER/WASPAA2007saitou.pdf)).

**Buzz.** Ternström & Howard proposed that buzziness rises with 5–8 kHz energy and with steadier F0 ([PAS 2004](https://ncvs.org/archive/pas/2004/abstracts/ternstrom1.htm)).

## Proposed changes (not built; waiting for "go")

In order of expected effect:

1. **1/f micro-fluctuation in the source (finding 5):** replace the white per-pulse draws with 1/f sequences (e.g. a sum of a few one-pole filtered noises) for period, amplitude **and pulse shape (Rd)**. Shape changes move high harmonics against low ones, so each harmonic flickers on its own. Optionally add a tiny 1/f wander of the tract areas. Calibrate so the Praat jitter/shimmer/HNR stay in range.
   - Pass: 10–20 Hz flicker 0.6–1.0 dB at 0–4 kHz, cross-harmonic coherence < 0.3.
2. **Effort curve per note (findings 2–3):** swells of ±1–3 dB peaking mid-note, plus a phrase arch. Effort drives AV, Rd and aspiration together; coupling strength is a style setting (classical ≈ +1.4 dB brightness per dB, pop ≈ 0). Vowel level compensation so quiet vowels don't sag.
   - Pass: held-part level std 0.3–1 dB; in-note brightness slope 1–1.5 (classical).
3. **Body moves with pitch (finding 6):** let pitch drive larynx height with a lag. The vibrato moves the pharynx (and through it F1/F2) with a delay, plus a little source AM tied to effort, instead of the in-phase pharynx-only bob.
   - Pass: out-of-step 0.3–0.9 below 2 kHz; harmonic pulsing at 2–8 kHz ≥ 1.5 dB.
4. **Leave pitch wobble alone.**

## Open questions for the user

- **Style:** classical (gets brighter as it gets louder), pop (steady brightness), or a knob between them?
- **Reference recordings:** a plain a cappella take in the target style, a low voice with few ornaments. Ideally also one vowel sung at a few different pitches, to measure how the body changes with note height.
