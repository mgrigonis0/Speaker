# 01 Control — score, timing, gestures

Synced through: R35b (2026-11-08) — "Our model" and "Open questions" checked against the code defaults on `stage-b`.

## Human
- Consonants hardly stretch with the note; the note's extra time goes to the vowel (NUS, GTSinger).
- Pitch moves during the consonant: the "b" of "boat" closes 20-30 ms before the pitch midpoint (VocalSet row).
- Gestures overlap (coarticulation); the jaw and tongue move together; tissue speed limits everything (rtMRI).
- Singing timing differs from speech: shorter VOT for /p/, longer for /b/, shorter stop gaps (McCrea & Morris 2007;
  Falk et al. 2016 — abstracts).

## Data we hold
| What | Numbers | Where | Status |
|---|---|---|---|
| NUS-48E (12 singers, sung + read, phone labels, 25,474 sung phones) | durations: voiceless stop CV 0.117 s, voiced 0.078; fric 0.131 (/s/ 0.177); nasal 0.090; /h/ 0.083; glides w 0.128, y 0.162 | `/home/claude/data/nus*` (all 96 wavs), `research/notes/control-measurements-2026-11-03.md` | verified (measured); label clock fixed by `M4.label_scale` |
| GTSinger English (phoneme alignment) | stop 0.080 / 0.050, fric 0.120-0.140, nasal 0.080 | huggingface labels | verified (measured); CC BY-NC-SA |
| VocalSet men's / women's "row" line | r half-depth 0.118 s (women 0.17), whole 0.245, entry 0.153 / exit 0.104; F3 dip at r ~1640 Hz | `prototype/refs/vocalset`, `renders/m3_row_measure.json` | verified (measured) |
| Singers' closure / release times | per stop, NUS (anchors for gestures) | `renders/m4_consonant_reference.json` | verified |
| rtMRI kinematics (USC 75-speaker, 3 men, VCV) | closing 96 ms 10-90 %, opening 120 ms; 23 / 19 cm/s; amplitude 1.0-2.3 cm | `renders/m11_rtmri_kinematics.json`, `/home/claude/data/usc75` | verified (measured; speech, 2.4 mm pixels) |
| VOT of singers (NUS men) | t 46.9 ms, p 23.9, k 39.4 | `prototype/m8_vot_reference.py` | verified |
| Sung syllable period (NUS men, vowel onset → next vowel onset, R3) | median 0.347 s [0.254-0.468], n 4071; phrase-final syllable 0.69 s [0.43-1.38], n 733 | RUNS R3; `lyrics.SYL_S / FINAL_S` | verified (measured, hand labels) |
| MOCHA-TIMIT msak0 EMA, connected read speech (D9; one man, 460 sentences, 500 Hz; non-commercial: statistics only) | 10-90 % close / open: lips 40 / 50 ms, tip 50 / 60, dorsum 40 / 60 (n 555 / 1078 / 327); closing reproduces M19 exactly | `prototype/m26_mocha_open.py`, `renders/m26_mocha_open.json`; RUNS R24 | verified (measured; one man, speech) |
| TADA (D14; English gestural model, non-commercial, not in git) | consonant gestures ≈ 67 ms 10-90 % (8 Hz critically damped); consonants in a cluster and across C#C coupled sequentially, not both to the vowel | read as a reference, RUNS R25 / R25b | read (reference only) |
| Vurma et al. 2025 (sung voiced consonant duration vs recognition) | — | — | checked, not read |

## Our model
- `score.py` (one score, defaults as on `stage-b` 2026-11-08): vowel targets, consonant overlays (virtual targets beyond
  the wall); **tissue-speed gestures with connected-speech times per articulator** (`SPEAKER_KIN=1`, `SPEAKER_KINSRC=ema`,
  R25: lips 0.040 / 0.050 s, tip 0.050 / 0.060, body 0.040 / 0.060 close / open, 10-90 %, each divided by 0.507 for the
  minimum-jerk path; `KINSRC=mri` = the old slow-VCV 0.096 / 0.120); contact anchored on the singers' closure times
  (holds, `HOLD`); glottal abduction timing (`SPEAKER_GLOT`, fitted to /t/ VOT); velum shut at stops (`SPEAKER_VELSHUT`);
  the line's **first onset before its first vowel** (`SPEAKER_LEAD=1`, R7); **stop release = Massey's rate decelerating
  into the post-release shape** (`SPEAKER_RELSMOOTH=1`, R27); release per sample (`SPEAKER_RELTIME`, acts only with the
  seal). Built, **off**: consonant takes over in its own hold (`SPEAKER_HOLDWIN`, R21: ear heard cuts after consonants) and
  same-articulator cluster hand-over (`SPEAKER_CLUSTER`, R26: ear not better). Control rate 100 Hz chunks.
- `lyrics.py`: text → phonemes (CMU dict, maximal onset) → syllables; **default score from text alone** (`default_notes` /
  `parse_text`, R4): one note per syllable at MIDI 50, 0.347 s each, the last 0.69 s (NUS, R3).
- Status: built, partial. Plan still wrong on the moon line: clusters with no vowel between (dh of "down the" / "and the",
  s-t-r of "stream", v-m, l-d) and AH F2 (08); no jaw coordination (08, R11).

## Discoveries
- 2026-11-03 Phase M: hand-picked durations replaced by NUS / GTS measurements; consonants do not stretch with notes.
- 2026-11-03: "row" in classical straight takes is nearly pure [o] (F2 −5 %): a strong offglide would be wrong.
- 2026-11-04 M10: our tongue tip moved ~10× faster and up to ~4× further than tissue ("organs spasming"): gesture times
  were hand-picked (35 ms), vowel tip rests sat at a fit floor, no jaw.
- 2026-11-04 M11: tissue-speed gestures built; tip peak 240 → 42 cm/s; user: "they glide … no artifacts like before".
- 2026-11-04 M14 / S2: releases fall on 10 ms chunk edges unless run per sample (up to 10 ms late, ~8× slow): fixed for
  releases (`SPEAKER_RELTIME`). General lesson: anything faster than 10 ms must run inside the chunk.
- 2026-11-04 Birkholz 2013 read (`../notes/sources-read-2026-11-04.md` §3): 6th-order critically damped gestures, τ 7 / 15 / 25 ms (l / stops, r / nasals)
  → 10-90 % 43 / 92 / 153 ms: the 15 ms stops match our rtMRI 96 ms independently. Consonant targets as weighted mixes of
  three measured shapes (in a / i / u); release halfway between the virtual target and the vowel. F2 onsets of fricatives
  (Jongman) are a target for the unmeasured transitions.
- 2026-11-05 M19 (EMA, one man, sentences): into a closure the tongue tip takes **50 ms 10-90 %** [30-60] at 16 cm/s
  peak, lips 40 ms / 19 cm/s, dorsum 40 ms / 13 cm/s, jaw ~3 cm/s — **vs M11's rtMRI 96 ms / 23 cm/s** (VCV, 3 men,
  12 ms frames, different start point). Our gesture times (0.189 s closing) rest on M11: open question before K1.1.
- 2026-11-07/08 (R18-R26, RUNS): the split tests put most of the word gap in the **plan**: VTL physics + our plan "a bit
  more understandable"; VTL's own plan on our timing understood ("give me the moon and the cold night"). Our slow VCV
  gesture times (M11, 0.19 / 0.24 s) took more than a 0.35 s sung syllable; **connected-speech times (MOCHA, M26: close /
  open lips 40 / 50, tip 50 / 60, body 40 / 60 ms 10-90 %) made "sells" "way more understandable"** (R25, default).
  TADA (D14) agrees (consonants 8 Hz critically damped ≈ 67 ms 10-90 %). Cluster takeover rules (R21, R26) not heard as
  better. The first onset before its vowel (R7).
- 2026-11-05 R3 / R4 / R7 (C1): the default score from text (syllable period 0.347 s, last 0.69 s, measured on NUS); the first
  syllable's onset used to start at the voice-start time inside the first note ("She" overlapped "sells", the first vowel
  had no time) → onset before the vowel, first note longer by the lead: fresh lines were heard as words for the first time
  (Whisper sells 0.00 → 0.17, moon 0.00 → 0.25). R2's "/s/ +24 dB, /g/ +24 dB" outliers were a scorecard artefact (R7b).
- 2026-11-07 R19 / R20 (plan vs VTL's plan, same measure): near-closed time ours 96 ms vs VTL 65; clusters / nasals 190-210 vs
  85-107 ms; opening ours 42 vs 14 ms; **/l/ closed in ours, 0.25 cm² open in VTL**. Through VTL's physics our releases are as
  steep as the singers' or steeper → release speed is not a plan fault (R20).
- 2026-11-08 R24 (M26): connected-speech gesture times measured on MOCHA (validated first: closing reproduces M19) — opening
  is 1.2-1.5 × closing, both less than half of M11's slow VCV. R25 near-closed run 160 → 112 ms with every stop / nasal still
  reaching 0; "sells" "way more understandable"; a click in the "str" of "stream" appeared (ear).
- 2026-11-08 R25b: the sounds still shut after R25 are all in same-articulator clusters with no vowel between (dh of "down
  the" 0, s of "stream" 0, v of "give me" 0.0003, dh of "and the" 0.0005, l of "cold" 0) → R26 hand-over opened four of five
  but the ear heard the same clicks (t-l, t-r) and no better words; **R27: those clicks were a corner in the plan's release
  (rate → 0 in one frame)**, fixed by the decelerating release, heard "mostly gone".
- 2026-11-08 R28 (gate on today's body): with R25's gesture times the gate's lyric job counts **67 click events, snap p99 9.62**
  (11-07 gate on R12's body: 26 / 7.85; `SPEAKER_KINSRC=mri` gives 25 / 7.78 again, the release smoothing makes no difference);
  every other gate check is identical. The ear kept R25; the gate's counter reads single HF impulses (12). Open for the user.
  Also: the score's grid (`n_grid`) was taken from a 20-frame sample mean while the singer builds from the mean of all
  chunks — a line near a rounding edge stopped the render (the lyric after R25: 46 vs 47); now the same mean, unchanged elsewhere.
- 2026-11-08 R29 (user hears i2end moon: "many artifacts on consonants"): R25-R27 had only been heard through VTL's physics, i2end is the
  first time through ours. With a validated click probe the moon has 26 clicks (singers 0.2-0.4 /s); with the slow gestures 17 —
  so the base level was there before R25 and R25's fast gestures add ~9 (around k of "cold", l, 1.26 s). The loudest four are
  velum swings (10, R29b), not consonant gestures.
- 2026-11-08 R34: velum timing measured (M27, 10): swing 10-90 % 0.07 s, opening complete at the nasal onset, closing starting at its
  offset — replaces hand-picked `CV_TRANS` / `VP_LEAD` for the velum when `SPEAKER_VPM=1` (R35; default unchanged until the ear).

## Couplings
- Drives 08 (articulator targets), 10 (velum), 04 (abduction, CT plan), 03 (breath plan).
- Read by 02 (the ear integrates only on consonant-free stretches).

## Open questions
- Sung (not spoken) articulator kinematics: no sung rtMRI read yet; the default gesture times are one man's connected
  read speech (MOCHA, R24) — the 50 vs 96 ms disagreement (M19 vs M11) is settled by the ear (R25), not by sung data.
- **Cluster timing** (no vowel between): the remaining plan fault on the moon line (R25b). Two overlay rules failed by ear
  (R21 across vowels, R26 in clusters); TADA's sequential coupling is the published alternative (D14) — not built.
- Coarticulation from data instead of overlay order: Birkholz 2013 (read) mixes three measured consonant shapes per context
  (not a dominance model — that is Birkholz et al.'s earlier work); needs consonant shapes in a / i / u (rtMRI VCV, 3 men, held).
- Vowel-to-vowel and velum timing: not measured (`VV_TRANS`, `VP_LEAD` still hand-picked).

## Full history (from `../notes/engine-architecture.md`, read in full 2026-11-04)
- Stage B(a)3 (11-02): articulation controller: syllables (midi, s, onset, nucleus, coda); **onset consonants before the beat
  (vowel on the beat), phrase-final coda held through a 0.25 s tail**; diphthongs as two targets; /h/ = adduction dip.
- Job 1: `lyrics.py` CMU dict, per-word overrides (sung diction differs from reduced dictionary forms), maximal onset (Kahn
  1976; Selkirk 1982); one syllable per note (no melisma yet). Glides /w j/ as extreme /u i/ + a constriction (Espy-Wilson
  1992: pass). CH = T+SH, JH = D+ZH. Voiceless obstruents: one abduction per obstruent (Löfqvist & Yoshioka 1980, not read).
- Pitch over the phrase: steady plans within 7 c; errors were dynamic (ear windows, carried corrections, sonorants unplanned).
  "-ver" −50 c near threshold pressure (unverified regime effect). /s/+/w/ clusters (sells, sweet) −19 / −43 c.
- Test phrases: "Ah, the moon's gazing over the horizon" (C♯ minor, Stage B), "She sells sweet wine to you", "Row, row, row
  your boat, gently down the stream" (slice 1 onward).

## Slice 1 criteria (2026-11-03) and what they taught
C1 /r/ F3 1500-1710, F2 960-1050 · C2 /j/ F2 peak 1575-1817 · C3 places and nasal zero order m < n < ŋ · C4 r timing
(half-depth 0.08-0.15 s, whole 0.22-0.38, entry 0.11-0.20, exit 0.10-0.13, dip ≤ 8 dB) · C5 "b" closure −45…−10 ms vs the note
change · C6 holds in NUS IQR · C7 /oʊ/ glide (mis-written; C7b: F1 / F2 change inside the singers' IQR: singers' F2 change
−6.3…+22.8 %, median −3.8; F1 −12.1…−2.8 %) · C8 gate · C9 whole line vs singers (reported). Milestone: the user hears the words.
- OW / EY were not diphthongs → "row" heard as "rah" (11-03 mistake).

## Human — from `../notes/voice-research.md` (2026-10-31 survey; secondary sources, status: summary)
- **Pitch gestures between notes (Saitou, Unoki & Akagi 2005):** score step + overshoot (2nd-order, ω 0.0348 rad/ms, ζ 0.5422) +
  preparation (ω 0.0292, ζ 0.6681) + vibrato + fine fluctuation > 10 Hz; **overshoot mattered most** in listening tests.
- Vibrato: 5.5-6.7 Hz (Prame's opera singers), ±50-60 c (10-100); rate rises ~15 % near the note end; mainly on long notes
  (predicted, not always on, ExpressiveSing 2022); training widens extent; also modulates partial amplitudes via formants.
- Timing: sung vowel : consonant ~3 : 1 (speech ~1 : 1); VOT and stop closures shorten (Falk et al. 2016); **the beat lands at
  the end of the onset consonant / start of the vowel** (Zhang & Slocombe 2020) — matches our "consonants before the beat".
- Pitch slides need ≥ ~20 ms to be heard; swoops < 300 ms (Wolfe); note changes land late at slow tempi.
- Vowels are not static: natural formant contours are identified better than flat ones (Hillenbrand 1995).
- Take-to-take variation: humans never repeat a waveform (NNSVS / Sinsy random modulation) — ours is deterministic (12-measures).

## Data checks (from `../notes/control-measurements-2026-11-03.md`)
- NUS: 12 singers (6 M / 6 F by read F0: men 114-130 Hz, women 215-266); labels ~20 ms from acoustic edges (both edges same way:
  durations biased ≤ 10 ms). **Timing is sex-independent:** 43 / 43 male medians inside the female IQR; r length is a singer /
  style choice (row men 0.118 vs women 0.17 s; NUS men 0.120 vs women 0.083: opposite directions).
- NUS vs GTSinger disagree on liquids / glides (r 0.120 vs 0.060 s): **r / w / y timing from acoustic trajectories**, not labels.
- NUS provenance: anonymous re-upload labelled CC BY → statistics only, never shipped.

## Phase G targets not yet checked (from `../notes/plan-G-2026-11-03.md`)
- Women's /r/ by scaling: F3 at the dip 1970-2390 Hz (row IQR) — never tested (no female body yet).
- Consonant length independent of note length: slope ≤ 0.06 s/s (as measured on NUS / GTS) — built as a rule, not measured on
  our render.
- Milestone G1 = the row line heard as words **and** a female voice of the same line by anatomy alone (the second half not
  started).
