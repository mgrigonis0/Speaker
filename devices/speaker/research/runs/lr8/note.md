# lr8: swap test, the man (2026-12-22)

**Question.** User 2026-12-22 17:16 "yes, update": which layer of a real singer, put into ours, moves it toward human?

**Prediction.** Timbre moves it most, and mostly through the consonants and joins, since the words are far from done (wd1).

**Tunnel check.** 1. The man. 2. f0 and slow level / spectral envelope / aperiodicity and voicing (WORLD, 44.1 kHz, 5 ms).
3. VocalSet Row, male1, first line, straight (CC BY 4.0). 4. Today's defaults. 5. "more human-like".

**Mechanism.** `ours.sh` (ours on male1's own note pitches and starts, lr1 prep; and the engine itself on his fine pitch and
loudness), `swap.py` (layers, our take warped onto his timeline), `check.py`. Eight files, equal loudness, one common ending.
- Differs from `swap_plan_2026-12-16.md`: ours sings the singer's note starts (lr1) rather than the d108 plain notes, so
  the warp is small; timing is therefore not tested. Two files added: his envelope only in the held vowels / only elsewhere.
- Slow level (100 ms) belongs to performance; the consonants' fast level changes stay in the envelope.
- VocalSet came from the Hugging Face copy `Bill13579/vocalset-mirror` (Zenodo is closed here). `row_straight.wav` there has
  no singer in its name; taken as male8 by elimination. Not used in this run.

**Evidence.** Whisper on the same line (word accuracy; NOT told to the user before their verdict):

| file | male1 | male3 |
|---|---|---|
| today | 0.33 | 0.00 |
| performance | loops | 0.00 |
| timbre | **1.00** | **1.00** |
| breath | 0.22 | 0.00 |
| all real | 1.00 | 1.00 |
| timbre, held vowels only | -0.22 | 0.33 |
| timbre, consonants and joins only | 0.33 | 0.33 |
| engine on his pitch and loudness | -0.11 | -0.11 |

(male3 before the common ending was added.) Warped envelope distance 15 dB, the warp within 60 ms of the phones' starts.

**Reading.** For words, the envelope is everything; pitch, loudness and breath nothing. Neither half of it is enough alone. Two
men, one line, a recogniser: the ear has not judged yet.

**Heard.** Pending: `man_A-H.wav`, key `blind_key.json` (opened only after the verdict).

**Trace.** `/home/claude/data/lr8/`.
