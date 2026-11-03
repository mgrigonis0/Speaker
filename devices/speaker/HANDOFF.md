# Speaker — Handoff

_Last updated: 2026-11-03 (branch `stage-b`). **Read first: `research/plan-2026-11-03-model-first.md` (the current plan).**_

## Where we are, in one paragraph
The engine sings in tune but **the words are not understandable** (user: "row" heard as "rah", r barely heard). A
comparison with 9 VocalSet male singers and a Routine 1 audit showed why: each part was calibrated on its own number,
the whole never against real singing; the control (timing, durations, glides) is mostly hand-picked; and too much recent
work fitted numbers instead of modelling parts. **The plan was revised (user, 2026-11-03): model first, measured
control.** The geometric articulator model (jaw, tongue, lips, velum, larynx height; earlier deferred) is now the core,
anatomy scales across sex / age, timing comes from measured singers, every change is tested on whole sung lines against
real recordings and on data it was not fitted to. **Phase R done (2026-11-03): `research/data-sources.md`; plan
refined (§5a, §6). Phase M done (2026-11-03): `research/control-measurements-2026-11-03.md`,
`renders/control_measurements.json`. Next: Phase G step plan `research/plan-G-2026-11-03.md` → the user's "go"** — see "Next step".

## What it does
A Max for Live instrument that sings: the user writes lyrics, plays or sequences MIDI notes, and the device sings them. The voice is built from anatomy (lungs, vocal folds, throat, mouth), not samples or neural models, so age, sex, timbre and singer type are physical settings of one engine. Goal: organic and life-like, aiming toward realism. It exists only as an offline Python/numba prototype so far.

## Current state (measured)
- **Folds / source (S2) and tract acoustics (S1, Stage A):** closed and kept (gate S1/S2 pass except piriform zero 3973 Hz).
- **Articulation (Stage B, Story 2005 model — to be replaced by geometric articulators):** lyric → phonemes (CMU dict,
  `lyrics.py`); vowels recalibrated to VocalSet male singers (cardinal vowels within ~3 %; shared epilarynx tube, larynx
  −1.2 cm, hypopharynx +45 %, `articulate.LOWER`); closures, nasals (paired sinuses), /l r/, /w j/, affricates,
  voiceless abduction, TEMPORARY frication source; pitch feed-forward over vowels and voiced sonorants.
- **Against the singers ("Row, row, row your boat, gently down the stream", `research/row-comparison-2026-11-02.md`):**
  in tune (±15.5 c); singer's ring 2.4–3.3 kHz 10–25 dB weak; no /oʊ/ glide (OW, EY not diphthongs); /r/ ~70 ms vs ~0.2 s;
  no stop bursts; frication weak above 5 kHz.
- **Gate** (`prototype/gate.py`, 34 checks, ~10 min): 24 pass, 0 regressions vs baseline. **Caveat:** PH / VC / S2 / LT
  run the old MRI-vowel singer, not the shipping (Story) singer — to be pointed at the shipping singer (plan §7).
- **UI mockup:** Design canvas "Speaker — device UI mockup" (A one strip / B compact tabs) — **parked by the user** until
  words are understandable.

## Structure (`devices/speaker/prototype/`)
- `phys_tract.py`: S1 acoustic network (branched transmission line at 176.4 kHz: walls, losses, radiation, subglottal tree, nose + sinuses, piriform), `build_voice`, `transfer`, `simulate`. Holds the shared loss fixes: steady-flow friction (`DC_FC`, `_rdc`) and sqrt(f) wall-loss bands (`HF_FC`, `HF_MULT`).
- `phys_glottis.py`: fold models inside the network. `simulate_bcm` / `simulate_bcm_chunk` with fold mode `tri`: 2 one-shape slices, 3 TBCM, 4 sectioned fold, **5 layered cover (used)**: `NSLICE` 12 sections × `NV` 5 cover layers + body, tension coupling, per-point Titze 2002 pressures, collision `colk`·3k(pen + 500 pen³) per layer. Muscle rules `ts_rules` (Titze & Story 2002), `_fibre_stress`, aspiration source.
- `posture.py`, `glottis_posture.py`: five-muscle laryngeal posture (Titze & Hunter 2007) → vocal-process gap, posterior chink, strain.
- `mu_pool.py`: motor-unit ripple (jitter/shimmer). `vt_model.py`: MRI vowel shapes (Story 1996/2008), `sung(name, larynx_drop, hypo_widen)` adds the singer's lower tract (Mainka 2015).
- `story_vt.py`: Story (2005) area-function model (tiers I–IV, Tables I/II). `story_q.json`: its coefficients fitted to the VocalSet singers (`sv_fit.py`; old MRI fit in `story_q_mri.json`). `lyrics.py`: text → syllables (CMU dict, maximal onset, [ARPAbet] override). `articulate.py`: lyric (syllables, ARPAbet) → per-chunk areas on the simulation grid, own lengths, velum port, /h/ adduction, vowel weights; `LYRIC` = the test phrase. `sb_sing_lyric.py` renders it. Checks: `sb_story_check.py`, `sb_consonant_check.py`, `r1b_sung_vowels.py`, `r1b_cons_in_context.py` (shapes as played).
- Singer comparisons: `sv_vowel_targets.py` (singers' F1–F4 and band levels from VocalSet), `sv_fit.py`, `sv_ring_scan.py`, `sb_listen_b.py row` (the test line), `sb_pitch_plan.py` (plan-only pitch check), `sb_fric_calib.py`, `sb_glide_check.py`, `sb_nasal_scan.py`. References in `prototype/refs/` (not in git): fetch with `tools/remote_zip.py` (see `research/row-comparison-2026-11-02.md`; `tools/vocalset_selection.txt` has one line with two paths joined).
- `singer.py`: `sing(notes, P0=5.7, vib_rate=, vib_cents=, art=, plan_only=)`: pitch map + pitch reflex, loudness reflex, note pressures, onset/release, firmness schedule, chunked simulation; `save`. Pitch-map cache `out/pitch_map.json` keyed by tract hash + `ENGINE_TAG`.
- Test suites: `s1_suite_mri.py`, `s2_suite.py` (singer config), `s3g_soft.py` (threshold/onset/snap/`report`), `s2_brightness_per_db.py`, `s2_collision_speed.py`, `s2_source_check.py`, `s2_lf_through_tract.py`, `s2_lf_render.py`, `s2_feedback_check.py`, `vocalset_brightness_vs_level.py`. Band comparison vs VocalSet: the harmonic-peak method in `vocalset_brightness_vs_level.py` / engine-architecture S2k.
- `renders/`: listening files (latest `sb_b_row.mp3`: the test line after the vowel recalibration) and suite JSONs. Older engines (`voice_engine*.py`, `tube_engine*.py`, `song*.py`) are the earlier formant/tube line, kept for reference.
- Run: `pip install -r prototype/requirements.txt` (+ ffmpeg); in the claude.ai sandbox `NO_PROXY=localhost,127.0.0.1 no_proxy=localhost,127.0.0.1 pip install --break-system-packages numba praat-parselmouth`. References: `tools/fetch_references.sh` (VocalSet subset via HTTP range reads from Zenodo; the selection file has one malformed line; male /a/ straight files are what the S2k–S2s comparisons use). From `prototype/`: `python3 singer.py`, `python3 s2_suite.py 1 current`, `python3 s1_suite_mri.py`.

## Parameters (singer.py / phys_glottis.py)
| Name | Value | Purpose |
|---|---|---|
| `TRI` | 5.0 | layered-cover fold |
| `COLK` | 0.03 | collision scale (contact pressure 0.5–2.4 kPa; in vivo 1.0 / 1.8 / 3.8 kPa soft / normal / loud) |
| `POSTURE` | LCA = IA 0.45, TA 0.2 | phonation posture (S2x: 0.5 closed the folds at once, pressed NAQ + kazoo; 0.6 closed the posterior gap) |
| `TA_SCHED` | 0.12 / 0.27 / 0.27 at 3.5 / 7 / 10 cmH₂O | firmness follows breath (keeps flow human, Zhang 2015); capped: TA 0.33 at low CT period-doubles |
| `P0` | 5.7 cmH₂O | default effort (user's choice between soft and normal) |
| `ONSET`, `ADD_ONSET` | 0.45 s, 0.12 s | adduction leads, breath ramps through threshold |
| `vib_rate`, `vib_cents` | off (test: 5.8 Hz, ±65 c) | CT vibrato; reflex expects it |
| `SUNG_KW` | {} (test: larynx −1.6 cm, hypopharynx +45 %) | open-throat option (MRI path) |
| `articulate.LOWER` | epilarynx 0.5 cm² × 2.8 cm, larynx −1.2 cm, hypopharynx +45 % | singer's lower tract on the lyric path (fitted to VocalSet formants; to become anatomy + technique) |
| `TURB_K`, `TURB_FREE`, `TURB_TEETH` | 3.7e-9, 0.2, 1.1 cm | TEMPORARY frication source (Wilde 1995: /ʃ θ/ fit, /f/ 16 dB loud) |

## Decisions (and why)
- Anatomy-based synthesis, not neural or sampled: one engine whose settings are physical.
- Every number from a source or a measurement; every stage judged against published data and VocalSet in time-frequency, not averages. Routine 1 (CONVENTIONS.md) audits plan vs code on request.
- Steady (mean) airflow gets pipe friction, sound keeps the 1 kHz boundary-layer value, and wall losses grow with sqrt(f) above 1.5 kHz: the 1 kHz value on the mean flow held ~4 cmH₂O above the glottis and starved the folds.
- Collision softened to measured contact pressure: the hard IF72 bounce raised the pitch floor ~35 % and shortened contact.
- Fold contact must be local and spread upward: one-shape and sectioned folds could not give both soft contact and singer-like 5–9 kHz levels; the layered cover can.
- Kazoo diagnosis: an LF source through our tract lands near VocalSet at 5–9 kHz, so the 5–6.6 kHz excess is the source; ~12 kHz is the tract (piriform resonances, 1D limit → S5). Tract feedback strength is set by epilarynx width (real physics: a singer-type setting).
- Diagnostics run on the same acoustic model as the singer (loss fixes live once in `phys_tract`).
- **2026-11-03 (user): the aim outranks the plan; model the parts, measure the control.** Structure from physics and anatomy; numbers are measured physics, measured control, or a few declared calibration constants validated on held-out data; fudge factors get replaced by model changes (CONVENTIONS, Routine 1). Geometric articulators (B(b)) un-deferred: Story's statistical vowel coefficients cannot generalise across singers.

## Rejected approaches
- Neural singing in Max (not real-time, not anatomical); WORLD resynthesis (gives up the anatomy engine).
- Harmonic low-pass / EQ on the output: the cause must be fixed in the physics.
- Speech flow norms as singer targets without checking singers; LCA 0.6 (closes the posterior gap).
- Cover viscosity between layers at the measured damping: no measurable effect.
- In-vivo linear contact law (Díaz-Cádiz 2019) as is: our folds reach contact with too much momentum (8 kPa).
- Excised-larynx contact ratio 0.51–0.88 × Psub as the target: in vivo is ~2.6 × Psub at normal loudness.
- Closure speed as the kazoo cause (collision/peak ratio 0.45 is within the measured spread).

## Known issues
- Kazoo returns with loudness (brightening 4× too steep): the main remaining source problem.
- Clicks/thump at normal level from firm folds on low notes; `TA_SCHED` cap only partly fixes it.
- ~12 kHz harshness from the tract (S5). Close vowels /i/, /u/ run at the pressure cap.
- Onset rise 40–50 ms (VocalSet p10 51 ms). Subglottal mean-flow resistance ~0.
- VocalSet comparisons are male /a/ only, without loudness or microphone matching.

## Next step
**Plan: `research/plan-2026-11-03-model-first.md`** (aim, principles, keep / replace list, phases R → M → G, milestone G1,
carried open items). Approval per stage (CONVENTIONS); nothing gets built without the user's "go".
1. **Phase R — done 2026-11-03** → `research/data-sources.md`. Reachable from the sandbox: Zenodo (NUS-48E sung +
   read with phone labels; VocalSet + Annotated VocalSet incl. female "row"; Mainka 2015 singer MRI, CC0), GitHub, PyPI.
   Blocked: figshare, huggingface, sail.usc.edu. Open questions for the user: OK to install VocalTractLab (GPL, as a
   yardstick only)? Allow figshare / huggingface (optional)?
2. **Phase M — done 2026-11-03** (`research/control-measurements-2026-11-03.md`). Measured: sung consonant lengths
   (NUS-48E, GTSinger; stops/fricatives/nasals longer than our holds), r as a slow F3 glide (half-depth 0.12 s, whole
   0.25 s; ours 0.04–0.08 / 0.07–0.12, too deep, 10–13 dB level gap), pitch changes inside the consonant (ours: b 0.28 s
   late), "row" nearly a pure [o] in classical singing, consonants hardly stretch with the note; Mainka: larynx −0.8 cm,
   hypopharynx +22 %, epilarynx unchanged (our fit −1.2 / +45 %). Open: Mainka tables (fetch needs user OK), bursts /
   frication in row, VV and velum timing; figshare files blocked at `s3-eu-west-1.amazonaws.com`.
3. **Phase G — in progress (2026-11-03): `research/g-a-progress-2026-11-03.md`.** G-a.0 tongue model vs MRI PASS
   (94 %), G-a.1 men's vowels PASS 5/5; G-a.2 male MRI shape FAIL (0.45 vs 0.35); G-a.3 women by scaling FAIL 2/5
   (shape PASS). Waiting for the user's design choice (scaling method for women; male shape check). Engine not switched.
   Phase G (plan) + scaling anatomy + gestures + noise placed by geometry; gate on the shipping
   singer; **milestone G1: "Row, row, row your boat…" heard as the words by the user**, within the singers' measured range.
Working rules agreed 2026-11-02/03: no rushing; judge the whole line against real recordings and the user's ears; no UI
until words are understandable; run Routine 1 on request (it now checks the whole vs the aim and modelling vs
number-picking). History: `research/engine-architecture.md`, audits `research/routine1-2026-11-03.md` (latest).
