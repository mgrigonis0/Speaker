# d32 — broad tuning run: narrow lips, the shape of /u/ and w, the w's transitions, h, diphthongs (Opus 5.5, 2026-11-19 night)

**Question.** The user (21:55): set U is "an overall improvement", but "W gets into trouble when changing fast from
another consonant" and "we" still sounds a little like "lee"; OWN made the default ("home way better"). A broad run:
why is U's narrow-lipped w too quiet, what is still l-like in w, and what else measurably falls short (bench: h worst).

**Prediction.** The engine loses too much sound through a ~0.2 cm^2 lip opening (a nonlinear loss term).

**Reading.**
1. **Narrow lips are not an engine fault** (`d32_lips.py`, the tract at the w of "we", only the lip tube scaled): level
   0 / -3.1 / -5.1 / -7.1 / -13.7 dB at 1.0 / 0.5 / 0.3 / 0.2 / 0.1 cm^2 with F1 669 -> 306. The kinetic loss off
   (V2_KIN=0), the lip-jet gain off (JLAB=0) or the glottal jet off (GJET=0) change it by <= 0.7 dB: linear acoustics.
2. **Our back rounded shapes are built around the wrong constriction.** By distance from the lips (cm^2):
   Story et al.'s MRI /u/ (vt_model): 0.65 / 2.34 / 5.41 / 4.70 at 1-4 cm, 0.14 at 8 cm (velar), wide pharynx;
   ours uu: 0.50 / 0.27 / **0.19** / 0.76 (pinched 3 cm behind the lips, the place of an l), 2.71 at 8 cm (velum open).
   oo the same (0.23 at 3 cm vs Story's 8.6). Every formant-fitted w (w_lib .. w_prot11) carries it (U's w: 0.09 at 3 cm,
   narrower than its lips). Formant-only fits are underdetermined; they found front-pinched solutions.
3. `d32_shape.py`: formants + a shape term (log area at 1-16 cm from the lips vs Story's /u/, x WS). The geometric tongue
   can make a real /u/: `uu_s0.3` front cavity 2.3-2.5 cm^2, velar 0.35 cm^2, shape error 0.30 (formant-only uu 2.41),
   F 339 / 1200 / 1976 (target 306 / 1261 / 2263; F3 ~13 % low in every /u/-shaped fit). **But the engine renders it at
   385 / 1393 / 2018** (the default uu renders 325 / 1230 / 2255, near its target): an engine-corrected refit was started
   (`uu_s0.3c`, targets x target / rendered) — see the end of this note.
   w as /u/'s glide with the shape prior: `w_sp1.1` (lips 0.49, protrusion 1.10, front cavity 3.1-3.6, velar 0.37,
   no front pinch; F 328 / 915 / 1954; engine 362 / 893 / 2080). `w_s30` and `w_sp0.8` sit on knife edges (rounding the
   stored x moves F2 861 -> 1087): not used.
4. **The /u/-shaped w in context** (set W11 = `SPEAKER_USHAPE=2 SPEAKER_USHAPE_W=w_sp1.1`). CORRECTED (same night):
   a first reading said F2 jumped ~1000 -> 2000 in ~30 ms out of the w; that was the Burg tracker flipping between a
   weak F2 and a strong F3. The spectrogram shows F2 rising smoothly ~900 -> 2000 over ~55 ms (0.33-0.39 s in "we").
   Its real deviations: **F3 ~2000-2080 Hz through the w** (men 2360-2474; low F3 colours toward r), a band that runs on
   into iy's F2 (1910); and "sweet" loses its s darkening (5146 Hz at the end; its lips 0.49 cm^2 are narrower than
   P11's 0.68, and narrowing raises an s). `SPEAKER_WCOART` had no effect on it (the guard scales the offset to 0).
   `SPEAKER_W_AREA` (d33, new, off): the w's onset / release interpolate area functions (Story 2005) instead of tongue
   parameters; small effect on either w (the default's transition was already smooth). Listening set W11A vs default.
5. **The default "we" w matches the men**: F 324 / 1077 / 2431 vs spoken men's initial w before iy 315 / 1050 / 2474
   (n 40; sung w before iy / ih 380 / 971 / 2360, n 120). Its release: F2 1057-1089 through the w, then to 1909 by
   0.41 s, core 20 -> 80 % ~40 ms (men sung 35, spoken 28). (`d28_wexit`'s "98 ms" for it was an artefact: a bogus F2
   minimum at voice onset.) `SPEAKER_W_REL` (new, off): the w's own release time; 40 ms overshoots (core ~15 ms).
   So "we" -> "lee" is not in the w's formants, level, or release speed; left: the onset from silence and the w's
   duration on a sung note (men's sung word-initial w label 123 ms, ours ~50 ms plateau + transitions).
6. **h is 20 dB too quiet** (bench: -32 dB re the vowel, men -9 .. -18; centroid 2.5-3.6 vs 1.6-2.1 kHz). Flow is
   realistic (570-630 cm^3/s through 0.41 cm^2; up to 1000 cm^3/s is normal for [h]), but the jet is slow (~15 m/s):
   only ~1.8 of 4.6 cmH2O falls across the glottis; the fixed epilarynx tube (0.30 cm^2, Story 1996's median; his 2002
   scans 0.3-1.0) is narrower than the abducted glottis and takes most of the rest. `SPEAKER_H_ADD` (new, off): h's own
   opening (h opens less than f; Frokjaer-Jensen et al., ARIPUC, no number): 0.41 -> 0.19 cm^2 gains only ~4 dB
   (-34 -> -30); one step further the folds vibrate. The jet-noise law (calibrated on s; it also sets the vowels' HNR,
   D25) gives too little at these speeds. Open: the epilarynx's opening with abduction, and the glottal noise gain
   against vowel HNR — engine work.
7. **Diphthongs** (sung men, `diph_men.json`, n 200 each): ey 526 / 1837 -> 457 / 2048 Hz (30 -> 85 %); aw
   752 / 1346 -> 605 / 1171. Ours: **aw matches the sung men** (736 / 1289 -> 609 / 1175; the bench's gap was the spoken
   men). ey glides a third of the men's F2 rise (static 382 / 1803 -> 307 / 1884). `d32_eyfit.py`: the fit cannot raise
   ey's end above F2 ~1814 (target 2048) from any start; our ii itself is 1911. Front-vowel F2 in the bench: ours sits
   between the spoken men (higher, iy 1992-2311) and the sung men (lower: "stay" 1486, "still" 1539): for singing not a
   clear fault. ey left as is.

**Changes (all switches, off; gate passes).** `SPEAKER_USHAPE` (1 = MRI-shaped uu and w, 2 = w only;
`SPEAKER_USHAPE_W` picks the w), `SPEAKER_H_ADD`, `SPEAKER_W_REL`. Data: `renders/g_shape_d32.json`
(uu_s0.3, uu_s1.0, w_s30, w_s50, w_sp0.8, w_sp1.1), `renders/g_ey_d32.json` (not used). OWN default (HANDOFF 57).

**Added later the same night.**
- Story's MRI shapes through our engine (held, 130 Hz): /u/ 311 / 681 / **2084**, /o/ 461 / 727 / 2299, /i/ 323 /
  **1992** / 2890, /a/ 651 / 1090 / 2804. So (a) the low F3 of every /u/-shaped fit comes with the MRI shape (his
  speaker), not from our acoustics; the men's sung uu F3 ~2260 and w ~2400 need a shape that differs from his /u/;
  (b) the engine CAN give F2 ~1990 for an /i/ shape: ey's ceiling (~1814-1911) is in our geometric tongue's reach.
- `uu_s0.3c` (the MRI-shaped uu, one engine-correction step, targets x target / rendered): engine 356 / 1171 / 2104
  vs the men's 306 / 1261 / 2263 (the default uu renders 325 / 1230 / 2255): right in the mouth, a little further from
  the men acoustically. In "moon": 351 / 1214 / 2527 vs the default's 350 / 1291 / 2299. `SPEAKER_USHAPE_U` picks it
  (default uu_s0.3c with USHAPE=1). Set **US** (`sets/US.env`: MRI uu + MRI w + area transitions).
- Bench, set W11A: 2.79 (defaults 2.76); w 2.95 -> 3.57 (its low F3, level).
- The MRI-shaped w refitted with F3 weighted x4 toward 2400 Hz (`w_sp1.1f3`): F 323 / 904 / 1965, unchanged. A /u/-like
  w (front cavity 3-3.5 cm^2 behind protruded lips + a velar constriction) holds F3 near 2000 in our anatomy; the men's
  w at ~2400 likely has a smaller front cavity than a full /u/ (next: fit the w's shape prior to a w, not to /u/; the
  USC 75-speaker rtMRI (D7) has w tokens).
- Listening (sent ~23:45): `renders/d32/listen/{we,wr,sw,coat}_D_then_W11A.mp3`, `moon_D_then_US.mp3`.

**Next (for the w).** The MRI-shaped w needs its F3 up (~2000 -> ~2400: the front cavity / lip tube balance; F3 is
~13 % low in every /u/-shaped fit, a property of these fits worth its own look) and lips that keep the s dark; then the
uu with an engine-corrected shape fit. For "we" -> "lee": the onset from silence and the sung w's duration. For h: the
epilarynx's opening with abduction and the glottal noise gain against vowel HNR.
