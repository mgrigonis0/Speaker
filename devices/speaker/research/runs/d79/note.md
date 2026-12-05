# d79: her vocal folds: a woman's breathier, softer-closing voice (female step 1)

**Question.** d78: our woman's voice source is brighter and cleaner than our man's (H1-A3 ~11 vs VocalSet women ~16 dB;
CPP ~25 vs ~17), the reverse of real voices. Which fold settings give her a woman's tilt, breath and first harmonic?

**Data.** VocalSet's women (CC BY 4.0), d78's measures on a, e, o (i / u left out: F1 on H1, and our close vowels
over-open), low (55-62) and high (65-72) bands; women 1-7 fit, 8-9 held out.

**Prediction.** More incomplete closure (wider rest gaps and / or a larger posterior chink) and a gentler closing
bring her tilt and noise to the women's; d36's toned-down female settings were the cause.

**Mechanism under test.** v2.geo_params' female end (Birkholz et al. 2019's geometric fold): rest gaps XR1 / XR2,
CHINK, PHI, SKEW, set through V2_GEO_* in a female-only process. No code changed; nothing default.

**Measurement.** d78_measure (H1-H2, H1-A3, CPP) on held vowels (`d79_model.py`), V2_BODY=female.

**Tunnel check.** 1. The whole female voice source. 2. d78 ruled out nothing yet; the tract and the opening rule are
steps 2-3. 3. A woman's voice quality as measured. 4. Every female note. 5. The user: "a womanly man's voice".

**Evidence** (`d79_search.json`, `d79_check.json`):
- Today: loss 3.57 (fit), 5.86 (held-out women).
- Round 1 (4 chains x 11): best 1.24 on the chink's bound (1.2). Round 2 (bound 2.5; two chains from round 1's two
  best): two different winners:
  - **A, "gaps"**: rest gaps 0.75 / 1.10 mm, chink 0.24, phase lag 80 deg, skew 0.33 -> fit 0.86, held-out **1.83**.
    (Birkholz's published female has gaps 0.6 / 0.6 mm: this is near it.)
  - **B, "chink"**: rest gaps 0.22 / 0.60 mm, chink 1.34, phase lag 42 deg, skew 0 -> fit 1.15, held-out **1.68**.
- Against the women (low a / e / o): tilt H1-A3 today 7.7 / 6.0 / 11.6 -> A 16.1 / 11.9 / 22.6, B 15.0 / 8.7 / 16.2
  (women 14.9 / 16.7 / 20.2); CPP today ~25 -> A / B ~20 (women ~17-18); H1-H2 a today -4.6 -> A / B ~-0.5 (women 0.5).
  e stays bright in both (its F1 over-opens: d78 step 2).

**Reading.** Both make her a woman by the measures: steeper, breathier, a stronger first harmonic; they hold on the
held-out women. They reach it two ways: wide edges along the whole fold (A) or a gap at the back (B). The ear chooses.

**Heard.** User 2026-12-05 05:24 on `listen/her_A_gaps.wav` / `her_B_chink.wav`: "well, yeah, B Is better"; 05:27
"yes and go": B is her default (body.json V2_GEO_*_F; the female end only, the man unchanged). UI decided: two knobs,
Male-Female (the body) and Voice (deeper-higher within it), "two knobs definitely" (05:26).

**Trace.** `d79_search.py fit` (-> `d79_search_r1.json`), `fit2`, `check`; `d79_listen.py`.
