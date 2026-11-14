# s4c — step 4 closes (Opus 5.5, 2026-11-14 18:40-20:30; plan revision 11, decision 2)

**Question.** Do the step-4 settings, written into `body.json` and rendered from it alone, keep both bodies where the
batches left them, and does the ear keep them?

**Prediction** (HANDOFF item 30 (2), before any closing row): the stops' class distance ~+0.2 dB worse than `s9_base`
from the hold alone (`runs/s10` § 3), everything else within the batches' own changes; 0 non-finite in either body.

**What closes.** `prototype/body.json` gains `V2_EXPSEAL=2`, `V2_EXP=12` (the voiced hold, held, not fitted; kept by
ear in session 5), `HB_RELTOK=1` (the bench's p t k released at the singer's own burst), `SPEAKER_GL_READD=0.055` (the
re-adduction after a voiceless release, fitted: `runs/a3`), `SPEAKER_ONSET=3` (the breath's rise placed by the ear for
vowel-, nasal- and voiced-fricative-initial phrases: `runs/a3`). Not `SPEAKER_VTGT` (session 5). Gate re-recorded once
(plan: row / sells / moon changed; sound print moved 21 dB, the rise and the hold); baseline `runs/s4c_m`.

**Reading.** Closing rows, from `body.json` alone (the prediction holds: stops +0.22, the rest within ±0.06 dB, 0 non-finite).
- `runs/s4c_m` (men's 64) against `s9_base`: all −0.03 dB, test songs −0.05, vowels −0.06, **stops +0.22** (the hold:
  declared and accepted, `runs/s10` § 3), nasals −0.17; b +1.73 (8 tokens: after ng / between vowels, the declared debt),
  t −0.40, v −0.42; failing vowels 2.2 %, p90 15.2; 0 non-finite. p t k voice onset from own releases: fit songs 45 ms
  (singers 47), **test songs 47 (singers 55)**: 8 ms short on the judging songs (at 50 ms: 40; at 65: 53) — the fit and the
  test songs want different times, as a1 found; declared (step 8's test: VOT within 8 ms and the breath within 4 dB at one
  time). The breath after p t k on own releases −9.1 dB at 0.3-3 kHz, 0.0 at 3-8 (step 8 / step 6).
- `runs/s4c_w` (women's 64) against `st4d_we12` (her hold at 12 ml), paired: all −0.018 ± 0.028 dB, **stops
  −0.339 ± 0.152**, vowels +0.027 ± 0.017, nasals −0.08, liquids +0.06; failing vowels 7.1 % (4 silent), p90 39.1; 0
  non-finite; her gap +1.33 dB.

**Listening session 6 (`research/listening/s6c.json`, key `s6c.key.json`): 12 blind pairs, sent to the user.**
- *start* (6: 4 men's, 2 women's; vowel / nasal / voiced-fricative-initial test-song phrases): as built (`s4c_*_on0`, the
  rise from the file's start) against `s4c_*`.
- *release* (6: 4 men's, 2 women's, the test-song phrases richest in p t k): as built (`s4c_*_rt0`: `REL_FRAC`
  releases, re-adduction 50 ms) against `s4c_*`.
- **Rule (revision 11):** each set is kept unless "as built" is preferred in ≥ 4 of 6; otherwise its switch comes out
  of `body.json` and the baseline is re-rendered.

**Debts carried out of step 4:** the b d g burst 5-15 dB short; the return after a short stop; b after ng; the voice
onset after p t k 8 ms short on the test songs; glide-, h-, b d g- and p t k-initial phrases still start ~60-100 ms early
(a3: their onset does not follow the breath); the phrase-initial h ~18-22 dB loud (step 8); the cuts (`runs/c1`).

**Records.** `prototype/body.json`, gate records; rows `runs/s4c_m`, `runs/s4c_w`, `runs/s4c_m_on0`, `runs/s4c_w_on0`,
`runs/s4c_m_rt0`, `runs/s4c_w_rt0`; `runs/a1/align_s4c_m.json`; `runs/b2/eval.json`; `research/listening/s6c*`.

- Map: 03, 02 (the ear's rise, a3), 09 (step 4 closed), a discovery line each.
