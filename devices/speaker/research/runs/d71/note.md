# d71 — the s's second way out (2026-12-02 02:38-, Opus 5.5)

**Evidence.** d70: the s's peak is the measured front's resonance, too sharp in a 1-D tube (-6 dB 1.4 kHz on a held s,
the sung men's 3.7 / 5.5), 8-10 kHz weak. User 02:38: "try the leak paths".

**Question.** Does a second radiating path out of the front (between the teeth, the buccal corridors to the lip corners)
broaden the s and fill 8-10 kHz?

**Prediction.** A short, open leak behind the incisors widens the peak and lifts 8-10 kHz; a long one adds its own
resonance.

## Model (v2: V2_LEAK, off by default)
During s / z (voice.py LEAK_SPANS, 20 ms ramps) a short path leaves the tract LEAK_AT = 1.0 cm behind the lip opening
(behind the incisors), LEAK_N = 3 dynamic cells after the tract (and the l's pocket), its own radiation edge, its flow
added to the output. Extra cells keep their built length (the l's pocket too). Gate: unchanged off.

## Fit (`d71_leakfit.py`, held s, against the mean of the GT tenor and NUS men: width 4600 Hz, bands re 4-8 kHz)
| A cm^2 x L cm | peak | width | 8-10k | score |
|---|---|---|---|---|
| none | 6675 | 1421 | -11.2 | 16.3 |
| 0.1 x 0.7 | 7020 | 1723 | -9.0 | 13.6 |
| 0.6 x 0.7 | 7278 | 2024 | -6.7 | 10.9 |
| 1.0 x 0.7 | 7278 | 2024 | -6.4 | 10.8 |
| 0.3-1.0 x 1.5 / 2.5 | 3500-5900 | 390-1200 | | 17-33 (their own resonance) |
Chosen A 0.6, L 0.7 (between 0.6 and 1.0 the score is flat). Shorter paths are below the explicit step's cell limit with
3 cells. Five s-lines: renders/words/s_leak (with today's default: OPOLE 2); clicks as before (line00 x4.6 vs x5.3).

**Mechanism.** A missing exit: the 1-D front had one way out; a short open second path damps and lifts its resonance.

**Tunnel check.**
1. A missing part of the body (a second exit) from anatomy, two numbers fitted in a range, scored on the reals' s.
2. Left: the width still half the reals' (2.0 vs 3.7-5.5 kHz), the jet's own spread (a source along the channel, not a
   point), the leak's position (fixed behind the incisors).
3. Complete: the front's exits and the source's spread from a 3-D mouth.
4. s, z.
5. The user hears s_leak against s_opole2.

**Reading.** Prediction right: the short leak widens the peak 1.4 -> 2.0 kHz and lifts 8-10 kHz 4.5 dB; long ones ring.

**Heard.** Pending.

**Trace.** Held s renders.
