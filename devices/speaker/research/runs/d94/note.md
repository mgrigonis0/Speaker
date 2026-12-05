# d94: her breathiness at the same notes

**Question.** d93: at the same notes (MIDI 55-60) her source is cleaner than VocalSet's women (CPPS 18-21 vs 13-17.5;
real women vs real men: -4 dB, breathier). Does a wider posterior gap (the chink) make her more of a woman?

**Prediction.** Breathier, more female; clarity not worse.

**Mechanism.** V2_GEO_CHINK_F 1.341 -> 3.2 (her end of the fold model's posterior gap, d79), along the voice axis.

**Tunnel check.** 1. Her voice quality. 2. Chink, source tilt. 3. A woman's breathier voice. 4. Every note. 5. "doesnt sound like a woman".

**Evidence** (`../d78/d78_model.py 55,57,60`; H1-H2 / H1-A3 / CPPS): today (d84 vowels) a 1.9/19.6/20.6, u 4.4/43.3/18.4;
CHINK_F 2.2: a 3.9/22.2/17.8; 3.2: a 5.5/23.0/15.7, e 2.7/22.3/15.9, i 11.3/32.3/15.2, o 8.8/24.0/15.0, u 6.3/50.0/13.2
(women a 0.8/14.9/17.3, u 16.9/42.0/13.4).

**Reading.** Breathiness is a singer's style, not a sex marker: VocalSet's women being breathier than its men is those
singers, not women. Her identity comes from her body (size, formant proportions), not from added air.

**Heard.** User 23:38 on `man_woman_breathy` (3.2): "too airy, its mostly airy now, so there's no good weight in the
singing". Dropped. Second try: CHINK_F 2.0 (`listen/man_woman_lightbreath.wav`). User 23:42: "women don;t necessarily sing more
breathily. this was an assumption of yours." Dropped; CHINK_F stays 1.341.

**Trace.** `d94_listen.py man_woman_today`; `d94_listen.py man_woman_breathy V2_GEO_CHINK_F=3.2`.
