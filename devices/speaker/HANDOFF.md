# Speaker — Handoff

_Last updated: 2026-10-31_

## What it does
A Max for Live instrument that sings: the user writes lyrics, plays/sequences MIDI notes, and the device sings them. The voice is built from anatomy (vocal folds, throat, mouth) rather than samples or neural models, so age, sex and timbre are settings of one engine. Right now it exists only as an offline Python prototype.

## Current state
- Working (offline Python): formant singing engine that renders lyrics + notes to audio; 6 anatomy presets (young baritone, deep bass, older man, young woman, older woman, child); C-minor demo song "what a good day, what a nice time to smoke a rolley".
- Working: real-vs-synthetic analysis (Praat via parselmouth) against 3 real a cappella clips.
- User verdict: v1 male "way better than imagined"; v2 lineup "not bad" but still robotic.
- Not started: Max for Live device, C++ engine, UI, lyrics input, MIDI handling.

## Structure
- `research/voice-research.md`: full research (anatomy, acoustics, variation, synthesis mapping, physical modelling, real-vs-synth comparison). Live doc with charts: https://claude.ai/artifact/PGdcF4AbX9myYBN6CDSL1e
- `prototype/voice_engine.py`: v1 engine. Klatt-style cascade/parallel formant synth: KLGLOTT-type pulse (open quotient, tilt), jitter/shimmer, flow-gated aspiration, nasal pole/zero, parallel frication; phoneme tables (`VOWELS`, `CONS`), score → segments → parameter tracks; Saitou F0 model (`second_order`).
- `prototype/voice_engine2.py`: v2 on top of v1: `PRESETS`, breath intakes, phrase-start scoops, phrase-end creak, open-phase F1/B1 shift, formant tuning (F1 ≥ 1.05·F0), smoothed coarticulation, formant drift, tremor. `render_voice2(..., ah_scale, breath_k)`.
- `prototype/song.py`: v1 full song → `out/rolley_*`. `prototype/song2.py`: v2 six-voice lineup of "what a good day" → `out/good_day_lineup_*`; calibrates noise on the full lyric, then breathiness per preset to an HNR target. `prototype/backing.py`: backing band (from song.py).
- `prototype/analyze.py`: jitter, shimmer, HNR, pitch micro-variation bands, vibrato stats, loudness/tilt dynamics, formant steadiness → `out/compare.json`.
- `renders/`: the delivered mp3s, spectrograms, `compare.json`.
- Run: `pip install -r prototype/requirements.txt` (+ ffmpeg), `tools/fetch_reference_sounds.sh`, then from `prototype/`: `python3 song.py`, `python3 song2.py`, `python3 analyze.py`.
- Flow: lyrics/notes → syllables (onset, vowel, coda, notes) → timed segments → per-sample tracks (F1–F3, B1–B3, AV, AH, AF, OQ, tilt, FNZ) + F0 contour → numba synth core → mix.

## Parameters (preset fields in `PRESETS`)
| Name | Range used | Purpose |
|------|-------|---------|
| transpose | −12 / 0 / +12 st | octave vs the baritone melody (key stays C minor) |
| fscale | 0.93–1.40 per F1/F2/F3 | non-uniform tract scaling (Peterson & Barney ratios) |
| F4, F5 | 3250–5600 Hz | upper resonances (tract length) |
| oq, tilt | 0.55–0.70, 0.34–0.50 | pulse shape: pressed ↔ breathy, brightness |
| breath | 0.9–2.6 | breathiness (voiced segments only) |
| jitter, shimmer | 0.4–1.2 %, 3–6 % | cycle-to-cycle irregularity |
| vib_rate, vib_depth | 4.5–6.0 Hz, 12–80 cents | vibrato |
| tremor | (cents, amp, Hz) | older voices |
| creak, cscale, sf_boost | 0–0.5, 1–1.15, 0–4 dB | phrase-end period doubling, consonant tempo, singer's formant |

## Decisions (and why)
- Source-filter formant synthesis first: controllable, real-time-cheap, intelligible; physical tube model is a later option (research shows real-time is feasible).
- Onset consonants end on the note-on; vowel gets the rest (singing beat alignment research).
- Noise levels are calibrated against measured vowel level, never fixed numbers: phrases without /s/ or /t/ broke a per-phrase calibration (v2 bug), so calibrate on the full lyric.
- Breathiness scaling applies only while voicing; breaths and consonants keep their calibrated level (v2 bug: breaths became loud hiss).
- Stop bursts set explicitly to −18 dB re vowel (`song2.py`).

## Rejected approaches
- Neural singing (DiffSinger etc.) inside M4L: not real-time in Max; user wants the anatomy-based engine.
- Fixed per-preset noise gains: levels drift with tract/pitch; always measure.
- My own HNR estimator for calibration: disagrees with Praat by ~6 dB; use Praat's measure (published norms use it).

## Known issues (measured, see research "Why it still sounds robotic")
- No "air": 8–16 kHz is 20–26 dB below real singers (v2 worse than v1).
- Brightness falls with loudness (real: rises); timbre varies 2–4× more than real.
- v2 roughness past clinical thresholds (woman: shimmer 10.6 %, jitter 1.4 %; Praat HNR 15.5 dB).
- KLGLOTT pulse rated least natural in listening tests; pitch randomness too fast, too little slow drift.
- Consonants are the weakest part (t, k especially).

## Next step
Wait for the user's "go" on the ranked plan in `research/voice-research.md` → "Design changes": (1) air as shaped noise above ~4 kHz + F6–F8, (2) one "effort" control coupling loudness, tilt, open quotient, aspiration, (3) LF pulse with per-cycle variation, (4) recalibrate with Praat (young: jitter 0.3–0.6 %, shimmer 2–4 %, HNR 20–27 dB). Files: `prototype/voice_engine2.py`, `prototype/song2.py`, verify with `prototype/analyze.py`. Open question for the user: a cappella reference recordings of the target voice style would give firmer targets than the 3 clips used.
