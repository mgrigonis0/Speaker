# Speaker — vision, plan and how every run is made (live, 2026-11-05)

Status: **proposed 2026-11-05, awaiting the user's approval** (restructure after the user's direction of 03:44).
Replaces the plan parts of `notes/engine-architecture.md`, `notes/plan-stage-k-2026-11-04.md` and the older plans in `notes/`.

## 1. Vision (user, 2026-11-05)
A Max for Live device: **type lyrics, and it generates a sung recording** of them, from one physical singing body.
It renders **offline** (a generator, not a live singer: no real-time requirement). Notes, rhythm and other controls come
later; until then the device uses fixed defaults (one comfortable pitch, syllable timing from real singers).
Aim (user, 2026-11-03): the most organic, best singing body possible — clear words and a voice as close to real as can
be, later across sexes, ages and styles. The plan is a means; the aim outranks it.

## 2. Acceptance ladder (judged in this order)
1. **The words are heard**: you understand the line; Whisper word score ≥ 0.8 × the singers' on the test lines.
2. **Consonants and vowels sit in the singers' ranges** on side-by-side spectrograms and the per-consonant measures.
3. **The device**: lyrics typed in Live → a rendered clip, on your Mac, in an acceptable time (render-time budget: **your
   decision, pending**).
4. A woman's voice by anatomy alone; then styles by technique; then notes / rhythm input.

## 3. How every run is made (user rule, 2026-11-05)
Every run (render, measurement, test) is entered in `RUNS.md` **before** it starts, with:
- **Plan step** it serves (section 5) and the **body part(s)** on the map it touches;
- **Data** it uses (`DATA.md` ID) — or, if the step needs data we do not have, the research that gets it;
- **Prediction**: the number(s) expected and why (physics / data), and what result would make us change course;
- **Kind**: modelling (a body part or its physics), measurement, or research. **No duct tape**: a change that hides a
  symptom without a body mechanism behind it is not made (CONVENTIONS "duct tape check");
- after it: the result against the prediction, and the map / data / parameter updates in the same commit.
A run that cannot name its plan step and prediction is not run. Two attempts on the same part without a result the
user can hear → stop, revert, Routine 2 (two-patch limit).

## 4. Which organ makes what (the responsibility table; numbers come from P0)
| Organ (map node) | Makes in the sound | Weight for words (provisional) | Our body |
|---|---|---|---|
| Lungs (03) | loudness; the pressure behind every consonant | indirect | built (pressure; no recoil) |
| Vocal folds (04) | pitch, voice quality, voiced vs voiceless, breath noise after p t k | high (voicing contrasts; every vowel) | built and validated; breath noise a stand-in |
| Larynx height / lower throat (05) | the singer's ring, vowel colour | low for words, high for realism | partly built |
| Tongue (08) | vowels (F1, F2); places of t d n s z sh l r k g | **highest** | geometric, built; timing from speech MRI (open: 96 vs 50 ms) |
| Jaw (08) | carries tongue and lower lip; vowel openness; 10-30 % of a closure | medium | **missing** (data: M19) |
| Lips (08) | rounding; p b m f v w | medium-high | built |
| Teeth (08 / 11) | obstacle that makes s and sh loud and sharp | high for s, sh | position only |
| Velum and nose (10) | m n ng; keeps oral pressure for stops | medium | built; membrane unsupported; N1 high |
| Walls (07) | voice during b d g closures; vowel damping | medium (voiced stops) | damping built; voice radiation off |
| Air jets (11) | all hiss: s f sh th h; noise right after releases | **high** | stand-in law, late after releases |
| Closures (09: tongue / lips in contact) | silence + pressure, then the release | medium (the release itself is 1-3 ms) | represented per 10 ms: the clicks (M20) |
| Tract acoustics (06) | resonances; everything above 5 kHz | high for vowels; s sh detail | 1D, validated < 5 kHz |

## 5. Plan
**P0 — Organ budget (analysis, first).** For each consonant and vowel of the test lines: which organ makes which part of
the sound, with its expected level, duration and spectrum from published physics and perception data, and our body's
current value. Then ablation in our body (freeze or remove one organ at a time; word score, spectra). Output: the table
above with numbers, and the order of P1. Criteria: every row sourced or measured; the order of P1 follows the largest
measured gap to the singers.
**P1 — Words: the consonant body** (Stage K, approved 2026-11-04, re-ordered by P0). Candidate parts:
closures per sample (contact, gap, cell volume and near-closed cells moving per sample from one articulator state:
the M20 finding) · one published jet law for every jet, glottis included, from the per-sample flow (Birkholz 2014 /
Stevens 1998) · voice through the walls · velum held when raised · jaw (M19) and vowel tongue rests · /l/ side channels
and context-dependent targets (D8) · above 5 kHz: a 3D layer (affordable offline). Criteria carried from Stage K:
K-a words ≥ 0.8 × singers and you hear the words; K-b no audible clicks, edges inside the singers' p10-p90; K-c releases
inside the singers' level / shape / 10-20 kHz; K-d voiced stops' closure depth and voicing; K-e fricative levels and
centroids, held-out fricatives without refit; K-f VOT; K-g /l/; K-h kinematics; K-i formant transitions; K-j gate and
vowels unchanged. Listening after each part that changes the sound.
**P2 — Lyrics front end.** Any English text → phonemes (CMU dict + rules) → syllables → the default score (one pitch,
singers' syllable timing). Criteria: the same text sung without hand edits; words timed inside the singers' ranges.
**P3 — The device.** The body ported to header-only C++ (offline tests on Linux, same results as the prototype), a
Max for Live device with a lyrics box that renders to a clip / buffer on a worker thread (CONVENTIONS), UI mockup first.
**P4 — Variety and control.** A woman by anatomy (Story & Vorperian 2018); styles by technique; notes and rhythm input.

## 6. Now
- Next step: **P0** (the organ budget), then P1's first part as P0 orders it. Decisions pending (user): approve this
  plan; the render-time budget per phrase.
- Known state: `../HANDOFF.md`. Map: `BODY-MAP.md`, `map/`. Data: `DATA.md`. Runs: `RUNS.md`. History: `notes/INDEX.md`.
