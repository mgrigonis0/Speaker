# 12 Measures, references, yardsticks

Synced through: R42 (2026-11-09) — tools, yardstick and "discoveries about measuring" checked against `prototype/`, `tools/vtl/` and RUNS R1-R27.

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
- **Since 2026-11-07 (PLAN §5b, user 14:55): VocalTractLab is a reference bench, still not a target.** Its physics is used to
  hear our plan alone (plan bench, `tools/vtl/our_plan_in_vtl.py`) and its own plan to hear what a working plan does
  (`tools/vtl/line_to_seg.py` + `vtl_render.py`); targets still come from the real singers (D1 NUS, D7 USC rtMRI, D2 VocalSet);
  VTL's targets are German speech, one man's anatomy. GPL: run outside Speaker, nothing copied.

## Tools
| Tool | Measures |
|---|---|
| `gate.py` (+ `gate_baseline.json`) | 35 regression checks (vowels, pitch, clicks, snap, bands … and the MAP check); **last full result (R28, 2026-11-08, 623 s): 25 pass / 10 fail; against the 11-07 gate on R12's body (23 / 11) only the lyric job moved: click events 26 → 67, snap p99 7.85 → 9.62, max cents 13.6 → 14.5; LT now runs (2 bands outside, pass)**; the failing checks are the iteration-0 ones (piriform zero, nasal N1, snap, clicks, VC 100 Hz, sung bands, lyric clicks / snap) |
| `click_probe.py` (R29) | **broadband clicks**: 2 ms frames of 6-20 kHz, > 12 dB over the ±25 ms median, merged within 2 ms; validated on singers (VocalSet row 0.2-0.4 /s) vs ours (moon 7 /s at i2end); the 0.5 ms version fired on every voice pulse (useless); times can be matched to the score's events / the velum `vp` crossings |
| `map_check.py` | **the map is in step with the runs** (BODY-MAP and node stamps vs the newest closed run, `Map:` line of every run after R27); called by `gate.py` |
| `scorecard.py` (i0, i1…, `--rephone`) | the fixed scorecard (PLAN §5): Whisper words on the row line and two fresh lines, edges over p90 (`m16_edges.py`), per-phone measures inside the singers' IQR, worst note pitch; baselines `renders/scorecard_*.json`. Known faults: line-end vowel reference (final /t/ reads +32 dB) |
| `tools/vtl/our_plan_in_vtl.py`, `compare_plans.py`, `line_to_seg.py`, `vtl_render.py` | plan bench: our plan through VTL's physics (seconds per line); the two plans compared (narrowest area, near-closed time, opening / closing rate); VTL's own plan from an ARPAbet line |
| `m21_velum_hold.py` (pressure ratio — **misleading**, R13), `m23_hold_flows.py` (mean flows per hold: **the valid velum / leak probe**), `m22_closure_flow.py` (**unusable**: slow mean-flow state, R12), `m24_blowup.py` (**void**: fires on the voice onset, R16) | closure / velum probes |
| `m25_nus_vowels.py` | formants of running sung vowels in the NUS men (5054 tokens) vs ours / VTL's (R23; validated on VTL's own plan first) |
| `m26_mocha_open.py` | closing AND opening 10-90 % times per articulator on MOCHA EMA (R24; validated against M19's closing first) |
| `judge.py`, `judge_words.py` | per-note pitch / snap; Whisper word recognition (M16 11-04: singers 1.00, ours 0.33, VocalTractLab 0.22). **Whisper only ranks versions; the ear decides** (R1: unseen text 0.00 where the row line's 0.33 leaned on Whisper knowing the song) |
| `spectro_compare.py` | ours vs singers per consonant + spectrograms |
| `m14_contact_check.py` | contact flow, pressure behind, release shape (any wav with `--wav`) |
| `m15_release_hf.py` | release 10-20 kHz vs 2-10 kHz |
| `click_count.py` | HF impulses (caveat: fooled by one huge spike; read with release levels) |
| `m15_dbg_render.py` / `singer.DBG` | per-sample network record |
| **`human_bench.py` (R41)** | **the human bench**: v2 sings a NUS-48E phrase with the man's own phones, phone times and pitch (Praat; one declared pitch-correction pass); per phone: log-mel distance (40 bands 0.1-8 kHz, 5 ms, level re the file's vowels, floor −60 dB) mean and 5 ms peak, ours vs that man, the other man (same song) vs him, ours vs the other man; `render` / `batch` / `table` / `report` / `degrade` |
| **`atlas.py` (R42)** | **the sound atlas**: every phone of the six NUS men (sung) → template (median of R41's features) and spread (leave-one-singer-out, p50 / p90); v2 on a-C-a / i-C-i / u-C-u and vowels alone, and in R41's lines; pass = within the men's p90; for failures a search over a simple constriction (place fixed per phone, degree / length / lips / timing free) asks whether the tube can make it; `refs` / `ours` / `search` / `report` (`renders/atlas/report_r42.txt`) |
| **`phone_ear.py` (R41)** | **a listener trained on human speech**: wav2vec2 lv-60 espeak (CTC, IPA); per labelled phone, is the right phone the top token over its interval; men's sung phones 72 % right (vowels 48 %); weights in `/home/claude/data/hf` (not in git) |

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
- 2026-11-05 R2 / R7b: the scorecard's token window held half of each 0.19 / 0.24 s gesture (tokens read 0.25-0.33 s, singers
  0.05-0.15) and its vowel reference came from note-based windows that took the silence before the first onset as a vowel →
  "/s/ +24 dB, /g/ +24 dB" were artefacts (withdrawn); fixed: token = the consonant's hold, vowels = the gaps between tokens.
- 2026-11-05 R10: a **pressure ratio (nasal / oral) hid a 230 cm³/s vent** — the nose radiates the vented air freely (R13:
  use flows, never pressure ratios, for venting). R12: the mean-flow probe state lags ~30 ms (M22 unusable). R16: M24's outlier
  threshold fires on the ordinary voice onset (void). Common cause: probes used before a known-case check.
- 2026-11-07 R20: measure the singers first — "are our releases too slow?" (ours 3 × slower in area) → through VTL's physics
  our releases are as steep as the singers' or steeper: no plan change (a change was avoided). R23: the formant probe was
  validated on VTL's own plan first (textbook values) before reading ours.
- 2026-11-08 R27: **release steepness through VTL's physics is set by the physics whatever the plan's release does** (t 29.9 →
  29.9; with the release at movement speed 30.2): not a plan measure — and the probe was not validated for the plan. The clicks
  were found by ear, then traced to a corner in the plan's area (rate → 0 in one frame).
- 2026-11-08 R28: the fetch script lacked the VocalSet long tones the gate's LT check reads ("failed to run" in every fresh sandbox);
  added (male, /a/). Gate checks that rebuild a network from the phrase's mean length can differ by one section from the frames'
  grid (`r1b_cons_in_context.tf` fixed; `score.build` grid now follows the same mean). numba installs here (0.68.1).
- 2026-11-08 R29: `click_count.py` (1 ms frames, 18 dB) found 6 clicks in the moon where the ear and the spectrogram show many
  more — with 2 ms frames and 12 dB (`click_probe.py`) the moon has 26 (17 with the slow gestures, i2c3a 3.8 /s) against 0.2-0.4 /s
  for singers. The gate's lyric counter has the same blind spot class: it rose 26 → 67 with R25 while the ear (on the VTL plan bench)
  kept R25 — the ear on **our** body (i2end) hears the clicks.
- 2026-11-08 R31: `click_probe.py` (6-20 kHz) finds a click at only 6 / 14 consonants of the moon where the user hears one on
  every consonant: **not valid per consonant** (the clicks are mostly below 8 kHz, 11-04). `click_bands.py` compares bands:
  ours 7.0 / 3.5 / 1.6 /s (6-20 / 2-8 / 0.5-4 kHz), our plan through VTL physics 1.3 / 0.8 / 0.5, singers ~0.

- 2026-11-08 R32: `r32_ablate.py` renders the moon with one switch changed (2 min per render here). The per-sample record
  (`singer.DBG`) keeps only the boundary with the largest > 8 kHz swing — always the glottis — so it cannot locate a tract
  source; a per-boundary record is needed for that. Its clicks (in the 176.4 kHz output) come in trains one voice period apart.
- 2026-11-08 R33: **`click_probe.py` was invalid on our body**: against the ±25 ms median, every glottal-closure frame of a voice
  with little noise between pulses reads ~12 dB over (singers have breath noise; validated on them only). R29-R32's counts were
  ~2.5 × too high (moon 26-30 → ~11). `click_probe2.py` (reference = p90 of ±25 ms, own ±2 frames excluded, > 8 dB): singers 0.00
  /s (max 0.93, 150 files), ours moon 2.96 / row 0.81 / sells 0.97, our plan in VTL 0.54 / 0.41 / 0.65, VTL's own plan 0.00. The
  per-boundary record: `singer.DBG_WIN = (t0, t1)` stores every boundary flow and section pressure per sample inside the window.

- 2026-11-09 R41: **the human bench** (user 18:08: compare against live humans, not feature by feature). Checks: man vs man 8.0 dB <
  ours vs man 11.0; added clicks / muffling are seen at the phones they touch; the recognizer hears the men 72 % right. **Not yet
  validated against the ear**: on the moon renders the user ranked, the recognizer gives 22-30 % for all (the moon has no human
  version, so only the recognizer applies there). First map: see RUNS R41.

- 2026-11-09 R42: **a spectral distance can be matched by the wrong sound**: an unconstrained shape search made "f" from breath through an
  open tract and "d" with nearly shut lips; with the place fixed per phone it is meaningful — but for stops a narrow leak (a
  fricative) still beats a real closure because our closures are silent where the men's labelled stops carry burst + aspiration
  energy: the verdict "a shape passes" is not valid for stops.

- 2026-11-10 stage 0 (`../runs/stage0/note.md`): **one scoreboard** `prototype/bench.py` (fast 8 phrases ~2 min / full 64 + atlas;
  fit songs 05 / 11, test songs 15 / 20; `runs/<tag>/`), **a gate for the live body** `prototype/gate.py` (the old gate is
  `archive/gate.py`), **listening sessions on a page** (`tools/listening_page.py`, `tools/listening_read.py`,
  `../listening/`). The restructured code reproduces the stored R41 table to +0.00 dB on the fast set.
- 2026-11-10 **a check that had gone blind:** `v2.py tube` / `bw` printed no resonances from R40 to R43 (the test puff needed the
  rectangular glottis's collision force to get through; R40's log did not re-run them). Lesson 11 again, on our own known-case
  check: a check that prints nothing must fail loudly — the gate now does. Excitation replaced by a wall step above the shut
  glottis; tube 477 / 1434 / 2394 / 3359 Hz, bandwidths 36.5 / 37.2 Hz (R37's values).

- 2026-11-10 stage 1: **the recordings carry a low-frequency tail** (100-300 Hz: −24 dB at 40 ms, −35 dB at 130 ms into p t k holds, the
  same for six men; nothing above 300 Hz) — the room, measured, `prototype/room.py`. On our side of the comparison (`HB_ROOM=1`) it moves
  fricatives −1.0 and stops −0.5 dB; off by default. My first reading (reverberation in all bands, "half the gap") was a hypothesis and
  was wrong on both counts when measured. `bench.py measure` re-measures stored renders (mp3-decoded: within 0.06 dB of the table).
  `noise_cal.py`: sounds alone against two groups of men (fit KENN SAMF ZHIY / test JLEE JTAN VKOW, `renders/atlas/refs_groups.npy`).
- 2026-11-11 y1 (plan step 1a): **event measures do not pick out what the ear names** (`prototype/yardsticks.py`, `runs/y1/note.md`).
  Per token, ours − the man on stop / fricative / glide / cut / pitch features, scaled by the men's own spread (other man of the song).
  Ours is beyond the men on 70-93 % of all stop, fricative, glide and cut tokens; named vs unnamed AUC 0.40-0.56 (glides 0.69); none
  agrees with the ear's 5-0 for aspiration 9× (≤ 3 of 6; most pairs differ only in breath noise). Known damage on the men's files:
  clicks 74 %, removed bursts 40 % (weak), 3 kHz low-pass 100 %. Usable as per-class gap sizes, not as a judge. Named events:
  `listening/events.json` (48 located, 6 not locatable — e.g. "next → nest": no k in the man's labels).
- 2026-11-12 s8 (`runs/s8` § 2): **a difference of two class medians can move 0.1 dB with no token moving.** "The men
  unchanged" is read per class on the common tokens, paired: mean within ±0.1 dB and no token by more than 1 dB
  (`s8_probe.py paired A B`; both hand-picked, plan revision 8). The women's balance by note gets her own note bands
  (< 270, 270-330, 330-400, 400-470, ≥ 470 Hz; `m1.py balance / bynote --women`).
- 2026-11-13 s9 (`runs/s9`): **the sound ran 0.227 % behind its plan since R36.** `v2.synth`'s default frame rate was 100
  while every plan is built at `v2.CPS` = 100.227 (1760 samples): at the bench's stops the sound lagged the singer's
  labels by 3.6 ms in the median, 15.7 at most, inside 15 ms edge windows. Fixed (default `CPS`): men stop edges all
  34.2 → 28.9, failing vowels 2.7 → 1.9 %; women gap +1.41 → +1.31, failing 8.2 → 6.8 %. Numbers before revision 9 were
  measured on the slow clock; compare only rows rendered after it.
- 2026-11-14 a1 (`runs/a1`): **read a release-anchored measure on each voice's own release.** P1 and `asp_bynote.py` placed
  the window on the singer's release while ours released a median 13 ms later (p 35): half of "the breath is short" was the
  window. The release detector validated on our own renders: the largest 6 ms rise of the 2-8 kHz level, 3.8 ms early on
  p t k, 50 of 60 within 6 ms; **not usable on b d g** (before the hold's quietest point on 9 of 21 d).

## Open questions
- **The human bench against the ear**: does the bench's ranking of two versions follow the user's? (Pairs to be heard.)
- A per-consonant "edge" measure at the 1-ms scale that separates real singers from ours (the user's click): `click_probe.py` (R29) does it for the moon (singers 0.2-0.4 /s vs 7 /s); not yet in the scorecard or the gate.
- **A plan-bench measure that sees a corner in the plan's release** (area slope breaks per 1-ms frame works: R27) — validated
  on a known case? Not yet.
- Scorecard: the line-end vowel reference (final /t/ +32 dB), pitch on short notes (02). Whisper on the row line looped "O, O, O …" at i2end (0.00): a ranker fault, not a word read.
- The gate's click counter against the user's ear: **settled at R29** — the ear on our own body (i2end moon) hears the many clicks the gate counted (26 → 67 with R25's faster gestures); the counter is right, but blind to the broadband ones `click_probe.py` sees. Open: put the probe into the scorecard / gate.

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
