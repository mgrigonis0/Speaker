# Speaker — revised plan: model first, measured control (2026-11-03)

_Status: **plan only, agreed in outline with the user; nothing built yet.** Phase R done 2026-11-03
(`research/data-sources.md`); the plan below is refined with it (§5a). Waiting for the user's "go" on Phase M._

## 1. The aim (user, 2026-11-03)
One aim: the most organic and best engine possible — **clear words and a voice as close to real as can be**, across a
wide variety of singers (sex, age, style, pitch range). The plan is a means: where the data shows a part, method or
criterion holding the aim back, change it (CONVENTIONS, Routine 1, step 0).

## 2. Why the plan changed (what we learned, 2026-11-02/03)
- The lyrics are **not understandable** (user: "I had no idea what was being said"; "row" heard as "rah", r barely heard).
- Compared with 9 VocalSet male singers on "Row, row, row your boat, gently down the stream"
  (`research/row-comparison-2026-11-02.md`): vowels were a speaker's, not a singer's (fixed by a fit, see below); the
  singer's ring (2.4–3.3 kHz) is 10–25 dB weak; "row" lacks its /oʊ/ glide; /r/ is ~70 ms vs the singers' ~0.2 s glide;
  stops have no bursts; frication is weak above 5 kHz; there are level gaps the singers do not have.
- Routine 1 (`research/routine1-2026-11-03.md`): every part was calibrated against its own number, **the whole was never
  calibrated against real singing**, and the control (timing, durations, glides) is mostly hand-picked.
- **Too much of the recent work was number-fitting, not modelling** (user's challenge, 2026-11-03). Story's 2005 model
  describes vowels by two statistical coefficients from one speaker's MRI; fitting them to nine male singers describes one
  population and cannot generalise to other sexes, ages or styles. Consonant holds, glide sizes and the teeth boundary are
  fudge factors.
- Earlier in Stage B a geometric articulator model (B(b)) was deferred "to save time". **Given the aim, that was the wrong
  call: it is now the core of the plan.**

## 3. Principles (binding; also in CONVENTIONS)
1. **Structure from physics and anatomy.** Variety comes from changing the body (anatomy that scales) and the technique
   (how the body is used), never from refitting numbers per voice.
2. **Three legitimate kinds of numbers:** (a) physical quantities measured on people (published, with meaning);
   (b) control measured from real singers (timing, gestures: a learned skill, not physics); (c) a few declared
   calibration constants, physically meaningful, fitted once and **validated on data they were not fitted to**.
   Anything else is a fudge factor: flag it, replace it with a model change.
3. **Judge the whole against the aim:** every step is tested on whole sung lines against real recordings (VocalSet) and
   then the user's ears; part-level numbers are necessary, never sufficient.
4. **Generalisation test:** fit on some singers, validate on held-out singers and on another group (VocalSet female
   singers) by changing only the anatomy; a change that only helps the data it was tuned on is rejected.
5. **No rushing:** no UI work until words are understandable; nothing is called "done" on part numbers; stop for the
   user's listening at each milestone; approval per stage (CONVENTIONS); regression gate after every engine change.

## 4. What we keep, what we replace
**Keep (models, physically grounded, tested):** the acoustic network (`phys_tract`: branched transmission line, walls,
losses, radiation, subglottal tree, nose with paired sinuses, piriform); the layered-cover folds and muscle posture
(`phys_glottis`, `posture`); the singer's control loops (pitch reflex and loudness ear, consonant-aware, per-note reset);
own tract length per frame and closures kept on the grid; Bernoulli jet loss at constrictions; text → phonemes
(`lyrics.py`); the gate infrastructure; the VocalSet tooling (`tools/remote_zip.py`, `sv_vowel_targets.py`).
**Replace (fudge or structure that cannot generalise):**
| Now | Why | Replaced by |
|---|---|---|
| Story 2005 vowel coefficients (q1, q2) fitted to singers | statistical, one speaker; cannot scale to other bodies | geometric articulators (jaw, tongue body / tip / root, lips, velum, larynx height) → area function |
| Story consonant constrictions laid on the vowel | shapes not tied to articulators | consonants as articulator targets (tip to ridge, lips together, dorsum to velum...) |
| Consonant holds `DUR`, `CV_TRANS`, `VV_TRANS`, `VP_LEAD`, `TAIL` | hand-picked | gestures with measured timing and articulator speed limits |
| Glide constrictions (0.07 cm²) | fitted to a relation | /w j/ as articulator targets |
| Shared lower tract fitted on a grid | a fit, at the edge of its range | larynx height, epilarynx and pharynx as anatomy + technique (measured on singers) |
| Voiceless = voiced + /h/-like abduction (`H_ADD`) | hand-picked | glottal abduction gestures with measured timing (VOT, aspiration) |
| Temporary turbulence source (K, free factor, teeth boundary) | calibrated stand-in | noise sources placed by geometry (teeth, lips from the articulators); stops get bursts |
| Missing diphthongs (OW, EY) | a gap | phoneme inventory with English diphthongs as gestures |

## 5. Phase R — research (first; no building)
For each gap: find the best source, **check it exists, can be reached from this sandbox, and its licence**, and note
exactly what the model will take from it. Also read the primaries of the claims Routine 1 marked unverified.
| Gap | Candidates (from memory: verify) | What it gives |
|---|---|---|
| A reference articulatory synthesiser | VocalTractLab (Birkholz; open source, GPL; MRI-based male / female speakers) | a yardstick to compare our shapes / timing; **our code written from the papers** (GPL would bind what we ship if copied) |
| Anatomy across people | USC 75-Speaker Speech MRI (Lim et al. 2021); Vorperian et al.; Fitch & Giedd 1999; Story female / child area functions | tract length and proportions by sex / age; articulator positions for every sound |
| Articulator movement | USC-TIMIT (real-time MRI); EMA corpora (mngu0, MOCHA-TIMIT, Haskins HPRC) | gesture speeds, overlap, timing |
| Timing in real singing | NUS-48E (sung + spoken, phoneme labels, 12 singers m / f); GTSinger (techniques) | sung consonant / glide durations across singers |
| Singers' technique | MRI of singers (e.g. Echternach et al.); Sundberg on the singer's formant | larynx height, epilarynx, pharynx in singing vs speech (technique separate from anatomy) |
| Consonant acoustics | Jongman et al. 2000 (fricatives; earlier fetch failed); burst spectra (Stevens & Blumstein; others); VOT in singing | validation targets for noise sources and bursts |
| Unverified primaries | Stevens U³A^−2.5 and Re_c; Löfqvist & Yoshioka 1980; Sundberg 1974 / Titze & Story 1997; Mainka 2015; Fujimura nasal zeros; Remez 1981 | confirm or correct what the engine already uses |
Deliverable: `research/data-sources.md` (source, access, licence, what we take) and this plan refined.

## 5a. What Phase R changed (2026-11-03)
- **Sung timing is measurable now:** NUS-48E (12 singers, the same lyrics sung and read, phone labels) is reachable on
  Zenodo. Provenance caution: an anonymous re-upload labelled CC BY; we use it for statistics only, never ship it.
- **Technique from measurement:** Mainka 2015 MRI of 13 male singers, speech vs singing, 5 vowels (CC0, reachable)
  replaces the fitted `articulate.LOWER` (the epilarynx / hypopharynx change becomes a measured technique setting).
- **Anatomy scaling recipe:** Story, Vorperian et al. 2018 (length warping + cross-dimension scaling by age and sex);
  female shape check on Story 1998 area functions.
- **Gesture dynamics from published EMA fits** (Birkholz 2007 target approximation; Birkholz et al. 2011): no EMA corpus
  download needed; spot check on Ruthven 2023 rt-MRI (reachable).
- **Yardstick:** VocalTractLab source and Python package are reachable, but installing them needs the user's OK
  (GPL-3.0: run as a comparison only, never copied into the engine).
- **Blocked hosts:** figshare (USC 75-speaker, likely the Dresden measured-tract dataset), huggingface (GTSinger). Only
  the user can allow them (claude.ai Settings → Capabilities); the plan works without them.
- **Ring (§9):** Zhang 2023 finds the epilarynx changes the source little; the ring gain is mainly tract acoustics.
  Supports fixing the ring in the tract / technique model, not in the folds.

## 6. Phase M — measure the control from singers (after R; no engine change)
- **NUS-48E:** for every phone, sung vs read duration by class (stop, fricative, nasal, liquid, glide, vowel) and
  position (onset / coda); consonant share of the syllable; /r/ and /w j/ durations. Fit on the male singers, keep the
  female singers held out. Check a sample of the hand labels by eye on the spectrogram (they are known to be rough).
- **VocalSet "row" lines** (9 male, female held out): our own phone segmentation (forced alignment from the known lyric,
  corrected by eye); /oʊ/ and /r/ formant trajectories, burst and frication timing, level contour. Note timing from
  Annotated VocalSet.
- **Mainka MRI:** epilarynx and hypopharynx areas, speech vs singing, per vowel and subject (subjects split for held-out).
- Deliverable: `renders/control_measurements.json` + figures; these numbers replace the hand-picked control
  (`DUR`, `CV_TRANS`, `VV_TRANS`, `VP_LEAD`, `TAIL`, `LOWER`).

## 7. Phase G — geometric articulators (the core build; after a "go")
1. **Anatomy model** that scales: tract length, pharynx / oral proportions, larynx size, palate, teeth, lips; male and
   female adult first (child later), all from measured data (Phase R).
2. **Articulators** (Birkholz-style geometry, from the papers): jaw, tongue body / tip / root, lips (opening, protrusion),
   velum, larynx height → midsagittal outline → area function (+ side-cavity sizes where the geometry gives them) → the
   existing acoustic network.
3. **Targets:** vowels and consonants as articulator positions; checked against the anatomy datasets (MRI positions) and
   the acoustic targets (singers' formants), on held-out speakers / singers.
4. **Technique:** larynx height, epilarynx narrowing, pharynx widening as controls (singer's ring), measured on singers.
5. **Gestures:** each phoneme a set of articulator gestures with measured timing and speed limits; coarticulation from
   overlap; English diphthongs.
6. **Noise and bursts placed by geometry** (temporary until the 3D high-frequency layer of stage C): jets at constriction
   exits, obstacles at the teeth / lips; stop bursts at release; aspiration from glottal abduction timing.
7. **Gate:** all phrase checks run on the shipping singer; new checks: whole-line comparison with the singers
   (LTAS bands, formant trajectories, durations), generalisation to held-out and female singers.
**Milestone G1:** "Row, row, row your boat, gently down the stream" — measured within the singers' range and **heard as
the words by the user**. Then the original test lyric ("Ah, the moon's gazing over the horizon") and a female voice by
anatomy alone.

## 8. After G (unchanged order, revisited at each milestone)
C: 3D high-frequency layer + full noise sources (replacing the temporary ones); D: styles (performance, registers, fry,
growl) as technique on the same body; E: C++ port + Max for Live; **UI mockup only once words are understandable** (a
first mockup exists on the Design canvas "Speaker — device UI mockup"; parked by the user).

## 9. Carried open items (from the measurements)
- Singer's ring 10–25 dB weak: not the epilarynx width alone (scan), partly effort (default 5.7 cmH₂O vs louder singers);
  decide with the articulator / technique model (source high-frequency content vs tract losses still to separate).
- /f/ frication 16 dB loud; /ʃ/ peak 2.06 kHz (low); nasal zeros below indicative targets; nasal N1 311 Hz (≤ 300).
- Closure snap and clicks in voiced constrictions; piriform zero 3973 Hz (4–5 kHz).
- VocalSet LT check can run here (references are fetchable: `tools/fetch_references.sh` or the targeted fetch used for
  "row" and scales).

## 10. Order of work and approvals
1. **R** research (no building) → `data-sources.md`, plan refined → user's "go".
2. **M** control measurements (no engine change).
3. **G** geometric articulators, in steps, gate after each engine change; stop for the user's listening at G1.
4. Routine 1 on request; it now checks the whole against the aim and modelling vs number-picking.
