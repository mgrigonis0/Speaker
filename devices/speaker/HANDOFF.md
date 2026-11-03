> **Latest handoff (2026-11-03 ~12:00): on branch `stage-b`, file `devices/speaker/HANDOFF.md`.** This copy on main is older. `git checkout stage-b` and read that one (plus `CONVENTIONS.md`).

# Speaker — Handoff

> **Current work is on branch `stage-b`** (Stage A is merged into main). Check out `stage-b` before continuing: the Stage B files named below (`articulate.py`, `story_vt.py`, `story_q.json`, renders) live there until Stage B is approved and merged.

_Last updated: 2026-11-02 (Stage A merged; Stage B in progress on branch stage-b: first sung lyric)_

## What it does
A Max for Live instrument that sings: the user writes lyrics, plays or sequences MIDI notes, and the device sings them. The voice is built from anatomy (lungs, vocal folds, throat, mouth), not samples or neural models, so age, sex, timbre and singer type are physical settings of one engine. Goal: organic and life-like, aiming toward realism. It exists only as an offline Python/numba prototype so far.

## Current state
- **Plan:** `research/engine-architecture.md`, stages S1–S8 with fixed pass criteria (S1 acoustics, S2 voice source, S3 articulators, S4 consonants, S5 3D/high-frequency tract, S6 performance/styles, S7 fry/growl/registers, S8 C++ + Max for Live). Status sections S1 … S2s record every measurement and decision; latest audits `research/routine1-2026-11-01.md` and `routine1-2026-11-01b.md`.
- **Working (offline):** male voice sings a phrase of held notes on /a, e, i, o, u/ in tune (note middles within ~12 cents), soft onset, airflow 220–345 mL/s, contact quotient ~0.4, clean note and vowel changes, optional vibrato and open throat.
- **S2 (voice source): closed 2026-11-02** (engine-architecture.md "S2 closed"): adduction 0.45, NAQ and brightening on the singers' curves, no pops/buzz at note and vowel changes. Carried: snap p99 6.6 / 5.3 (≤ 5.2), flows up to 345 mL/s at 10 cmH₂O, pitch jump CT 0.7 → 0.85, no breathy regime, TA ≥ 0.4 lock-up.
- **S1:** built; on the MRI vowels F2 bandwidths still a bit narrow (median 46 vs 50–90 Hz), closed-lips resonance 213 Hz (150–200), F1 falls when the glottis opens (should rise). Missing parts: valleculae, ventricle, interdental/sublingual cavities, two nasal passages, wall radiation.
- **Not started:** S3 geometric articulators (vowels are interpolated MRI shapes), S4–S8, female/child/older voices, UI, Max for Live.

## Structure (`devices/speaker/prototype/`)
- `phys_tract.py`: S1 acoustic network (branched transmission line at 176.4 kHz: walls, losses, radiation, subglottal tree, nose + sinuses, piriform), `build_voice`, `transfer`, `simulate`. Holds the shared loss fixes: steady-flow friction (`DC_FC`, `_rdc`) and sqrt(f) wall-loss bands (`HF_FC`, `HF_MULT`).
- `phys_glottis.py`: fold models inside the network. `simulate_bcm` / `simulate_bcm_chunk` with fold mode `tri`: 2 one-shape slices, 3 TBCM, 4 sectioned fold, **5 layered cover (used)**: `NSLICE` 12 sections × `NV` 5 cover layers + body, tension coupling, per-point Titze 2002 pressures, collision `colk`·3k(pen + 500 pen³) per layer. Muscle rules `ts_rules` (Titze & Story 2002), `_fibre_stress`, aspiration source.
- `posture.py`, `glottis_posture.py`: five-muscle laryngeal posture (Titze & Hunter 2007) → vocal-process gap, posterior chink, strain.
- `mu_pool.py`: motor-unit ripple (jitter/shimmer). `vt_model.py`: MRI vowel shapes (Story 1996/2008), `sung(name, larynx_drop, hypo_widen)` adds the singer's lower tract (Mainka 2015).
- `singer.py`: `sing(notes, P0=5.7, vib_rate=, vib_cents=)`: pitch map + pitch reflex, loudness reflex, note pressures, onset/release, firmness schedule, chunked simulation; `save`. Pitch-map cache `out/pitch_map.json` keyed by tract hash + `ENGINE_TAG`.
- Test suites: `s1_suite_mri.py`, `s2_suite.py` (singer config), `s3g_soft.py` (threshold/onset/snap/`report`), `s2_brightness_per_db.py`, `s2_collision_speed.py`, `s2_source_check.py`, `s2_lf_through_tract.py`, `s2_lf_render.py`, `s2_feedback_check.py`, `vocalset_brightness_vs_level.py`. Band comparison vs VocalSet: the harmonic-peak method in `vocalset_brightness_vs_level.py` / engine-architecture S2k.
- `renders/`: listening files (latest `s2s_soft/mid/normal/loud.mp3`) and suite JSONs. Older engines (`voice_engine*.py`, `tube_engine*.py`, `song*.py`) are the earlier formant/tube line, kept for reference.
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
**Stage B in progress on branch `stage-b`** (engine-architecture "Stage B …"):
- Done: Story 2005 model (`story_vt.py`), vowels fitted to our MRI vowels with an airway floor (`story_q.json`, within 6.8 %); consonant shapes checked (liquids pass, nasals partial: N1 high); stable closures and a moving velum in the engine; articulation controller `articulate.py` (lyric → per-chunk areas, velum, /h/ adduction; consonants before the beat, final coda held); `singer.sing(None, art=...)`; first render of the user's test phrase `renders/sb_a_lyric_5.7.mp3` (`prototype/sb_sing_lyric.py`), sent to the user for listening.
- Gate on stage-b: 21 / 25 (known fails: piriform zero 3973, PH 5.7 clicks 29, snap 9.6 / 6.1); VC 100 Hz excess 0.24 → 1.13 dB (≤ 6), explained.
- **Next:** (1) the user's listening notes on the draft; (2) the singer's pitch over articulation: vowel glides swing the pitch up to ~±130 cents (worst "ri-", "moon's"): feed-forward over the articulated shape, not only the note's first vowel; (3) the TEMPORARY turbulence source (th, z, v, h; validated < 5 kHz; replaced in Stage C); (4) nasal N1 (velum attachment / nasal volume); (5) side cavities; lyrics → phonemes for arbitrary text.
- **Stage B(b) (geometric jaw / tongue / lips model) DEFERRED (user, 2026-11-02):** not built for now, to save time; Story's model (a) is the articulator. Revisit only if (a) limits us (e.g. needs real articulator controls, /ʊ/-type shape problems, style/age physics). Plan kept in engine-architecture "Stage B plan".
- First listening (user, 2026-11-02): vowels recognisable; words mostly unintelligible as expected without frication noise / bursts.
