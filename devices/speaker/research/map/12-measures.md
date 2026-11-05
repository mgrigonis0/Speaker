# 12 Measures, references, yardsticks

> 2026-11-05: the list of data sets (IDs D1-D12, status, licence, fetch) lives in `../DATA.md`; the table below is the
> older per-measure view, kept for its notes.

## References (real singing and scans) — the container is wiped between sessions: "on disk" is checked per session
| Set | Use | Where | On disk 2026-11-04 | Fetch |
|---|---|---|---|---|
| NUS-48E (96 wavs, phone labels) | consonant reference (M4), releases (M5), VOT (M8), release shape (M14), release HF (M15), edges | `/home/claude/data/nus*` | yes (all 96) | `tools/fetch_phase_data.sh` + `tools/fetch_nus_all_wavs.py` |
| VocalSet men / women "row", scales | vowels, LTAS, brightness, clicks on real singing (0-6, mostly 0) | `prototype/refs/vocalset` | yes | `fetch_phase_data.sh` |
| GTSinger English labels | durations | `/home/claude/data/gts` | partial (fetch broke mid-way 2026-11-04) | `fetch_phase_data.sh` step 3 |
| Ruthven rt-MRI masks | anatomy, tongue | `/home/claude/data/ruthven` | yes | step 4 |
| MOCHA-TIMIT msak0 (EMA, one man) | jaw, kinematics (M19) | `/home/claude/data/mocha` | yes (user upload 11-05; re-upload if wiped) | user (CSTR server closed to our tools) |
| Whisper small.en | word judge | `/home/claude/data/whisper` | yes | step 7 |
| **USC 75-speaker rtMRI** (2D video all 75; 3D volumes 35 men / 40 women) | kinematics (M11, 3 men); M17 invalid; M18 edge measures (valid on sub004, not across men) | `/home/claude/data/usc75` | no (re-fetch each session; see "USC 75 holdings" below) | `tools/fetch_usc75.py`; video figshare 26416990; 3D 26420580 |
| **Mainka raw MRI** | technique | `/home/claude/data/mainka` | **no (empty)** | step 5 |
| **Dresden Vocal Tract Dataset** | area → sound | `/home/claude/data/dvtd` | **no** | step 6 |
| VocalTractLab library | read-only reference for published methods (not a yardstick since 2026-11-04 22:53) | `/home/claude/ref/vtl/lib` | built 11-04 (re-build each session) | `tools/vtl/README.md` |

## Yardstick
- **Real singers only** (user 2026-11-04 22:53). VocalTractLab is **not** a yardstick any more: K0.1 / M16 measured it
  spikier than ours (17 / 34 edges over the singers' p90 vs ours 9 / 26), words 0.22 vs ours 0.33, and its clean
  10-20 kHz is a 12 kHz output filter. Kept (GPL, read / run only, `tools/vtl/README.md`) to see how a published
  method was implemented. (The earlier note "clicks 0; releases inside singers" came from `click_count.py`, which one big
  spike can fool; superseded by M16.)

## Tools
| Tool | Measures |
|---|---|
| `gate.py` (+ `gate_baseline.json`) | 34 regression checks (vowels, pitch, clicks, snap, bands …) |
| `judge.py`, `judge_words.py` | per-note pitch / snap; Whisper word recognition (last run 2026-11-04, M16: singers 1.00, ours 0.33, VocalTractLab 0.22) |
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

- 2026-11-05 M18: **USC 75 audio lags its video** by 67 ms median [p10 98, p90 43] (closure centres, aligned files);
  any timing from this dataset's audio must add the per-file offset (`m18_rtmri_edges.av_offset_tokens`). In 86 / 210
  files the 18 audio utterances do not map cleanly onto the 18 words (offsets scatter 0.1-0.9 s). Intensity-deficit
  apertures read a 2-4 mm floor at contact (relative, not absolute zeros). Tools: `m18_rtmri_edges.py`,
  `m18_summary.py` (per-man validation), `m18_qa_sheet.py`, `m18_larynx_pitch.py`.

## Open questions
- A per-consonant "edge" measure at the 1-ms scale that separates real singers from ours (the user's click).

## Full history (from `../notes/engine-architecture.md`, read in full 2026-11-04)
- **Closure snap** (S3b): p99 / median of > 6 kHz level in 2 ms frames; VocalSet 2.3-5.2, ≤ 6. Stage A: judged **per note**
  (whole-phrase median hid close-vowel snap).
- **Harmonic-peak bands** re strongest harmonic (S2c/k): steady-tone radiated bands did not predict phrase renders — judge on
  renders.
- **IAIF** NAQ / ClQ pipeline (`iaif.py`, S2w), validated on LF pulses (0.94-1.17) and on the engine's own flow (0.90-1.04).
- `vocalset_brightness_vs_level.py`, `s2_brightness_per_db.py` (dB per dB), `s2_collision_speed.py`, `s2_closure_anatomy.py`,
  `s1_suite_mri.py`, `s2_suite.py`, `s3g_soft.py` (threshold, onset, snap, report).
- Gate: 25 → 33 → 34 checks; click-count regressions need +35 % (seeded counts differ across machines: 29 vs 39 same code).
- Lesson (S1b): compare like with like — the full singer with breath noise, not steady noise-free tones.

## Run reproducibility and unknown renders (resolved 2026-11-04)
- `hxoff` / `hxseal` (16:53-16:54, earlier part of this session, undocumented at the time) = test 1 runs: seal off + HFX, and seal +
  500 Hz jet + release timing + HFX. Their M14 numbers equal tonight's `hx0` / `hx1` to every digit: **renders are deterministic**
  (same code + switches → same audio; seeded noise).
- M4 limits: hand labels ±10-20 ms; spectral moments in the Jongman convention from memory (primary not read); Whisper word times on
  VocalSet imprecise (repeated "row" crops say nothing).

## Comparison data identified but never fetched (from `../notes/plan-review-2026-11-03b.md`)
| Need | Source | Access | Would close |
|---|---|---|---|
| Vowels across men, women, children | Hillenbrand et al. 1995 (/hVd/, formants every 10 % + wavs) | small download | female / child checks |
| Sung English, sung + spoken pairs | NHSS (NUS-HLT Speak-Sing; 10 singers 5 M / 5 F, 20 songs, 7 h) | public, licence file to read | more test lines, women |
| 3D tracts already segmented | open annotated vocal-tract database (2025; 10 French speakers, 53 volumes, 21 phonemes) | figshare; licence not stated | gap → area calibration across people |
| **Singing articulation** | rt-MRI of 27 trained singers (ESRC Vocal Imitation Study, vocolab.net) | **on request only** | **sung (not spoken) kinematics** |
| Intelligibility yardstick | wav2vec 2.0 lyric recognition (ISMIR 2022) | huggingface | second word judge besides Whisper |
| Folds by sex / age | Titze 1989; fold growth (Vorperian / Kent group) | to read | scaling the folds for women / children |
| Sung resonances by voice type | Henrich, Smith & Wolfe 2011 (22 classical singers: S A T B) | read | R1 / R2 tuning per voice type |

## USC 75 holdings (2026-11-04)
- 2D video, all 75 speakers: `/home/claude/data/usc75/video.zip` (2.55 GB; re-fetch each session from figshare file 26416990).
- 3D volumes: figshare file 26420580, read per file with `remotezip` (~19 MB each); subjects sheet: figshare file 26388174.

- 2026-11-04 M16: `m16_edges.py` (steep 0.3-8 kHz / 5 ms; 1-ms 2-8 kHz spike) with singers' p10-p90 per phone and side
  (`renders/m16_edges_real.json`); Whisper: ours 0.33, VocalTractLab 0.22, singers 1.00.
