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
| real female | 0.20 / 0.75 / 1.03 / 1.13 | 0.65 / 0.82 / 1.06 / 1.77 | 0.60 / 0.86 / 0.09 / 0.44 | 35 / 18 / 15 / 6 |
| real male | 0.95 / 0.86 / 0.99 / 1.33 | 1.22 / 3.76 / 3.05 / 3.05 | 0.92 / 0.95 / 0.85 / 0.54 | 32 / 27 / 25 / 18 |
| ideal copies (range) | 0.01–0.02 / 0.03–0.18 / 0.11–0.16 / 0.11–0.50 | 0.06–0.10 / 0.07–0.98 / 0.29–0.68 / 0.30–1.84 | ≤ 0.03 / ≤ 0.04 / ≤ 0.16 / ≤ 0.30 | 34–37 / 34–36 / 30–36 / 29–36 |
| **tube v2 woman (dry)** | 0.39 / 0.35 / 0.55 / 1.40 | 0.49 / 0.77 / 0.87 / 2.00 | 0.03 / 0.36 / 0.15 / 0.08 | 32 / 24 / 14 / 6 |
| **tube v2 baritone (dry)** | 0.12 / 0.24 / 0.56 / 1.08 | 0.66 / 0.33 / 0.99 / 1.44 | 0.19 / 0.20 / 0.22 / 0.07 | 27 / 20 / 13 / 8 |

Also measured: how far the vibrato-swept slope of each harmonic's level differs from the fixed-body slope (`slope_ratio`; 1 = fixed body). Real 0.04–6.8 (far from 1, few harmonics, noisy); ours baritone 0.85–1.08 at 1–8 kHz, i.e. a fixed filter.

5. **Mini instabilities are missing below 4 kHz.** Every real voice flickers about 0.7–1 dB per harmonic at 10–20 Hz, and each harmonic flickers on its own (coherence ≈ 0–0.3). Ours flickers 0.1–0.4 dB below 2 kHz, and its harmonics move more together (0.3–0.6 below 2 kHz). **Cause in code:** `synth_tube2` draws period, amplitude and pulse-shape (`Rd`) perturbations as **independent random numbers per glottal pulse (white)**. White per-pulse noise spreads its energy up to F0/2 and averages out over a few cycles, so little of it reaches the 10–20 Hz range the ear hears as "alive". Shimmer scales the whole pulse, so all harmonics move together.
6. **The body doesn't move with pitch.** In real singing, the harmonics' pulsing with vibrato is out of step with the pitch (0.3–0.95 below 2 kHz). That means the resonances and/or the source shape move with a lag as pitch moves, not a fixed filter being swept. Real high harmonics also pulse much more than a fixed body explains (soprano 4–8 kHz 3.4 dB vs 1.8 ideal; male 3 dB vs 0.3). Ours is close to a fixed filter (out-of-step ≤ 0.36, baritone slope ratio ≈ 1). We do move the pharynx ±10% with vibrato, but in phase and only there.
7. **Between the harmonics, ours is fuzzier at 2–8 kHz** (6–14 dB vs soprano 19, male 18–25). The pop clip is as fuzzy (6–15), so this is partly style, but for the baritone it confirms the known "fuzzy highs" issue.

**Not measured:** how the body changes with note height *across* notes. Different notes carry different vowels here, so pitch and vowel can't be separated. That needs a recording of one vowel sung at several pitches.

## C. Reference library (20 singers) and a cleaner flicker measure

**Library** (`tools/fetch_references.sh`, not stored in the repo; `prototype/ref_analysis.py` → `renders/ref_analysis.json`, Praat values in `renders/ref_praat.json`):
- **VocalSet** (Wilkins et al. 2018, CC BY 4.0): 20 professional singers (9 female, 11 male). Sung song excerpts (straight, vibrato), long tones on "a" (straight, messa di voce, forte, pp), and scales on "a" (straight, vibrato, breathy, belt, vocal fry). 297 files.
- **vocobox** (MIT): one male singer holding notes from D2 to A4 (for step 3, how the body changes with pitch).

**Cleaner measure: `flicker_resid_db`.** Regular vibrato makes harmonics rise and fall at twice the vibrato rate (11–12 Hz), which falls inside the 10–20 Hz band. The ideal copies showed this as fake, lockstep "flicker". The residual measure first removes everything the pitch track explains (regression on the 10–20 Hz parts of cents, cents² and |Δcents|). On the ideal copies it reads 0.00–0.09 dB, so what remains is real source/tract instability. `resid_coherence` is the same lockstep measure on that residual.

**Targets: sung excerpts, median (IQR), dB, 0–1 / 1–2 / 2–4 / 4–8 kHz**

| | residual flicker | residual coherence | Praat jitter / shimmer / HNR |
|---|---|---|---|
| male straight (33) | 0.16 (0.12–0.20) / 0.35 (0.27–0.46) / 0.59 (0.48–0.73) / 1.01 (0.76–1.11) | 0.10 / 0.16 / 0.13 / 0.09 | 0.48 % / 2.8 % / 23.1 dB |
| male vibrato (32) | 0.32 (0.24–0.36) / 0.52 (0.44–0.63) / 0.88 (0.76–1.04) / 1.25 (1.12–1.39) | 0.01 / 0.08 / 0.09 / 0.04 | 0.74 % / 4.9 % / 16.3 dB |
| female straight (27) | 0.17 (0.11–0.21) / 0.38 (0.28–0.45) / 0.51 (0.42–0.61) / 0.86 (0.68–0.99) | 0.28 / 0.30 / 0.21 / 0.14 | 0.30 % / 1.8 % / 30.2 dB |
| female vibrato (27) | 0.35 (0.31–0.43) / 0.56 (0.42–0.62) / 0.82 (0.73–0.97) / 1.41 (1.27–1.59) | 0.20 / 0.08 / 0.12 / 0.01 | 0.45 % / 2.8 % / 25.7 dB |

The library also confirms step 2's targets. In sung excerpts, brightness rises 0.75–0.99 dB per dB of level (every technique except breathy, which is about 0.1). The slow level swells inside notes are 2.1–2.7 dB (std). Flux is 1.1–1.5 for men and 1.4–2.1 for women.

## D. Step 1 built: 1/f micro-fluctuation (tube engine v3)

`prototype/tube_engine3.py` + `prototype/shimmer_ab.py` (results `renders/shimmer_ab.json`, listening file `renders/step1_shimmer_listen.mp3`). Changes to the source, all 1/f between 0.5 and 40 Hz:
- period, amplitude and Rd get slow 1/f drift on top of v2's white per-pulse terms;
- **pulse shape:** skew (Rk) and open-phase length (Rg) drift independently. This reshapes the pulse spectrum harmonic by harmonic ("waveform fluctuation"). The main excitation instant is held on the beat (the pulse is shifted by ΔTe); otherwise the reshaping showed up as 2–5 % pitch jitter;
- a small 1/f drift of the first 3 spatial modes of the tract area.

What did *not* work, and why:
- More common amplitude, Rd or tract drift alone raises flicker, but moves all harmonics together (coherence 0.5–0.9, real ≈ 0.1).
- More tract modes (6–10) don't break that lockstep.
- Breath-noise level drift barely changes the 4–8 kHz flicker, because the HNR calibration compensates.

| variant | rk/rg, rd, shim, tract | residual flicker (dB) | residual coherence | Praat jitter / shimmer / HNR | flux |
|---|---|---|---|---|---|
| baritone v2 | – | 0.09 / 0.18 / 0.46 / 0.92 | 0.31 / 0.46 / 0.47 / 0.24 | 0.79 / 3.05 / 23.2 | 1.03 |
| baritone **gentle** (wf1) | 0.06, 0.03, 0.02, 0.02 | 0.24 / 0.37 / 0.47 / 0.79 | −0.23 / 0.12 / 0.12 / 0.25 | 0.85 / 3.96 / 21.4 | 1.14 |
| baritone **medium** (wf2) | 0.10, 0.03, 0.02, 0.02 | 0.36 / 0.36 / 0.57 / 0.81 | −0.14 / 0.27 / 0.13 / 0.21 | 0.87 / 4.61 / 20.1 | 1.22 |
| baritone **strong** (wf3) | 0.15, 0.03, 0.02, 0.03 | 0.43 / 0.31 / 0.47 / 0.76 | −0.09 / 0.16 / 0.26 / 0.30 | 0.96 / 6.26 / 18.2 | 1.32 |
| woman v2 | – | 0.20 / 0.27 / 0.43 / 1.01 | 0.18 / 0.16 / 0.09 / 0.10 | 0.52 / 1.80 / 23.6 | 1.63 |
| woman **gentle** (wf1) | 0.06, 0.03, 0.02, 0.02 | 0.31 / 0.53 / 0.73 / 0.99 | 0.11 / 0.36 / 0.19 / 0.21 | 0.58 / 2.26 / 23.3 | 1.75 |
| woman **medium** (wf2) | 0.10, … | 0.31 / 0.76 / 0.81 / 1.02 | 0.37 / 0.45 / 0.49 / 0.31 | 0.69 / 2.64 / 23.5 | 1.86 |
| woman **strong** (wf3) | 0.15, … | 0.46 / 0.77 / 0.80 / 1.07 | 0.48 / 0.45 / 0.50 / 0.67 | 0.77 / 3.23 / 23.6 | 1.93 |

(All variants also keep v2's white per-pulse jitter 0.2 %, shimmer 1.5 %, Rd 2 %, plus a 1/f period drift of 0.3 %.)

**Reading it:**
- Woman gentle sits inside the real female-vibrato range at 0–4 kHz with low coherence.
- Baritone medium sits between real male straight and vibrato singing, with real-like independence.
- Jitter, shimmer and HNR stay inside the real ranges.
- The 4–8 kHz flicker stays at the low end of straight singing (0.8 vs 1.0–1.4).
- The woman's coherence rises at medium/strong. The baritone at strong adds three borderline clicks (12.0–12.2 dB; v2 has only the stop releases).
- **Measured pick:** woman gentle, baritone medium. The final choice is by ear.

## E. User verdict on step 1: "still pretty plastic, no body" (2026-11-01). Diagnosis

Measured right after (1/3-octave long-term spectrum, dB re loudest band, sung excerpts vs our wf2 renders):

| band, Hz | 80–160 | 160–315 | 315–630 | **630–1250** | **1250–2500** | 2500–5000 | 5000–10000 | H1–H2 |
|---|---|---|---|---|---|---|---|---|
| VocalSet male (straight / vibrato) | −22 | −9 / −10 | 0 | **−1.6 / −1.2** | **−8.9 / −5.5** | −11.7 / −8.6 | −27.6 | −1.3 / −3.8 |
| ours baritone | −43 | −6 | 0 | **−12.6** | **−12.7** | −16.3 | −31.1 | −4.2 |
| VocalSet female (straight / vibrato) | −45 | −16 | 0 | **−1.2 / −3.3** | **−7.4 / −6.3** | −13.4 / −11.8 | −28.4 / −26.1 | 2.7 / 5.6 |
| ours woman | −53 | −44 | 0 | **−10.9** | **−15.0** | −19.1 | −30.4 | **19.9** |

- **The middle (630–2500 Hz) is 7–12 dB too weak in both voices.** The real voice is nearly flat from 315 to 1250 Hz. Ours has nearly all its energy in one band, so it sounds hollow and thin, like plastic.
- Our phrase also sits higher than the references (F0 median: baritone 258 vs male refs 194 Hz; woman 513 vs female refs 395 Hz), but that doesn't explain a 10 dB hole.
- **Cause 1, the source (mainly the woman):** Rd 1.4 (soft, breathy pulse). Rd sweep, woman 630–1250 / 1250–2500 / 2500–5000: Rd 1.4 −11.4/−16.7/−21.8; 1.0 −7.9/−12.6/−16.2; 0.8 −5.5/−8.9/−12.5; 0.6 −3.6/−5.5/−8.6 (H1–H2 20.5 → 12.9). A firmer pulse brings back most of her middle. For the baritone, Rd barely helps (630–1250 stays at −10 to −13).
- **Cause 2, the tube (both voices): formants are 2–3× too wide.** −3 dB bandwidths of the fitted tube vowels (male tract), F1/F2/F3: AH 200/202/120 Hz, AX 161/167/152, UH 237/158/166, EY 97/170/236, AY 201/174/135, UW 223/122/221. Closed-glottis vocal-tract bandwidths are usually put at roughly 50–100 Hz for F1–F2 (Fant's classic values). So our resonances barely ring, and the peaks are only 6–18 dB above DC. The losses are fixed: `GLOT_REFL = 0.75` (the glottis is treated as half-open all the time), `FADE = 0.999` per section per sample, lip reflection −0.85 plus a 5 kHz lip lowpass.
- In reality the glottal end closes once per cycle. During the closed phase the tract rings with narrow formants; during the open phase F1 is damped and shifts up (source-filter interaction: [Birkholz et al. 2019](https://www.vocaltractlab.de/publications/birkholz-2019-jasa.pdf); [Barney et al., Southampton](https://eprints.soton.ac.uk/50429)). Ours is a fixed average, so it never rings and never changes within the cycle.

**Proposed fix ("body"), before steps 2–3:**
1. Glottal reflection follows the glottal opening every cycle (closed ≈ 0.97, open lower). The tract rings between pulses and is damped while open: real source-tract interaction.
2. Retune the losses (FADE, lips) so the closed-glottis bandwidths land at about 50–100 Hz, measured on the fitted vowels.
3. A firmer default source (Rd about 0.8–1.0), checked against the VocalSet spectrum per band and H1–H2.
4. Put the test phrase at the references' pitch (or measure at matched pitch).

Pass criterion: per-band long-term spectrum within ±3 dB of VocalSet (same sex, same technique), H1–H2 within the reference IQR.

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

## Proposed changes

In order of expected effect:

1. **[built, awaiting the listening check: see D]** **1/f micro-fluctuation in the source (finding 5):** replace the white per-pulse draws with 1/f sequences (e.g. a sum of a few one-pole filtered noises) for period, amplitude **and pulse shape (Rd)**. Shape changes move high harmonics against low ones, so each harmonic flickers on its own. Optionally add a tiny 1/f wander of the tract areas. Calibrate so the Praat jitter/shimmer/HNR stay in range.
   - Pass: 10–20 Hz flicker 0.6–1.0 dB at 0–4 kHz, cross-harmonic coherence < 0.3.
2. **Effort curve per note (findings 2–3):** swells of ±1–3 dB peaking mid-note, plus a phrase arch. Effort drives AV, Rd and aspiration together; coupling strength is a style setting (classical ≈ +1.4 dB brightness per dB, pop ≈ 0). Vowel level compensation so quiet vowels don't sag.
   - Pass: held-part level std 0.3–1 dB; in-note brightness slope 1–1.5 (classical).
3. **Body moves with pitch (finding 6):** let pitch drive larynx height with a lag. The vibrato moves the pharynx (and through it F1/F2) with a delay, plus a little source AM tied to effort, instead of the in-phase pharynx-only bob.
   - Pass: out-of-step 0.3–0.9 below 2 kHz; harmonic pulsing at 2–8 kHz ≥ 1.5 dB.
4. **Leave pitch wobble alone.**

## Open questions for the user

- **Style:** classical (gets brighter as it gets louder), pop (steady brightness), or a knob between them?
- **Reference recordings:** now found (VocalSet, vocobox; section C). Still useful: a plain a cappella take in the target style, a low voice with few ornaments. Ideally also one vowel sung at a few different pitches, to measure how the body changes with note height.
