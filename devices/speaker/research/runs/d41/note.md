# d41 — fixes, then sung gesture timing (2026-11-24 02:00-, Opus 5.5)

**User (01:55-02:00):** Wing: B best (C "some hh"); still "hung huung round the ring"; Mary: C best but "the pitch is a
bit wobbly, is this by intention?"; Happy birthday: B (C "too-ee-you"). "if the run is long, we need to engage in
progression, not only fixes" -> chose number 2 (gestures that share the tongue / lips) after the fixes; "remember to
model, not to duct tape".

**Question.** (1) What makes "home -> hung", "on -> round" and C's wobble; (2) where do our overlapping gestures differ
from singers', and can a model of sung gesture timing close it?

**Prediction.** (1) Lip rounding carried through the m; the wobble = the wander. (2) The squeezed z of "words" (k's body
during the z) is the blending fault to fix (task-space blending: each gesture owns its tract variable).
(Both partly wrong: "hung" was the velum; the z was already fixed by d39's homorganic rule; the measured gap is timing.)

## 0. B is the default
body.json: SPEAKER_PREPHON 1, SPEAKER_VFIT40 1 (user's ear 01:55, go 02:00). Gate re-recorded, passing.

## 1. C's "hh" in "Wing"
Not noise: before the voice C is as quiet as B (-37 / -47 dB broadband, the same above 2 kHz). C's organic attack starts
"Wing" ~1.2 st under the note, rising over 0.3 s. The same thing as the wobble: §2.

## 2. The organic attack by melodic step (`d41_scoopfit.py`, SPEAKER_ORGANIC with 11 values)
NUS men, start >= 60 c flat by the step from the previous vowel: rise 50-250 c 27 %, rise >= 250 c 28 %, repeat 17 %,
fall 11-13 %; louder than the previous note 28 %, softer 12 %. The pitch rises more slowly than it falls (Sundberg 1979;
Xu & Sun 2002): a rise finishes in the vowel. Model: the attack's probability and depth per class (rise / repeat /
fall), fall-in, relaxation and wander shared; fitted to the singers' start quantiles per class + trend / drift / the
vowel's first 120 ms: PU rise 0.40 (DU 213 c), repeat 0.16 (424 c), fall 0.22 (184 c), PD 0.125 (200 c), TAU 0.23 s,
SW 16.3 c, TW 0.30 s (err 0.72). The singers need MORE slow wander than d40 used (16 vs 11 c): the user's "wobble".
The data and the ear disagree: both versions go to the ear (with and without the wander).

## 3. "home -> hung", "on -> round": the velum (`SPEAKER_NVN=2`)
D22's rule (SPEAKER_NVN=1, default) holds the velum fully open between two nasals with only vowels / sonorants between
(the h is no obstruent): "home home on" m-h-o-m-a-n kept the port at 1.04-1.09 cm^2 from 0.50 to 1.35 s, both vowels
fully nasal. Real velums make a trough between nasals, rising more the longer the vowel (Bell-Berti & Krakow 1991; Kent,
Carney & Severeid 1974). NVN=2: no fill, every nasal's velum at the measured speed (R35, MOCHA EMA 10-90 % 70 ms; D22's
problem was the hand-picked 35 ms swings). The port now closes in the second "home" (1.04 -> 0.00) and nearly in "on"
(0.04). Second "home" o F1 356 -> 464 Hz (the singers' o at our size 472 -> 410), "on" 724 -> 690; no click events.
"range": not nasal (the velum opens at the n); its e reaches F1 ~440 / F2 ~1700 mid-vowel but the r holds F2 near 1140
for the first 40 % of the vowel: a timing matter (§4).

## 4. Sung gesture timing (`d41_trans.py`, `d41_skinfit.py`, SPEAKER_SKIN)
- The words squeeze is gone already (d39 HOMORG: the z holds 0.077 cm^2 until the k closes): no blending fault left to
  fix there. Measured instead how vowels and consonants overlap. Burg F2, NUS men vs ours (D40B), medians, ms:
  | join | singers [IQR] | ours |
  |---|---|---|
  | after a stop, F2 within 20 % of the vowel middle | 70 [48-106] | 48 |
  | after a nasal | 77 [40-114] | 32 |
  | after a fricative | 74 [52-105] | 44 |
  | after l / r / w / y / h | 81 / 118 / 76 / 108 / 104 | 77 / 70 / 52 / 96 / 25 |
  | before a stop, F2 leaves the middle by 20 % | 124 [62-245] | 31 |
  | before a nasal / fricative / l / r | 106 / 103 / 76 / 71 | 62 / 31 / 64 / 93 |
  A singer's vowel is never still: it flows out of one consonant and bends toward the next > 100 ms ahead. Ours: a plateau
  within ~40 ms and a turn in the last ~30 ms. Our consonants move at read speech's speeds (MOCHA EMA).
- SPEAKER_SKIN: each consonant class's approach / release time x a factor, fitted through the engine (render the 22
  lines, measure, factor x (singers / ours)^0.8). Pass 1: stop [3.07, 1.35], nasal [1.53, 2.0], fric [2.58, 1.52],
  l [1.14, 1.05], r [0.8, 1.53], w [1.0, 1.35], y [1.0, 1.1]; before a stop 31 -> 98 ms (124), fricative 31 -> 89 (103);
  after a stop 48 -> 44 (70), nasal 32 -> 48 (77), fric 44 -> 52 (74). Passes 2-3: factors climbing (stop approach 4.4),
  before-stop stuck ~100, after-stop ~50: the scaling saturates. Taken: pass 1 (a stop's closing 10-90 % 40 -> ~120 ms).
- Why the after-consonant side does not follow: in-phase timing starts the vowel's move with the consonant's approach
  (d39), so a slower approach also starts the vowel earlier and it ends sooner relative to the release. The vowel's own
  move time (VV_IN 0.28 s, fitted with speech-speed consonants) is the free number: next.
- **Clarity, 22 lines (men):** D41A defaults -2.806 nats / Whisper 0.619 / 5 click events; D41N (+ NVN 2) **+0.042
  (4 better / 1 worse) / 0.633 / 4**; D41NS (+ NVN 2 + SKIN pass 1) **-0.378 (1 / 14) / 0.368 / 5**. Slowing the
  consonants matches the joins but smears them: the singers' constrictions stay fast. SKIN rejected (kept as a switch,
  off, for the record).
- Ohman (1966): in V-C-V the tongue body moves from the first vowel to the second across the consonant, slowly, and the
  consonant's constriction rides on it at its own speed. SPEAKER_VVO = T: a vowel after an onset consonant takes over in
  one min-jerk move of T s centred on that consonant's middle (VINPHASE's anchoring, a slower vowel). From the two joins
  (20 % done ~110 ms before the consonant, 80 % ~75 ms after) T ~ 0.6-0.8 s. Scanned through the engine (d41_vvofit.py).
- VVO scan (22 lines, + NVN 2): T 0.4 / 0.6 / 0.8 s -> before a stop 40 / 57 / 42 ms (singers 124), nasal 54 / 69 / 56
  (106), fric 29 / 42 / 38 (103); after a stop 39 / 49 / 48 (70), nasal 46 / 31 / 32 (77), fric 44 / 41 / 43 (74).
  Not monotonic, never near: a slow vowel move does not produce the singers' joins either. Off (a switch, for the record).
- **Reading:** two physical models of the measured flow failed: slower consonants match it but smear the words; a slow
  vowel-to-vowel move does not produce it. Either the singers' flow comes from something neither has (the vowel's own
  drift / modification, the jaw, the lips' timing) or the join measure reads real voices' formant tracks differently from
  ours (tracker behaviour on breathy / high voices). Settle that first: e.g., the measure on a second corpus, on our
  renders with the singers' F2 jitter added, and against EMA-based sung articulation data if any is reachable.

## 5. Listening and result
`renders/listen_d41/{home,mary,happy,wing}_{men,soprano}_A_B_C_D.mp3`: A defaults (B of d40) | B + SPEAKER_NVN 2 (the
velum trough) | C B + the organic attack by step with the singers' wander (SW 16 c) | D the same without the wander.
Defaults unchanged since §0. Open: the gesture-timing question above; the anTelope t click (user to point at the file).
