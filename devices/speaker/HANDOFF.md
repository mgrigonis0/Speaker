# Speaker — Handoff

_Last updated: 2026-11-02 (Stage B Job 1 done on branch stage-b: preliminary Stage B complete, listening session next)_

## What it does
A Max for Live instrument that sings: the user writes lyrics, plays or sequences MIDI notes, and the device sings them. The voice is built from anatomy (lungs, vocal folds, throat, mouth), not samples or neural models, so age, sex, timbre and singer type are physical settings of one engine. Goal: organic and life-like, aiming toward realism. It exists only as an offline Python/numba prototype so far.

## Current state
- **Plan:** `research/engine-architecture.md`: stages A tract losses (merged) → **B articulation (in progress, branch `stage-b`)** → C high frequencies + noise → D styles → E port; UI mockup alongside B. Every step's measurements are in its section. Audits: `research/routine1-2026-11-02-stageB.md` (latest), earlier `routine1-2026-11-01*.md`.
- **Working (offline):** male voice sings held vowels in tune (gate phrases within 15 cents) and a first lyric ("Ah, the moon's gazing over the horizon") on Story's 2005 area-function model: vowels as played within 7.4 % of the MRI vowels, closures (b d g m n ng) closed, /r/ and /l/ shapes, moving velum, /h/ as an abduction dip, coarticulation timing (CV 35 ms, VV 120 ms).
- **Lyric now:** per-note cents 2, 12, 5, −8, 6, −1, −50, 13, −5, 12, −3 (10 of 11 within 15); temporary frication noise on th, z, v, s, sh, f, h.
- **S1 / S2:** closed (S2 carried items: snap per note, no breathy regime, TA lock-up). S1 left: piriform zero 3973 Hz (4–5 kHz).
- **Not built:** stages C–E (3D high-frequency layer, real noise sources and bursts, styles, port); female/child/older voices; melisma; Max for Live.

## Structure (`devices/speaker/prototype/`)
- `phys_tract.py`: S1 acoustic network (branched transmission line at 176.4 kHz: walls, losses, radiation, subglottal tree, nose + sinuses, piriform), `build_voice`, `transfer`, `simulate`. Holds the shared loss fixes: steady-flow friction (`DC_FC`, `_rdc`) and sqrt(f) wall-loss bands (`HF_FC`, `HF_MULT`).
- `phys_glottis.py`: fold models inside the network. `simulate_bcm` / `simulate_bcm_chunk` with fold mode `tri`: 2 one-shape slices, 3 TBCM, 4 sectioned fold, **5 layered cover (used)**: `NSLICE` 12 sections × `NV` 5 cover layers + body, tension coupling, per-point Titze 2002 pressures, collision `colk`·3k(pen + 500 pen³) per layer. Muscle rules `ts_rules` (Titze & Story 2002), `_fibre_stress`, aspiration source.
- `posture.py`, `glottis_posture.py`: five-muscle laryngeal posture (Titze & Hunter 2007) → vocal-process gap, posterior chink, strain.
- `mu_pool.py`: motor-unit ripple (jitter/shimmer). `vt_model.py`: MRI vowel shapes (Story 1996/2008), `sung(name, larynx_drop, hypo_widen)` adds the singer's lower tract (Mainka 2015).
- `story_vt.py`: Story (2005) area-function model (tiers I–IV, Tables I/II). `story_q.json`: its coefficients fitted to our MRI vowels. `articulate.py`: lyric (syllables, ARPAbet) → per-chunk areas on the simulation grid, own lengths, velum port, /h/ adduction, vowel weights; `LYRIC` = the test phrase. `sb_sing_lyric.py` renders it. Checks: `sb_story_check.py`, `sb_consonant_check.py`, `r1b_sung_vowels.py`, `r1b_cons_in_context.py` (shapes as played).
- `singer.py`: `sing(notes, P0=5.7, vib_rate=, vib_cents=, art=)`: pitch map + pitch reflex, loudness reflex, note pressures, onset/release, firmness schedule, chunked simulation; `save`. Pitch-map cache `out/pitch_map.json` keyed by tract hash + `ENGINE_TAG`.
- Test suites: `s1_suite_mri.py`, `s2_suite.py` (singer config), `s3g_soft.py` (threshold/onset/snap/`report`), `s2_brightness_per_db.py`, `s2_collision_speed.py`, `s2_source_check.py`, `s2_lf_through_tract.py`, `s2_lf_render.py`, `s2_feedback_check.py`, `vocalset_brightness_vs_level.py`. Band comparison vs VocalSet: the harmonic-peak method in `vocalset_brightness_vs_level.py` / engine-architecture S2k.
- `renders/`: listening files (latest `sb_a_lyric_5.7.mp3`) and suite JSONs. Older engines (`voice_engine*.py`, `tube_engine*.py`, `song*.py`) are the earlier formant/tube line, kept for reference.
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
| `SUNG_KW` | {} (test: larynx −1.6 cm, hypopharynx +45 %) | open-throat option |

## Decisions (and why)
- Anatomy-based synthesis, not neural or sampled: one engine whose settings are physical.
- Every number from a source or a measurement; every stage judged against published data and VocalSet in time-frequency, not averages. Routine 1 (CONVENTIONS.md) audits plan vs code on request.
- Steady (mean) airflow gets pipe friction, sound keeps the 1 kHz boundary-layer value, and wall losses grow with sqrt(f) above 1.5 kHz: the 1 kHz value on the mean flow held ~4 cmH₂O above the glottis and starved the folds.
- Collision softened to measured contact pressure: the hard IF72 bounce raised the pitch floor ~35 % and shortened contact.
- Fold contact must be local and spread upward: one-shape and sectioned folds could not give both soft contact and singer-like 5–9 kHz levels; the layered cover can.
- Kazoo diagnosis: an LF source through our tract lands near VocalSet at 5–9 kHz, so the 5–6.6 kHz excess is the source; ~12 kHz is the tract (piriform resonances, 1D limit → S5). Tract feedback strength is set by epilarynx width (real physics: a singer-type setting).
- Diagnostics run on the same acoustic model as the singer (loss fixes live once in `phys_tract`).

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
**Plan (2026-11-02, user):** A tract losses → B articulation (S3 + side cavities + consonant geometry + a TEMPORARY turbulence source) → C high frequencies + noise (S5 + S4) → D styles (S6 + S7) → E port (S8); UI mockup alongside B. **Approval per stage** (CONVENTIONS). Full history of every step: `research/engine-architecture.md` (S1 … S2z, Stage A, Stage B sections).
**Regression gate:** `prototype/gate.py`, baseline `prototype/gate_baseline.json` (after Stage A). Run after every engine change.
**Stage A: merged** (tract losses calibrated on in-vivo data).
**Stage B in progress on branch `stage-b`** (engine-architecture "Stage B …" sections; latest "Stage B, Job 1"):
- Done (preliminary): Story 2005 articulator; closures, nasals (paired sinuses: N1 285–308 Hz), /l r/, /w j/ glides, affricates; voiceless consonants (abduction); TEMPORARY turbulence source (Stevens U³A^−2.5 + teeth obstacle, calibrated on Wilde 1995: /ʃ θ/ pass, /f/ 16 dB loud); text → phonemes (`lyrics.py`, CMU dict + [override]); pitch feed-forward over vowels and voiced sonorants, consonant-aware loudness/pitch ears (10 of 11 notes within 15 c); jet loss fixed (full below 0.1 cm²). Side cavities evaluated, not built (no measured gain now; Stage C).
- UI mockup: Design canvas "Speaker — device UI mockup", options A (one strip) / B (compact tabs): **waiting for the user's choice**.
- Gate: `prototype/gate.py` (~8 min + the lyric job). Known fails: piriform zero, PH snap / clicks, AR /r/ F3 1246, AR N1 308, AR lyric (“-ver” −50 c, clicks, snap), LT (needs `tools/fetch_references.sh`).
- **Next:** the user's big listening session (`renders/sb_b_lyric.mp3`, `sb_b_second.mp3`, `sb_fric_calib.mp3`); then close Stage B → Stage C (high frequencies + noise: 3D layer, real noise sources, bursts, /f/ level, /s/ above 5 kHz). Carried into C: "-ver" pitch near threshold, /s/+/w/ cluster pitch ("sells", "sweet"), /ʃ/ peak 2.06 kHz, nasal zeros, snap / clicks in voiced constrictions.
- **Stage B(b) (geometric jaw / tongue / lips model) DEFERRED (user, 2026-11-02):** not built for now, to save time; Story's model (a) is the articulator. Revisit only if (a) limits us (e.g. needs real articulator controls, /ʊ/-type shape problems, style/age physics). Plan kept in engine-architecture "Stage B plan".
- First listening (user, 2026-11-02): vowels recognisable; words mostly unintelligible as expected without frication noise / bursts.
