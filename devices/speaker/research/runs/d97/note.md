# d97: rounded vowels lengthen the tract (both voices, female body step 3)

**Question.** Real speakers lengthen the tract for rounded vowels (lips protruded, larynx lowered): the Dresden pair's
/u/ is 2.2 cm (her) and 4.3 cm (him) longer than their /a/; ours 0.3-0.6 cm (`../../female_body_review_2026-12-06.md`).
Our dark u / o came from closing the lips (d87: "who knew" lost). Does lengthening give dark, clear u / o?

**Prediction.** Hillenbrand's F1 / F2 reached with the lips no more closed than today; u / o carry.

**Mechanism.** g_tract: SPEAKER_RNDLAR (new, cm of larynx lowering per cm of lip protrusion; 0 = as before) = 1 (declared,
a dart later). score: SPEAKER_VOWX (new, a path): the man's postures for named vowels. uu / oo refitted in each body
(`d97_fit.py`: d37's prior and limits, lip height >= today's, 0.8 cm protrusion to start, engine-corrected at MIDI 55 / 58)
to Hillenbrand et al. 1995 (men u 378/997, o 497/910; women 459/1105, 555/1035). Also removed: a duplicate of the
SPEAKER_FEMV84 block in score.targets (applied before d48's set and again after it; identical at full voice).

**Tunnel check.** 1. u / o (who, knew, so, low, moon, row) in both voices. 2. Lips, larynx, tongue, opening. 3. Rounding as
people make it. 4. Every rounded vowel and w (protrusion lowers the larynx wherever the lips protrude). 5. "who knew".

**Evidence.** Him: uu 397/984 (tract 20.9 cm, protrusion 0.89 cm, lip height 0.52), oo 494/899 (19.9 cm, 0.83, 1.57);
his a 18.4 cm. Her: uu 453/1083 (17.5 cm, 0.80, 0.27), oo 547/1034 (17.2 cm, 0.89, 1.26); her a ~15 cm. Gate with it on
(him): finite, repeatable; losses / plan / sound changed in row, sells, moon (the intended change).

**Reading.** Rounding by length, not by closing the lips, is kept for both voices.

**Heard.** User 2026-12-06 00:42: "B is better, way more natural. there's an intersting artifact right after g in sing, check it." -> body.json SPEAKER_RNDLAR 1, SPEAKER_VOWX vowx_d97.json, SPEAKER_FEMV84 fem_vowels_d97.json; gate re-recorded; render 2026-12-06a.

**Trace.** `SPEAKER_RNDLAR=1 d97_fit.py male / female`; `d97_listen.py`.
