# d84: her own vowel shapes, fitted to VocalSet's women (female step 3b; d83's tract proportions inside)

**Question.** d78 / d83: her vowels are the man's tongue and lip postures in her smaller anatomy: u 495 / 1408 Hz where
VocalSet's women sing 294 / 810, e 757 / 1835 vs 530 / 1925. Do her own postures (fitted in her anatomy) reach the
women's vowels, and does d83's tract-proportion search say anything first?

**Data.** VocalSet's women (CC BY 4.0), MIDI 59-62 (their lowest common notes), women 1-7 fit, 8-9 held out.

**Prediction.** Her own postures close the vowel gap; the tract's two proportions matter less (Story 2013: a voice's
identity lives in its neutral shape, the vowel modes are shared).

**Mechanism under test.** d83: V2_FEM_X / V2_FEM_Y (the tract's oral / pharynx ratios re the man) searched within Story
et al. 2018's segment ratios. d84: `SPEAKER_FEMV84` (new, off; a path): her postures for aa eh ii oo uu from
`d84_vowels.json`, along the voice axis (the man unchanged), fitted with d37_ffit's prior and physical limits (the least
change from the man's posture) to F1 / F2, then corrected for the engine (render, measure as the women were measured,
move the tube target by the miss; three passes). The high-note rule off while fitting (OPEN_K 0: on these notes the women
keep i / u closed).

**Tunnel check.** 1. Her vowels everywhere. 2. d78 named posture, tract and opening; d83 tests the tract first. 3. A
woman's vowels from her own anatomy and postures. 4. Every female vowel. 5. The user heard d79 / d82 today.

**Evidence.**
- d83 (`../d83/d83_search.json`): proportions alone 6.86 -> 4.71 at the bound (X 1.01-1.02, Y anywhere 0.79-0.92: flat);
  F3 stays 300-600 Hz low and u / e stay off: the proportions were compensating for postures. Not adopted: today's
  Vorperian 2011 ratios kept.
- d84 (`d84_vowels.json`, `d84_check.json`; F1 / F2 Hz): pass 0 -> 2: aa 868/1272 -> 774/1214 (women 763/1226), eh
  590/1864 -> 536/1963 (530/1925), ii 303/2308 -> 287/2316 (288/2529: her anatomy cannot reach the women's F2, as
  d37 found), oo 650/1009 -> 531/958 (546/989), uu 314/829 -> 288/801 (294/810).
- Loss (mean z^2 of log F1 / F2): fit women today 26.6 -> **0.14**; held-out women today 48.7 -> **10.1** (their o is
  closer, 360 / 853: they sing a closed o).
- F3 stays low (shared with the man: d62's darkness), not targeted.

**Reading.** Her own five vowel shapes put her vowels where the women's are; it holds on the held-out women, strongly
improved though not inside them (their o is a different o). Other vowels (ih, ae, ah, uh, aw, diphthong ends) keep the
man's posture in her anatomy: no safe data for them yet (USC 75's 40 women, d81).

**Heard.** Pending: `listen/her_vowels.wav` (today | her own vowels; the high-note rule is still the men's, so close
vowels on the higher notes still open: step 4).

**Trace.** `../d83/d83_search.py fit`; `d84_vfit.py 3` -> `d84_vowels.json`; `d84_check.json` (inline check); `d84_listen.py`.
