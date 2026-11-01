# Speaker — Handoff

_Last updated: 2026-11-01 (S2s: brightening with loudness 4x too steep; firmness capped)_

**Start here (new chat):** the lead engine is now the full physical engine in `prototype/singer.py` (see "Next step" at the bottom and `research/engine-architecture.md`, sections S1–S3g). The formant and tube engines below are the older line, kept for reference.

## What it does
A Max for Live instrument that sings: the user writes lyrics, plays or sequences MIDI notes, and the device sings them. The voice is built from anatomy (vocal folds, throat, mouth), not samples or neural models, so age, sex and timbre are settings of one engine. Goal: organic and life-like, aiming towards realism rather than fully reaching it. It exists only as an offline Python prototype so far.

## Current state
- **Formant engine (v1, v2)**: renders lyrics and notes; 6 presets (baritone, bass, old_man, woman, old_woman, child).
  - User verdicts: v1 "way better than imagined"; v2 "not bad, still robotic".
- **Throat-tube engine (tube v2)**, current lead, test phrase "what a good day" (baritone, woman):
  - passes the measured tests against 3 real clips: clicks, clean harmonics to ~6 kHz, 4–6 kHz dips, vibrato-linked harmonic loudness, jitter/shimmer/HNR (`renders/tube_tests.json`);
  - **user verdict (spectrogram): "still not as dynamic as the real voice"**, which is correct: the timbre is static over time.
- **Performance analysis done** (`research/performance-dynamics.md`; JSON + figures in `renders/`: `perf_*`, `harm_*`). Measured on **dry** renders (the A/B mp3's reverb fakes harmonic flicker: never measure through it):
  - pitch wobble (vibrato, drift, fine jitter) is in range: leave it;
  - **harmonic mini instabilities missing:** real harmonics flicker 0.7–1 dB at 10–20 Hz, each on its own; ours 0.1–0.4 dB below 2 kHz and more in unison. Cause: `synth_tube2` per-pulse jitter/shimmer/Rd are white noise (literature: real ones are 1/f, white sounds noise-like, Aoki & Ifukube);
  - **body doesn't move with pitch:** real harmonics pulse out of step with vibrato (body/source move with a lag) and high harmonics pulse 1.5–3.4 dB; ours behaves like a fixed filter;
  - **notes never swell** (AV is a flat step per syllable) and **brightness doesn't follow loudness** (classical soprano +1.4 dB per dB; pop ≈ 0, style choice);
  - baritone flux is the lowest of all (1.03 vs real 1.27–1.69).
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
- `prototype/harm_analysis.py`: pitch-synchronous per-harmonic tracking (flicker, coherence, vibrato pulsing and phase, fixed-body slope test, gaps), with an "ideal copy" control (same pitch through a fixed body) for every real clip. `harm_figure.py` draws the figure.
- `prototype/perf_analysis.py`: numpy/scipy-only frame analysis (YIN F0, level, tilt, flux, LPC formants, steady-note segmentation, vibrato/drift/swell stats); measures our renders from the A/B mp3 and the real clips through the same reverb + mp3 to size the bias. `perf_figure.py` draws the figure.
- `research/performance-dynamics.md`: measurements, literature (effort↔tilt, note/phrase shaping, vibrato), proposed effort model, pass criteria.
- `prototype/song.py`, `song2.py`, `backing.py`, `analyze.py`: v1 song, v2 lineup, backing band, v2 analysis (`out/compare.json`).
- `renders/`: delivered mp3s, spectrograms (`tube2_vs_real_spectrogram.png` = real vs every engine, same zoom), test JSONs.
- Run:
  1. `pip install -r prototype/requirements.txt` (+ ffmpeg), then `tools/fetch_reference_sounds.sh` (MTG sms-tools clips, pinned commit; falls back to a git fetch if raw.githubusercontent is blocked).
     - claude.ai cloud sandbox: pypi.org + files.pythonhosted.org are allowed (user setting), but pip skips the proxy for them; install with `NO_PROXY=localhost,127.0.0.1 no_proxy=localhost,127.0.0.1 pip install --break-system-packages numba praat-parselmouth`.
  2. From `prototype/`: `python3 song2.py` (makes `out/dry_*.npy`), `python3 tube_ab.py`, `python3 tube_ab2.py`, `python3 tube_tests.py`.
  3. A first run of `tube_ab2.py` fits shapes for about 5 min; after that they come from the cache.

## Key reference numbers (3 real clips: soprano E4, female pop, male Indian classical)
- **Irregularity:** jitter 0.25–0.99 %, shimmer 1.7–6.1 %, HNR 18.8–27 dB.
- **Spectrum:** 8–16 kHz band 28–33 dB below the loudest band; harmonic lines to 7–8 kHz; 4–6 kHz dip 19–32 dB deep.
- **Dynamics:** louder means brighter (positive correlation); vibrato-synchronous harmonic AM 0.97–2.5 dB.

## Decisions (and why)
- Brightness follows loudness through a knob, and the engine targets every style through settings (user, 2026-10-31).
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
**Full physical engine, user said "go" (2026-11-01).** Design: `research/engine-architecture.md`. Audit (parts 1 + 2): `research/anatomy-audit.md`. The user excluded microphone modelling and breath intakes.
- Branched time-domain transmission line (not Kelly-Lochbaum): walls, losses, radiation from lip area, subglottal tract, nasal tract + sinuses, piriform/valleculae/ventricle/interdental branches.
- Body-cover folds with muscle rules, interactive flow from lung pressure, chink, flow-driven noise.
- Articulator model; 3D layer (multimodal vs 2D mesh vs precomputed, chosen in S5).
- Stages S1-S8 with fixed pass criteria. Listening after S2, S3 and S5.
- VocalTractLab is GPL-3.0: only a local measurement reference, never copied.
- **S1 acoustic core done** (see the S1 status in engine-architecture.md): closed-lips 194 Hz (was 974), closed-glottis bandwidths in the measured range (were 3-5x too wide), subglottal Sg1-2 validated on women, piriform zeros. Open: back-vowel F2 bandwidths, Sg3, nasal damping.
- S2a done (2026-11-01): IF72/Birkholz two-mass folds + nonlinear interactive flow + lungs in the S1 network; results table in research/engine-architecture.md (S2a status). Fails: F0 does not rise with pressure; flows look ~2x high; pressed CQ too low.
- S2b first pass done: body-cover + Titze & Story 2002 rules + Titze 2002 pressures (constants from pyLeTalker 0.1.0, GPL-2, used as reference only). Measured MRI /a/ epilarynx matters a lot (STORY96_AA). Fails: F0 falls with pressure, amplitude grows ~linearly, narrow TA/LCA range. See engine-architecture.md S2b status.
- Done: dynamic bowing strain (F0 now rises a little with pressure), triangular glottis in the body-cover model (brightness into the VocalSet range), motor-unit ripple (mu_pool.py: jitter 0.29 %, fine pitch 1.4 cents, both in range). Preview A/B sent: renders/s2b_preview.mp3 vs s2b_preview_steady.mp3.
- User on s2b_preview: rhythm better but rough ('like someone who can't sing'). Cause: TA tension ripple (shimmer 3.7 % from TA alone). With measured firing rates (~24/s, Luschei 1999) it gets worse, so tissue smoothing is missing: Kelvin time constants (Hunter 2004 PMC1550351 / Titze & Hunter 2007 PMC6371396 - PMC captcha) and the fold model's oversensitivity.
- Fixed with the user's PDFs (Hunter 2004, Titze & Hunter 2007): Kelvin-cascade twitch (TA peak 19 ms) + measured motor-unit counts (Santo Neto & Marques 2008). s2b_preview2: jitter 0.24 %, shimmer 2.8 %, HNR 27 dB, flicker near the VocalSet low end.
- S2c done: singer.py = pitch map + pitch-shift reflex (0.13 s delay). In tune within 2 cents; within-note spread narrower than VocalSet. Render renders/s2c_singer.mp3.
- S2d: five-muscle posture (posture.py) + bowing fold in slices (tri=2) + singer in posture mode (LCA=IA=0.5). Buzz source bands now inside or near VocalSet except 1-1.5 kHz and 3-4 kHz (tract). renders/s2d_singer.mp3. Audit: research/audit-2026-11-01.md.
- S2e/S2f: tissue stiffening (Story & Titze 1995), loudness ear + per-note feed-forward + voice-range pressure cap in singer.py. renders/s2g_singer.mp3: in tune, even loudness and timbre, top band brightening per dB in the VocalSet range.
- Clicks fixed (70 ms transitions). S3 tier 1 (vt_model.py: Story 1996 MRI vowels -> mean + 2 modes; singer lower tract per Mainka 2015). Moving tract in singer.sing. s3a_singer_aa.mp3; s3b_vowels.mp3 (/i/ fails).
- S3b: buzz (closure snap, calibrated vs VocalSet) and kazoo (weak F1) trade off through adduction; current fold mechanics cannot give long contact without snap; F0 ceiling ~175 Hz (/i/ ~115 Hz). Stable baseline renders/s3e_aa.mp3.
- S3c: published TBCM implemented (tri=3) - not better than the slice model; kept for comparison. Pitch range opened with the Titze & Story strain rule (/a/ 128-333 Hz). Per-note breath->pitch compensation. s3f_aa.mp3 (in tune, snap in range), s3f_vowels.mp3 (/i/ -41 cents, spikes at /i/ transitions).
- S3e (commit 5aad57c): /i/ fixed at the source. The 1996 MRI /i/ (0.094 cm² constriction) acted as a near-fricative and halved the glottal flow. Now: Story 2008 shapes (`out/story08_vowels.npy`, taken from the TBCM code's `getMaleVocalTract_Story2008.m`), a joint PCA over both sessions, and per-vowel session by formant match to VocalSet (/a/ from 1996; e ('ey'), i, o, u from 2002). `vt_model.sung(name)`. Pitch-map cache now keyed by a shape hash (it was reusing stale maps). s3f_vowels: a/e/i/o/u within 8 cents, snap 3.7.
- S3f (commit 7909d9b): phrase onset/release breath ramps, pre-phonatory adduction from `BREATH` posture (`rules(..., add=)`). User heard all 5 vowels (s3g_vowels_check.mp3) but heard a click on note starts (voice rise 22 ms; VocalSet male −30 → −6 dB 51/119/260/524 ms, p10/25/50/75).
- S3g (see engine-architecture.md S3g; probes in `prototype/s3g_soft.py`):
  - bug fixed: the 1 kHz wall-friction resistance also acted on the mean airflow, holding ~4 cmH₂O above the glottis in breathy settings. Now split per branch (`phys_glottis.DC_FC`, `_rdc`): sound keeps the S1 loss, mean flow gets Poiseuille/Blasius friction. Small-motion threshold at 1 mm half-gap 20 → 5.5 cmH₂O; level range threshold → 7 cmH₂O ~44 dB (was ~10);
  - singer: adduction leads (`ADD_ONSET` 0.12 s), breath ramps through threshold (`ONSET` 0.45 s); pitch reflex held during the onset ramp. Pitch-map cache key carries `ENGINE_TAG`;
  - renders/s3g_aa.mp3, s3g_vowels.mp3, A/B s3g_onset_ab.mp3 (old vowels → new): onset −36 → −6 dB in 60–70 ms (was 30), all notes within 6 cents, snap aa 5.3 (max 6.7), vowels 3.7 (max 6.1). **Waiting for the user's listening verdict.**
- **S2h (user: "do S2", 2026-11-01; see engine-architecture.md S2h, `prototype/s2_suite.py`):** S2 re-audited on the singer's real fold configuration with human flow references (PMC10497319, PMC3539821). The too-large swing is the lax singer posture (TA 0.2); TA 0.4 matches human flows in steady tones, but firm postures **lock up** (contact 1.0, tiny flutter, dead pockets) and the singer goes semitones off in phrases. Singer still uses LCA/IA 0.5, TA 0.2.
- **S2i/S2j (engine-architecture.md):** collision stiffness scaled to measured contact pressure (`singer.COLK` 0.03; was 8–26× too hard), which lowered the pitch floor (149 → 113 Hz), lengthened contact (CQ ~0.4) and gave human flows at TA 0.2; gentle firmness schedule TA 0.12 / 0.20 / 0.30 at 3.5 / 7 / 10 cmH₂O (`TA_SCHED`, Zhang 2015). Singer options: `sing(vib_rate=, vib_cents=)` (CT vibrato, expected by the reflex), `SUNG_KW` (larynx drop, hypopharynx widening). User on S2i tests: vibrato and open throat better, kazoo remains. Renders s2j_*.mp3. **Waiting for the user's listening verdict.**
- **S2k (engine-architecture.md S2k):** user located the kazoo at 5.2–6.6 kHz and ~12 kHz; measured 17–26 dB above VocalSet male /a/. LCA back to 0.5 (0.6 closed the posterior gap, +10 dB HF); firmness TA 0.12 / 0.27 / 0.33. The soft measured-pressure collision adds 12–20 dB HF; the hard one matches the HF but bounces (pitch floor, contact pressure). Cause: the fold moves as one shape, so contact can't be local.
- **S2l (engine-architecture.md S2l):** sectioned fold built (`tri = 4`, singer `TRI`; same first mode as the one-shape fold, local contact) and sqrt(f) viscous/thermal wall losses above 1.5 kHz (`HF_FC`, `HF_MULT`). In the phrase the kazoo bands improved 2–6 dB but are still 9–22 dB above VocalSet (5.2–6.6 kHz −40 vs −50; 11–13 kHz −36 vs −58). Renders s2l_aa_*.mp3.
- **S2m:** user on s2l: same or slightly less kazoo, nothing worse. Closure speed checked against DeJonckere & Lebacq 2020: our collision/peak ratio 0.45 is inside the real spread at this loudness, so not the cause (`prototype/s2_collision_speed.py`). The excess is a broad tilt above ~2 kHz.
- **S2n:** source vs tract separated (`s2_source_check.py`, `s2_lf_through_tract.py`): an LF source through our tract is near VocalSet (9–13 kHz +6–9 dB: piriform / S5); our fold source is 12–20 dB brighter at 4–13 kHz: ~9–13 dB from a closure sharper than LF's return phase, ~10–15 dB from tract feedback on the glottal flow.
- **S2o:** LF source through our tract (`renders/s2n_lf_through_tract.mp3`): 5.2–6.6 kHz at the singers' level, ~12 kHz still +12 dB (tract, S5). Tract feedback on the glottal flow is set by the epilarynx width (MRI 0.2–0.5 cm²: +10…16 dB; 1 cm²: +6…7): real physics ("twang"), so epilarynx width becomes a singer-type setting. **Waiting for the user's verdict on the listening test.**
- **Routine-1 audit (evening):** `research/routine1-2026-11-01b.md`. **S2p:** loss fixes moved into `phys_tract` (one model for singing and diagnostics); S1 rerun on the MRI vowels (`s1_suite_mri.py`: F2 BW 38 → 46 Hz; fails: closed lips 213 Hz, open-glottis F1 falls 12 %); S2 rerun on the singer's config (`s2_suite.py`: flows, contact, threshold pass; TA ≥ 0.4 silent at 7 cmH₂O); VocalSet loud vs quiet frames differ ≤ 3 dB above 4 kHz, so the kazoo is not a loudness mismatch. User: "diag cut both" (−9 dB at 5.2–6.6 kHz and −11 dB at 10–13.5 kHz) is least kazoo.
- **S2q:** contact-pressure target corrected to in-vivo values (1.0 / 1.8 / 3.8 kPa soft / normal / loud, Díaz-Cádiz 2019; the engine's 0.5–2.4 kPa is mostly inside). Contact damping and the in-vivo contact law tested: neither is the cause of the 5.2–6.6 kHz excess (in-vivo law option kept as `colk < 0`, not used).
- **S2r (engine-architecture.md S2r):** layered cover built (`tri = 5`, 5 layers per section; singer `TRI = 5.0`). Kazoo bands down 6–10 dB in the phrase (5.2–6.6 and 6.6–9 kHz now in the VocalSet range; 11–13 kHz −45 vs −58); firm postures oscillate again. New: closure spikes and period doubling at swell peaks (probably under-damped vertical modes). Renders s2r_aa_*.mp3. **Waiting for the user's verdict.**
- **S2s:** user on s2r: kazoo better, glitches sparse but audible, louder → kazoo returns. Measured: brightening ~1.1 dB per dB of level vs VocalSet 0.26. Cover viscosity tested, no effect, removed. Glitches = period doubling with firm TA at low CT; firmness capped at TA 0.27. Renders s2s_soft / normal / loud: soft inside the VocalSet range, normal still spiky. **Waiting for the user's comparison.**
- **NEXT (proposed):** why the closure sharpens with amplitude ~4× faster than in singers (the main remaining kazoo cause); the normal-level spikes; then S5 for ~12 kHz.
- Still open from S3g: no breathy regime at 1.5–2 mm with the MRI epilarynx; onset at the fast end of VocalSet; subglottal mean-flow resistance ~0; note-change pitch pulls (19 % of the vowel phrase > 25 cents off).
- **Then:** articulator controls (S3). Jaw, tongue (q1/q2), lips (aperture + protrusion → per-vowel tract length, needs a moving grid; the phrase now uses the vowels' mean length), larynx height, tongue/hyoid pull on CT (real /i/ is +4–5 % in pitch over /a/; ours −3.6 %), and formant tuning so F1 avoids harmonics (fixes the +1 semitone blip at i→o). After that, S4 consonants (lyrics), S5 3D/HF losses (4 kHz excess), S6 performance/styles, S7, S8 C++/M4L.
- Other open items: raw /i/, /u/ output 12–15 dB below /a/ at equal effort (singers ~0 dB; the loudness plan covers 6 dB); F2 too strong relative to F1 (kazoo); brightness knob. Push only when the user agrees.
- Reference data: run `tools/fetch_references.sh` (VocalSet subset from tools/vocalset_selection.txt, now including the male straight scales on all five vowels used for the S3e level/formant checks). The /tmp/mbvf copy of the Zañartu code may be gone in a new container.
- Earlier: aspiration (turbulence) noise for independent harmonic flicker; posture-based adduction (Titze & Hunter 2007 now available); amplitude still ~linear with pressure. User heard s2a_preview.mp3 (2026-11-01): definitely better, more lifelike; onsets/offsets have something real. Problems: vibration too uniform/mathematical in rhythm (no fluctuation sources yet); swells too fast/too deep (preview envelope 3->10->3 cmH2O over 1.6 s, a test signal, not singer-like); brightness over the top (check absolute tilt vs VocalSet; abrupt two-mass closure and the old wide epilarynx are suspects).
- Step-1 1/f patch (tube_engine3) is an F-type stand-in; it is removed once S2 produces flicker physically.
