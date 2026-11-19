# d26 — w and r measured from the library (Opus 5.5, 2026-11-19)

**Question.** User on d25 C: in the new "coat" line the w of "walk" and the r of "road" are not pronounced; "boat" still a touch alien.

**Prediction.** The w is missing its tongue; the r loses its time after a consonant.

**Reading.**
- Men in the library (`d26_glide.py men`; w and r before a vowel, deepest point): w F1 342 / F2 639 / F3 2321 spoken (n 120), 325 / 956 / 2207 sung (43), level -6 / -1 dB re the vowel; r 383 / 1064 / 1469 spoken (116), 441 / 1250 / 1506 sung (4).
- Ours (C): "walk" w F2 1304, "will" 1328, "wine" 1333: no w. The w target was the English uu's tongue with small lips, and English uu is fronted (F2 1335): the planned w itself had F2 1297. "road" r (after ng) F3 2138, "river" r (after n) 2106: no r; r after a vowel was fine (F3 1477-1538).
- w and r targets fitted to the men's F1-F3 (`d26_fit.py`, mid of spoken and sung; `SPEAKER_GLIDE_LIB=1`): w 334 / 802 / 2266 (lips open more than before, the back of the tongue up), r 409 / 1098 / 1491. In the lines w F2 now 454-691.
- r after a consonant: NUS men sung r label after a consonant 95 ms, after a vowel 143 ms (read 40 / 70). Ours had r's hold 0 everywhere: after a vowel its approach is heard, after a closure the approach is hidden and r was gone within ~20 ms. `SPEAKER_R_AFTER_C=0.043` (95 ms minus the exit's audible half, 52 ms): "road" F3 2138 -> 1729, "river" 2106 -> 1622. Not yet at 1490.
- w after a consonant needed no change (men 48 ms sung; ours ~68 audible).

Renders: renders/d26/{coat,wr}_{C,D,E}.wav, {moon,row,sells}_E.wav. C = d25 C; D = C + GLIDE_LIB; E = D + R_AFTER_C. "wr" = "we will row a red wine river" (new, a w/r check line).
