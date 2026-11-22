# d37 — growing the model: articulation against the singers, performance (2026-11-22 06:50-, Opus 5.5)

**Question.** With the pitch fixed (d36: the geometric glottis, now default by the user's ear), what in our articulation
and performance is unlike real singers, and does modelling it — our model upgraded, not copied — make the words and the
voice more human? Benchmarks: words (Whisper smooth meter `asr_lp.py`, per word `asr_words.py`; men set 3, soprano set
3 at +15) and real-singer measures (library, sung).

**Prediction.** Where ours differs from the library singers in a measured way (a sound's formants, its burst, the
vibrato, the loudness shape) and the difference has a physical cause in our model, removing the cause brings the words
and the voice closer to the singers.

**Base.** `V2_GLOTTIS=geo` default (+ PITCHMAP 0, EAR_N 1, CTV 0, PREBREATH 0.05); gate made glottis-aware (the
impulse response with the glottis shut; the vowel check expects the command); references re-recorded. Base suites
MEN36G7 (0.678) / SOP3G7 (0.389).

**Reading.**
1. Per word (`asr_words.py`): phones over-represented in the worst third of words: JH 11 / 0, B 11 / 0, L 46 / 10, NG,
   G, M. Worst word everywhere: "fleece" (-26.5 men, -33.6 soprano; typical words -5..-15).
2. The l (`d37_l.py`): men sung l-onset F2 = 0.10 F2_vowel + 1249 (n 400; context-resistant), ours 0.93 F2_v + 17 (the
   vowel's body); onset F1/F2/F3 394 / 1372 / 2580, coda 519 / 1219 / 2729; ours' coda F2 ~835 (too dark), F3 2100-2490
   (low). The D18 lateral body shut the tract (-65..-87 dB). New `d37_lfit.py`: the l's body fitted to the sung formants
   with the posture prior and the tract open behind the tip (onset 366 / 1357 / 2498, coda 441 / 1163 / 2428).
   `SPEAKER_LLOCUS=0.9` (1 - the sung slope) + `SPEAKER_LCODA=1`: ours 0.10 F2_v + 1216. Words: men +0.013 (se 0.030),
   soprano +0.072 (0.046; 10 better / 3 worse); words with L -0.10 / -0.16 (se 0.15). Kept as switches.
3. Consonant bench (`d37_cons.py`, sung tokens vs our words alone): fragile (labels vs plan spans; phrase-initial vs
   medial). Robust: glides / r too quiet (r onset -9.5 vs -0.8 dB re vowel, y -8.4 vs +0.3, w -6.1 vs +0.2); our r's
   channel 0.10 cm^2 (j 0.26, w 0.31).
4. Stop bursts (`d37_burst.py`, 2-8 kHz peak at the release re the vowel, men): reals p -11.8, t +0.6, k -4.0, b -10.7,
   d -2.8, g -7.0; ours p -11.9, t -17.6 (tea -34), k -29.3, b -7.5, d -8.7, g +2.4. Old mass folds the same (t -20, k
   -32): not the glottis. `V2_REL` (D24's measured release rates) is off: the plan opened t / k at 5-7 cm^2/s (measured
   20-30). REL: d -2.3, g -5.8 (match), t / k unchanged. New `V2_RELJET` (the jet at the releasing gap): no change.
   D24's palate-wall source `V2_WALL` 0.3: t -4.2, k -11.9 (+REL); 1.0 matches the bursts but the 20-60 ms after go 7-12
   dB too loud. REL + WALL 0.3 on words: men -0.054 (0.036), soprano -0.026 (0.017). Not adopted alone. p's aspiration
   is +5 dB re vowel in every setting (reals -10): open.
5. A hidden velar channel: Whisper hears a k before our w ("fleece was" -> "squad", "swans" -> "scum", "wine" -> "climb").
   The D18 coronal locus body raises the dorsum: s before i 0.072 cm^2 behind (the s's own channel 0.071; the vowel
   0.149), before u 0.102 (0.232), before w 0.138 (0.307). New `SPEAKER_DGUARD=1`: the coronal's body shift may not
   narrow the tract behind its place below the context's (weight bisected). Words: men -0.052 (0.028), soprano -0.034
   (0.016); "sweet wine" -> "weed-clamp" again. Not adopted alone.
**Pattern:** three realism fixes (each closer to the singers) score neutral-to-slightly-worse on Whisper: the base was
tuned on Whisper over d33-d35 and its parts compensate for one another.
6. All three realism fixes together (L + REL / WALL 0.3 + DGUARD): men -0.103 (0.041), soprano +0.027 (0.052). Not adopted.
   The user's ear and Whisper disagree at least once (d36: the user heard the geometric glottis' high soprano as clearer,
   Whisper scored her lower): from here the singers' measures lead, Whisper guards against gross losses, and the realism
   fixes go to the user's ear as pairs.
7. Vibrato (`d37_vib.py`, library held sung vowels >= 0.7 s, men / women): 20 / 23 % of long notes with > 20 c, depth
   34 / 31 c, rate 5.62 / 5.48 Hz, in-note rate sd 0.77 / 0.85 Hz, depth cv 0.39 / 0.45. Ours (D23's fixed sine, off): none.
   New `SPEAKER_VIB=2` (`score.vibrato2`): a reflex resonance (Titze et al. 2002) — noise-driven resonator 5.45 Hz, Q 2.8
   + 0.3 sine, per-note lognormal depth (median 18 c) and 0-0.2 s onset; the model's measured statistics: share 0.25,
   depth 29 c, rate 5.7, rate sd 0.62, cv 0.44. In the suites: share 0.03 -> 0.23, depth 29 c; words men -0.008 (0.020),
   soprano +0.006 (0.018). **Default** (both benchmarks agree).
