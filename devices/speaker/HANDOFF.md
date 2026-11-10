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
- **Stage 1 stops (2026-11-10 evening):** the bench released every stop at the end of the man's label, but the men's labels
  hold closure + release; measured release points (b .85 d .77 g .68 p .78 t .54 k .60 of the label, `human_bench.REL_FRAC`,
  default) cut the stop-edge error on the test songs 80 → 34 dB and stops' distance 14.2 → 12.5 dB. Aspiration 9× (not default)
  → 28.8. Both wait for session 2.
- **Listening session 1 answered (16:14), read:** the bench distance does not rank phrases like the ear (rho +0.20, rule
  −0.6), nor the recognizer; R43 got no preference (stays off). The ear names consonant events — hiss at closures, cuts,
  missing p / t, wrong notes, muffled — and `prototype/stop_edges.py` measures all three stop faults on R43 against the men.
  Results: `research/listening/calib1.result.json`, `map/13-listening.md`.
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
- The bench's per-phone distance does not follow the ear at phrase level (session 1); use it for gross checks only.
- `map/open-items.md` is re-read only for rows touched by R36-R43; the rest is as of R30.
- `map/parameters.md` and `code-literals.md` describe the old engine's numbers; v2's constants are in `v2.py` and
  `body.json` (to be generated into the register when stage 1 declares its calibrated gains).
- The fast set is harder than the full set (11.8 vs 11.0 dB): compare fast with fast.

## Next step
1. **Read listening session 2** when the user has answered (page "Speaker listening session 2 — stops", artifact
   88ccbf27-c800-4ce8-8a45-8577f8029aff, document `listening/s2`; `python3 tools/listening_read.py s2 <answers.json>`,
   tags r41 / s1_c1f / s1_c2_asp9). If C1 wins: today's changes stand (they are already default). If aspiration 9× wins:
   set `V2_ASP` 9 in `body.json`, `gate.py record`, baseline → `s1_c2_asp9`.
2. **Stage 1, stops, still open:** the closing hiss (d +15 fit / +3 test, k +9 test, b +6 / +10 dB at the closing edge):
   for k it is the jet source while the constriction passes 0.3 → 0 cm² over ~20-30 ms (`/tmp`-free trace in the note).
   Candidate, physics not a gain: the jet speed is taken from flow / area and capped at the lungs' Bernoulli speed; the
   pressure drop across the constriction is what sets it. Plan it in `research/runs/stage1/note.md` first.
3. Then fricative shapes with the gains (batch B's proposal). Pitch: "wrong note" notes on the bench lines.
