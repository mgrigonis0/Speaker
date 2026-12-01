# d69 — the hissy s (2026-12-01 19:46-, Opus 5.5)

**Evidence.** User 19:46: "the Ss are hissy, I dont like the Ss in a lot of cases." (Earlier: "s too sharp and hissy in
high end", 11-30.)

**Question.** What in our s (and around it) is hissy against the sung men?

**Prediction.** The s's top (above 12 kHz) is too strong and its 6-10 kHz body too weak (d58).

## The s on today's default (289 phrases, lines:L66, n 154; `d58_sspec.py`)
Median spectrum re 4-8 kHz: ours peaks at 6.7 kHz (GT tenor 8.3, NUS 5.9), its -6 dB band narrower (2.8 kHz vs 3.7 /
5.5: a ringing peak), 8-10 kHz -10.9 (GT -1.1, NUS -4.7), and from the peak to 16-20 kHz it falls 20 dB (GT 25, NUS
31). Re the vowel, 4-8 kHz as the singers'; 8-10 kHz 6 dB weak; 16-20 kHz 5-8 dB strong.

## Sources, in context (`d69_ssrc.py`: sw + m0's s's; and whole-line spectra of five s-lines)
- The glottal noise (V2_GJET 0) and the palate-wall source (V2_WALL 0): no change in the s.
- The jet's second pole (V2_OPOLE 0): the top +5..+8 dB.
- With the oral jet at ~0 the lines' 16-20 kHz drops only 3 dB (4-16 kHz 11-13 dB): most of the lines' 16-20 kHz is
  not the s's jet.
- A held "ah": a narrow peak at **17.5 kHz** (-62 dB re 0.1-1 kHz; 10-14 dB over 15-17 / 18.5-19 kHz), with or without
  the glottal noise, the wall radiation, the sinuses, the piriform fossae, the directivity. The singers' vowels fall
  steadily there. Its source is in the engine, still unlocated.

**Mechanism.** (to settle) Two things: the s's own spectrum (a narrow, low peak without the 8-10 kHz body, a top that
falls too little), and a constant 17.5 kHz ring in the voice. The ear (most adults hear little above 15-16 kHz) is
more likely to call the first hissy.

**Tunnel check.**
1. Measured the s against the singers and every noise source switched off in turn; found a second, unexpected fault.
2. Places: the jet source's spectrum (poles), the front cavity (the peak's frequency and width), the 17.5 kHz ring (the
   engine: fold, cells, radiation edge), the recordings' own top (NUS's fall above 16 kHz looks like a low-pass:
   not a target).
3. Complete: the s's spectrum from a jet hitting the teeth into a front cavity of the singers' size; no spurious ring.
4. Every s z sh f th; the ring is in every sound.
5. Ear test: five s-lines, four variants (renders/words/s_*).

## Low-frequency pops (user 20:03: "the Ss now produce some lower frequency pops. but overall, the rolloff is good")
`d69_pop.py` (20-300 Hz, 5 ms, re the neighbouring vowel; men sung): the s's middle GT -27.8 / NUS -24.3 / ours -50.6.
Around the edges (median time course): into an s the reals' low band falls to a -26 dB floor and stays, ours to -52;
out of it the reals jump from their floor (-36) to the vowel within ~10 ms, ours rise from -52 over ~25 ms. Our s's are
dead silent below 300 Hz (the jet noise is high-passed at 200 Hz, V2_SRC): against that silence a voice's stop and
start may read as a pop. Not yet located on the user's files (which file, which words: asked). The click meter (d39)
flags nothing new in any variant.

**Reading.** Pending.

**Heard.** 20:03: the rolloff is good (s_opole2 / s_both, which: asked); "lower frequency pops" in the s's.

**Trace.** Spectra of renders; the 17.5 kHz ring's trace next.
