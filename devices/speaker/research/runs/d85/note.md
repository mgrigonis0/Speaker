# d85: her singer's posture (the men's larynx drop + hypopharynx widening): not adopted

**Question.** The user: d84's vowels are "a bit better, but ... a bit more hollow". Is her F3 low because she carries the
men's singer posture (Mainka 2015, 13 men: larynx 0.8 cm down, hypopharynx +21.9 %)? Female classical singers widen
differently (Lyubarskaya ... Mainka 2024, J Voice, 11 women: a larger endolaryngeal tube).

**Prediction.** Without it (V2_SING_F=0) her tract shortens ~1 cm and F3 rises toward the women's 2.7-3.1 kHz.

**Mechanism.** `g_tract.area_function`: V2_SING_F (new; 1 = as before, the default) = her share of the men's posture
along the voice axis. Vowels refitted with it at 0 (`d85_vfit.py`, a copy of d84's).

**Tunnel check.** 1. Her timbre. 2. Length, F3, voice quality. 3. Her own singer's posture. 4. All her vowels. 5. "hollow".

**Evidence.** Length 16.2-17.7 -> 15.2-16.6 cm. With her own vowels (d84) F3 is already near the women's except a (2711
vs 2990) and u (2445 vs 2910); without the posture a 2951, u 2583, i 2991 (vs 2884), but F1 / F2 converge worse (F1-F3
loss fit 0.53 -> 1.67, held 6.98 -> 9.12).

**Reading.** F3 was not the main cause of the hollowness once her vowels are hers. Not adopted (V2_SING_F stays 1).
The measurement pointed elsewhere: her close vowels are opened by the men's opening ratio on every note (d86).

**Heard.** Not rendered.

**Trace.** `V2_SING_F=0 d85_vfit.py 3` -> `d85_vowels.json`; compared inline with `../d84/d84_vowels.json`.
