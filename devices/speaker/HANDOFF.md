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
   `research/RUNS.md` (R18-R32); the map node of the part in hand (`research/map/`). `research/notes/INDEX.md` says which
   notes are valid.
3. The container is wiped between chats: re-fetch data (`research/DATA.md`; `tools/fetch_phase_data.sh` minus Mainka / Dresden
   is enough for scorecard and gate, ~10 min; `pip install numba` works); rebuild VocalTractLab
   (`tools/vtl/README.md`: g++ the library directly); **TADA must be re-attached by the user** (zip; unpack to
   `/home/claude/ref/tada`, never into git).
4. **Check the map before anything else:** `cd prototype && python3 map_check.py` (0 problems expected; the overview and nodes
   carry `Synced through: R32 (2026-11-08)`). If it fails, fix the map first (code wins), then continue. Every run you close
   needs its `- Map:` line in `RUNS.md` and the stamps moved in the same commit.
5. Long jobs: run with the tool's background mode (not `&`, which dies), cache to `/home/claude/data`. Never
   `pkill -f` a pattern that also matches the command itself (it kills its own shell).
6. Every run into `RUNS.md` first (plan step, body part, data, numeric prediction). The ear decides what is kept.

## Current state
- **Words:** the user's ear is the measure (Whisper only ranks versions). Through VTL's physics our plan now gives
  "sells" "way more understandable"; "moon" still unclear; row "a bit better". Our own physics has **not** been heard
  with today's plan **by the user until R29: the i2end moon (`renders/sc_i2end_moon.mp3`) has many consonant artifacts (see Next step).**
- **Default body** (switches in `research/map/parameters.md`): C1 text → score with the first onset before its vowel
  (`SPEAKER_LEAD`), connected-speech gesture times (`SPEAKER_KINSRC=ema`, R25), smooth stop release
  (`SPEAKER_RELSMOOTH`, R27), √A jet law at 500 Hz (R8), lip exit loss (R12). **Gate on today's body (R28): 35 checks,
  25 pass / 10 fail** (the iteration-0 failures); against the 11-07 gate only the lyric job moved — click events 26 → 67, snap
  p99 7.85 → 9.62 — and that follows R25's gesture times (`SPEAKER_KINSRC=mri` gives 25 / 7.78), not R27. Scorecard i2end:
  words 0.00* / 0.50 / 0.12 (*Whisper looped on the row line), edges over p90 9 / 9 / 4, worst cents 29 / 33 / 14.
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
- Scorecard: line-end vowel reference wrong (final /t/ reads +32 dB); pitch on short notes ("sweet" 127 cents at i2c3a, 33 at i2end: cause not investigated).

## Next step
**Heard (12:10): the i2end moon has "many artifacts on consonants"** — true on our body (R25-R27 were heard only through VTL).
**Heard (12:49): a click on every consonant of `sc_i2vpc_moon`** — R31: the same plan through VTL's physics has a fifth of
our clicks (1.3 vs 7.0 /s; singers ~0) → **the clicks are our physics**; R32: no physics switch removes them (jet / velum / abduction / lip exit / HFX); they are single voice pulses the tube passes with 12-30 dB more HF while a constriction moves; `SPEAKER_TRUE=1` NaNs on the moon. **Next: VTL rebuilt (refused by the sandbox this session: needs the user) → same tube shape through VTL's tube and ours side by side.** The probe misses clicks the ear hears.
**Heard (12:30): `sc_i2vpt_moon` has clearly fewer clicks but "sounds very nasal"** (R30: the 0.10 s swing keeps the port open
0.83 s of the moon's vowels against 0.49 s). R29: `click_probe.py` (singers 0.2-0.4 clicks/s, ours 7/s) finds 26 clicks in the
moon (R25 adds ~9); the loudest four are **velum swings**. R30: `SPEAKER_VPT=0.10 SPEAKER_VPC=1` (swing centred on the old
midpoint) keeps the mean port area (0.162 vs 0.160 cm²), crossing-aligned clicks 12 → 3, total 23, but two strong clicks stay
(0.81 s +20, 1.53 s +26 dB); `renders/sc_i2vpc_moon.mp3` is **waiting for the ear** (still nasal? the two clicks?). Default body
unchanged (`VPT` 0.035 s, `VPC` 0). Then: keep / change; the remaining clicks on oral closures / releases (k, d, dh, l) are the
**physics bench** (VTL's "ada" plan into our tube, one element at a time, PLAN §5b); lead not looked into: the moon's vowels are
15-20 dB darker above 1.2 kHz than the NUS men's; `click_probe.py` is not yet in the scorecard / gate: add it first.
