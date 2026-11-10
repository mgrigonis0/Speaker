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
   `research/RUNS.md` (R18-R43); the map node of the part in hand (`research/map/`). `research/notes/INDEX.md` says which
   notes are valid.
3. The container is wiped between chats: re-fetch data (`research/DATA.md`; `tools/fetch_phase_data.sh` minus Mainka / Dresden
   is enough for scorecard and gate, ~10 min; `pip install numba` works); rebuild VocalTractLab
   (`tools/vtl/README.md`: g++ the library directly); **TADA must be re-attached by the user** (zip; unpack to
   `/home/claude/ref/tada`, never into git).
4. **Check the map before anything else:** `cd prototype && python3 map_check.py` (0 problems expected; the overview and nodes
   carry `Synced through: R43 (2026-11-10)`). If it fails, fix the map first (code wins), then continue. Every run you close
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
**R36 (18:04-, user "go"): engine v2** (`prototype/v2.py`; the whole physics layer rebuilt in one per-sample design from the
papers; old engine untouched, default unchanged). Uniform tube exact; moon **0.81 clicks /s** with every piece on (old 2.96,
our plan through VTL 0.54), **0.27 /s** without the displacement flow of shut cells (`V2_DISP=0`: the k of "cold" was air
squeezed out of 16 cells that shut together). So the old engine's clicks were mostly its own construction. With real seals
the closures go silent (g −94, n-d-dh −55, k −77 dB; singers −18...−27): the **voice bar** (wall radiation, Birkholz & Zhang
2025; cavity expansion, Rothenberg 1968) is the next piece, then pitch reflexes (v2 −60...+61 cents) and noise gains.
v2 since (11-09): R37 √f friction + wall heat conduction; R38 noise by place (teeth dipole only near the teeth: the short
hisses at g / dh / d-dh gone, ear 16:53 asked for it); R39 active pharyngeal expansion in voiced holds (Rothenberg: 8 ml, 80 ms;
voicing kept through the d, gated on the breath being up); R40 triangular glottis (voiced 4-12 kHz −38.9 dB re loud, singers
−36; pitch −7...+14 cents with `V2_F0Q1=173`). Render with `V2_DISP=0 V2_F0Q1=173 python3 v2.py moon <tag>`. Open: the
consonant transients now stand out against the darker voice (dh frication, the k's closure-side jet burst; clicks 1.88 /s),
/s/ 6-12 dB weak and fricatives too bright (v2 noise gains not calibrated on v2), the dh of "and the" nearly shut in the plan.
`renders/v2_moon_r38/r39/r40.mp3` wait for the ear.
**R41 (user 18:08): the human bench** (`prototype/human_bench.py`, `phone_ear.py`; needs all NUS wavs via `tools/fetch_nus_all_wavs.py` and `pip install torch transformers` from PyPI — the pytorch.org index is blocked here). v2 sings 64 NUS phrases with the men's own phones / times / pitch: 11.0 dB from the man vs 8.0 man to man; a recognizer of human speech hears 35 % of our phones vs 72 % of theirs; worst w, hh, f, t, sh→s, k→t, d→t; 5 ms jumps in every class. **Every engine change is measured here first** (`batch 8 <files>`, `table`, `report`); Ear 20:37 agrees with the distance on the first pair, not with the recognizer.
**R42 (user 20:39): the sound atlas** (`prototype/atlas.py`, `renders/atlas/report_r42.txt`): every sound of six NUS men vs v2 alone and in lines. 13 pass; 10 pass alone, fail in lines (vowels, d g l: joins); 14 fail alone, mostly too quiet / silent. Shape search: plan for w (lips shut instead of narrowed), ng, m, v, s, ch, jh; physics for f th z sh hh (noise too weak) and t k (burst / aspiration). Ear 11-10: the better w / s shapes sound closer.
**R43: plan shapes** (`SPEAKER_VELAR2=1 SPEAKER_WLIP=0.25`, off until heard): w lips 0.07 → 0.25 cm²; velar contacts kept on the velum in front of the velopharyngeal port (next to /a/ they ran past it and cut the nose off: ng silent). Lines (held out): w gap +13.2 → +2.9 dB, ng +5.1 → +2.9, all 11.0 → 10.8; the recognizer still hears w as m. Bench renders: `HB_TAG=r43`. **Next:** the ear on `renders/hb_trio_JLEE_sing_05_p01_man_r41_r43.mp3`; then v2's noise sources (f th z sh hh, t / k bursts), then the joins. VTL source (GPL, read-only) re-clone:
`git clone --depth 1 https://github.com/TUD-STKS/VocalTractLabBackend-dev /home/claude/ref/vtlsrc`
(`notes/web-search-2026-11-08.md`). Earlier: velum timing from MOCHA (R34-R35b, switches `SPEAKER_VPM` / `VPS`, off).
