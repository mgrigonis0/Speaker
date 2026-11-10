# Speaker — Handoff

_Last updated: 2026-11-10, stage 1 open (branch `stage-b`)._

## What it does
A Max for Live device that **generates a sung recording from typed lyrics**, offline (a generator, not a live singer).
The voice is **one physical singing body** (lungs, folds, larynx, tract, tongue, lips, velum, nose) whose parts
interact; nothing sampled or neural. Notes / rhythm later. Today it is an offline Python / numba prototype
(`prototype/`); the C++ engine and the device wait until the body sings understandable lines.

## Start of a new chat
1. `git fetch --depth=1 origin stage-b && git checkout -b stage-b FETCH_HEAD`.
2. Read `CONVENTIONS.md`, this file, `research/PLAN.md` (one page: aim, method, stages), `prototype/README.md`, the note
   of the stage in hand (`research/runs/<tag>/note.md`) and the map node of the part in hand (`research/map/`).
   `research/RUNS.md` (R1-R43) and `research/notes/` are history: read an entry only when something points to it.
3. The container is wiped between chats: `tools/setup.sh` in the tool's background mode (about 10 minutes for everything;
   the bench's eight sung files come first, so a fast bench works after ~2 minutes; `tools/setup.sh quick` stops there).
4. `cd prototype && python3 gate.py` (all pass expected, ~25 s).
5. Long jobs: the tool's background mode (not `&`, which dies). Never `pkill -f` a pattern that matches its own command.

## Current state
- **Method (user, 2026-11-10): derive the body, fit the skill; one question per batch; the ear per stage** (`PLAN.md` §3).
- **Live path:** `lyrics → score (plan) → g_* (geometry) → v2 (physics)`; everything else is in `prototype/archive/`.
  Settings that differ from code defaults: `prototype/body.json` (now `V2_DISP=0`, `V2_F0Q1=173`).
- **Scoreboard:** `python3 bench.py run <tag> --fast [--set NAME=VALUE]` (8 phrases, ~2 min) or without `--fast`
  (64 phrases + atlas); `bench.py diff A B`; results in `research/runs/<tag>/`. Baseline: `r41` (the default body:
  10.99 dB from the man, man-to-man 8.03, recognizer 35 % vs 72 %). Candidate `r43` (10.85 dB; w gap +13.2 → +2.9).
  Songs 05 / 11 are for fitting, 15 / 20 only judge. Since stage 1 the default body is `r41` plus the two source
  fixes (fast run `s1_fix`: fricatives −0.31 dB against `r41`); a full run of it has not been made yet.
- **Gate:** `python3 gate.py` after every change to the body; `gate.py record` only when the plan or sound is meant to change.
- **Stage 0 is built; it waits for the user's listening session 1** (private page "Speaker listening session 1";
  answers are saved in the page's store, document `listening/calib1`). Read them with
  `python3 tools/listening_read.py calib1 <answers.json>`: part 1 says whether the bench distance follows the ear
  (rule in `PLAN.md` §3), part 2 whether R43's switches (`SPEAKER_VELAR2=1 SPEAKER_WLIP=0.25`) become defaults.
- **What fails, by the atlas (R42) and stage 1:** fricatives' shapes and levels (s at the teeth edge, sh without a front
  cavity, f a long lip tube, z without flow), t k (no noise inside the labelled stop); vowels and d g l right alone but wrong in lines (the joins); w still heard as "m".

## Decisions (and why)
- Skill fitted to singers by constrained search, physics derived: the hand-written plan held most of the word gap, and
  the one automatic search so far (R42) was the most productive run in the log.
- Batches with one prediction, records written by the tool: per-run records cost more than the runs and still drifted.
- A gate with loud failures: `v2.py tube` / `bw` had printed nothing since R40 and nobody saw it.
- Environment switches stay as the override mechanism (`--set`), but the values in force live in `body.json` and are
  written into every scoreboard.
- Licences: NUS audio only on the private listening page, never in git; VTL (GPL), TADA and MOCHA reference only.

## Rejected approaches (do not re-propose)
- Neural / sampled singing; output EQ or filtering to hide artefacts; random-noise frication rules.
- Patching closures or the velum on full lines one switch at a time (R6-R17, R29-R35b).
- Overlay rules for clusters (R21, R26): the joins wait for one coupling design (stage 3).
- Whisper as the word judge; the recognizer alone as a line ranker; pressure ratios for velum venting.

## Known issues
- The bench distance has been compared with the ear on one pair only, until session 1 is read.
- `map/open-items.md` is re-read only for rows touched by R36-R43; the rest is as of R30.
- `map/parameters.md` and `code-literals.md` describe the old engine's numbers; v2's constants are in `v2.py` and
  `body.json` (to be generated into the register when stage 1 declares its calibrated gains).
- The fast set is harder than the full set (11.8 vs 11.0 dB): compare fast with fast.

## Next step
1. Read listening session 1 when the user has answered (not answered at 2026-11-10 16:30); write
   `research/listening/calib1.result.json`, one row in `map/13-listening.md`, and make R43 the default (and the
   baseline) if the ear picks it.
2. **Stage 1, noise sources — open; read `research/runs/stage1/note.md` first.** Done: two source faults fixed and kept
   (aspiration is now a flow source; jets at the lips have a source). A joint fit of the three gains
   (`python3 noise_cal.py fit`: JET 1.4, JAQ 0.35, ASP 11.2) takes fricatives in held-out lines from +7.1 to +3.8 dB
   above man-vs-man but is **not default**: the same teeth gain makes sh 13 dB too loud, because the plan's s sits at
   the teeth edge. **Proposed next batch, waiting for the user's go:** fit fricative shapes (place, channel area, lip
   opening; glottal opening for z v dh) together with the three gains on the fit men (KENN SAMF ZHIY), judge on the
   test men and test songs, then an audition. Files: `noise_cal.py`, `atlas.py` (`shape_hook`, `search`), `g_cons.py`
   (the targets), `v2.py` (jet block at the top of the sample loop in `run`).
3. Optional measure: `HB_ROOM=1` adds the recordings' measured 100-300 Hz tail to our side (`room.py`); off by default.
