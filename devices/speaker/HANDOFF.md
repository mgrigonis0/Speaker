# Speaker — Handoff

_Last updated: 2026-10-31 (evening: performance analysis done)_

## What it does
A Max for Live instrument that sings: the user writes lyrics, plays or sequences MIDI notes, and the device sings them. The voice is built from anatomy (vocal folds, throat, mouth), not samples or neural models, so age, sex and timbre are settings of one engine. Goal: organic and life-like, aiming towards realism rather than fully reaching it. It exists only as an offline Python prototype so far.

## Current state
- **Formant engine (v1, v2)**: renders lyrics and notes; 6 presets (baritone, bass, old_man, woman, old_woman, child).
  - User verdicts: v1 "way better than imagined"; v2 "not bad, still robotic".
- **Throat-tube engine (tube v2)**, current lead, test phrase "what a good day" (baritone, woman):
  - passes the measured tests against 3 real clips: clicks, clean harmonics to ~6 kHz, 4–6 kHz dips, vibrato-linked harmonic loudness, jitter/shimmer/HNR (`renders/tube_tests.json`);
  - **user verdict (spectrogram): "still not as dynamic as the real voice"**, which is correct: the timbre is static over time.
- **Performance analysis done** (`research/performance-dynamics.md`, `renders/perf_analysis.json`, `renders/perf_level_vs_brightness.png`):
  - pitch micro-movement (vibrato rate/extent/irregularity, drift, fine fluctuation) is already inside the real range: don't add more wobble;
  - **the gap is dynamics:** our notes peak at the onset and only fall (AV is a flat step per syllable), while real notes swell and peak 35–59% through;
  - our brightness doesn't follow loudness (corr ~0); the classical soprano gets +1.4 dB brighter per dB louder (corr +0.68), the pop clip shows no link (style-dependent);
  - baritone envelope flux is the lowest of all (1.05 vs real 1.27–1.69, new definition); woman is in range;
  - formant wander can't be measured from these clips (needs a low, plain a cappella reference).
- Baritone harmonics above 4 kHz are fuzzier than the real male's, which stay sharp to 7–8 kHz.
- Not started: Max for Live device, C++ engine, UI, lyrics input, MIDI handling.

## Structure (`devices/speaker/`)
- `research/voice-research.md`: full research (anatomy, acoustics, variation, synthesis mapping, physical modelling, real-vs-synth). Live doc: https://claude.ai/artifact/PGdcF4AbX9myYBN6CDSL1e
- `prototype/voice_engine.py` (v1): Klatt-style cascade/parallel formant synth, KLGLOTT pulse, phoneme tables `VOWELS` / `CONS`, Saitou F0 overshoot model.
- `prototype/voice_engine2.py` (v2): `PRESETS`, breaths, scoops, phrase-end creak, `build_segments2`, `tracks2`, `f0_track2`, `render_voice2`.
- `prototype/tube_engine.py` (step A): LF source (`lf_params(Rd)`, `lf_value`), Kelly-Lochbaum tube at 2× sample rate (section length 0.397 cm; 43 sections ≈ 17 cm male, 36 ≈ 14 cm female), area shapes fitted to formant targets (`shape_from_params`, `fit_shape`), `PLACE` / `constrict` for stops.
- `prototype/tube_engine2.py` (current):
  - same tube with two piriform side branches (1.98 / 1.59 cm, areas 0.8 / 0.6 cm², reflection 0.95) on an N-way junction at the epilarynx top;
  - no harmonic lowpass;
  - `synth_tube2`, `fit_shape2` (cached to `out/shape_cache2.pkl`), `constrict2`, `sinus_spec`.
- `prototype/tube_ab2.py` (current render):
  - `build` makes per-segment shapes;
  - stop closures 18 ms down to 0.01 cm², bursts 4 ms;
  - grey closing bridges builder gaps under 30 ms;
  - S-shaped smoothing of AV (8 ms), AH (10 ms), AF;
  - onset pulse softness from a 35 ms lagged AV;
  - pharynx areas move ±10% in log area with the vibrato;
  - `make` calibrates bursts to −18 dB and breaths to −28 dB re vowel, and HNR to target via Praat (baritone 24, woman 23);
  - writes `out/tube2_ab_good_day.mp3` and `out/tube2_*.npy`.
- `prototype/tube_tests.py`: the same tests on real clips and every engine version:
  - `clicks_hf`: >4 kHz burst vs 30 ms median, audible only, 12 dB;
  - `harmonic_tests` (in `tube_ab2`): harmonic-vs-gap contrast per band, dip depth, vibrato-synchronous harmonic AM;
  - Praat jitter/shimmer/HNR.
- `prototype/perf_analysis.py`: numpy/scipy-only frame analysis (YIN F0, level, tilt, flux, LPC formants, steady-note segmentation, vibrato/drift/swell stats); measures our renders from the A/B mp3 and the real clips through the same reverb + mp3 to size the bias. `perf_figure.py` draws the figure.
- `research/performance-dynamics.md`: measurements, literature (effort↔tilt, note/phrase shaping, vibrato), proposed effort model, pass criteria.
- `prototype/song.py`, `song2.py`, `backing.py`, `analyze.py`: v1 song, v2 lineup, backing band, v2 analysis (`out/compare.json`).
- `renders/`: delivered mp3s, spectrograms (`tube2_vs_real_spectrogram.png` = real vs every engine, same zoom), test JSONs.
- Run:
  1. `pip install -r prototype/requirements.txt` (+ ffmpeg), then `tools/fetch_reference_sounds.sh` (MTG sms-tools clips, pinned commit; falls back to a git fetch if raw.githubusercontent is blocked).
     - In the claude.ai cloud sandbox PyPI is blocked: only numpy/scipy/matplotlib exist, so the tube engines (numba) and Praat tests don't run; `perf_analysis.py` does.
  2. From `prototype/`: `python3 song2.py` (makes `out/dry_*.npy`), `python3 tube_ab.py`, `python3 tube_ab2.py`, `python3 tube_tests.py`.
  3. A first run of `tube_ab2.py` fits shapes for about 5 min; after that they come from the cache.

## Key reference numbers (3 real clips: soprano E4, female pop, male Indian classical)
- **Irregularity:** jitter 0.25–0.99 %, shimmer 1.7–6.1 %, HNR 18.8–27 dB.
- **Spectrum:** 8–16 kHz band 28–33 dB below the loudest band; harmonic lines to 7–8 kHz; 4–6 kHz dip 19–32 dB deep.
- **Dynamics:** louder means brighter (positive correlation); vibrato-synchronous harmonic AM 0.97–2.5 dB.

## Decisions (and why)
- Anatomy-based synthesis, not neural or sampled: the user wants one engine where age, sex and timbre are physical settings.
- The tube replaced the formant filter as the lead engine: the side branches and length give real 4–6 kHz dips and high harmonics that the formant engine cut off.
- Never low-pass the harmonics: real singers keep clean lines to 7–8 kHz.
- Noise levels are always calibrated against the measured vowel level, on the full lyric (per-phrase calibration exploded on phrases without /s/ or /t/).
- Use Praat's measures for calibration: my own HNR estimator was about 6 dB off.
- Judge against real vocals in time-frequency (spectrograms, per-frame metrics), not just averages. The user insists on this, and averages passed while the sound was still static.
- The click test uses >4 kHz bursts at an audible level: the old 2nd-difference test flagged every onset from silence, the real singer included.

## Rejected approaches
- Neural singing (DiffSinger etc.) in M4L: not real-time in Max, and not what the user wants.
- Harmonic lowpass on the source (step A): contradicts real spectra.
- More throat-model patching to get dynamics: the stillness comes from the hand-written controls, not the tube.
- Full WORLD-style resynthesis of a real singer: the fallback only if the step below fails, since it gives up the anatomy engine.

## Known issues
- Timbre static over time (see Current state). This is the main problem.
- Baritone harmonics above 4 kHz fuzzy; woman 6–8 kHz contrast at the bottom of the real range.
- Consonants weak (t, k especially); the "d" burst is the loudest transient.
- The score builder (`build_segments2`) emits 2–7 ms SIL gaps inside phrases; `tube_ab2` hides them with grey closing, but they should be fixed at the source.
- Only 2 of 6 presets ported to the tube; reference clips don't match the target style (2 of 3 are ornamented).

## Next step
**Build the effort model, waiting for the user's "go"** (step 1, analysis, done 2026-10-31). The proposal is in `research/performance-dynamics.md`:
1. Add one effort curve per note: a quick rise, a swell peaking 35–60% through (±1–3 dB), a shorter fall, and a longer arch per phrase. Keep the final decrescendo, shorter than the crescendo.
2. Effort drives AV, Rd (brighter when higher) and aspiration together. Coupling strength is a style setting (classical ≈ +1.4 dB tilt per dB, pop ≈ 0).
3. Vowel level compensation: divide the tube's per-vowel gain out of AV.
4. Leave pitch movement alone.
- Files: new `prototype/performance.py`, `prototype/tube_ab2.py` (`build`), `voice_engine2.build_segments2` (AV step).
- Pass: note peak 30–60% through; in-note level↔tilt corr > +0.5, slope 1–1.5 (classical); baritone flux ≥ 1.27; no new clicks. Rerun `perf_analysis.py` on dry renders.
- Needs a machine with numba + Praat to render (not the claude.ai sandbox).
- **Open questions for the user:** classical vs pop brightness behaviour (or a knob); a plain a cappella reference in the target style.
- If the user still hears it as static after this, propose resynthesis from a real singer's recordings.
