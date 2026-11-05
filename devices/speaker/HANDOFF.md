# Speaker — Handoff

_Last updated: 2026-11-05 (branch `stage-b`): K0.2-K0.4 second pass (M18) done, awaiting a user decision — see "Next step". Previous: 2026-11-04 ~20:30. Written for a fresh chat. Latest audit: `research/routine1-2026-11-04.md`
(written before M11–M14; read `research/m10-consonant-kinematics-2026-11-04.md` and `research/m14-contact-element-2026-11-04.md`)._

## Start of a new chat (checklist)
1. Clone `mgrigonis0/Speaker`, `git checkout stage-b` (shallow clone: `git fetch --depth=1 origin stage-b && git checkout
   -b stage-b FETCH_HEAD`).
2. Read `CONVENTIONS.md` (above all "The organism principle", the body map and the two-patch limit), this file,
   **`research/BODY-MAP.md`**, then
   `research/m10-consonant-kinematics-2026-11-04.md` (M10–M13), `research/routine1-2026-11-04.md`,
   `research/m8-stop-organs-2026-11-04.md`, `research/m14-contact-element-2026-11-04.md`, `research/routine2-2026-11-04.md`,
   `research/routine1-2026-11-04b-plan-check.md`, `research/plan-consonant-releases-2026-11-04.md` (with its Results).
   Tools added 2026-11-04: `m14_contact_check.py` (seal + release shape), `m15_release_hf.py` (release HF vs singers / VTL),
   `m15_dbg_render.py` (per-sample record), VocalTractLab yardstick `tools/vtl/README.md`.
3. Data (not in git): `bash tools/fetch_phase_data.sh` (NUS-48E, VocalSet, GTSinger, Ruthven, Mainka, Dresden, Whisper;
   hosts in `research/access.md`); rtMRI: `pip install --break-system-packages remotezip; python3 tools/fetch_usc75.py`.
4. Propose the next step below to the user and wait for "go". Keep messages short. Renders take ~4–5 min, the gate ~9–11
   min: run them in the foreground of the turn (background jobs die when a turn ends).

## What it is
A Max for Live instrument that sings (lyrics + MIDI → voice), modelled as **one human body** (lungs, folds, larynx,
tract, tongue, lips, velum, nose; **no jaw yet**) whose parts interact. Offline Python / numba prototype only
(`devices/speaker/prototype/`). Test line: the man's "Row, row, row your boat, gently down the stream".

## Current state
- **M14 contact element built (2026-11-04), switch `SPEAKER_CONTACT=1`, default OFF; waiting on a decision.** Closures now
  seal: flow at the contact boundaries 0 exactly (was 53–142 cm³/s), pressure behind t / d 4.5–7.7 cmH₂O (lung 5.7). But the
  releases got worse: physical bursts (t: peak 3.75 kHz) ~20 dB stronger, with almost no hiss after them, because the jet
  source's speed comes from the 5 Hz mean flow, which is ~0 after a real seal and lags ~30 ms (release share .96–1.0 vs real
  .24–.38; clicks 7 → 24). Pitch unchanged. Proposed next (user to decide): jet speed from the pressure drop across the
  constriction (Bernoulli). Full numbers: `research/m14-contact-element-2026-11-04.md`. Gate not re-run (default
  behaviour unchanged: contact off).
- **User, latest render `renders/judge_harness_kin2.mp3`:** "improvement! they glide … no artifacts like there used to
  be", but "mostly all of the consonants have the clicks, like an unpleasant artifact". Words still not clear.
- **Why the clicks (measured, M12–M13):** every remaining strong HF impulse sits at a stop release and stays with the jet
  source off. Real releases keep 56–81 % of their > 2 kHz energy after the first 4 ms (NUS men, 50–60 tokens per stop);
  ours 27–39 %: a bare tick. Inside the network, 40–120 cm³/s still flows through every "closed" stop: the closure floor
  (`singer.A_CLOSED` 0.01 cm²) is a hole for the 1D solver, so pressure behind voiced stops stays at 2–3 cmH₂O (lung
  5.7) and the release has little to release. A smaller floor (`SPEAKER_SEAL=1`, 1e-4) cut the flow only to 36–60 cm³/s
  (mostly oscillating acoustic flow through the inertance) and went unstable (304 cmH₂O spikes): off.
- **Built and ON by default** (env var; `=0` / `old` turns it off):
  - `SPEAKER_KIN` (`score.py`, M11): consonant gestures at tissue speed measured on rtMRI (USC 75-speaker, 3 men, all VCV
    lists: into a closure 96 ms 10–90 %, out 120 ms → min-jerk 0.189 / 0.237 s, glides too); in a cluster the next
    gesture starts at the previous hold's end (floor `CV_TRANS`); overlays in a fixed order (closures last, then onset;
    lips: narrowest wins); contact anchored on the singers' closure times by bisection on the geometry (`A_CONTACT` 0.01).
    Tongue tip peak 240 → 42 cm/s.
  - `SPEAKER_VEL` velum membrane (Dang 2016, published; /b/ closure ~16 dB too loud).
  - `SPEAKER_JET_AD` 0.19 / `SPEAKER_JET_AQ` 0.10 jet source (option B; fitted on men's s / f, sh z dh within 2–7 dB;
    s / sh / z centroids wrong; `OBS_RAMP` 0.4 hand-picked; jet speed from the < 5 Hz mean flow, capped at the
    lung-pressure Bernoulli speed).
  - `SPEAKER_AREA` continuous cell areas (`score.frame_areas`).
  - Stop organs: `SPEAKER_GLOT` (folds widest 10 ms before release, `GL_READD` 0.05 s fitted to singers' /t/ VOT 47 ms;
    /k/ inside, **/p/ 57–65 vs 24 ms fails**), `SPEAKER_REL` (release 100 / 25 cm²/s, no effect at 10 ms control),
    `SPEAKER_VELSHUT` (velum shut through oral stops).
  - Off (tested, no gain): `SPEAKER_JETFC` (faster jet state: helps /t/, not b / d, pitch snap worse), `SPEAKER_CPS`
    (control rate; 500 gives real bursts, breaks pitch / loudness), `SPEAKER_CVT`, `SPEAKER_SEAL`.
- **Gate** (`renders/gate_last.json`, 2026-11-04 03:55, everything above on): 23 pass / 11 fail / 6 regressed vs the old
  baseline. Fails: lyric clicks 45 (was 89 before KIN), lyric snap 9.3, PH 5.7 clicks 23 / snap 8.9, PH 10 clicks 9 /
  snap 8.4, VC 100 Hz buzz 19.7 dB, vowel bands outside IQR 13, N1 319 Hz, piriform 3973 Hz, LT does not run. Passing:
  vowel worst formant error 9.1 %, lyric pitch 13.6 cents.

## Structure (`devices/speaker/prototype/`)
- Body / physics: `phys_tract.py` (1D network; Borda–Carnot loss `KIN_LOSS`, `KIN_A0` / `KIN_A`), `phys_glottis.py`
  (`simulate_bcm_chunk`: folds with contact, network, velum membrane `mem`, jet source `jetc`; `A_SHUT` 0.02),
  `posture.py`, `glottis_posture.py`, `mu_pool.py`.
- Geometry: `g_anatomy.py` (Ruthven rt-MRI walls), `g_tongue.py`, `g_tract.py` (outline → areas, lip tube), `g_vowels.py`
  (vowel fits, limits mu ± 5 sd), `g_vowels_more.py`, `g_cons.py` (consonant places, virtual targets beyond the wall).
- Control: `score.py` (one score: vowels, consonant overlays, larynx abduction, velum, stop organs, M11 kinematics),
  `singer.py` (reflexes, breath, chunked simulation; closure floor `A_CLOSED`; `PROBE` = per-chunk network snapshots),
  `shipping.py`.
- Measures: `gate.py`, `judge.py`, `judge_words.py`, `spectro_compare.py --tag X` (render + ours vs NUS men per
  consonant + per-word spectrograms → `research/fig/harness_X_*.png`), `m4` consonant reference (NUS label clock fix
  `label_scale`), `m5` release from audio, `m6` velum, `m7` jet calibration, `m8` singers' VOT, `m9` VOT fit, `m11`
  rtMRI kinematics (`renders/m11_rtmri_kinematics.json`). Click counter: `click_count.py TAG` (HF > 3 kHz 1 ms frames > 18 dB
  over the local median). Release-shape metric (M12): share of > 2 kHz energy in the
  first 4 ms of the 12 ms after the release found by `m5_release_reference.release`.

## Decisions (and why)
- One body, data and physics first; every new number declared (measured / published / hand-picked / calibration).
- Articulator timing comes from tissue data (rtMRI), not from hand-picked transition times: the "organs spasming" was the
  tongue moving ~10× faster than tissue.
- Stop releases are found in the audio, not from NUS labels (labels misplace bursts by 20–40 ms).
- Jet source = option B (user-approved): statistical, driven by the body's jet speed (p ∝ ρv²(v/c) obstacle,
  ρv²(v/c)² free jet).
- Velum is a vibrating membrane, not a leak (Dang 2016).

## Rejected approaches (do not re-propose)
- Random-noise frication rules tuned blind (heard as static); Wilde-style fricative calibration.
- Unattenuated wall radiation (vowels darker, clicks). Birkholz & Zhang 2025 has a validated wall model but needs its FEM
  radiation filter (their ref. [25], unread).
- Driving consonants from measured event shapes (an add-on, not the body).
- For the clicks: finer chunks, slower `CV_TRANS` alone, area-grid smoothing, a faster jet state, a smaller closure floor
  (all tested, no gain or unstable). The click chain is far past the two-patch limit: next fix must be the contact model.
- Single-number acceptance; patch chains.

## Known issues
- **Releases carry 20-35 dB too much energy at 10-20 kHz** vs singers and VocalTractLab, seal or not (M15,
  `prototype/m15_release_hf.py`, `renders/m15_release_hf.json`): the tube in front of a release rings at 14-18 kHz. Most
  likely the physical content of the user's "clicks". **Test 1 (continuing the sqrt(f) losses above 8 kHz, `SPEAKER_HFX=1`,
  off): no effect (< 2 dB)** — not a friction problem; the real damping above 8 kHz is outside the 1D tube (S5). Next:
  research + plan for approval (plan doc "Test 1").
- **Velum membrane (Dang 2016) has no static support:** behind a sealed closure it bulges 2-14 cm³ and vents the oral pressure
  into the nose (flows up to 480 cm³/s); a raised velum pressed on the pharyngeal wall cannot. Fix belongs to "finish B".
- **Jet source law:** our option B is ρv²(v/c) (∝ v³) without the published sqrt(A) factor (Birkholz 2014 / Stevens 1998:
  p_s = G |v|³ sqrt(A)), which quietens the hiss at tiny openings. Not changed (user-approved law); a decision if needed.
- **Click counter caveat:** `click_count.py` counts impulses relative to the local median of a peak-normalised file; one huge
  spike lowers the whole file and the count drops (rs1: 1). Read it with the release levels (M5) and M15, never alone.
- Seal + 500 Hz jet + per-sample release are built but OFF (`SPEAKER_CONTACT=1`, `SPEAKER_JETFC=500`; `SPEAKER_RELTIME`
  acts with the seal); `SPEAKER_IMPBC` (implicit Borda-Carnot everywhere) off, no effect; numba bakes it at compile time.
- Closures leak (above). No jaw; vowel tongue-tip rests sit at the fit limit in aa / eh / oo / ah / aw (the Ruthven-posture
  conditional mean keeps the /a/ tip low too, so the fit is not the only cause).
- /p/ VOT too long; voiced releases (b, d) make no post-release noise; bursts weak at 10 ms control.
- s / sh / z spectra (front-of-mouth geometry); /ð/ ~7 dB loud; /b/ closure too loud with the velum.
- Glottal aspiration is a filtered-noise stand-in; ring 2.5–4 kHz ~5 dB weak; no sex scaling; speech (not singing)
  kinematics.
- Verified 2026-11-04: Massey 1994 release rates (100 / 25 cm²/s, §2.3 / §2.6, from Fujimura) and the Birkholz 2014 source
  law (text read via the fetch tool; the PDF host is blocked for the shell). Still unverified (summariser-read): Löfqvist /
  Ridouane timing, other Birkholz values. rtMRI kinematics measured on
  3 men with a simple edge tracker (2.4 mm pixels, 12 ms frames).

## Next step (propose, then wait for "go")
**Stage K — consonant body: APPROVED (user "go", 2026-11-04 22:46); plan `research/plan-stage-k-2026-11-04.md`.**
Criteria from real singers only (K-a words ≥ 0.8 × singers, user 22:53); VocalTractLab dropped as a yardstick (K0.1 showed
it spikier than ours, words 0.22 vs ours 0.33, its clean 10-20 kHz = a 12 kHz output filter).
Done: K0.1 (`research/m16-k01-vtl-edges-2026-11-04.md`, `prototype/m16_edges.py`), K0.2-K0.4 first pass
(`research/m17-rtmri-body-2026-11-04.md`: velum still under pressure; jaw ~40 % of /t d/ after /a/; line measures invalid).
**2026-11-05 (M18, `research/m18-rtmri-edges-2026-11-05.md`):** M17 is invalid. Edge / intensity-deficit measures
(`prototype/m18_rtmri_edges.py`, per-man checks `m18_summary.py`) are right on sub004 but fail in most men; USC audio
lags its video ~67 ms (corrected per file). Routine 2 recommendation, **awaiting the user**: jaw from EMA (find an open
set with a lower-incisor sensor), cavity expansion from Rothenberg 1968 (published), rtMRI only for a velum bound after
an eye check of the large-movement tokens; then K0.5 / K0.7 (3D volumes already fetched for 35 men: ala asa asha afa
atha r1 → `/home/claude/data/usc75_3d`, re-fetch with `remotezip` from figshare 26420580 if wiped; teeth are dark like air).
**M19 (`research/m19-mocha-jaw-2026-11-05.md`):** jaw from EMA (MOCHA msak0, one man; user upload, non-commercial
licence): jaw share of closures 10-30 %, vowel / consonant jaw positions; tip into closure 50 ms vs M11 96 ms (open).
**NEXT STEP — APPROVED (user "go", 2026-11-05 02:46): the release chain, with data in hand** (Stage K re-ordered: K1.2
seal, K3.8 published jet law, K1.3 velum held, K1.6 glottal timing, K2.7 expansion first; jaw K1.1 after; K4 decision
after). Judged on: Whisper words (K-a ≥ 0.8 × singers, both lines), release spikes / shape / level (K-b, K-c), voiced
share (K-d), fricatives (K-e), VOT (K-f), gate (K-j), render time (K-k); spectrograms vs singers; then the user listens
against `renders/judge_harness_kin2.mp3`.
**Known blocker, read before building** (`research/plan-consonant-releases-2026-11-04.md` Results + Test 1, M14, M15):
on 11-04 the seal + 500 Hz jet + per-sample release (rs1) made releases **+11..+44 dB re vowel** (singers −13..−6),
share .73-1.0, and the 1D front cavity rings at 14-18 kHz (20-35 dB over singers, seal or not; wider sqrt(f) losses: no
effect). Re-running parts 1-2 as before will fail the same way.
**DONE 2026-11-05 (M20, `research/m20-tube-release-2026-11-05.md`):** bench + per-sample singer record. The clicks come from
how closures are represented in time (sealed: closed cells' volume path ahead of the opening; default: leak floor +
per-chunk area jumps of near-closed cells in holds), not from release physics. Two patches tried and reverted.
**Proposed next (user decision):** one designed change, "closures per sample" (contact geometry, gap, cell volume and the
near-closed cells' areas per sample from one articulator state), bench criteria first, then the line + audition.
**Was the first sub-step:** the cheapest discriminating case — a minimal tube (straight
tract, one constriction near the lips, cavity at lung pressure, opening at Massey's 100 cm²/s) through `phys_tract` /
`simulate_bcm_chunk`, radiated level vs (a) the analytic quasi-steady estimate (U = A(t) √(2P/ρ), p ∝ ρ dU/dt / 4πr) and
(b) Massey 1994 "15-20 dB below the vowel". Is the +20-30 dB in the release physics we model, in the 1D grid's ring, in
the radiation, or in the singer's control (opening rate / jump)? Then build the parts in the order the answer gives.
Rules: two-patch limit per part; ≤ 3 hand-picked numbers per group; map in the same commit.
**Data in this container (2026-11-05):** `/home/claude/data/{usc75,usc75_3d,mocha}`; reference sets from
`tools/fetch_phase_data.sh` + `tools/fetch_nus_all_wavs.py` were being fetched (re-run in a new container).
Data note: per-man M18 results cache in `/home/claude/data/m18_out` (wiped with the container; rerun takes ~20 min).
**Superseded (11-04):** K0 continues — edge-based rtMRI measures with a zoomed QA sheet (re-fetch
`/home/claude/data/usc75/video.zip` from figshare file 26416990 and unzip the 35 men's vcv / bvt / postures; registration is in
`renders/m17_registration.json`), validate tracking on known contrasts, then K0.5-K0.7 from the 3D volumes (figshare file
26420580 via `remotezip`), then K0.8. Data for every part: `research/stage-k-data-2026-11-04.md`. Map: `research/BODY-MAP.md`.

### Older notes (superseded by Stage K where they overlap)
**Whole view (2026-11-04 ~20:45, user: stop tunnel vision): `research/consonants-whole-view-2026-11-04.md`.** The clicks are the
sum of missing body parts (no jaw, rigid contact, closures fall silent, hiss late, aspiration stand-in, velum without static
support, 1D ringing). UI mockup dropped for now (user, 20:45: "forget the ui mockup, we're not even nearing anything sounding at least semi
quality"). Proposed: one "Stage K — consonant body" (shape → air → sources → minimum S5), judged as a whole
(word judge first); plan with criteria to be written for approval. Supersedes the items below where they overlap.
**Consonant-release stage STOPPED at S2 (2026-11-04 ~16:30), user decision needed** (`research/plan-consonant-releases-2026-11-04.md`
"Results"): seal + 500 Hz jet + per-sample release built (switches, off); releases still fail. Measured cause: our releases
carry 20-35 dB too much energy at 10-20 kHz vs singers and VocalTractLab, **with or without the seal** (front cavity rings
at 14-18 kHz; tube losses stop growing above 8 kHz) = the old "12 kHz harshness" (S5). Also: velum membrane bulges
2-14 cm³ under a sealed closure (no static support; Stage B velum). Proposed: test extending the sqrt(f) loss law above
8 kHz (one measured step), then the S5 high-frequency question if needed.
**Order agreed with the user (2026-11-04 14:48):** (1) consonant releases as a short stage (seal + hiss, taken forward
from C / S4): plan `research/plan-consonant-releases-2026-11-04.md`, **awaiting approval**; (2) finish Stage B (jaw,
vowel tongue rests, nasal N1, side cavities); (3) rest of Stage C (S5 high frequencies / 3D tract).
**Routine 2 (2026-11-04, `research/routine2-2026-11-04.md`) changes the order:** drifting in method (rebuilding a known
turbulence model rule by rule; VocalTractLab's published method unread; its noise follows the flow at 500 Hz, ours 5 Hz;
word judge not run since 11-03). Recommended: a short consonant stage with fixed criteria on the published method
(Birkholz noise-source papers; jet from the ~500 Hz flow, v³√A, outgoing only, area tapers, place spectra) with the M14
seal ON, judged against singers AND VocalTractLab on the same line, word judge first. Supersedes 0 below.
0. (superseded by Routine 2) **Decision on M14 (user):** jet speed from the pressure drop across the constriction (Bernoulli, smoothed only enough to
   remove the voicing ripple) with `SPEAKER_CONTACT=1`; then the four M14 criteria (`m14_contact_check.py TAG --real`,
   `click_count.py TAG`), gate, spectrograms, listening against `judge_harness_kin2.mp3`.
1. ~~**Contact element for closures**~~ (built, M14; see 0) in `phys_glottis.simulate_bcm_chunk` (and the matching floor in `singer.py`): while
   the walls touch at a section, the boundary flow is blocked (no flow, no acoustic leak); as they part, it opens
   continuously with the separation, like the fold contact. Pass criteria, measured before listening: flow through a
   held closure ~0 (now 40–120 cm³/s, `singer.PROBE`); pressure behind voiced stops near lung pressure (now 2–3 cmH₂O);
   release shape (M12) inside the singers' range (> 2 kHz energy after the first 4 ms: real 56–81 %, ours 27–39 %); gate
   no new regressions; spectrogram vs singers; then the user listens against `judge_harness_kin2.mp3`.
2. Jaw (it carries tongue and lower lip) and vowel tongue rests from the rtMRI (`m11` data; measure positions, not only
   speeds).
3. Then: /p/ VOT, voiced-release frication, sub-chunk release timing, wall radiation if ref. [25] is readable.
