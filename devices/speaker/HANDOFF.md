# Speaker — Handoff

_Last updated: 2026-11-02 (gate added; plan regrouped A–E; Stage A on branch stage-a-losses)_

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
**Plan regrouped (2026-11-02, user):** A tract losses → B articulation (S3 + side cavities + consonant geometry) → C high frequencies + noise (S5 + S4) → D styles (S6 + S7) → E port (S8); UI mockup alongside B. **Approval per stage** (CONVENTIONS).
**Regression gate:** `prototype/gate.py` (S1, S2, phrases, chunk-step detector, same-pitch vowel change, sung /a/ vs VocalSet), baseline `prototype/gate_baseline.json`; main: 19 / 25 pass, fails = known (S1 F2 width, closed lips, piriform zero; snap; one borderline click).
**Stage A in progress on branch `stage-a-losses`** (engine-architecture "Stage A"): losses calibrated on Fant 1972 + Hanna 2016 (S1 closed lips and B1 now pass), but the singer's pitch loop hunts on the new tract (loud phrase ±19 cents) and the vowel-change residual rose (8.6 dB): fix those, then merge. Also merge the gate's per-note click measure.

**S1b (in progress):** piriform fossae now Dang & Honda MRI means (1.75 cm × 0.74 cm² each; /a/ zero 3.99 kHz); fair sung /a/ vs VocalSet (`prototype/s1b_sung_ltas.py`): 2.2–3.1 kHz within ±3 dB, F2 band +7 dB, 3.1–4.3 kHz −11…−15 dB. S2z's "valley" claim was an artefact (steady sims without breath noise). Next: tract loss split vs Hanna et al. 2016 bandwidths (B2 ~30 % narrow, B1 too wide), then S3.

S2 closed. Next: S1 tract bandwidths (the /a/ colour: F2 +5.7 dB, F2–F3 valley −6…−11 dB vs VocalSet, pitch-averaged, `prototype/s2z_f2_pitch_avg.py`), then S3 articulators. Older notes below.

**S2z done:** 0.45 adopted (user: sounds better); the note-change pop was the firmness stepping the folds' rest gap every 10 ms, now ramped (`sing`: `ta_rows`); compensation gain and reflex reset glide too. **S2z-b:** the vowel-change underlayer and the vowel-move bursts were the moving-wall flow stepping every 10 ms; now ramped (`simulate_bcm_chunk` dV0/dV1/S_end, `sing` a_all/v_edge): buzz at changes −62…−67 dB (in-note level), no click events. Left: snap p99 6.6 / 5.3 (≤ 5.2). /a/ 1–2 kHz: source fine, tract formants too narrow (F2 +5.7 dB, F2–F3 valley −6…−11 dB, pitch-averaged): S1 loss physics. Flows now 223–345 mL/s (3–10 cmH₂O). **Proposed:** close S2 here (leftovers listed), then the tract bandwidths (S1 missing parts), then S3.

**S2u done (engine-architecture.md S2u, `prototype/s2_closing_shape.py`):** vs Björkner et al. 2005 baritones our NAQ is 0.06–0.08 from 5.7 cmH₂O (singers reach ~0.07 only at their loudest) and MFDR ~2× theirs; ClQ does not shrink, the flow's fall is 2–2.6× steeper than the area's (inertive skew before closure, not a cut at closure). **S2v done (`prototype/s2_closure_anatomy.py`, `s2_epilarynx_naq.py`):** the skew is mostly tract loading (transglottal pressure ~3× its mean at MFDR; −12 cmH₂O above the folds at 5.7), the rest the glottis' air mass; the fold closes all at once along its length (≤ 0.4 ms). Widening the epilarynx helps but would cost the singer's ring (1/6 rule), so not the fix. Next: decide loading vs area shape from measured near-fold pressure swings and closing-zipper data (PDFs: Sundberg 1999 JASA; Björkner 2006 LPV; Sundberg et al. 2013 J Voice 27:411). **S2w done (`prototype/iaif.py`, `s2_iaif_validate.py`, `s2_vocalset_naq.py`; paid papers not available, so singers measured ourselves):** validated IAIF (±10 %) on VocalSet male /a/ low notes (F0 100–180 Hz, 10 singers): NAQ soft 0.154, loud 0.103, −0.0053/dB. Engine through the same pipeline: 0.099 at its softest (4 cmH₂O) to 0.057 at 10; default 0.074. Engine ~1.5–2× too pressed at every level, half the singers' NAQ change per dB. Target: NAQ ~0.13 at 5.7 cmH₂O, ~0.15–0.19 soft, ~0.10 loud, same pipeline. **S2x done (`s2_lever_test.py`, `s2x_render.py`):** the lever is adduction, not new physics: LCA/IA 0.45 gives NAQ 0.18 / 0.11 / 0.07 (4 / 5.7 / 10), brightening 0.24 dB/dB (VocalSet 0.26; was 0.96), tuning within ±12 c, close vowels off the cap; flow 224–344 mL/s; snap p99 5.3–5.9 (≤ 5.2 not yet) and one isolated click at 5.7. Waiting for the user's listening A/B (`renders/s2x_0.5_*` vs `s2x_0.45_*`); then adopt, fix the click, close S2 and move on (S3). Earlier text below kept for context.

Continue S2, the loud kazoo. Located (engine-architecture.md S2t, `prototype/s2_brightening_split.py`): the fold opening brightens like a singer's (0.3–0.5 dB per dB of level; VocalSet 0.26), but the glottal flow brightens 1.0–1.35 dB per dB: the inertive flow still moving when the area closes is cut off, and that grows with loudness. Epilarynx width does not change the slope. Task: compare the closing-phase flow shape vs loudness (closing quotient, NAQ, MFDR) with published singer inverse-filtering data (Sundberg et al. 1999 JASA baritones; Björkner, Sundberg & Alku 2006 Logop Phoniatr Vocol 31:159: full texts needed, ask the user for PDFs if not open), then fix the too-steep final approach to closure in the layered cover (`phys_glottis` `tri = 5`). Also the clicks/thump at the default 5.7 cmH₂O. Then S5 (~12 kHz), then S3 articulators. Pass: high bands within VocalSet and brightening ≤ ~0.5 dB/dB, snap ≤ 5.2, flows and tuning unchanged; listening check with the user.
