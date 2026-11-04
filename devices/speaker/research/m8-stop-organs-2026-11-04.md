# M8 — how a stop is made: data vs our body (2026-11-04, measurement only, no model change)

## Real data
- **Glottal opening at voiceless stops** (published): opening starts at the oral closure, peak opening 0-10 ms before the
  release (Tashlhiyt singletons, Ridouane et al., PGG + fiberscope, 2 men) / 10-30 ms before release for aspirated stops
  (Löfqvist, Swedish, PGG); re-adduction starts at the release (USC course summary); voiceless 30-100 ms after release.
- **VOT of real singers** (M8, `m8_vot_reference.py`, NUS-48E men sung, release found in the audio by M5): t 46.9 ms
  [14.0-70.8] (n 156), p 23.9 [6.5-40.4] (47), k 39.4 [21.2-61.4] (90). Closure fade measure inconclusive (median 0).
- **Release opening rate** (Massey 1994 MIT thesis, from Fujimura's data): ~100 cm^2/s labial and alveolar, ~25 cm^2/s
  velar; transient lasts 1-3 ms, ~15-20 dB under the following vowel. Hanson & Stevens 2000: the area rises fast, pauses,
  rises again (the burst is the flow during the pause).
- **Intraoral pressure**: builds to about the subglottal pressure (textbook; Massey §2.1).

## Ours (row line, velum + jet on, chunk-end probe)
- /t/ "boat": oral pressure rises to lung pressure (5.6 -> 7.8 cmH2O vs lung 6.5): OK. Glottal area peaks mid-closure
  (0.75 cm^2 at 3.55 s), is 0.40 at 3.58 and 0.20 at the release (3.59), 0.07 10 ms later: **the aspiration is cut off.**
  Score rule: symmetric window centred on the consonant middle (`score.build`, H_ADD) - not the measured timing.
- /t/ "gently" (after /n/): oral pressure only 1-2 cmH2O, glottal flow ~1000 cm^3/s: **the velum is still open during the
  oral closure** (VP_LEAD after the nasal), the air leaves through the nose, no pressure, no burst.
- /t/ "stream": pressure builds (7-19 cmH2O).
- Release opening: /t/ "boat" 0.0014 -> 0.156 cm^2 in 10 ms = ~15 cm^2/s: **~7x slower than the published ~100.**

## Built (2026-11-04, switches, default OFF): SPEAKER_GLOT / SPEAKER_REL / SPEAKER_VELSHUT (score.py)
- Fold timing: GL_PEAK 0.010 s (hand-picked within published), GL_READD **fitted 0.05 s** (M9, `m9_vot_fit.py`):
  /t/ VOT 46.9 ms (renders 0.05 / 0.08 / 0.12 -> 47 / 68 / 105 ms). Held out: /k/ 47-55 ms (men 39 [21-61]: inside),
  **/p/ 57-65 ms (men 24 [6-40]: too long)**.
- Release rate 100 / 25 cm^2/s; velum shut through oral stops (nt of "gently").
- Burst level (10 ms control): t -19...-29 dB re vowel (men -8.9): still low. With 2 ms control (SPEAKER_CPS=500) t
  -10 (median), so the release needs sub-chunk timing; but CPS 500 throws pitch / loudness control off (cents up to 30,
  rms halved): not usable as is.
- Row line (all on + velum + jet + harm areas, `judge_harness_stops3`): HF impulses 12 -> 8, steps >10 dB 2, sample jumps 1x.
