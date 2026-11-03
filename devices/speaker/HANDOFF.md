# Speaker — Handoff

_Last updated: 2026-11-03 ~12:00 Vilnius (branch `stage-b`, pushed). Written for a new chat: everything needed is here
or linked._

## Start of a new chat (checklist)
1. Clone `mgrigonis0/Speaker`, `git checkout stage-b`. Read `CONVENTIONS.md`, this file, then in order:
   `research/plan-2026-11-03-model-first.md` (the plan), `research/plan-G-2026-11-03.md` (current phase, fixed
   criteria), `research/g-a-progress-2026-11-03.md` (where G stopped), `research/access.md` (websites).
2. Check the hosts in `research/access.md` reach the sandbox; tell the user which are still blocked.
3. `bash tools/fetch_phase_data.sh` (≈ 1.5 GB: NUS-48E labels + wavs, VocalSet row/scales, GTSinger labels,
   Ruthven rt-MRI masks, Mainka MRI) — data is not in git. Python deps are installed by the script.
4. Optional yardstick: VocalTractLab — build steps in `tools/vtl/README.md` (user OK'd the install 2026-11-03; GPL,
   comparison only, never linked into Speaker).
5. **Answer the open decision below before building.**

## Where we are, in one paragraph
The engine sings in tune but **the words are not understandable** ("row" heard as "rah"). The plan was revised
(2026-11-03): **model first, measured control** — geometric articulators (jaw, tongue, lips, velum, larynx height),
anatomy that scales across sex / age, timing measured from real singers, every change checked against real recordings
and on data it was not fitted to. **Phases R (sources) and M (control measured from singers) are done. Phase G (the
geometric model) has started: the tongue model and the men's vowels pass; two checks failed and wait for the user's
design choice.** The singing engine itself has not been switched to the new geometry yet.

## Open decision for the user (blocking G)
Two G-a checks failed (details `research/g-a-progress-2026-11-03.md`):
1. **G-a.3 women by anatomy scaling: 2 / 5 vowels pass** (two published ratios over-shorten the pharynx: F2 8–14 % high).
2. **G-a.2 male shape vs Story's MRI: median log-area rms 0.45 (limit 0.35)**; female shape passes (0.42 ≤ 0.45). The
   check mixes model reach with "Story is a different person".
**Recommended (asked, not yet answered):** user allows `s3-eu-west-1.amazonaws.com` → download the Dresden Vocal Tract
Dataset (same man / woman: midsagittal shape + 3D areas + measured acoustics): (a) replace G-a.2 with a check on the
Dresden man (same person); (b) women by region-wise scaling (Story, Vorperian et al. 2018 length warping; fetch the
paper), checked on the Dresden woman + Story 1998; (c) VocalSet women's vowels only for F2 / F3 (their F1 locks to 2F0).
Alternative: accept the male shape result as person difference and only redo the women's scaling (weaker).

## Phase results (2026-11-03)
**R — sources** (`research/data-sources.md`): reachable sung corpora (NUS-48E, VocalSet + Annotated, GTSinger labels),
singer MRI (Mainka 2015, CC0), anatomy recipes, VocalTractLab (GPL; built from source in the sandbox; its German speaker
JD3 has no English /r/). Rendered VTL "row" for comparison: `renders/vtl_row.mp3`.

**M — control from singers** (`research/control-measurements-2026-11-03.md`, numbers `renders/control_measurements.json`;
men fit, women held out):
- Sung consonant holds (NUS-48E, labels checked against audio: ~20 ms, duration bias ≤ 10 ms): voiceless stop CV 0.117 s,
  voiced 0.078, voiceless fricative 0.131 (/s/ 0.177), nasal 0.090, /h/ 0.083 (engine: 0.06–0.08). GTSinger shorter
  (stops 0.08, liquids 0.06): label conventions differ → glides timed acoustically.
- /r/ in "row" (acoustic): half-depth 0.118 s, whole 0.245 s, entry 0.153, exit 0.104; F3 dips 730 Hz to ~1640 (women
  ~2160); level dip 6 dB. **Ours: 0.04–0.08 / 0.07–0.12 s, too deep, 10–13 dB gap.**
- Pitch moves inside the consonant: "b" closure −20…−30 ms before the pitch midpoint, y peak −15…−30 ms. **Ours: b
  +0.28 s late.** Our "y" F2 1050 Hz vs singers 1750.
- Consonants hardly stretch with the note (slope 0.01–0.06 s/s). "Row" is nearly a pure [o] (F2 −5 %) in classical
  straight singing. Phrase end: style (clean stop ~30 ms or long decrescendo).
- Held out: 43 / 43 NUS male medians inside the female IQR; r length is a singer choice, not sex.
- Mainka 2015 (full text): singing vs speech larynx −8 mm, hypopharynx area +21.9 % (vol +16.8 %), epilarynx n.s.,
  epilarynx/hypopharynx ratio 0.29 → 0.26; Hammarberg −4.5 dB mean. Our earlier fit (−1.2 cm, +45 %) overshoots.

**G-a — geometry + vowels** (`research/g-a-progress-2026-11-03.md`):
- Anatomy from **Ruthven et al. 2023 rt-MRI hand masks** (5 adults, 392 frames; sex not recorded) — `g_anatomy.py`.
- Tongue (`g_tongue.py`): body circle (R per person 2.4–3.2 cm), root line, jointed blade + tip.
  **G-a.0 PASS: 94 % of frames ≤ 2 mm rms.**
- Tract (`g_tract.py`): measured walls (velum raised, from closure frames) + tongue → gaps → areas by **Baer 1991**
  (pharynx 0.865 S^1.81, mouth 1.27 S^1.40, lips 2.0 h^1.97) + epilarynx 2.4 cm × 0.30 cm² (Story 1996 median) +
  technique (larynx −0.8, hypopharynx ×1.22); female scaling by Vorperian 2011 ratios (y 0.767, x 0.956, lips 1.31).
- Vowels (`g_vowels.py`, ref person S4, posture prior from their frames, ±5 sd limits — widened from ±3 after a and i
  hit them; declared): **G-a.1 PASS 5/5** (a −0.6/−0.1/−1.9, e −1.7/−1.0/−1.2, i +0.3/−4.5/−0.8, o −1.8/−4.0/−5.6,
  u −1.7/−1.8/−3.3 %). G-a.2 / G-a.3: see the open decision. G-a.4 (technique switch) not run.
- Shape check `g_story_check.py` (per set: `python3 g_story_check.py story96|story08|story98_f`; story08 not yet run).

## Structure (`devices/speaker/prototype/`)
- **Engine (unchanged this session):** `phys_tract.py` (acoustic network), `phys_glottis.py` (layered-cover folds),
  `posture.py`, `glottis_posture.py`, `mu_pool.py`, `vt_model.py`, `story_vt.py`, `articulate.py`, `singer.py`,
  `lyrics.py`; gate `gate.py` (34 checks, 24 pass, PH / VC / S2 / LT still on the old MRI singer).
- **Phase M:** `m1_nus_durations.py`, `m1_label_check.py`, `m2_gts_durations.py`, `m3_row_measure.py` (`python3
  m3_row_measure.py` then `... timing`); figures `research/fig/m3_row_*.png`.
- **Phase G:** `g_anatomy.py`, `g_tongue.py` (~13 min), `g_tract.py`, `g_vowels.py` (resumable: `python3 g_vowels.py
  ai`), `g_story_check.py`, `sv_vowel_targets_f.py`; data `story98_female.json` (Story 1998 female areas via TBCM code).
  Results `renders/g_*.json`, figures `research/fig/g_*.png`.
- Sandbox note: runs over ~10 min should be split (background jobs die when the environment restarts).
- Older structure / parameters / decisions: unchanged, see git history of this file (commit 149bc76) and
  `research/engine-architecture.md`.

## Parameters still in the engine (to be replaced in G)
`articulate.DUR` (0.06–0.08), `CV_TRANS` 0.035, `VV_TRANS` 0.12, `VP_LEAD` 0.04, `TAIL` 0.25, `LOWER` (fit), glide
constrictions, `H_ADD`, `TURB_*` (temporary frication). Folds: `TRI` 5, `COLK` 0.03, `POSTURE` LCA = IA 0.45 TA 0.2,
`TA_SCHED`, `P0` 5.7 cmH₂O, `ONSET` 0.45 / `ADD_ONSET` 0.12 s.

## Next steps after the decision
G-a finish (2/3/4) → G-b consonants as articulator targets (/r/ F3 1500–1710, F2 960–1050; /j/ F2 1575–1817; places,
nasal zeros, Birkholz 2013 coarticulation) → G-c gestures and timing (criteria from Phase M, measured with the same
scripts on our render) → G-d noise + bursts → G-e gate + whole line → **G1: user listens to "Row, row, row your boat…"
and a female voice by anatomy alone.** Criteria are fixed in `research/plan-G-2026-11-03.md`.

## Known issues (carried)
Kazoo with loudness (source brightening 4× too steep); clicks at normal level on low notes; ~12 kHz harshness (1D
limit); singer's ring 10–25 dB weak (Zhang 2023: mainly tract, not source); /f/ 16 dB loud; nasal zeros below targets.

## Working rules (user)
User = idea manager (intent, feel, taste, yes/no); Claude = all technical work with a recommendation + one-line reason.
Short plain replies, one digest per decision. Approval per stage: one "go" covers a stage; stop only for listening,
taste or a failed criterion needing a design choice. The aim (clear words, voice as real as possible) outranks the
plan. No fudge factors (Routine 1 rules in CONVENTIONS). Regression gate after every engine change. No UI until words
are understandable. Commit every step; push agreed (user said yes to pushing 2026-11-03).
