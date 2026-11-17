# d5 — the pitch at the end of voicing (the user's "wobble"; Opus 5.5, 2026-11-18)

**Question.** d4 found F0 jumping up at the end of voiced stretches before voiceless consonants ("boat" +270 cents,
"gent-ly" +1070). What makes it, and what fixes it at its cause?

**Prediction.** (The pass mark, written first.) At vowel → voiceless offsets, our pitch rise (the highest F0 in the last
60 ms of voicing re the vowel's middle) lies inside the men's distribution: median ≤ 50 cents, > 100 cents in ≤ 20 % of
offsets. My guess at the cause: the folds' mechanics as the glottis opens (c1).

**Method.** `prototype/offset_probe.py`, Praat F0. Scoreboards: `runs/d5base`, `runs/d5ear0`, `runs/d5hum`, `runs/d5hum2`. Men: every vowel → voiceless offset in the six atlas men's NUS sung
files (n = 1200). Ours: the fast bench at the current default (`runs/d5base`), then with switches.

**Reading.**

| | n | median | p75 | p90 | > 100 cents |
|---|---|---|---|---|---|
| men | 1200 | +21 | +44 | +84 | 8 % |
| ours, default (`d5base`) | 17 | **+213** | +299 | +332 | 88 % |
| ours, the ear off (`SPEAKER_EAR_N=0`, `d5ear0`) | | +76 | +111 | +138 | 35 % |
| **ours, the ear at a human's speed** (`SPEAKER_EAR_HUMAN=1`, `d5hum`) | | **+10** | +47 | +90 | 12 % |

- **Most of the rise was the ear, not the folds.**
  - The singer's ear (`score.ear`, 2 passes) heard the folds' pitch move at each offset and raised the command
    there. The next pass overshot.
  - A singer cannot do that: the pitch-shift reflex answers after 100-150 ms and builds over 150-300 ms (Burnett et al.
    1998; Hain et al. 2000), so a 30 ms offset is over before the ear can act.
- **The fix is at that cause:**
  - the ear ignores what it hears within 100 ms of an unvoiced frame (the reflex's latency)
  - it corrects with a 150 ms window (its build-up)
- **The pass mark is met.** Median +10 (men +21), p90 +90 (+84), 12 % over 100 cents (8 %). "boat" ends 168 → 165 →
  154 Hz, "gent-ly" 168 → 164: the chirps are gone.
- The folds' own part (+76 with the ear off) is no longer heard: the human-speed ear keeps the stable command through
  the offset.
- **Bench against the default:** all −0.30 dB; vowels −0.22, stops −0.59, liquids −0.69 (l −1.9, iy −2.0, d −1.1).
  Nothing worse by more than 1 dB.
- **Tuning in the vowels' middles against the man:** median 2 → 5 cents, **p90 14 → 35 cents**. Short vowels now
  have few frames the ear may use, so their correction comes from their neighbours. Trained singers are usually
  within ±20-30 cents; logged, not tuned. With the old 50 ms window (`SPEAKER_EAR_SMOOTH_H=0.05`, `d5hum2`): median
  2, p90 39, the rise the same. The 150 ms window is kept, as the reflex's.
- Listening: `renders/cx/d5_listen.mp3` (each line: default, then the human-speed ear).

- Map: 04 (the singer's ear corrected faster than a human's feedback, which made the offset chirps), a discovery line.
