# 01 Control — score, timing, gestures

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
| Vurma et al. 2025 (sung voiced consonant duration vs recognition) | — | — | checked, not read |

## Our model
- `score.py` (one score): vowel targets, consonant overlays (virtual targets beyond the wall), tissue-speed gestures
  (`SPEAKER_KIN`, on), contact anchored on singers' closure times, glottal abduction timing (`SPEAKER_GLOT`, fitted to
  /t/ VOT), velum shut at stops, release per sample (`SPEAKER_RELTIME`, with the seal). Control rate 100 Hz chunks.
- `lyrics.py`: text → phonemes (CMU dict, maximal onset).
- Status: built, partial (speech kinematics, overlay rules, no jaw coordination).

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

## Couplings
- Drives 08 (articulator targets), 10 (velum), 04 (abduction, CT plan), 03 (breath plan).
- Read by 02 (the ear integrates only on consonant-free stretches).

## Open questions
- Sung (not spoken) articulator kinematics: no sung rtMRI read yet.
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
