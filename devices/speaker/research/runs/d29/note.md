# d29 — "sweet" still heard as "sleet" in FL: what separates the men's sw from sl (Opus 5.5, 2026-11-19, long run)

**Question.** The user still hears "sleet" in set FL (d28: the s front yields; lips round through the s). Which acoustic
cues separate the men's s + w from s + l before a front vowel, and where does ours sit on them?

**Prediction.** Literature (O'Connor et al. 1957; Polka & Strange 1985; Espy-Wilson 1992): l vs w is carried by F2 / F3
at the sonorant's onset and by the transition's abruptness. d28 added the s's rounding (Mann & Repp 1980: listeners
expect an s lowered before a rounded sound and compensate; an unlowered s points to an unrounded sonorant).

**Reading.**
- Men, LibriSpeech spoken, s + {w, l} + front vowel (`d29_swsl.py men`; n 141 w, 150 l). Medians, w / l:
  s centroid (1.5-7.5 kHz, last 40 ms) **3700 / 4721**; sonorant level re vowel -4.9 / -1.9 dB; F2 minimum 960 / 1118;
  F3 there 2457 / 2638; F1 at voice onset 416 / 374; voicing rise in 25 ms 5.9 / 5.6 dB (not a cue); voiced sonorant
  48 / 43 ms (not a cue). Logistic model (standardized, 5-fold cv 0.77): weights s centroid +1.30, level +0.91, F1 -0.49,
  F3 +0.37 ... ; the s centroid alone 0.76, every formant alone 0.49-0.67. **The s is the cue.**
- Ours, set I and FL: P(l) 0.3-0.6, outside both groups: s end 4600-5340 Hz (the l side), w F2 minimum 520-750 (behind
  every man's w), level -9 .. +3.5.
- Why our rounding barely lowered the s: a tube model of our s front (channel exit -> lips, source at the teeth) puts the
  front-cavity peak at 5.3 kHz; narrowing the lips RAISES it (0.7 cm^2: 6.1 kHz) and only protrusion lowers it
  (+0.8 cm: 4.0 kHz). Toda et al. 2002 find the same for English sibilants. Our w rounds by narrowing (lips 0.62 cm^2,
  protrusion 0.23 cm).
- Men's w locus (`d29_wlocus.py`, n 1072): F2(w) = 0.25 F2(vowel) + 496; before iy 998 Hz, before ao 668; after s the same
  slope. Ours: one w for every vowel.

**Changes (switches, all off; gate passes).**
- `V2_JTOL=0.25` (engine): of near-equal constrictions (within 1.25 x the narrowest) the jet is the one nearest the lips.
  Fixes d28's collapse (a protruded s moved its jet to a palatal cell 6 cm back; the s fell 35 dB). With it the protruded
  s holds (-17 dB re the vowel mid-s; -14 unprotruded).
- `SPEAKER_LIPAHEAD=2`: look-ahead rounding with opening and protrusion (1 = opening only, d28).
- `SPEAKER_GLIDE_LIB=5 / 8 / 11`: w refitted (`d29_wprot.py`, d27_wfit's cost) with protrusion fixed at 0.5 / 0.8 / 1.1 cm:
  the men's w F1-F3 reached with lips 0.62 / 0.60 / 0.68 cm^2 (`g_cons.json` w_prot5 / 8 / 11).
- `SPEAKER_WCOART=0.2`: the w's tongue moves by 0.2 x (next vowel's tongue - mean vowel tongue); the engine's w F2 against
  the men's per-vowel medians: slope 1.03, rms 108 Hz (fixed w 124). Scaled down per w until the tract is nowhere narrower
  than the fixed w's (back vowels pinched the pharynx to 0.05 cm^2): back vowels keep the fixed w.
- Tried and dropped: a later glottal re-adduction after voiceless fricatives (our voicing after s comes 18 ms late and
  13.7 dB abrupt; men s + eh: 4 ms, 3 dB). Lagging the glottis only delayed voicing (26-32 ms), still abrupt: our s's
  tongue channel opens 10-40 ms after its hold while the folds are already closed. The abruptness is not a w / l cue in
  the men (5.9 vs 5.6 dB) and is left as a separate naturalness item.

**Result (set P11 = I + FRONT_SHARE + LIPAHEAD=2 + JTOL 0.25 + WCOART 0.2 + GLIDE_LIB 11; `sets/P11.env`).**
- s end centroid 3690-3915 Hz (men's w 3700; I 4600-5340); w F2 before iy 1008-1052 (men 960-1245); P(l) 0.09-0.33
  (I 0.27-0.59). P8 (protrusion 0.8): s end 4210-4490, P(l) 0.21-0.84.
- Word bench (d27_bench, 40 words): 2.76 (I 2.77). "sweet" s 5593 -> 5292 Hz (men's whole s 4734), w F2 741 -> 934.
  "way" sung 3.07 -> 2.16, spoken 1.32 -> 2.05; "walk" sung 4.97 -> 5.33; nothing else moves > 0.05.
- Still on the l side: the sonorant's level in its first 25 ms (ours -6 .. +2 dB re the vowel, men's w -4.9).
- Sung men (GTSinger EN-Tenor-1 + NUS, `d29_swsl.py men sung`; only n 14 w / 23 l): the s's end separates them here
  too, **4284 / 5402 Hz**; the level does not (-3.9 / -3.9 dB); onsets are steep in both (rise 28 / 23 dB, ours 11-19:
  not abnormal for singing). The sung model calls every render of ours w (P(l) 0.00-0.05) with our w F2 outside its
  range: not trusted at this n.
- Calibration choice: P11's s end (3690-3915) matches the spoken men (3700) and lies below the singers' (4284); **P8**
  (protrusion 0.8 cm: 4206-4493) matches the singers. Bench P8 2.75 (I 2.77, P11 2.76). P8 is the main candidate.
- Renders: `renders/d29/{sw,sells,coat,wr}_{I,P3,P8,P11}.wav`, `sweet_{I,P8,P11}.wav` (P3 = P11 with the old w: protrusion 0.23); listening set `renders/d29/listen`:
  `{sweet,sw,sells}_I_P8_P11.mp3` play I, P8, P11 with pauses.
- Map: none (defaults unchanged); HANDOFF 53.
