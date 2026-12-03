# d76: a steady vibrato (training stage 5)

**Question.** The user: the vibrato "sounds amateurish". d73 measured ours wandering in rate (IQR 5.7-8.3 Hz, period
CV 0.25) and jumping in depth (extent CV 0.42), against a trained 5.9 Hz, CV 0.15 / 0.25. What do trained men do, and
can the reflex-resonator model (d37, `score.vibrato2`) sing it?

**Data.** VocalSet's men, technique "vibrato" (arpeggios, scales, excerpts; CC BY 4.0), men 1-8 fit, 10-11 held out
(9: countertenor); "straight" measured as the contrast.

**Prediction.** Trained vibrato is steadier than ours in rate and depth; the fit moves the model from noise toward
the sine (VIB2_SINE up, the rate's wander down).

**Mechanism under test.** `score.vibrato2` as it is: a noise-driven 2nd-order resonator (rate, Q) plus a sine share,
per-note depth lognormal and an onset delay. Two hard-coded numbers made settable, defaults unchanged (checked: same
random draws): VIB2_EXT_SD (the depth's spread across notes, was 0.6) and VIB2_DELAY (onset delay range, was 0.2 s).
Searched: VIB2_RATE, VIB2_Q, VIB2_SINE, VIB2_EXT_SD, VIB2_DELAY. The depth stays the user's Vibrato knob.

**Measurement.** d73's vib() (our pitch_ac, cents re the note, 0.25 s drift removed; rate, extent, period CV, extent
CV, onset). The men's held notes: runs on one semitone >= 0.8 s (`d76_men.py`); ours: the plan's note times, 20 held
"ah" notes of 1.4 s on MIDI 45-55 at the fit men's median depth (`d76_model.py`; the planner's per-note attacks and
wander (d40) break a semitone test on ours, so the plan's boundaries are used: a small difference in where the
onset is counted from). Per man the medians, and the spread of his depth across notes (sd of ln extent).

**Tunnel check** (RULEBOOK tunnel-vision check):
1. Not one part's settings: the vibrato's whole shape (rate, its steadiness, depth and its steadiness, onset), on
   every long note.
2. d73: the vibrato is the brain's (the commanded pitch). Not looked at: the vibrato's loudness and timbre side
   (amplitude vibrato follows from the physics), pitch-dependent rate.
3. A quality version sings a trained, even vibrato at the user's depth; this measures and fits that shape.
4. Every note of 0.45 s or more.
5. The user called it amateurish; d73 measured why.

**Evidence.**
- The men (`d76_men.json`, per man, "vibrato"): rate 5.0-6.25 Hz (fit median 5.37, IQR 0.54), period CV 0.05-0.10
  (median 0.085), extent CV 0.04-0.21 (0.167), onset 0.16-0.24 s (0.175), depth 59-127 c (78), depth spread across
  notes sd ln 0.26. Their "straight" singing: rate 5.3-7.1, period CV 0.17-0.45, extent 6-33 c (a wobble, not a
  vibrato).
- Ours today at the men's depth: rate 6.25, period CV 0.28, extent CV 0.35 (loss 20.8 on the held-out men).
- Round 1 (`d76_search.json`, 4 chains x 11): the chain from today stayed at 12.7; random starts reached 1.43 (sine
  0.87, rate 6.05, Q 2.2). A pure-sine probe placed by hand (loss 2.67) showed the far side: period CV 0.06, extent CV
  0.05, steadier than the men. Round 2 (2 chains, smaller jumps, from round 1's best and from the probe): best
  **0.066**: rate 5.215 Hz, sine share 0.954, Q 1.60, depth spread sd 0.269, onset delay 0-0.242 s -> measured 5.26
  Hz, period CV 0.088, extent CV 0.156, onset 0.19 s, depth spread 0.24: every number inside the men's IQR.
- Re-checks (`d76_check.json`): held-out men today 20.8, winner 1.61 (round 1's 1.16-loss winner: 4.0). At the knob's
  default depth (18 c) the winner keeps 5.26 Hz and a depth spread of 0.19; its period CV reads 0.22 (today 0.33):
  at 18 c the planner's own pitch wander (d40) is a large share of the swing, as in the men's straight singing.
- Whisper (22 lines, each line clipped at 0): today 0.526, winner **0.472**. The drop is two lines: "row row row
  your boat" 0.6 -> 0 ("Ro-ro-roly are both gently boundless cream") and "happy birthday to you" 1.0 -> 0.5 (the long
  last "you" heard as "Puyuuu"); three others move +-0.1..0.25 both ways. Pass criterion 3 (no drop) is not met on the
  numbers; whether a steadier, sine-like vibrato on long notes misleads a speech recogniser or a listener is for the ear.

**Reading.** Brain, as d73 said (the shape; criterion 3 open, see Whisper): a trained vibrato is close to a sine (95 %), slower (5.2 Hz) and even, note to note
a moderate depth change; ours was a noisy resonator. The randomness method worked again, with one honest caveat: the
best valley was found by a refining round, one of whose starts was a probe placed by hand.

**Heard.** User 2026-12-03 21:11 on `listen/vib18_new.wav` / `vib60_new.wav` (today | new): "yes, i like B, make B
default". Default since then (body.json VIB2_RATE 5.215, VIB2_Q 1.604, VIB2_SINE 0.954, VIB2_EXT_SD 0.269,
VIB2_DELAY 0.242; the preview's resonator the same: preview.h VIB_RATE / VIB_Q / VIB_SINE; render 2026-12-03b, core
2026-12-03d).

**Trace.** `d76_men.py` -> `d76_model.py` -> `d76_search.py fit`, `refine`, `check` -> `d76_listen.py`; Whisper:
`prototype/d46_rend.py d76_new` + `asr_suite.py d76_new --norender` (SUITE_SET 3).
