# Morning report, overnight run B, 2026-12-07 (go 08:29)

**Status.** All five stages done. No default changed. The gate is green and everything is pushed. The new settings are
options, off by default.

## Measured (the Row bench: ours and 20 real singers on the same song)

- **The timbre's largest gap is the o.** "Row" is sung three times plus "boat".
  - His o has no ring at 2.5-3.2 kHz (−17 to −24 dB under the real singers).
  - Her o carries its second resonance too high and strong (+15 dB at 1.6 kHz).
- **Our voices are steadier than real ones.**
  - Shimmer (cycle-to-cycle level change): ours man 1.30 %, woman 1.10 %; the real singers 2.23 % / 1.53 %. Ours is
    below every real singer.
  - Partial flicker: the man is at 0.4-0.75 of real.
- **Our resonances are narrower than measured in people.** Closed-glottis widths: ours 23-40 Hz, people about 50-90 Hz
  (Hanna et al. 2016).
- **The vowel after b / d arrives 35-60 ms late** (ours about 60 ms, real about 25-30). Part of it: after a voiced
  stop, the folds regrow their swing as slowly as at a phrase start.
- **A confound caught.** Real singers' vibrato inflates partial flicker 2x, so ours is compared only with the singers'
  straight takes.

## Waiting for the ear

**Main pair: all the candidates together**, so the difference can be heard at all:
- start of the song: `listen_A_today_start.wav` against `listen_all_start_B.wav`;
- end of the song: `listen_A_today.wav` against `listen_all_end_B.wav`;
- each file is the man, then the woman, on the same notes;
- the files are in `research/runs/d110/listen/`.

**B contains:**
1. resonance losses as measured in people (`V2_BL` 2.5);
2. shimmer at the real singers' level (`V2_GEO_SHIM_M` 0.03, `_F` 0.015);
3. her darker sung o (`fem_vowels_d110o`);
4. her open ee (`fem_vowels_d110e`; F2 width 566 → 50 Hz, F3 toward her ring);
5. the folds' fast regrowth after a voiced stop (`V2_GEO_ONSET_MID` 0.01).

On the bench, B stays at 135 measures outside the real middle half (today 135) with the same clarity.

**If B is better:** split it next. The single-change pairs are ready in the same folder: `listen_her_sung_o_B`,
`listen_regrowth_B`, `listen_shimmer_*`, `listen_losses_*`, `listen_her_ee_open_B`.

**Before any of 2 or 5 becomes a default:** shimmer and the fast regrowth live in the numba kernel only. They must be
added to the C++ core (`source/core`) and checked sample for sample (`tools/core/cpp_check.py`).

## Traced, not offered

- **His o's ring cannot be made by the vowel posture.** A wider throat, F3 targets, a longer epilarynx and side
  branches off all failed.
- **Lighter walls** move F1 +8 %: rejected.
- **The l / m / r lengths.**
  - Shorter l and nasal holds bring them to real lengths but cost clarity (her Whisper 0.35 → 0.00): rejected.
  - A wider l channel changes nothing.
  - The l's slow transitions remain the open question.
