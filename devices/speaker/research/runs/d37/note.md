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
8. Loudness-brightness (`d37_tilt.py`): alpha (1-5 kHz re 0.05-1 kHz) vs level within singers 0.29 / 0.27 dB/dB (men /
   women); ours (held ah, 3-16 cmH2O): geometric glottis 0.23, the old mass folds 0.54. Close: nothing to change.
9. Loudness in the phrase, at the vowels (`d37_phr.py`; level re the phrase mean): library men / women stressed +0.3 /
   +0.7 dB, function words -0.2 / -0.3, phrase start -> end -0.8 / -1.6, +0.36 / +0.71 dB per semitone, sd 2.0 / 3.2 dB;
   ours (men / soprano suites) +0.6 / +1.2, +0.0 / +0.2, -0.0 / -0.8, +0.48 / +0.49, sd 2.5 / 3.2. **Close.** The
   part-7 gap of d36 (level sd 8.6 vs 4.6 dB over voiced frames, notes' first 100 ms -8 vs -1 dB) is in the consonants
   and transitions, not the vowels' dynamics: d36's swell (part 8) acted on the wrong place.
10. Breath (`d37_breath.py`, NUS sung, pauses 0.25-1.5 s inside songs): an audible breath in 95 / 97 % of pauses, its
   loudest 100 ms -25.1 / -27.9 dB re the vowels, centroid 2371 / 2094 Hz, pauses ~0.45 s. New `SPEAKER_INHALE=1`
   (`score.inhale`): the body breathes in before the phrase — lungs below atmosphere (sin^2 over 0.4 s, 2.9 / 2.0 cmH2O
   men / women, fitted to the level), glottis partly adducted (0.85: wide open gave centroid 0.9 kHz), velum shut, the
   first vowel's shape; the glottal jet's noise cap uses |P| (v2). Ours: -29 / -30 / -31 dB, centroid 1.7-2.0 kHz.
   Words: men -0.198 (0.019; 18 lines worse), soprano -0.117 (0.027). Off (Whisper hears the breath); listening pair.
11. Larynx with pitch (`d37_larynx.py`): library men's F3 / F4 within singer x vowel -1.4 / -0.8 % per octave: these
   singers keep the tract's length across the range. Nothing to model.
12. r's channel: the in-use r (D26, library men's formants) reached them at 0.09 cm^2; refit with a 0.30 floor: the same
   F1-F3 (409 / 1098 / 1497). `SPEAKER_ROPEN=1`: r level -5.9 -> -4.1 dB re vowel (men sung -0.8), F3 dip 1453 -> 1570.
   Words: men +0.044 (se 0.020; 4 better / 0 worse), soprano +0.050 (0.032; 4 / 1), soprano accuracy 0.340 -> 0.420.
   **Default** (both benchmarks agree). Gate plan hashes re-recorded (row / sells / moon carry r).
13. Her vowels (`d37_vow.py`, library women sung <= 330 Hz vs ours at C4): mean F1 -0.86 st, F2 -0.74 st; front vowels' F2
   low (iy -2.0, ih -2.9, ae -1.9 st), uw F2 -2.1, ah / uh F1 -3.1 / -2.8 st. The tract's horizontal ratio (V2_FEM_X 0.956
   -> 0.92 / 0.88) hardly moves them: the gap is in the postures (the men's fits), a lead for her words.
14. y's channel: the j fit 0.243 cm^2 -> refit 0.300 with the same formants (`SPEAKER_JOPEN=1`, g_cons.json j_open).
   No effect on the suites (MEN37J / SOP37J identical to the base: the plan's y does not use this target). Dropped.
15. Least-effort o's (`d37_vopen.py`): the o-family targets pinched the pharynx to 0.18-0.27 cm^2 for no articulatory
   reason; refitted to their formants with the floor up (all F1 kept; F2 ow0 942 -> 1082, others within 0.5 st):
   `SPEAKER_VOPEN=1` words men -0.002 (0.010), soprano -0.023 (0.023) ("Silent night ... all is calm, all is bright" and
   "Hold me close" now whole for the men). Switch, off (no measured gap to the singers behind it).
16. Her own vowels (`d37_ffit.py`): each monophthong fitted in her anatomy to the library women's F1 / F2 (ii kept his:
   hers could not reach their F2 here). Full weight overshoots F1 (+1.14 st: the jaw-tuning rule adds its opening on
   top); half (`SPEAKER_FEMV=1`, `FEMV_K=0.5`): mean |error| F1 1.23 -> 0.73 st, F2 1.40 -> 1.27 st. Words soprano +15
   +0.036 (0.060), +10 0.000 (0.050; accuracy 0.430 -> 0.473). **Default** (singers' measure better, words neutral).
17. The r-coloured vowel: library sung er men / women F1 439 / 566, F2 1371 / 1586, F3 2013 / 2347 (IQR men 1800-2259).
   Ours: 'ah' then the consonant r over the last 70 % (F2 ~1085, F3 ~1555: "words" sang "wuh-rrr-dz", 4 st darker). New
   er posture fitted to the men's (436 / 1357 / 2008) held as a vowel: `SPEAKER_ERV=1` -> "words" / "bird" / "her" at
   ~443 / 1330 / 2000. Words men -0.023 (0.017), soprano -0.034 (0.020); the word "words" -14.4 -> -14.9. Off; it is
   the user's "words" complaint: a listening pair.
18. p's aftermath (2-8 kHz, 20-60 ms after the release) +5..+6 dB re the vowel in every setting (reals -10). New
   `V2_LABDENT=1` (the lip-edge jet gain JLAB only in the plan's f / v spans: a bilabial release is a free jet): no
   change (+6.3): not the lip jet; the glottal aspiration through the open lips (GJT fitted in d34 to another measure). Open.
19. The release model alone (`V2_REL=1`: D24's measured rates; d / g bursts to the singers'): words men -0.022 (0.020),
   soprano -0.017 (0.006). Off.
20. Phonation onset (`V2_GEO_ONSET` = tau, new): the geometric glottis' swing rises with tau, falls in 5 ms (a Hopf
   onset grows over cycles). Notes' first 100 ms re their middle: library men -8.4 dB; ours -0.5 (men) / -1.6 (soprano);
   tau 25 / 50 / 70 ms: -2.9 / -5.5 / -7.0 (men), -3.5 (soprano, 70). Words (70 ms) men -0.071 (0.040), soprano +0.014
   (0.044). Off; listening pair.
21. Listening (`renders/listen_d37`, old first): vibrato_*, breath_*, realism_* (L + REL / WALL + DGUARD), er_*,
   hervowels_*, r_*, onset_*, ALLREALISM_* (current defaults, then every realism switch on: ERV VOPEN INHALE
   GEO_ONSET 0.07 LLOCUS 0.9 LCODA DGUARD REL WALL 0.3), RUN_* (this morning's base, then now).

**Run summary (d37, 06:50-13:15).** Defaults changed (both benchmarks agreeing): `V2_GLOTTIS=geo` (+ PITCHMAP 0,
EAR_N 1, CTV 0, PREBREATH 0.05; the user's ear, d36), `SPEAKER_VIB=2` (reflex-resonance vibrato), `SPEAKER_ROPEN=1` (r
with an open channel: words better for both voices), `SPEAKER_FEMV=1` + `FEMV_K=0.5` (her own vowel postures). Switches
built, off, closer to the singers but not better on Whisper (the user's ear decides): `SPEAKER_LLOCUS` / `LCODA` (the l's
own body), `V2_REL` + `V2_WALL` (bursts), `SPEAKER_DGUARD` (no hidden velar channel in s / t), `SPEAKER_VOPEN`
(least-effort o's), `SPEAKER_ERV` (the r-coloured vowel), `SPEAKER_INHALE` (a physical breath), `V2_GEO_ONSET` (a
growing onset), `V2_RELJET`, `V2_LABDENT`. Measured and close already: loudness-brightness, phrase dynamics at the vowels,
tract length vs pitch. New tools: asr_words, d37_l / lfit / cons / burst / vib / tilt / phr / breath / larynx / vow / ffit /
vopen. Open: p's aspiration (+16 dB in 2-8 kHz), her front vowels' F2 (the anatomy cannot reach the women's /i/), the glides'
level (w / y), "fleece".

**After the run (2026-11-22 17:26 / 19:03, the user).** "Mary had a little lamb sounds exactly the same just more vibrato
at the end. words still sounds like earth. AllRealism has organicity indeed, words are just a bit clearer. Overall, not a
big improvement." Default by the user's go: ERV, VOPEN, INHALE, V2_GEO_ONSET 0.07, LLOCUS 0.9, LCODA, DGUARD, V2_REL,
V2_WALL 0.3 (the defaults now render the ALLREALISM files sample for sample). Gate plan / sound re-recorded.
Next (proposed): "words" -> "earth" = the w is missing (ours ~6 dB under the singers' w re the vowel, worse after n);
"Mary": a reference recording of the user singing the two lines, compared sound by sound; short runs ending in a
listening check, the ear as the gate.
