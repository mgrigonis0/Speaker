# d107: step 1 trace, our man's vowels against all real men (2026-12-07)

**Question.** The user 2026-12-07 02:20 / 05:53: "go" (step 1: the man's vowel top and the ee valley and ring). What makes the man muffled, source or tract, judged against all real men?

**Prediction.** The d104 phrase said our ee fills the 1-2 kHz valley; checked against all men it may be inside their range.

**Tunnel check.** 1. The man. 2. Held vowels' resonance envelope, source vs tract. 3. 13-14 real men (d105 + d106). 4. ee, eh, ah, oh, oo at 196 Hz. 5. "muffled".

**Mechanism.** As below.

User: "go" (step 1: d105 points 1-2, the man's vowel top and the ee valley and ring).

**Method:**
1. Ours sang held see, said, saw, so and sue at 196 Hz (`d107_trace.py`). Its glottal flow was kept, so the output
   splits into source and tract.
2. Each vowel was read as d105 reads the real singers: the resonance envelope from the partials.
3. It was compared with every real man (d105 + d106) in `fig_male.png` (`d107_fig.py`).
4. The d104 same-phrase pair was also run through the d105 analysis and compared vowel by vowel (`d107_phrase.py`,
   `d107_pairs.py`).

**Evidence.** Findings:
1. **The d104 result was one singer, not our model.** In the d104 phrase, ours was 20-37 dB above the real singer at
   1-2.2 kHz in ee. But that singer (LM-SSD 1M) has the darkest ee of all 14 men:

   | ee, dB re the strongest partial | 1-1.6 kHz | 1.6-2.2 kHz | 2.2-3.2 kHz | 3.2-4.5 kHz |
   |---|---|---|---|---|
   | 1M | −50 | −46 | −32 | −48 |
   | Other men | −27 to −44 | −8 to −33 | −8 to −28 | −24 to −50 |
   | Ours | −33 | −25 | −28 | −46 |

   Ours sits inside the men's range. Lesson for the rulebook procedure: a same-phrase comparison shows *where* we
   differ from that singer; the size of a fault must be judged against the range of all singers.
2. **What is really off in our man, against the men's median (13 men):**
   - **The ring is weak.** At 2.2-4.5 kHz: ee −8 dB (and its peak sits at 2.1 kHz, not 2.3-2.8), ah −12 dB at
     3.2-4.5 kHz, oh −7 dB at 2.2-3.2 kHz.
   - **oo has nothing above 2 kHz:** −28 dB at 2.2-4.5 kHz.
   - **The top (4.5-8 kHz) is 6-11 dB weak** in ee, eh, ah and oo.
   - **oh is 10 dB too strong at 1-1.6 kHz.**

   Together this matches the user's "muffled" for the man.
3. **Source.** Our flow-derivative partials fall about 11 dB per octave (partials 1-20). That is a soft closing, which
   would weaken everything high. To check next, against the tract.

## The first change: a sharper fold closing for the man (source)
The geometric folds' skew (`V2_GEO_SKEW`; Birkholz 2019) warps each cycle: the folds open slowly and close fast. The
man had 0 (a symmetric pulse); the woman has 0.2 since d79. Our man's held vowels against the 13 real men's median, by
band (dB; `d107_score.py`):

| skew | 0.7-1k | 1-1.6k | 2.2-3.2k | 3.2-4.5k | 4.5-8k | mean abs error | source slope (dB/oct) |
|---|---|---|---|---|---|---|---|
| 0 (today) | +5 | +2 | −8 | −6 | −7 | 6.3 | −10.8 |
| 0.4 | +7 | +4 | −3 | −2 | −2 | 5.4 | −9.3 |
| 0.6 | +8 | +6 | +3 | +4 | +2 | 6.1 | −7.7 |

- Smaller rest gaps (`V2_GEO_XR1` 0.015, `XR2` 0.03) act much like skew 0.6.
- With skew 0.4, ee, eh and ah reach the men's top range.
- oo still lacks 2.2-4.5 kHz (−23 dB): that is the tract, a later step.
- oh stays 13 dB too strong at 1-1.6 kHz: also the tract.

Listening pair `listen_d107_skew.wav` (A = today, B = skew 0.4, man, "bright jungle voices"). Not a default until the
user's go.

**Reading.** See the points / findings above.

**Heard.** The user 2026-12-07 06:00 on `listen_d107_skew.wav`: "B is better" (skew 0.4); default V2_GEO_SKEW_M 0.4. "the whole pronunciation could be more human-like overall" (noted for later).

**Trace.** `d107_trace.py`, `d107_fig.py`, `d107_phrase.py`, `d107_pairs.py`, `d107_score.py`, `d107_listen.py`.
