# Archive (moved here 2026-11-10, stage 0)

Not on the live path (`../README.md`). Run a script from inside this folder; `out`, `real`, `refs` here and `renders`,
`research` one level up are links that keep the old relative paths working. Modules that stayed live (`score.py`, `g_*`,
`lyrics.py`, `v2.py` ...) are one level up: add `sys.path.insert(0, '..')` or run with `PYTHONPATH=..`.
Below: the prototype's index as it stood before the move (2026-11-05), for what each file was.

---

# Speaker prototype — what each file is (2026-11-05)

Python / numba offline prototype of the singing body. Run everything from this folder. Data paths: `../research/DATA.md`.
Environment switches (`SPEAKER_*`) are listed with their defaults in `../research/map/parameters.md`.

## The body (what a render runs)
| File | Role |
|---|---|
| `phys_tract.py` | acoustic network: tract, subglottal tree, nose + sinuses, piriform, walls, losses, radiation (176.4 kHz) |
| `phys_glottis.py` | folds (layered cover) inside the network; `simulate_bcm_chunk` = the solver every render uses (contact element, velum membrane, jet source, aspiration) |
| `posture.py`, `glottis_posture.py` | five-muscle laryngeal posture → fold settings |
| `mu_pool.py` | motor-unit ripple (jitter / shimmer) |
| `singer.py` | the singer: breath, pitch and loudness reflexes, feed-forward, chunked render (`sing`) |
| `score.py` | one gesture score: vowels, consonant overlays, glottal and velum timing → per-chunk articulator state and areas |
| `g_anatomy.py`, `g_tongue.py`, `g_tract.py`, `g_vowels.py`, `g_vowels_more.py`, `g_cons.py` | geometry: measured walls, tongue, lips → area function; vowel and consonant targets |
| `lyrics.py`, `shipping.py` | text → syllables; the shipping articulation (geometric) |
| `articulate.py`, `story_vt.py`, `vt_model.py` | older articulation line (Story 2005 model, MRI vowels): baseline for the gate |

## Measures and judges (keep; re-run after model changes)
`gate.py` (regression gate; also runs `map_check.py`), `map_check.py` (is the body map in step with `RUNS.md`: stamps, `Map:` lines), `judge.py` / `judge_words.py` (pitch, Whisper words), `spectro_compare.py` (ours vs singers),
`click_count.py`, `m16_edges.py` (edges, spikes), `m14_contact_check.py` (seal, release shape), `m15_release_hf.py`,
`m15_dbg_render.py` (per-sample record), `m20_tube_release.py` (bench release test), suites `s1_suite_mri.py`,
`s2_suite.py`, `s3g_soft.py`, `iaif.py`.

## Reference measurements of real singers / scans (results in `../renders/*.json`)
`m1_*`, `m2_*`, `m3_row_measure.py`, `m4_consonant_reference.py`, `m5_release_reference.py`, `m8_vot_reference.py`,
`m11_rtmri_kinematics.py`, `m18_*` (rtMRI edges; valid on sub004 only), `m19_mocha_jaw.py`, `sv_vowel_targets*.py`,
`vocalset_brightness_vs_level.py`, `g_dvtd*.py`. `m17_*` is invalid (kept as a record).
`scorecard.py` (PLAN §5 fixed scorecard: words, edges, phones, pitch on three lines; `--rephone`); `m21_velum_hold.py`
(pressures either side of the velum in holds — NB pressure hides a vent: use M23); `m23_hold_flows.py` (mean flows in
each stop hold: glottis in, lips + nose out, velum membrane); `m25_nus_vowels.py` (NUS men's vowel formants, running sung
English); `m26_mocha_open.py` (MOCHA EMA gesture times closing / opening). **Invalid as written:** `m22_closure_flow.py`
(slow `ulp` state), `m24_blowup.py` (threshold fires on voice onset).

## One-off diagnostics of finished steps (history; run only to reproduce a note)
`s1_*`, `s1b_*`, `s2_*`, `s2b_*`, `s2x_*`, `s2y_*`, `s2z_*`, `sa_*`, `sb_*`, `r1b_*`, `probe_consonants.py`, `m6_*`, `m7_*`,
`m9_*`, `sv_fit.py`, `sv_ring_scan.py`, `g_story_check.py`, `code_literals.py`.

## Legacy engines (2026-10-31, before the physical body; not used by renders)
`voice_engine*.py`, `tube_engine*.py`, `song*.py`, `backing.py`, `tube_ab*.py`, `tube_tests.py`, `shimmer_ab.py`,
`listen_step1.py`, `analyze.py`, `audit_tests.py`, `perf_*.py`, `harm_*.py`, `ref_analysis.py` (some S2 diagnostics
still import `tube_engine` for its LF source).
