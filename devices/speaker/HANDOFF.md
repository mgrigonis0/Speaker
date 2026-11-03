# Speaker — Handoff

_Last updated: 2026-11-03 evening (branch `stage-b`, pushed). Written for a fresh chat. **Next-step 1 (consonant reference
+ side-by-side harness) is DONE: `research/m4-consonant-reference-2026-11-03.md`.** Not yet listened to by the user._

## Start of a new chat (checklist)
1. Clone `mgrigonis0/Speaker`, `git checkout stage-b` (a shallow clone has only `main`: `git fetch --depth=1 origin
   stage-b && git checkout -b stage-b FETCH_HEAD`).
2. Read `CONVENTIONS.md` — **above all "The organism principle"** (user rule 2026-11-03) — then this file, then
   `research/routine1-2026-11-03b.md` (the latest audit: what went wrong and why), `research/plan-slice1-2026-11-03.md`
   (slice 1 criteria, corrections, listening notes), `research/plan-review-2026-11-03b.md` (layers + listening slices).
3. `bash tools/fetch_phase_data.sh` (NUS-48E, VocalSet row / scales, GTSinger labels, Ruthven, Mainka, Dresden, Whisper
   model, pip deps; hosts in `research/access.md`, all allowed by the user 2026-11-03). Data is not in git.
4. **Propose the next step below to the user and wait for "go"** (it is a plan step; nothing is approved yet).

## What it is
A Max for Live instrument that sings: lyrics + MIDI notes in, a singing voice out. It is **one modelled human body**
(lungs, folds, larynx, tract, tongue, jaw, lips, velum, nose), not samples or neural models; voice types, sexes and
styles are settings of that body. **Its parts interact** (tract shape pulls the pitch, larynx height changes vowels and
ring, one airflow feeds voicing and jets, a closure stops voicing and releases a burst); judge every change on the whole
sound. Offline Python / numba prototype only (`devices/speaker/prototype/`).

## Where we are (2026-11-03)
- **Slice 1** (the man's "Row, row, row your boat, gently down the stream") is built on the geometric articulators but
  **its aim is not met**: the user hears no clear words; the word judge (Whisper, no lyric hint) gives the 9 VocalSet
  men 1.00 and us 0.00. User: the new body is "definitely better and more understandable than the old one"; weak words:
  r in "row", t in "boat", dʒ / t in "gently", s t r / m in "stream".
- **Measured against the singers** (`renders/judge_geo.json`, noise off): /r/ F3 1560 Hz (singers 1503–1709), /j/ F2
  1705 (1575–1817), "b" timing −0.04 s (−0.045 … −0.01), /oʊ/ F2 −4.4 % (in range), F1 −1.2 % (needs ≤ −2.75); r whole
  movement 0.21 s (0.22–0.38), entry 0.107 (≥ 0.11); vowels
  5–9 dB too dark at 1.5–4 kHz (part effort 5.7 vs the singers, part the ring); short notes slip in pitch ("your" +59,
  "the" −44 cents).
- **Consonant noise is OFF** (`singer.TURB_K = 0`, = the version the user called the cleaner base, "5a"). It was a
  random-noise **stand-in** (not the body's physics) and was heard as static ("tuning a TV antenna"). See Next step.
- **Gate** (`prototype/gate.py`, baseline = the old singer through the same checks; rerun 2026-11-03 evening with
  the noise OFF, 729 s): 19 / 34 pass, 15 fail, **7 regressed** (/o/ F4 error 17.6 % vs 7.8, PH 5.7 pitch 23.1 cents,
  VC buzz +18.3 dB, PH 10 pitch 20.5 cents / 30 clicks / snap 12.2, lyric pitch 24.8 cents); the whole-phrase snap is no
  longer a regression (14.6 vs baseline 29.9); LT fails to run (also in the baseline).
- **Consonant reference (M4, done):** 26,127 NUS-48E consonant tokens (men fit, women held out: 81 % of the men's
  medians inside the women's IQR; misses are spectral positions, not timing / level). **NUS label clock: the labels of
  the 44.1 kHz wavs run 0.227 % off the audio (44100 / 44000); `m4_consonant_reference.label_scale` fixes it. Use it for
  anything that cuts NUS audio by label times.** Harness: `prototype/spectro_compare.py` (ours vs men per consonant /
  mean spectra / per word), first render: no frication or burst (as expected with noise off), closures much deeper than
  the men's (t −54 dB vs −30), /s/ ~42 dB under the vowel (men −13). (An earlier "/s/ keeps voicing 0.86" was a
  measurement artefact and is retracted: the voiced flag ignores level; the folds do stop at /s/, step-2 note §8.)

## Structure (`devices/speaker/prototype/`)
- **Body / physics:** `phys_tract.py` (1D acoustic network: walls, losses, radiation, subglottis, nose + sinuses,
  piriform), `phys_glottis.py` (layered-cover folds in the network; `simulate_bcm_chunk`; noise source code kept but
  off; `wrad` wall radiation kept but off), `posture.py` / `glottis_posture.py` (larynx muscles), `mu_pool.py`.
- **Geometry:** `g_anatomy.py` (Ruthven 2023 rt-MRI walls), `g_tongue.py` (tongue model), `g_tract.py` (outline →
  areas by Baer 1991; tongue–wall contact = closure), `g_vowels.py` (vowel fits with physical limits from Story's MRI:
  ≥ 0.09 cm², lips 0.11–5.03 cm²), `g_vowels_more.py` (ih ey ae ah aw uh mapped; ow0 / ow1 from the singers' row
  glide), `g_cons.py` (consonant places from the anatomy; /r/ /j/ fitted to the singers).
- **Control:** `score.py` (one score on one clock: vowel tier + consonant targets laid over it, larynx abduction, velum;
  Phase-M timing), `shipping.py` (switch: `SPEAKER_ART=geo` default / `old`), `singer.py` (pitch / loudness reflexes,
  breath, chunked simulation). Old Story-model controller `articulate.py` kept for comparison.
- **Judges:** `judge.py [old|geo]` (row line, same measures as the singers: `m3_row_measure`), `judge_words.py` (word
  recognition, in-order recall; `rescore`), `gate.py`. Dresden checks `g_dvtd.py` / `g_dvtd_l3.py` (G-a.2 L3 failed:
  1D flat-cut tube resonances +2–4 %, front vowels up to +26 %).
- Renders: `renders/judge_old.mp3`, `judge_geo.mp3`; the user's listening files were built from these.

## Decisions (and why)
- One body, interacting parts, data and physics first (CONVENTIONS organism principle): the 2026-11-03 noise work
  failed by tuning a stand-in against single numbers.
- Vowels need physical limits (measured on Story's MRI): without them the fit made a tongue-tip near-closure in /o/ and
  voicing stopped.
- Overlapping consonants are applied weakest-first per chunk (the strongest wins); a stop before another consonant is
  released (the t of "boat"); the first syllable's consonants start at the computed voice onset (breath ramp + fold
  threshold 3.88 cmH₂O).
- Timing from singers (Phase M): holds per class (NUS-48E), r entry 0.153 / exit 0.104 s without a hold (VocalSet row).

## Rejected approaches (do not re-propose)
- Random-noise frication of any kind (Stevens U³A^−2.5, Flanagan & Cherry Re², caps, teeth-reach rules, smoothing):
  a stand-in tuned blind; heard as static.
- Wilde-style fricative calibration (peak > 2 kHz, 20 ms before the vowel): reads the returning voice, not the noise.
- Wall radiation as the inner wall's volume velocity, unattenuated: vowels 4 dB darker, clicks; needs tissue data.
- Single-number acceptance of a part; patch chains (two-patch limit).

## Known issues
- No modelled jet → turbulence → sound: s, sh, f, th, t / k bursts have no noise; glottal aspiration is also a
  stand-in (LeTalker filtered white noise, kept on since S2).
- Front vowels F2 8–13 % low and most vowels at the lip-area ceiling: the front-of-mouth anatomy (rough wall, no teeth
  contour) is the suspect. Voiceless abduction `H_ADD` 0.35 hand-picked. Hand-picked timing: `MAX_CONS`, release gap,
  `GLIDE_TR`, diphthong 70 %, `VV_TRANS`, `VP_LEAD`. Full list: `research/routine1-2026-11-03b.md`.
- The ring (2.5–4 kHz) ~5 dB weak; folds have no sex / age scaling (needed for slice 2, the woman).

## Next step (propose, then wait for "go")
1. **DONE (2026-11-03 evening): consonant reference + harness** (`research/m4-consonant-reference-2026-11-03.md`).
   NUS-48E only (12 singers, sung + read; 6 men fit, 6 women held out); the VocalSet row line has no phone labels, so it
   serves only as the real side of the per-word spectrograms (Whisper word times, imprecise for the repeated "row").
   Open from it: the harness has 1–5 tokens per phone (one render of one line), so add more test lines before judging a
   phone by its IQR; GTSinger / NHSS (more singers, other labels) are not used yet.
2. **DONE as far as the sources allowed (2026-11-03 evening): `research/physics-hiss-burst-2026-11-03.md`.** Read: Zhang
   2002, Birkholz 2014, Teixeira 2003, Jesus & Shadle 2002, Massey 1994, Chen 2011, Shadle (IOA), Stromberg (IOA) — through a
   summarising tool, numbers to be checked against the PDFs. **Abstract only / unread:** Krane 2005, Sinder, Shadle & Oeters
   1990, Stevens 1998, Narayanan & Alwan 2000 (bot checks / books; the user must attach them). Result: the body already holds
   the aerodynamics (jet speed v = Q / A_c, pressure behind closures, voicing stopping at /s/) and should already produce the
   release transient (our stops open at 13–71 cm²/s, median 25, vs ~100 cited for labial / alveolar: hypothesis, not
   measured); the **turbulent source's absolute level and spectrum cannot be derived from what was read** (published models
   fit a gain per source type). Read-only probe: `singer.PROBE`, `prototype/probe_consonants.py`.
   **Open decision for the user (§7 of the note): A, leave the hiss out until a mechanism is derived; B, a statistical jet
   source whose level, spectrum, place and timing follow the body's jet state, one declared calibration constant per source
   class, validated on held-out women and other fricatives. Recommendation: B, after reading Krane / Sinder / Narayanan &
   Alwan / Stevens in full (user attaches them).** Derivable parts to do either way: release opening speed from measured
   articulatory data; closure voice bar (needs outer-tissue transmission data); a clean transient measure (1 ms envelope,
   releases located from the audio, not from ±10–20 ms labels).
   **Option A done (2026-11-03 night), user said "go": `research/m5-release-voicebar-2026-11-03.md`.** Release found from the
   audio (the NUS labels do not place the burst): real men t rise 9 ms [1–19], level −8.9 dB re vowel; ours (boat t, 1 token)
   rise 19 ms (inside IQR), level ~12–16 dB low. So **no timing change** (the "4× too slow" hypothesis is not supported);
   the level gap is the turbulent part, undecided (A / B). No tissue-transmission data exist in what was found; lead: Dang
   et al. 2016 (JASA 139) nostril-radiated voice bar via a vibrating velum; our oral-stop velum port is exactly 0 (candidate,
   not built). **Open for the user: B or not; compliant velum (Dang 2016: velar vibration, not a leak; covers word-initial stops, not medial; note §7) for the closure voice bar.**
3. Only then build it, compare by spectrogram with step 1, run the gate, and let the user listen.
