# d87: her u with rounded, protruded lips (why "who knew" went unpronounced)

**Question.** The user on d86 (ratio 1.0): "who knew becomes very unpronouced, so A Is better. but the overall sound B
might be better". Why?

**Prediction.** d84's u reached the women's low F2 by nearly closing the lips (lip height 0.229, lip area 0.11 cm^2 vs
the man's u 0.559 / 0.64) with no protrusion (0.07 cm); the men's opening rule hid it by opening the jaw, ratio 1.0 left
it shut. With the lips opener and protruded (rounding, as people make u) the women's F1 / F2 are reached and u is audible.

**Mechanism.** `d87_ufit.py 0.4 0.8`: u refitted (d37 prior and limits, engine correction, 3 passes) with lip height
>= 0.4 and started at 0.8 cm protrusion; other vowels from d84. With the man's lip height (0.559) F2 stays 1194-1425:
not reachable without rounding.

**Tunnel check.** 1. Her u (who, knew, you, do). 2. Lips, tongue, opening ratio. 3. A rounded u. 4. Every u. 5. The user's "who knew".

**Evidence.** u F1 / F2 / F3: d84 288 / 801 / 2445 (lips nearly closed) -> d87 334 / 854 / 2458 (lip height 0.400,
protrusion 0.815 cm); women 294 / 810 / 2910.

**Reading.** Her u now rounds the lips instead of closing them.

**Heard.** User 08:40 on her_u.wav: "who knew still better In A." Not adopted (two fixes for "who knew" without a gain: stop). Reading: VocalSet's classical women close u for tone at the cost of the word; for clarity u keeps the men's opening (d88).

**Trace.** `d87_ufit.py 0.4 0.8` -> `d87_vowels.json`; `d87_listen.py`.
