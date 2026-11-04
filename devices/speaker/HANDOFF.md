# Speaker — Handoff

_Last updated: 2026-11-04 night, amended 04:40 (branch `stage-b`, pushed). Written for a fresh chat. Latest audit:
`research/routine1-2026-11-04.md`. **Next step: articulator kinematics + jaw from rtMRI (proposed, not approved).**_

## Start of a new chat (checklist)
1. Clone `mgrigonis0/Speaker`, `git checkout stage-b` (shallow clone: `git fetch --depth=1 origin stage-b && git checkout
   -b stage-b FETCH_HEAD`).
2. Read `CONVENTIONS.md` (above all "The organism principle"), this file, `research/routine1-2026-11-04.md`, then
   `research/m10-consonant-kinematics-2026-11-04.md` and `research/m8-stop-organs-2026-11-04.md`.
3. Data (not in git): `bash tools/fetch_phase_data.sh` (NUS-48E, VocalSet, GTSinger, Ruthven, Mainka, Dresden, Whisper;
   hosts in `research/access.md`); rtMRI: `pip install remotezip; python3 tools/fetch_usc75.py` (figshare, reachable).
4. Propose the next step to the user and wait for "go". Keep messages short.

## What it is
A Max for Live instrument that sings (lyrics + MIDI → voice), modelled as **one human body** (lungs, folds, larynx,
tract, tongue, lips, velum, nose; **no jaw yet**) whose parts interact. Offline Python / numba prototype only
(`devices/speaker/prototype/`). Test line: the man's "Row, row, row your boat, gently down the stream".

## Current state
- **User's verdict (2026-11-04):** consonants "not as harsh, but not near how real consonants sound"; earlier "organs
  spasming", "cuts plus the click". Words still not clear.
- **Cause found, not fixed (M10):** tongue tip travels up to 4.9 cm at ~240 cm/s per consonant (real ~1–1.5 cm,
  ~15–25 cm/s, rtMRI estimate; dorsum 5–9 cm/s, Ostry & Munhall 1985). Vowel fits park the tip at the fit's lower limit
  (tip y 2.10 = mu − 5 sd, `g_vowels.fit`) in aa / eh / oo / ah / aw; consonant gestures last `CV_TRANS` 35 ms (real
  ~100 ms); no jaw shares the movement.
- **All built parts ON by default** (each switch: env var, `=0` / `old` turns it off):
  - velum membrane `SPEAKER_VEL` (Dang 2016, published numbers; voice bar; /b/ closure ~16 dB too loud);
  - jet source `SPEAKER_JET_AD` 0.19 / `SPEAKER_JET_AQ` 0.10 (option B, fitted on men's s / f, validated sh z dh 2–7 dB;
    centroids of s / sh / z wrong; `OBS_RAMP` 0.4 hand-picked);
  - continuous cell areas `SPEAKER_AREA` (`score.frame_areas`; fixed a grid flip, improved vowels and pitch);
  - stop organs (`score.py`): fold timing `SPEAKER_GLOT` (peak 10 ms before release, `GL_READD` 0.05 s fitted to the
    singers' /t/ VOT 47 ms; /k/ inside, /p/ 57–65 vs 24 ms fails), release rate `SPEAKER_REL` (100 / 25 cm²/s, Massey from
    Fujimura; no effect at 10 ms control), velum shut through oral stops `SPEAKER_VELSHUT`.
  - Off: `SPEAKER_JETFC` (faster jet state, no effect), `SPEAKER_CPS` (control rate; 500 gives real bursts but breaks
    pitch / loudness), `SPEAKER_CVT` (gesture time test).
- **Gate** (`renders/gate_last.json`, 645 s): 23 pass / 11 fail / 6 regressed. Better than before (vowel worst error
  9.4 % pass, lyric pitch 14.6 cents pass); worse: PH 5.7 clicks 2 → 23 (cause not isolated), VC buzz 19.7 dB.
- Row line: 8 strong HF impulses (was 12), consonant measures inside the men's IQR 36 / 90; render
  `renders/judge_harness_all1.mp3`, figures `research/fig/harness_all1_*.png`.

## Structure (`devices/speaker/prototype/`)
- Body / physics: `phys_tract.py` (1D network), `phys_glottis.py` (`simulate_bcm_chunk`: folds, network, velum membrane
  `mem`, jet source `jetc`), `posture.py`, `glottis_posture.py`, `mu_pool.py`.
- Geometry: `g_anatomy.py` (Ruthven rt-MRI walls), `g_tongue.py`, `g_tract.py` (outline → areas, lip tube), `g_vowels.py`
  (vowel fits, limits mu ± 5 sd), `g_vowels_more.py`, `g_cons.py` (consonant places).
- Control: `score.py` (one score: vowels, consonant overlays, larynx abduction, velum, stop organs), `singer.py` (reflexes,
  breath, chunked simulation; `PROBE` for network snapshots), `shipping.py`.
- Measures / judges: `gate.py`, `judge.py`, `judge_words.py`, `spectro_compare.py` (ours vs NUS men per consonant + per
  word spectrograms), `m4` consonant reference, `m5` release from audio, `m6` velum check, `m7` jet calibration, `m8`
  singers' VOT, `m9` VOT fit. NUS labels need `m4_consonant_reference.label_scale` (clock 44100 / 44000).

## Decisions (and why)
- One body, data and physics first; every new number declared (measured / published / hand-picked / calibration).
- Stop releases are found in the audio, not from NUS labels (labels misplace bursts by 20–40 ms).
- Jet source = option B (user-approved): statistical, driven by the body's jet speed v = Q / A, p ∝ ρv²(v/c) (obstacle) or
  ρv²(v/c)² (free jet), capped at the lung-pressure Bernoulli speed (mean flow lags at closures).
- Velum is a vibrating membrane, not a leak (Dang 2016: no residual port).
- Background renders die when a turn ends: wait for them inside the turn.

## Rejected approaches (do not re-propose)
- Random-noise frication rules tuned blind (heard as static); Wilde-style fricative calibration.
- Unattenuated wall radiation (vowels darker, clicks). Birkholz & Zhang 2025 has a validated wall model but needs its FEM
  radiation filter (their ref. [25], unread).
- Driving consonants from measured event shapes (an add-on, not the body).
- Fixing clicks by finer chunks, slower `CV_TRANS` alone, area-grid smoothing alone, or a faster jet state: tested, no gain.
- Single-number acceptance; patch chains (the click chain hit five attempts).

## Known issues
- Articulator kinematics (above); no jaw. /p/ VOT too long; bursts 10–20 dB weak at 10 ms control.
- Closures are full-band silent where real ones keep a voice bar / breath (wall path, tissue: no data used yet).
- s / sh / z spectra (front-of-mouth geometry); /ð/ ~7 dB loud; /b/ closure too loud with the velum.
- Glottal aspiration is still a filtered-noise stand-in; ring 2.5–4 kHz ~5 dB weak; no sex scaling.
- Unverified (summariser-read): Massey rates, Löfqvist / Ridouane timing, Birkholz values. rtMRI numbers eyeballed.

## Next step (propose, then wait for "go")
State after this handoff was written (same night): **M11 built and ON (`SPEAKER_KIN`)**: gestures at tissue speed from
the rtMRI (0.189 / 0.237 s, fixed overlay order, contact anchored on the singers' closure times); user: "improvement!
they glide … no artifacts like there used to be", but "mostly all of the consonants have the clicks". Notes:
`research/m10-consonant-kinematics-2026-11-04.md` (M11-M13).
1. **Contact element for closures** (M13): 40-120 cm^3/s flows through every "closed" stop (the 0.01 cm^2 floor is a hole
   for the 1D solver), so pressure does not build and the release is a bare tick (real releases keep 56-80 % of their
   energy after the first 4 ms, ours 27-39 %). A smaller floor is unstable. Build a boundary that blocks flow while the
   walls touch and opens continuously as they part (like the fold contact), in `phys_glottis.simulate_bcm_chunk`; then
   re-measure the release shape (M12 metric) and listen.
2. Jaw (anatomy) and vowel tongue-tip rests; the speed/time data are in `renders/m11_rtmri_kinematics.json`.
3. Sub-chunk release timing, /p/ VOT, voiced-release frication, wall radiation if ref. [25] is readable.
