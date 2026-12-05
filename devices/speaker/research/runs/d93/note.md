# d93: her vowels at the same notes as the man: speech ratios instead of classical women

**Question.** The user 22:09: "woman doesnt sound like a woman ... make them sing same height notes". At the same notes
(MIDI 55-60), what separates her from him?

**Prediction.** Formant scaling (the strongest sex cue at equal F0): hers should sit ~10-25 % above his on every vowel.

**Mechanism.** `../d78/d78_model.py 55,57,60` on both bodies. B: her five vowels refitted (`d93_vfit.py`, d84's fitter)
to his vowels today x Hillenbrand et al. 1995's women / men F1 / F2 ratios (48 women, 45 men), not to VocalSet's
classical women.

**Tunnel check.** 1. Her identity at his notes. 2. Formants, breathiness (CPPS), tilt (H1-A3). 3. A woman, not a high
man. 4. Every vowel. 5. The user's words.

**Evidence.** Her / his F1 F2 F3 at MIDI 55-60 today: a 1.05 / 1.07 / 1.16, e 0.94 / 1.27 / 1.18, i 0.74 / 1.21 / 1.28,
o 1.08 / 0.99 / 1.29, u 0.80 / 0.63 / 1.08: her back vowels are his (d84 copied VocalSet's classical women, who darken a
o u as much as men). Real VocalSet women vs men: H1-A3 +12-16 dB, CPPS -4 dB (breathier); hers vs the women at these
notes: H1-A3 like the women, CPPS 18-21 vs 13-17.5 (too clean). V2_GEO_CHINK_F 3.2 brings CPPS to 13-16 (not yet heard).
B (`d93_vowels.json`, measured): a 824/1328, e 729/1767, i 451/2087, o 694/1153, u 470/1323 (targets 819/1310,
731/1765, 481/2309, 636/1146, 468/1262).

**Reading.** At the same notes her identity needs women's formant proportions; classical-singer targets made her male.

**Heard.** User 23:35: "B is better" -> body.json SPEAKER_FEMV84 = fem_vowels_d93.json.

**Trace.** `d93_listen.py man_woman_today`; `d93_vfit.py 3` (him_low.json from `d78_model.py 55,57,60`);
`d93_listen.py man_woman_B SPEAKER_FEMV84=.../d93_vowels.json`.
