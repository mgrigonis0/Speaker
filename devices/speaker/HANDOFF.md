# Speaker — Handoff

_Last updated: 2026-11-08 (branch `stage-b`)._

## What it does
A Max for Live device that **generates a sung recording from typed lyrics**, offline (a generator, not a live singer).
The voice is **one physical singing body** (lungs, folds, larynx, tract, tongue, lips, velum, nose) whose parts
interact; nothing sampled or neural. Notes / rhythm later (one pitch, singers' syllable timing until then). Today it is
an offline Python / numba prototype (`prototype/`); the C++ engine and the device are deferred (user, 2026-11-05).

## Start of a new chat
1. `git fetch --depth=1 origin stage-b && git checkout -b stage-b FETCH_HEAD`.
2. Read `CONVENTIONS.md`, this file, `research/PLAN.md` (§5b = how every change is checked), the newest entries of
   `research/RUNS.md` (R18-R27); the map node of the part in hand (`research/map/`). `research/notes/INDEX.md` says which
   notes are valid.
3. The container is wiped between chats: re-fetch data (`research/DATA.md`); rebuild VocalTractLab
   (`tools/vtl/README.md`: g++ the library directly); **TADA must be re-attached by the user** (zip; unpack to
   `/home/claude/ref/tada`, never into git).
4. **Check the map before anything else:** `cd prototype && python3 map_check.py` (0 problems expected; the overview and nodes
   carry `Synced through: R27 (2026-11-08)`). If it fails, fix the map first (code wins), then continue. Every run you close
   needs its `- Map:` line in `RUNS.md` and the stamps moved in the same commit.
5. Long jobs: run with the tool's background mode (not `&`, which dies), cache to `/home/claude/data`. Never
   `pkill -f` a pattern that also matches the command itself (it kills its own shell).
6. Every run into `RUNS.md` first (plan step, body part, data, numeric prediction). The ear decides what is kept.

## Current state
- **Words:** the user's ear is the measure (Whisper only ranks versions). Through VTL's physics our plan now gives
  "sells" "way more understandable"; "moon" still unclear; row "a bit better". Our own physics has **not** been heard
  with today's plan.
- **Default body** (switches in `research/map/parameters.md`): C1 text → score with the first onset before its vowel
  (`SPEAKER_LEAD`), connected-speech gesture times (`SPEAKER_KINSRC=ema`, R25), smooth stop release
  (`SPEAKER_RELSMOOTH`, R27), √A jet law at 500 Hz (R8), lip exit loss (R12). Gate on R12's body: 23 pass / 11 fail as
  iteration 0, lyric clicks 45 → 26 (`notes/routine1-2-2026-11-07.md`); **not re-run since R25 / R27**.
- **Built, off** (each logged with why): seal / true areas (`SPEAKER_TRUE`: holds ring, line clicks), velum support
  (`SPEAKER_VELSUP`: stops a 230 cm³/s vent, line worse while closures leak), wall voice (`SPEAKER_WALLRAD`), slit
  resistance (`SPEAKER_SLIT`), cluster rules (`SPEAKER_HOLDWIN`, `SPEAKER_CLUSTER`: ear not better / cuts).
- **Benches** (`tools/vtl/README.md`): plan bench `our_plan_in_vtl.py` (our plan through VTL physics, seconds);
  `line_to_seg.py` + `vtl_render.py` (VTL's own plan, understood on our timing); physics bench not built.

## Decisions (and why)
- Two benches (PLAN §5b): a plan change is heard through VTL's clean physics, a physics change against VTL's plan; full
  lines through our engine only at iteration end — coupled faults made every full-line test look like a miss.
- Targets come from real singers (NUS labels / audio, VocalSet, USC rtMRI, MOCHA EMA); VTL (German speech, one man) and
  TADA (English gestural model) show working methods, not our targets.
- Gesture times from connected speech (M26), not slow read VCV (M11): the slow ones filled whole sung syllables.
- Probes are validated on a known case before use (five wrong readings 11-05..11-08 came from unvalidated probes).
- Licences: VTL GPL, TADA non-commercial / no redistribution, MOCHA non-commercial: reference / statistics only, nothing
  copied into Speaker, raw data never in git.

## Rejected approaches (do not re-propose)
- Neural / sampled singing; output EQ or filtering to hide artefacts; random-noise frication rules.
- Patching closures on the full line one switch at a time (R6 → R17: five runs, nothing heard).
- Hard reorder of gestures at hold edges (900 cm/s jumps), fading across vowels (cuts), cluster hand-over (R26: not
  better) — clusters wait for TADA-style coupling, not more overlay rules.
- Release steepness / spikes on the plan bench as a plan measure (it is VTL's physics, R27); Whisper as the word judge;
  pressure ratios for velum venting (use flows, M23); smaller closure floor (unstable).

## Known issues
- Moon line not understood on the plan bench; AH F2 ~1030-1140 Hz vs NUS 1285-1678 (R23); dh of "and the" barely opens.
- Our physics: closures leak through the 0.01 cm² floor; sealing them clicks / rings in the singer (bench passes, R5).
- Scorecard: line-end vowel reference wrong (final /t/ reads +32 dB); pitch on short notes ("sweet" 127 cents).

## Next step
Ask the user which first (both proposed 11-08): (a) **plan bench, moon line**: one change for AH F2 (vowel target vs
NUS, `score.py` / `g_vowels`), then the dh of "and the"; `tools/vtl/our_plan_in_vtl.py moon`, the ear on a pair; or
(b) **iteration-end render through our physics** with today's plan: `prototype/scorecard.py i2end` + `gate.py`
(~30 min, background), then the user listens. After both: build the physics bench (VTL's "ada" plan into our tube).
