# Speaker — vision, plan and how every run is made (live, 2026-11-05)

Status: **APPROVED (user, 2026-11-05 12:15).** Render time: **as long as needed** (no budget). The device is **out of scope
for now**: build the body / engine first; the device, when it comes, starts with the C++ engine (no Python bridge).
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
3. **The device** (deferred until the body is built; it starts from the C++ engine): lyrics typed in Live → a rendered clip.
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

## 4. Which organ makes what (the responsibility table; measured weights come from the iterations' scorecards)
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

## 5. How we get there: iterations, not one part at a time (user, 2026-11-05)
Each **iteration** passes through **every component once**, gives each one exactly **one planned change** (one run with
its prediction, `RUNS.md`), checks the whole line on a **fixed scorecard**, and ends with an **audition**. A part that
misses its prediction is **not fixed inside the iteration**: it is logged, the change is kept only if it does not make
the whole worse (else reverted), and it goes into the next iteration's list. So every iteration leaves something to
show for each component, the scorecard shows the trend, and no part can hold the rest hostage. No multi-fix runs: one
change per run, one component per change.

**Components** (end to end): C1 lyrics → phonemes → default score · C2 articulators (tongue, jaw, lips) · C3 closures
(contact, release) · C4 air jets (hiss, burst noise, aspiration) · C5 walls (voice during closures) · C6 velum + nose ·
C7 folds + breath · C8 tract acoustics (incl. > 5 kHz). (C9, the device, is deferred: user 2026-11-05.)

**Fixed scorecard** (same lines, same tools, every iteration; first values = iteration 0 baseline):
Whisper words on the row line and on two lines typed fresh (K-a) · release / edge spikes over the singers' p90 (K-b,
`m16_edges.py`) · per class: stop release level, voiced share in b d g, fricative level + centroid, nasal N1, VOT
(K-c…K-f, M4 / M5 / M8 references) · vowel formant error and pitch (gate) · render time (reported only) · **the
user's ear**: per component "better / same / worse" on a before / after pair, and one overall line.

**Iteration 0 (baseline, no change):** run the scorecard on today's body; render the three lines; the user listens once.
**Iteration 1 — "every component exists"** (crude is fine; target 3-4 sessions):
| C | The one change (modelling, from data in hand) | Check (prediction written in RUNS first) |
|---|---|---|
| C1 | any English text → phonemes (CMU dict + letter rules) → syllables at one pitch, singers' syllable timing | the two fresh lines render with no hand edits |
| C3 | closures per sample: contact, gap, cell volume and near-closed cells from one per-sample articulator state (M20) | bench: release inside singers ±3 dB, no in-hold bursts; line: spikes down |
| C4 | one published jet law (Birkholz 2014 / Stevens 1998) from the fast flow, glottis included | noise right after releases (share4 into the singers' IQR); s / f / sh levels vs M4 |
| C5 | voice through the walls (laryngeal / cheek path, published method) | b / d closure depth vs M4 (b −37..−18 dB) |
| C6 | velum held when raised (one-sided support; moves < 1-2 mm under stop pressure) | no nasal venting in holds; m n unchanged |
| C2 | jaw carrying tongue and lower lip (M19 positions, shares) | vowel formants within gate; jaw shares in M19's range |
| C7 | (no change: validated) | gate |
| C8 | (no change in iteration 1) | gate |
End of iteration: scorecard, before / after clip per component, audition, a short Routine 2 ("what limits most now?")
→ the iteration 2 list, ordered by the largest gap on the scorecard and the user's ear (the organ budget is folded
in here: the iteration's ablations and scorecard give each organ's measured weight).
**Iteration 2+:** same loop; the list comes from the scorecard. Candidates already known: C3 in the singer (R6: the
per-sample seal passes the bench but doubles the line's edge spikes; candidates in RUNS R6), /l/ side channels and context
targets (D8), the 3D high-frequency layer (affordable offline), gesture timing (96 vs 50 ms), s / sh spectra, nasal N1,
the C++ engine for the device, then a woman's voice, styles, notes and rhythm.
Stage K's criteria K-a … K-j stay the targets; an iteration does not have to meet them, only move toward them visibly.
## 6. Now
- **Iteration 1 closed 2026-11-05** (`RUNS.md`, "Iteration 1 — close"). Kept C1, C4. The ear: fresh lines not understood;
  VocalTractLab "way better". Routine 2: closures do not close.
- **Iteration 2 (now):** C3a lip exit loss → C3b sealed closures → C5 / C6 on the seal → C4b glottis jet law → C2 gesture
  time → scorecard fixes; audition at the end. Whisper ranks versions only; the ear judges words.
- Known state: `../HANDOFF.md`. Map: `BODY-MAP.md`, `map/`. Data: `DATA.md`. Runs: `RUNS.md`. History: `notes/INDEX.md`.
