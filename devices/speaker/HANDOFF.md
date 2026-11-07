# Speaker — Handoff

_Last updated: 2026-11-05 (branch `stage-b`, rewritten after the repo restructure)._

## What it does
A Max for Live device that **generates a sung recording from typed lyrics**, offline (not a live instrument; user
2026-11-05). The voice is **one physical singing body** — lungs, vocal folds, larynx, tract, tongue, lips, velum, nose —
whose parts interact; nothing is sampled or neural. Notes and rhythm come later (fixed defaults until then). It exists
as an offline Python / numba prototype (`prototype/`); the C++ port and the Max device are not started.

## Start of a new chat
1. `git fetch --depth=1 origin stage-b && git checkout -b stage-b FETCH_HEAD`.
2. Read `CONVENTIONS.md` (organism principle, run rule), this file, `research/PLAN.md`, `research/BODY-MAP.md`; then only
   the map nodes / notes the next step names. `research/notes/INDEX.md` says which notes are valid.
3. Data is wiped with the container: re-fetch what the step needs (`research/DATA.md`, column "Where / fetch").
4. Renders ~5-6 min, the gate ~10 min: run them in the foreground of a turn (background jobs die when a turn ends);
   cache intermediate results to `/home/claude/data`.
5. Every run goes into `research/RUNS.md` first (plan step, body part, data, prediction). Propose, then wait for "go".

## Current state
- **Working (validated on data):** folds (layered cover, five-muscle posture, motor-unit ripple, reflexes), lungs +
  subglottal tree, tract acoustics < 5 kHz with in-vivo losses, nose + sinuses, piriform, singer's lower tract (Mainka);
  vowels sung in tune; geometric tongue / lips from real MRI walls; consonant gestures timed from singers and rtMRI.
- **Words:** Whisper recognises 0.33 of the row line (singers 1.00; target ≥ 0.8 × singers). The user hears clicks on
  most consonants (`renders/judge_harness_kin2.mp3`, the last render heard).
- **Why the clicks (M20, `research/notes/m20-tube-release-2026-11-05.md`):** closures are represented per 10 ms chunk while
  air moves per sample: in /t/ holds the 0.01 cm² floor leaks and near-closed cells jump ±40 % at chunk edges (bursts);
  with the seal (`SPEAKER_CONTACT=1`) the closed cells' volume grows ahead of the opening (release +11 dB re vowel). The
  release physics itself is fine where the representation is consistent (bench).
- **Missing body parts:** jaw (data in hand: M19), voice through the walls during b d g, a velum held when raised, the
  published jet law driven by the fast flow (hiss arrives late), /l/ side channels, anything 3D above 5 kHz.
- **Gate** (`renders/gate_last.json`, 2026-11-04): 23 pass / 11 fail (clicks, snap, VC 100 Hz buzz, vowel bands, N1,
  piriform 3973 Hz, LT does not run). Not re-run since; the later changes (M13-M14, consonant-release S2, Test 1) sit
  behind switches that are off by default — re-run the gate before relying on it.

## Structure
- `prototype/README.md`: every file by role (body, measures, references, diagnostics, legacy).
- `research/PLAN.md` vision, iteration plan (components C1-C8, fixed scorecard), run rule · `research/DATA.md` data sets D1-D12 and needs · `research/RUNS.md` run
  log · `research/BODY-MAP.md` + `research/map/` the body (nodes, parameter register with every `SPEAKER_*` switch,
  open items, listening log) · `research/notes/` history with `INDEX.md`.
- Render: `singer.sing(None, art=score.build(lyrics.parse(text, notes), singer.CPS))`; judges in `prototype/judge*.py`.

## Decisions (and why)
- One body from anatomy and physics, not samples or neural nets: settings stay physical (age, sex, style later).
- Every number declared (measured / published / calibration / hand-picked) in `map/parameters.md`; criteria from real
  singers only (VocalTractLab is not a yardstick: spikier than ours, 12 kHz output filter).
- Gesture timing from tissue data (rtMRI, singers' holds); stop releases found in the audio, not labels.
- Jet source "option B" (statistical, scaled by the body's jet speed) as a declared stand-in until the published law.
- Velum as a vibrating membrane (Dang 2016) — needs static support when raised.
- Offline generator, render time as long as needed (user): per-sample closures, finer grids, a 3D layer are allowed.

## Rejected approaches (do not re-propose)
- Neural or sampled singing; WORLD resynthesis; output EQ / low-pass to hide artefacts.
- Random-noise frication rules tuned blind (heard as static); per-sound rules.
- For the clicks: finer chunks alone, slower CV_TRANS alone, area-grid smoothing, a faster jet state on leaking closures,
  a smaller closure floor (unstable), sqrt(f) losses above 8 kHz (no effect), cell volume tied to the gap, peeling the
  contact cell by cell (both worse, M20).
- 2D rtMRI for millimetre facts (jaw share, cavity expansion): below its 2.4 mm resolution across men (M17 invalid, M18).

## Known issues
- Clicks (above); hiss late after releases; /p/ VOT too long; s / sh / z spectra off; /ð/ ~7 dB loud; nasal N1 high.
- Tongue gesture time: rtMRI 96 ms vs EMA 50 ms (10-90 %) — open before the jaw is built.
- USC rtMRI audio lags its video ~67 ms; MOCHA (jaw data) is non-commercial: statistics only.

## Next step
Method changed 2026-11-07 (`research/PLAN.md` §5b, approved): every change is checked on one of two VocalTractLab
benches in seconds — the **plan bench** (our movement plan through VTL's physics, `tools/vtl/our_plan_in_vtl.py`) or
the **physics bench** (VTL's plan through our physics vs its own) — with targets from real singers, coupled parts built
as one subsystem, probes validated on a known case first, full lines through our engine only at iteration end.
Why: the user's split test (R18) — VTL physics + our plan "a bit more understandable"; VTL's own plan "way better" →
most of the word gap is our plan. R19: ours stays closed ~1.5-2 × longer in clusters / nasals, opens 3 × slower
(42 vs 14 ms), /l/ closed. **Now:** plan bench — singers' release opening, then cluster / nasal closure time, then an
open /l/; then the physics bench (sealed closures click, R6 / R15). VTL is built at /home/claude/ref/vtl (rebuild:
`tools/vtl/README.md`; g++ the library directly, the cmake test download is blocked).
