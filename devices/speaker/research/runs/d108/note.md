# d108: the Row bench (Aims 1-2 of the overnight plan, 2026-12-07)

**Question.** Overnight plan Aims 1-2 (user 06:07: "sure, and let me know your aims for the run"): with ours singing the
same song as 20 real singers, which of our faults fall furthest outside the real singers' range?

**Prediction.** The top faults are the woman's low ring and the man's oo / oh (d107). The joins may rank high too (d103's
hint, never checked on the same material).

**Tunnel check.** 1. Both voices. 2. Every d105 point. 3. VocalSet "Row, row, row your boat", straight takes, 11 men and
9 women. 4. The whole song, every event. 5. "rank our faults ... against the whole range".

**Mechanism.**
- `d108_bench.py`: ours (man for the men, woman for the women) sings the song's melody in each real singer's key
  (duration-weighted median = the singer's median f0) and tempo (the singer's length / 48 eighths). Plain notes, today's
  defaults. The d105 pipeline (align, features, events) then runs on ours.
- `d108_compare.py`: 224 measures. Real per-singer medians give a middle half (25-75 %) and a range. Ours is the median
  over its 11 / 9 renders. Faults are ranked by the distance outside the middle half, divided by its width (with a floor
  per unit). Output: `ranked.txt` / `ranked.json`.
- `d108_clarity.py`: Whisper on each real take and each of ours.
- `d108_fig.py` → `fig_joins.png`.

**Evidence.**
- 135 of the 224 measures fall outside the real middle half; 53 fall outside every real singer.
- **Clarity (Whisper, words right).**

  | | Real median | Ours median |
  |---|---|---|
  | Men | 1.00 | 0.56 |
  | Women | 1.00 | 0.33 |

  Typical slips: "row" → "roll"; "boat" → "books / bullets / both"; "down" → "bound"; "stream" → "screen"; "but a dream"
  → "pep-pe-brim / better Breen / good to greem".
- **Joins with b / d / g (`fig_joins.png`).**
  - Ours closes for 65-75 ms against a real 40-55 ms (d).
  - Ours is silent in every band, including the voice bar below 300 Hz (d voiced: ours 0.07-0.35, real 0.38-0.60).
  - After the release, ours' upper bands take 50-100 ms to arrive (women 55-90 ms after a voiced stop; real 7-25 ms).
  - Before the closure, ours starts falling 50-95 ms early (real about 0-25 ms).
- **The flap.** "but a": t between vowels across a word boundary. The real men voice it (0.59, a flap); ours is a full
  voiceless t (0.00, 70 ms).
- **Sonorants are about twice as long as real.**

  | Sound | Ours | Real |
  |---|---|---|
  | l (men / women) | 137 / 150 ms | 67 / 70 ms |
  | m (men / women) | 122 / 105 ms | 85 / 77 ms |
  | r (women) | 100 ms | 47 ms |

  After l / r, ours' 1-5 kHz has a deep dip for about 100 ms; the real dip is shallow.
- **Vowels.** The woman's oh is too bright at 1.5-2.4 kHz (ours −18 to −21, real −38 to −40 dB, at her ~330 Hz). Her ee
  is too strong at 4.8 kHz.

**Reading.**
- The worst faults on the same song are in the joins and the consonant timing, not the vowel colour.
- Our voiced stops are long, silent closures that sound voiceless ("pep-pe-brim"). Our sonorants hold about twice as
  long as real.
- These match the Whisper slips and the user's "pronunciation could be more human-like overall".
- Aim 3 is reordered: these come first, the woman's ring and the man's oo / oh after.

**Heard.** The user 2026-12-07 08:01 on listen_A_today / listen_flap_B / listen_voicing_B: "honestly, all sound the same." Neither candidate becomes a default; SPEAKER_FLAPX stays off, V2_EXP unchanged.

**Trace.** `d108_bench.py all`; `d108_compare.py`; `d108_clarity.py`; `d108_fig.py`.

## Candidates (overnight Aim 3)

Each candidate is one change, run on the whole Row bench (20 renders) with Whisper. Measures outside the real middle half
are out of 224 (244 for vvin).

| Candidate | Outside | Whisper men / women | What moved |
|---|---|---|---|
| Today | 135 | 0.56 / 0.33 | |
| `SPEAKER_SONHOLD=0` (son0) | 138 | | Sonorant lengths unchanged (the long l / m / r are not the hold rule) |
| **`SPEAKER_FLAPX=1`** (the cross-word flap, new, off by default) | 137 | 0.61 / 0.44 | "but a" t voiced 1.00 / 0.40 (real 0.59 / 0.15) |
| **`V2_EXP=4.5 V2_EXP_F=10`** (vexp: voicing held through b / d / g) | 129 | 0.61 / 0.33 | d voiced 0.53 / 0.33 (real 0.60 / 0.38) |
| `V2_EXP=6` (exp6) | 125 | 0.44 / 0.33 | The man's d voiced 1.00: over |
| `SPEAKER_VVIN=0.16` (vvin) | 157 of 244 | 0.50 / 0.00 | Worse: rejected |

Listening files: `listen_A_today.wav`, `listen_flap_B.wav`, `listen_voicing_B.wav`. Each is man then woman, the same
notes: the end of the Row song.
