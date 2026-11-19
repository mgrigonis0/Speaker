# d25 — the clicks are a gap at voice onset; one jet law for the glottis (Opus 5.5, 2026-11-19)

**Question.** The user on d24 B: the click on "cold" is still there, clicks in the row line too, "boat" unchanged. Where is the click?

**Prediction.** If it is the burst, it sits at the release; if it is the voice onset, it sits 40-60 ms later.

**Reading.**
- `d25_clicks.py` (lone >3 kHz ticks): the loudest in moon sits 60 ms after the k's release, at the voice onset (a 48 dB jump in 1 ms), and in moon's "give" and row's "stream" the same: voice onsets after stops. The detector alone does not separate ours from real speech (similar tick rates in NUS read files), so the onset was measured directly.
- `d25_onset.py`, >2 kHz level re the vowel, 2-16 ms after voice onset after p t k: men (NUS, n 80) breath before -2.5, after onset -5.4 / -6.6 / -7.0 / -7.6 dB. Ours (d24 B): breath before +3.8, after onset -21 / -29 / -33 / -9 dB: a ~10 ms hole between the breath and the voice. The click is the burst-plus-breath standing alone before that hole.
- Cause (`/tmp`-style trace in the note's run, d25_thresh): the folds start vibrating late in the re-adduction (area ≤ 0.03 cm²; steadily they vibrate up to 0.15, so it is growth time, not a threshold). The flow then falls under LeTalker's Re 1200 and the breath source switches off before the voice has any high end. The Re law depends on the flow only, not on how fast the jet is: a narrowing glottis with less flow and a faster jet goes silent, which real ones do not.
- Model (`V2_GJET`): the glottal jet as a turbulence source by the same law, the same source spectrum (white below 0.15 v/d) and the same gain as every supraglottal jet (Stevens 1998); no threshold; replaces the LeTalker flow source and its unexplained x9. Nothing fitted: `V2_GJET=1` is the fricatives' gain.
- Checks at V2_GJET 1, none used to set it: vowel HNR 24.7 dB (men 24.3; ours before 38.3 — too clean); onset breath before -4.8 (men -2.5), after onset -5.5 / -6.4 / -9.5 / -6.4 (men -5.4 / -6.6 / -7.0 / -7.6); breath 0.3-3 kHz after p t k -22 to -26 / -24 to -26 / -19 to -22 (men -18 / -22 / -17): 2-6 dB low. The line's k -22.7 (men -14.4).
- Still open: the first 24 ms after the cold k's release are 25 dB thin below 2 kHz (unchanged by every source tried: jet, wall, breath, glottal timing). VOT by place (p too long, k too short).

Renders: renders/d25/{moon,row,sells,coat}_C.wav and coat_B.wav (moon/row/sells B in renders/d24) — B = d24 B, C = B + V2_GJET 1. "coat" = a new line ("Take my coat and walk the long road home"), not tuned on.
