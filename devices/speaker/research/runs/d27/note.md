# d27 — the word bench, vowels at a measurable pitch, measured lips (Opus 5.5, 2026-11-19, overnight run)

**Question.** Which sounds sit furthest from real men, measured word by word, and why?

**Prediction.** The consonants the user flagged (w, r, final m) lead; vowels are close after d23.

**Reading.**
- `d27_bench.py`: 41 words sung alone (one note per syllable, D3) against the same words from the library's men (LibriSpeech spoken, up to 15 tokens; GTSinger / NUS sung where the word exists). Per phone: vowel F1 F2 at 25 / 50 / 75 %; sonorant F1-F3 + level; fricative centroid (1-7.5 kHz: LibriSpeech is 16 kHz) + level. Gap = mean |semitones| (+ |dB| / 3). Before (d26 E set): overall 3.24.
- Vowels were not close. Ours F1 high and F2 central across the board (ow 610 / 1310 vs the men's ~460 / 1050; iy 422 / 1902 vs ~300 / 2230; ah 706 vs ~420). The d23 set was measured from sung tokens at every pitch: above ~180 Hz a Burg tracker reads harmonics, F1 high. `d27_vowels.py`: the men's vowels at voice F0 <= 180 Hz (sung NUS / GTSinger n 13-81 per vowel; spoken LibriSpeech n 56-66) -> runs/d27/vowels_lowf0.json.
- The fits had also left the lips free, and the optimizer opened them to the limit (5.03 cm^2) for every vowel but u — English o / ow unrounded (likely the "beAut" in boat). English keeps lip rounding for u and o and fronts them with the tongue (Havenhill, ICPhS 2019). Lip openings measured from the Dresden Vocal Tract Dataset (two men, MRI; narrowest area in the last 1.5 cm, `g_dvtd.py`): tense u 0.35 / 0.50, tense o 0.54 / 0.83, lax u 0.95, lax o 1.74, schwa 1.69, unrounded 0.8-4.8 (a ~3.2, e / i ~2.2). `d27_fit.py` fits F1-F3 and the lip area: renders/g_vowels_low.json, `SPEAKER_VSET=low` (ow0 lip 1.24, ow1 0.74, uu 0.48, uh 1.15, ao 2.09).
- w: d26's fit (formants only) reached the men's F1-F3 with an l's shape (a blade constriction 0.13 cm^2 behind open lips 0.84) — "sweet" heard as "sleet". `d27_wfit.py` fits a labial-velar w (front of the mouth kept open >= 0.5 cm^2, lips a target): w_lib3 (F1 370, lips 0.62) `SPEAKER_GLIDE_LIB=3`.
- Fricatives at full band (`d27_fric.py men`, NUS 44.1 kHz): f level -17.3 dB re the vowel, centroid 4602; ours +4.5 dB. JLAB (lip-edge jet gain, calibrated on an older body to a different measure) 40 -> 3.2: f -17.2. Its spectrum is still too dark in band and too strong above 8 kHz (open). h ours -15 to -21 mid-phrase, -27 at a phrase start (men -9): open. v / dh too dark (noise weak under the voice): open.
- Bench: E 3.24 -> F (VSET low + GLIDE_LIB 2) 2.93 -> G (+ GLIDE_LIB 3, JLAB 3.2) 2.82. ow 3.89 -> 2.80, iy 3.43 -> 1.63, ah 3.43 -> 2.21, uw 3.72 -> 2.23, f 8.61 -> 5.60.
- Through the engine (`d27_engine.py`): each target rendered as a held vowel and measured like the men. The fit's tube model
  is not the engine (walls, open glottis, radiation, nasal leak), so each fit target is moved by men / rendered and refitted
  once (`SPEAKER_VSET=low2`, renders/g_vowels_low2.json). Held vowels vs the men, mean |F1|,|F2| error: 1.10 -> 0.94 st
  (ah 0.79 -> 0.05, aw 0.94 -> 0.39, uu 1.73 -> 1.11). ow and ey (narrow diphthongs) now start from the men's 50 % point:
  at 25 % the men's are still in the onset consonant's transition (ow F2 1190 at 25 % vs 1050 at 50 %), which the engine
  adds itself. In words, ow 2.80 -> 2.13 (F2 1150 flat -> 940 rising to 1120; men 850-1170).
- Bench H (low2 + w_lib3 + JLAB 3.2): 2.83 overall (G 2.82; ow better, hh worse: h is the largest gap, see below).
- Diphthong ends were measured at 90 % of every token, most with a coda (mostly alveolar, which raises F2). `d27_diphend.py`:
  word-final (open-syllable) diphthongs, men, F0 <= 180 Hz, at 75 %: ow 470 / 1010 sung (414 / 972 spoken) vs the old end
  454 / 1106; aw 636 / 1164. ow1 and aw1 refitted from these and through the engine. Bench H 2.81; ow 2.07, aw 2.57 -> 1.69.
- VC transitions (`d27_vc.py`, F2 over the last 120 ms into a final nasal, men spoken vs ours): "home" men 840-910 throughout,
  ours 1118 -> 782, falling only in the last 30 ms; "mine", "rain" men rise toward the n (alveolar pull, to ~2050), ours
  flat or falling; "down" men fall 1650 -> 1090, ours rise. Our coda nasals barely pull the vowel's end: open (likely part
  of "home" -> "hone").
- h: flow through h ~800 cm^3/s at a 0.42 cm^2 glottis (plausible), but the glottal source by the jet law gives h -34 dB re
  the vowel (men -9; its spectrum is right: centroid 2500, men 2476). What we heard as h (-15 to -21 mid-phrase) is mostly
  the supraglottal jet at the vowel's narrowest point, too bright (>8 kHz share -4 dB, men -27). Excluding the epilarynx
  from that search (`V2_JFROM=12`) did not remove it. Open, the largest bench gap.
- Dark l: the men's word-final l has F2 ~900 whatever the vowel (feel 976, still 904, cold 698); ours kept the vowel's body
  (feel 1914, still 1637). English coda l has a dorsal gesture besides the tip (Sproat & Fujimura 1993). `d27_darkl.py` fits
  the tongue body with the l's tip laid by g_cons.target to 433 / 900 / 2580 (F2 883-899 in i, a, o contexts);
  `SPEAKER_DARKL=1` uses it for coda l only (onset l, e.g. "gently", unchanged — the user likes it). feel l 431 / 876 / 2445,
  still 433 / 874 / 2438, cold 470 / 801 / 2257. Bench l 3.10 -> 2.44; overall 2.77.
- Brightness: vowel band levels (re 0.1-7.5 kHz) ours -0.8 / -9.8 / -17.2 / -20.9 / -26.1 / -34.4 dB in 0.1-1 / 1-2 / 2-3 /
  3-4 / 4-5.5 / 5.5-7.5 kHz; NUS sung men -0.6 / -11.9 / -20.2 / -25.9 / -35.9 / -36.8: ours 5-10 dB too bright at 3-5.5 kHz.
  With the posterior glottal gap back (`V2_AADD=0.05`): -0.3 / -13.5 / -22.0 / -28.1 / -33.9 / -34.6, within ~2 dB of the men.
  The final-m murmur is also 14-16 dB too bright above 1.6 kHz (men's m and n murmurs fall steeply and look alike); the gap
  takes ~4 dB of that. But the bench gets worse with it (2.77 -> 3.21: r and n tracking) and AADD 0 was chosen by ear, so it
  is only rendered for listening (set J).
- Renders (renders/d27/lines): moon, row, sells, coat, wr, hand ("Hold my hand and sing me home tonight", new) in sets
  H (low2 vowels), I (+ dark l; recommended), J (I + AADD 0.05); E-set references in renders/d26 and hand_E.
- w level: ours -9 to -15 dB re the vowel in words (men -1 to -8). A w fitted with lips ~1.0 cm^2 (`SPEAKER_GLIDE_LIB=4`,
  w_lib4: F 382 / 797 / 2304, front of the mouth still >= 0.5) gives -3.5 to -5.5 (wine -12.7). Kept as an option; the
  recommended set stays at 3 (lips 0.62) until the user has heard "sweet" again.
- "the": the men's vowel in "the" (bench refs, n 15 + 15) is 417 / 1407 spoken, 415 / 1476 sung at 50 %. ax (used only
  with `SPEAKER_SCHWA=1`, AH0 -> AX) fitted to 416 / 1470 with the schwa's measured lips (1.69) and through the engine:
  rendered held 429 / 1480; in the lines "the" 396-429 / 1419-1502. The d18 "thE" came from an F2-only locus and a schwa
  target that was not the men's. Set K = I + SCHWA for listening.
