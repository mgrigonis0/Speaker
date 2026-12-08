# sp4: consonants against speech and real singers (2026-12-08)

**Question.** User 12:40 "consonant pronunciations, what If you tried mixing It Into the model a little bit?", 13:17
"full scope". Where do our consonants fall outside the real singers (with 80 speakers alongside), and can they be
moved in steps?

**Prediction.** Real singers keep consonants close to speech; ours are off mostly in timing (l / m / r long, known).

**Tunnel check.** 1. Man and woman. 2. WORLD at 24 kHz, 5 ms; the aligner's boundaries refined to landmarks (vowel exit
= steepest fall of 0.5-4 kHz, entry = steepest rise); per consonant run between two vowels: length, stop closure and
burst brightness (the most the 2-8 kHz band stands over 0.5-4 kHz from the closure to 25 ms into the vowel), fricative
noise level / centroid / rise / fall, sonorant level. 3. VocalSet Row (11 men, 9 women) and the sp1 readers (80).
4. Ours on the Row bench with today's defaults (d108_today3). 5. "consonant pronunciation isnt perfect".

**Mechanism.** `cons.py` (measures), `summ.py` (per sex and phone: median of the speakers' medians [q1 q3]),
`calib.sh` (a candidate on 4 singers). New switches, both off: `SPEAKER_CODA_K` (word-final consonants' holds x k) and
the existing `SPEAKER_MAXCONS` (the share of a note its consonants may take; d39 fitted 0.74 on NUS, default 0.5).

**Evidence** (summ.txt; real singers / ours; speech in brackets):

- Singers and speech agree on single sonorants (l, m, r 50-70 ms) and fricative noise; singers' stop and cluster spans
  are longer than speech's (d 95-120 vs 35-40 ms; "s t r" 235-260 vs 160). Singing wins where they differ.
- Ours outside the real range:
  - **Word-final consonants too long:** "down the" n dh 215-225 ms vs 100; "gently" n t l 280-325 vs 175-190; "is but"
    z b 175-180 vs 115-150; her "life" f 120 vs 25-55; his "your boat" r b 130 vs 85.
  - **"the stream" s t r too short:** 100-105 ms vs 235-260 (squeezed into the short "the" by the 0.5 cap).
  - **d's release dull:** burst brightness man −12 dB vs −2.6, woman −5.9 vs +1.6 (t fine).
  - **His f weak and dull:** noise −37 dB re the vowel vs −26, centroid 2.3 vs 5.2 kHz.
- Steps on 4 singers:
  - `SPEAKER_MAXCONS` 0.74: s t r 230-255 (= real); but n t l and d r get longer (370-395, 170).
  - `SPEAKER_CODA_K` 0.6: n dh 175, n t l 300-305, his z b 80, her f 85, t jh 180-220 (= real).
- Not moved (open): the f's noise and the d's burst did not answer the jet gain at all (`V2_JET` x4, both kernels: the
  f unchanged, an s +1.9 dB for +12 dB of gain; a man-only `V2_JET_XM` added for the test, off), nor `V2_RELG` (numba
  only; the C++ core does not read it) or the give-way volume. The noise in those places is not limited by the source
  gain: to be traced.

**Reading.** The clearest consonant faults are timing: word-final consonants held too long, and onset clusters on short
notes squeezed too short. Both are timing rules, both now have a switch. The noise faults (d, his f) are real but
their cause is not the gain we have.

**Heard.** User 2026-12-08 16:13: "m58 is good. and k - none of them". SPEAKER_MAXCONS=0.58 is now the default; the
word-final holds stay as they were (SPEAKER_CODA_K off): the measured n dh / n t l / z b gap is not what the ear
wants changed. Files: `listen/A_today.wav`; word-final holds `k8` / `k6` / `k4` (x0.8 / 0.6 / 0.4); the consonants'
share of a short note `m58` / `m66` / `m74` (0.58 / 0.66 / 0.74, the last = the real "s t r"); and `k6m74` (both). Row
start line, man then woman.

**Trace.** `summ.txt`; `/home/claude/data/sp4/*.pkl`; bench `/home/claude/data/d108_today3`.

## The noise faults (user go 16:24)

**Mechanism.** The core's jet (v2core.h) has three terms: the obstacle (dipole) term `jad` (V2_JET) acts only when the
teeth lie downstream of the narrowing (`rel = dexit - tth > 0`); the free-jet (quadrupole) terms `jaq` (V2_JAQ) and, at
the lips, `jaq x jlab` (V2_JLAB). A labiodental f narrows at the lips, so V2_JET never reached it: that is why x4 did
nothing. New, off by default: `v2.jlab_xm` (V2_JLAB_XM), the man's labial free-jet gain only.

**Evidence** (4 singers; his f noise re the vowel / centroid; real men −26 dB / 5.2 kHz):
- today −36.7 / 2.1 kHz; V2_JLAB_XM x2 −30.1 / 4.1 kHz; x4 (all-voice V2_JLAB 6, his part) −24.0 / 4.1 kHz. Hers is
  already −27 against the real women's −33, so only his.
- The d: his release gives no noise to any gain tried (V2_JET x4, V2_JAQ x3, V2_RELG x10 in numba, the give-way volume):
  −11.7 dB every time (real −2.6). Hers answers V2_JAQ x3 (−5.2 → −0.1, real +1.6) but that also lifts her f and t.
  His d has no jet at the release: the flow through the opening is too slow to make noise (open: the pressure behind
  his closure).

**Heard.** User 2026-12-08 17:58 on `listen_f/` x2 / x3 / x4: "All sound mostly the same." Not a default: a 10 dB
measured change in one short f on a long line is below what the ear picks out; V2_JLAB_XM stays off.
Then 18:00 "I listened on my phone, I may not have heard the burst replicated"; on headphones 2026-12-09 00:51: "heaerd
no difference In the man xn audio files, the d sounds the same on headphones". (The d is the same in these files by
design: the ladder changes only the f.)

**Reading (noise faults).** The measured gaps in consonant noise (his f −11 dB, his d's missing click) are real but not
heard in a sung line, even on headphones; the timing change (0.58) was. Consonant noise is low priority for the ear.
