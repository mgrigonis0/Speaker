# 12 Measures, references, yardsticks

## References (real singing)
| Set | Use | Where | Status |
|---|---|---|---|
| NUS-48E (96 wavs, phone labels) | consonant reference (M4), releases (M5), VOT (M8), release shape (M14), release HF (M15), edges | `/home/claude/data/nus*` | in hand |
| VocalSet men / women "row", scales | vowels, LTAS, brightness, clicks on real singing (0-6, mostly 0) | `prototype/refs/vocalset` | in hand |
| GTSinger English labels | durations | huggingface | labels only |
| USC 75-speaker rtMRI (3 men) | kinematics | `/home/claude/data/usc75` | in hand |
| Ruthven, Mainka, Dresden | anatomy, technique, area → sound | `/home/claude/data/*` | in hand |

## Yardstick
- VocalTractLab (GPL, read / run only): `tools/vtl/README.md`; full line `tools/vtl/row_full.seg` →
  `renders/vtl_row_full.mp3`; clicks 0; releases inside singers.

## Tools
| Tool | Measures |
|---|---|
| `gate.py` (+ `gate_baseline.json`) | 34 regression checks (vowels, pitch, clicks, snap, bands …) |
| `judge.py`, `judge_words.py` | per-note pitch / snap; Whisper word recognition (last run 2026-11-03: singers 1.00, ours 0) |
| `spectro_compare.py` | ours vs singers per consonant + spectrograms |
| `m14_contact_check.py` | contact flow, pressure behind, release shape (any wav with `--wav`) |
| `m15_release_hf.py` | release 10-20 kHz vs 2-10 kHz |
| `click_count.py` | HF impulses (caveat: fooled by one huge spike; read with release levels) |
| `m15_dbg_render.py` / `singer.DBG` | per-sample network record |

## Discoveries about measuring
- 2026-11-03: NUS label clock wrong (M4 `label_scale`); labels misplace bursts 20-40 ms → releases found in the audio.
- 2026-11-04: the 5 Hz probe flow lags ~30 ms and cannot show a seal; use instantaneous contact-boundary flow.
- 2026-11-04: M5 window reached the previous stop → fixed (start after the previous release).
- 2026-11-04: click counter normalisation caveat; word judge not run for ~13 renders (Routine 2).

## Open questions
- A per-consonant "edge" measure at the 1-ms scale that separates real singers from ours (the user's click).
