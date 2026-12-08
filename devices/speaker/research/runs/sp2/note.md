# sp2: the speech points carried over to the singer (2026-12-08)

**Question.** User 11:29 "try carrying It over In varying degrees", go 11:31. After sp1 ("tuned even more so [human]"),
do the points that carry over from speech (envelope movement inside vowels, micro-pitch, breath noise in vowels) also
separate our singer from real singers, and does moving them in steps make him or her more human?

**Prediction.** Ours holds vowels stiller than real singers (sp1: an average voice 0.01 vs speech 0.05-0.07), and slow
articulator wandering closes the gap.

**Tunnel check.** 1. Man and woman. 2. WORLD at 24 kHz, 5 ms, the middle half of each vowel: envelope movement, f0
wobble around its 50 ms smooth, low-band aperiodicity. 3. VocalSet Row straight takes (11 men, 9 women; d105
alignment). 4. Ours on the Row bench (d108, today's defaults; the same aligner). 5. "un-organic timbre", "more human".

**Mechanism.**

- `score.drift` (SPEAKER_DRIFT, off by default): slow wandering (2-10 Hz) of the tongue, jaw and lip parameters during
  vowels, each by SPEAKER_DRIFT x its spread across vowels (the d37 prior), fixed seed; never where the tract above the
  larynx is narrower than 1 cm² (full) / 0.3 cm² (none).
  - Without that limit, her first "row" closed (0.001 cm²) and the render diverged; the man's measured "movement" then
    came mostly from the narrow r / l frames, not from the vowels.
- `v2.gjet_xm` (V2_GJET_XM, 1 by default): the man's glottal jet (breath) noise x N, along the voice axis. (The LeTalker
  aspiration source is not used when V2_GJET is on, as it is by default: a first try there changed nothing.)
- Fix on the way: `d108_bench.py` rendered into `/tmp/d108_<singer>.npy`, shared by benches running at the same time
  (two candidates got the same audio). Now per tag.

**Evidence** (`sg_points.py`; real median [q1 q3]; ours on the Row bench, today, and calibration renders of men 1, 10, 11
and woman 1)

| | Real men | Ours (man) | Real women | Ours (woman) |
|---|---|---|---|---|
| Envelope movement in vowels | 0.035 [0.032 0.042] | 0.024 | 0.051 [0.048 0.057] | 0.041 |
| f0 wobble (cents) | 2.9 [2.2 3.1] | 2.5 (in range) | 1.9 [1.8 2.1] | 2.4 (a bit above) |
| Vowel aperiodicity (dB) | −17.0 [−17.6 −13.1] | −22.2 (too clean) | −20.5 [−21.0 −19.5] | −18.9 (a bit noisy) |

Steps tried (man; movement / aperiodicity):

| Setting | Movement | Aperiodicity |
|---|---|---|
| today | 0.023 | −22.3 |
| drift 0.6 / 1.0 (limited) | 0.025 / 0.027 | −22.1 / −21.2 |
| breath x2 / x3 / x4 | 0.028 / 0.032 / **0.035** | −22.0 / −21.4 / −20.9 |
| breath x4 + drift 1.0 | 0.039 | −20.0 |

- The woman: drift 0.6 / 1.0 → 0.042; shimmer 0.03 / 0.05 → 0.042 / 0.043. Nothing tried closes her gap; her breath is
  already above the real women's, so more breath is the wrong way.

**Reading.**

- The per-5 ms movement in a real singer's vowel is mostly fast (breath, turbulence), not slow articulator wandering:
  the slow drift moves the number little once it keeps away from narrow places.
- The man: too clean a voice. Breath x4 brings his movement to the real median and his aperiodicity 1.4 dB closer
  (still 4 dB short of the real men). This fits "muffled" and "less organic than her".
- The woman: no lever found; left as is.

**Heard.**

User 2026-12-08 12:39: "yeah, breath definitely adds organicity. x3 might be the sweet spot". V2_GJET_XM=3 is now the default. Files: `listen/man_A_today.wav`, `man_B1_breath_x2.wav`, `man_B2_breath_x3.wav`, `man_B3_breath_x4.wav`,
`man_B4_breath_x4_drift.wav` (the Row start line, the man only).

**Trace.**

`sg_points.py`, `calib.sh`, `points_*.json`, `real_points.json`; calibration renders under `/home/claude/data/d108_sp2*`.
