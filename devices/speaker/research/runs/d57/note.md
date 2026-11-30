# d57 — voiceless stop releases (2026-11-30 05:37-, Opus 5.5)

**User (05:31):** "Its fleece - no change", "still tweet wine", "C sounds most natural" (made default 05:33), "g in range still
almost unheard". 05:37 "go" on: step 1 the t / k release burst, then the voicing after s, then the j.

**Question.** Why do our t / k releases click (exposed once the glottal noise was gated, d56), and what model makes a burst?

**Prediction.** The burst is missing: a bare release transient with too little noise around it.

## 1. Measured (`d57_rel.py`): men sung, a real voiceless closure (>= 30 ms, quiet), then a vowel / w r l y
Re the next vowel's middle, 2-8 kHz (burst 0-5 ms, fric 5-20, asp 20-40), voicing onset, crest (1-11 kHz peak/rms -2..+8 ms)
| | burst | fric | asp | vot ms | crest |
|---|---|---|---|---|---|
| singers t (84) | -2.8 | -7.3 | -3.6 | 24 | 3.8 |
| ours t (D57A, 17) | -21.2 | -12.1 | -8.5 | 42 | 4.6 |
| singers k (123) | -5.1 | -10.6 | -9.1 | 20 | 3.2 |
| ours k (11) | -25.3 | -29.2 | -12.0 | 43 | 5.3 |
| singers p (76) | -10.9 | -17.8 | -11.4 | 18 | 3.6 |
Our bursts are 18-22 dB short and sharper; our voicing comes ~20 ms late (step 2's question too).
Every click left on the 22 lines (d39) sits on a stop release (t/aw, k/aa, sil/t, t/w; D57A).

## 2. Causes found (traces, `a top` / `a cake` / m7)
- VTL's 3 ms noise onset limit (V2_GATE=1) also slows a release: the noise came 6-10 ms after the transient.
  **V2_RELTAU** (s): the onset time at a release (REL_D window, gap not closing). 0.3 ms on `a top`: burst -21.3 -> -10.5,
  fric -12.3 -> -7.3 (singers -7.3), crest 4.5 -> 3.9, clicks 1 -> 0. k and p hardly move.
- The release rate (D24) acts only on the fully shut cells: the cells beside them keep the plan's slow opening and
  become the gap (k: 1.6 cm^2/s instead of 15; t: held at 0.0245 cm^2 for 8 ms). **V2_RELSPAN** (cm^2) extends it over
  the contact. Alone it makes t weaker (-18.7) and k only a little better (-28.5): with the whole contact opening, the
  channel is long (k: 6 cells, 2.3 cm) and its air takes ~3 ms to reach Bernoulli's speed (U/A ~ t / length).
- A short channel length for a peeling contact (viscous only: no effect; viscous + inertance): **unstable** in this
  solver (U/A 19000 cm/s, drops over the lung pressure) — the explicit step cannot carry that light an air column.
  Removed. A peeling contact needs a different treatment (an implicit or analytic orifice at the release).

## 3. 22 lines, V2_RELTAU=0.0003 (D57R) vs D57A
Whisper 0.668 -> 0.717, smooth -2.580 -> -2.580 (m0 +0.10, sw +0.08; m3 -0.07, n7 -0.05), clicks 5 -> 5
(gone: sw t/w, m6 zh/ih; new: coat t/ah, n6 p/iy). Line median t burst unchanged (-21.3): the probe's gain is not general.
Pack renders/listen_d57/<line>_men_A_B.mp3: A D57A | B D57R.

**Reading (so far).** Confirmed: the burst is missing, not the transient too loud. The onset limit is one cause
(fixed for t with V2_RELTAU, off by default); the release's geometry (a long contact opening as one slit, its air
slow to move) is the other, and it needs an orifice model the explicit solver can carry. Open: k, p, the late voicing.

## 4. The glottal brain (`d57_gbrain.py`, score.py SPEAKER_GBRAIN): re-adduction per voiceless consonant, trained on lines 200-259
Target: the sung men's gap from the consonant's end to periodic voice (d57_voice, Boersma periodicity). Loss per
consonant (ms + 0.5 dB). Grid of 12 (readd x shift) applied to all, per-consonant choice, guarded combination.
- Stops learn: readd 0.5, earlier by 20-35 ms -> P 26 -> 10, T 22 -> 16, K 33 -> 23. S / SH best on the rules.
  F / TH: the singers measure voiced there (gap -70 / -80), a bad target; left on the rules.
- The guard (worst-4 lines >= -0.10) rejected every change, down to K alone (-0.136); the run would end on the rules.
  Every pass, however small, moves single lines both ways (worst-4 -0.13..-0.19, best-4 +0.15..+0.32, sd 0.06-0.12):
  the d56 floor (0.025) was for a 0.1% change, not for a real timing change. Not re-tuned mid-run.
- Held out, stop-only candidate (gb_cand.json: P T K readd 0.5, shift -0.035 / -0.02 / -0.02), 22 lines, D57G vs D57A:
  Whisper 0.668 -> 0.691, smooth -2.580 -> -2.620 (n0 'the quick brown fox' -0.34, m3 -0.17, m0 -0.12; moon +0.11),
  clicks 5 -> 3, voice gap dist 25.9 -> 22.8 ms (t>V 45 -> 32, k>V 46 -> 35; singers 21 / 20), vot t 42 -> 35, k 43 -> 35.
  Clips renders/listen_d57/gb/ (A then G, each normal + half speed).

**Reading.** Prediction half right: earlier, faster re-adduction brings the voice back sooner after stops (still 10-15 ms
late: vibration builds over cycles; the rest is the release, section 2) and it removes clicks, but whole-line clarity
does not improve (smooth -0.04, one line -0.34). After s / sh the rules are already as close as this gesture gets.
Not a default; the user's ears decide on the clips.
