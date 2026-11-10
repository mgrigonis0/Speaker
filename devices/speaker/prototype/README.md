# Speaker prototype — what each file is (2026-11-10, stage 0)

Python / numba offline prototype of the singing body. Run everything from this folder. Fresh container: `tools/setup.sh`
(from the repo root). Method and stages: `../research/PLAN.md`.

## The live path (what a render runs)
`lyrics → score (the plan) → geometry → v2 (the physics) → sound`

| File | Role |
|---|---|
| `lyrics.py`, `lines.py` | text → syllables; the three test lines |
| `score.py` | the movement plan: one gesture score (vowels, consonant overlays, glottal and velum timing) → areas per 10 ms frame |
| `g_anatomy.py`, `g_tongue.py`, `g_tract.py`, `g_vowels.py`, `g_cons.py` | geometry: measured walls, tongue, lips → area function; vowel and consonant targets |
| `articulate.py`, `story_vt.py`, `vt_model.py`, `phys_tract.py`, `sv_fit.py`, `story*.json` | tables and helpers the plan still imports (Story vowel shapes, timing constants) |
| `v2.py` | the physics, per sample at 176.4 kHz: tract, nose, sinuses, piriform, trachea, walls, losses, radiation, two-mass folds, jet and aspiration noise |
| `body.json`, `cfg.py` | the body's declared settings (every value that differs from a code default, with kind / since / why); `cfg` puts them in force. An environment variable overrides one for a single experiment (`bench.py --set NAME=VALUE`) |

## Measuring
| File | Role |
|---|---|
| `gate.py` | after every change to the body (under a minute): tube, losses, vowel pitch, plan and sound unchanged unless meant (`gate.py record`), records in step |
| `bench.py` | the scoreboard: `run <tag> [--fast] [--set ...]`, `diff A B`, `baseline`; writes `../research/runs/<tag>/` |
| `human_bench.py` | v2 sings a man's phrase with his phones, times and pitch; per-phone distance to him and between two men |
| `atlas.py` | every sound alone and in lines against six men; shape search (`search`) |
| `phone_ear.py` | recognizer of human speech (wav2vec2, needs torch) |
| `map_check.py` | are the records in step |

Listening sessions: `tools/listening_page.py` builds the page, `tools/listening_read.py` reads the answers against the bench.

## `archive/`
Everything else, kept runnable for the notes that cite it (run from inside `archive/`; the links `out`, `real`, `refs`
there and `renders`, `research` here keep the old relative paths working): the old engine (`singer.py`, `phys_glottis.py`,
posture, motor units), its gate and scorecard, the judges (Whisper, clicks, edges), the reference measurements of singers
and scans (`m*_`, `sv_*`, `g_dvtd*`), one-off diagnostics of finished steps (`s1_*` … `sb_*`, `r1b_*`, `r32_*`, `v2_probe.py`,
`v2_fric.py`), and the first engines of 2026-10-31. Its own index: `archive/README.md`.
