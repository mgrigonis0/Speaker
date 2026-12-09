# lr6: her dropouts (2026-12-09 evening)

**Question.** The user heard "little silence artifacts" in every one of lr5's woman_vowels files, today's included.
Where does her sound cut out, and why?

**Prediction.** The gaps are in the line's consonants, not in her vowels (they were in today's file too).

**Tunnel check.** 1. The woman (the man only where a shared rule moves him). 2. Closure depth and length. 3. VocalSet
Row, the start line, 9 women and 9 men (CC BY 4.0). 4. Today's defaults (version 2026-12-09a). 5. "little silence
artifacts".

**Mechanism.**
- `closures.py`, `fill.py`, `gaps.py`: per stop of the line (b of boat, j of gently, t of gently, d of down, t of
  stream) the closure found by the signal (the deepest dip within +-120 ms of the label; the labels are coarse), its
  depth re the vowel before it and how long it stays 20 dB under that vowel.
- Two settings that already existed: `V2_EXP_F` (her own give-way volume in voiced holds, d91; unset = the man's 3 ml)
  and `SPEAKER_HOLD_STOP_VL` (the voiceless stop's hold, d111; 0.117 s from NUS-48E).
- New, off: `SPEAKER_VLS_ADD` (how far the folds stay together at a t's opening peak).

**Evidence.**

| stop | real women: quiet ms, depth dB | her today | her V2_EXP_F 5 + t hold 0.06 |
|---|---|---|---|
| b (boat) | 35, -30 | 60, -43 | 20, -25 |
| j (gently) | 75, -40 | 115, -55 | 15, -23 |
| t (gently) | 35, -32 | 60, -59 | 30, -37 |
| d (down) | 20, -29 | 50, -43 | 20, -25 |
| t (stream) | 35, -36 | 80, -64 | 65, -60 |

- The man's voiced stops already match the real men (b 20 ms -22, d 0 ms -19); his t's are as dead as hers (gently 85
  ms -63, stream 75 ms -89; real men 20 / 35 ms, -24 / -35).
- Closing her posterior chink in holds (`V2_PGAPH=1`) changes nothing. Folds nearly together at the t
  (`SPEAKER_VLS_ADD` 0.55 / 0.70 / 0.85) change nothing either: once the mouth seals, the voice stops whatever the folds
  do; only a shorter seal helps.
- V2_EXP_F 6 overshoots (b 10 ms -22); 5 is the step chosen as "full". d91 heard "boat" as "broke" at 10.
- The t of "stream" is only 27 ms sealed (-42..-63 dB); its 65 ms count includes the weak r after it (-24..-37 dB).
  Left for later.

**Reading.** Her dropouts are her stop closures: her b, d and j lose their voice in the seal (her give-way volume is
the man's 3 ml), and every t holds its seal about twice as long as the singers do. The real closures are never dead:
they stay 30-40 dB under the vowel, mostly below 400 Hz (a voice bar, perhaps with some of the room's echo).

**Heard.** User 2026-12-10 00:08, blind:
- Stops: "stops D Is best I think" (D = 1/3: V2_EXP_F 3.67, SPEAKER_HOLD_STOP_VL 0.098). Made default. Also: "now the
  clarity on man Is htere, but woman doesnt match clarity."
- Vowels (stops fix at full in all four): "In neither of those, also there're hte stops I talked about In them. the
  vowels pitch bend weirdly a bit". No verdict; LEARNV stays off. The gaps she hears are not (only) the closures.

**After the verdict (2026-12-10 00:30).** What she still heard, measured on her vowel-ladder file (`bends.py`,
`weak.py`):
- The scoop into "down": +2.3 st over the vowel's first 120 ms with the full fix (real women +0.2, 0.0-0.4); +0.2 at
  the chosen 1/3 step and today. The vowel ladder carried the full fix, so all four files had it.
- A squeak in the j of "gently": 13.5 st over the eh (before the fix), 6.2 at the 1/3 step; real women 2.6 st median
  (0.3-14.4). Older than lr6.
- Weak stretches (12 dB under the vowels) are of the singers' length (boat-gen 280 ms vs 230, gen(t)ly 100 vs 110,
  the stream 160 vs 160); ly-down 110 vs 60 is the one long one.

**Trace.** `sweep.sh TAG SEX K=V ...` (renders with `render_line.py`, then `gaps.py`); tags pgaph, exp6, both, v55,
v70, v85, mv70, h85, h60, mh60, e5; `ladder.py stops|vowels`.
