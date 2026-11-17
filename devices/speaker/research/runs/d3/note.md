# d3 — the velopharyngeal seal during obstruents (Opus 5.5, 2026-11-17)

**Question.** d1 found the plan opening the velum for a nasal on a fixed lead (40 ms + the swing) whatever is held:
"give me"'s v was a nasal (port 1.04 cm²). Does a seal rule from physiology fix it without harming the rest?

**Prediction.** (The pass mark, written first.)
- Every obstruent hold (stops, fricatives) of the test lines and the fast bench's phrases has its port ≤ 0.05 cm²,
  except where a rule allows it.
- The moon line's v and m get closer to the men.
- Bench: nothing more than 1 dB worse.
- The ear: "give me" clearer.

**Method.** `score.py`, switch `SPEAKER_SEAL` (default off until the user's ear). Two rules:
- **Opening:** a nasal's port opens at the preceding obstruent's release, not before.
  - Physiology: an obstruent's pressure needs a sealed port, and a port over ~0.2 cm² in an obstruent is heard as nasal
    emission (Warren's aerodynamic measurements). The anticipation runs through vowels, not obstruents (Bell-Berti
    1976; Moll & Daniloff 1971).
  - Exception: a stop on the same articulator right before the nasal (d n, t n, b m, p m) is released through the
    nose, so the port may open from the middle of its closure ("hidden").
- **Closing:** the port's closing is centred on the next obstruent's onset.
  - First try: shut by the onset. Bench `runs/d3`: n s / n d / n b got 2-5 dB worse. The sealed alveolar closure
    builds pressure, and the release becomes an inserted stop (n s → n t s).
  - Second try: centred on the onset, i.e. on the oral release out of the nasal's closure. Bench `runs/d3b`.

Checks: `prototype/seal_check.py` (the plan's port in every obstruent hold); `line_probe.py moon`; the fast bench against
`runs/c3b` (the current default).

**Reading.**
- **Port in obstruent holds > 0.05 cm²:** 14 of 71 → 2 of 71 (first try) → 10 of 71 (second try).
  - The 10 are the half-swing at a nasal → obstruent onset, by design.
  - Before, 7 holds had the port at 1.04-1.09 cm², i.e. fully nasal: "give me"'s v, s after n in two phrases, v, dh.
- **The moon line** (distance; men's p90):

  | phone | before | after |
  |---|---|---|
  | v | 12.2 | 9.7 (9.3) |
  | m after it | 12.0 | 10.6 (8.8) |
  | d (1st) | 9.9 | 9.2 |
  | d (2nd) | 10.5 | 9.6 |

  Others unchanged (`runs/d1/line_moon_seal.json`).
- **Bench, second try, against the current default:** all +0.04 dB; vowels +0.12, stops −0.26, fricatives +0.26,
  nasals 0.00, liquids −0.13.
  - k −2.6, l −0.8.
  - iy +1.8: one token, "k eh iy s ey" in VKOW 20 p07, after a v whose port was fully open before. That token was nasal
    before and is oral now; the man is closer to the old one. Not explained; logged.
  - s +0.6.
- **Pass marks:**
  - seal: met (all but the designed onsets)
  - the moon line's v and m: closer, as predicted
  - nothing > 1 dB worse: met except one iy token (+1.8 phone mean, n small)
  - the ear: `renders/cx/d3_listen.mp3` (each line, default then seal; moon first)
- **Open (not tuned):** the port's size for nasals (ours 1.04-1.09 cm², CHIMERA 0.45). It needs measured values
  before any change.

- Map: 01 / 10 (the seal rule; the closing centred on the oral release), a discovery line.
