# d92: the d / t release as a slit with its transient (her and the man)

**Question.** d91: her d release has a b's spectrum and is weak; the man's d too. What restores the alveolar release's
3.5-7 kHz energy (women: d in down -28 / -25 dB re the vowel, dream -19 / -23; ours -55..-70)?

**Prediction.** The release source is dark because its corner is computed for a round hole (fc = 0.15 v / d, d of a
circle of the gap's area: ~1-1.5 kHz); a release gap is a slit, thin and ~2 cm wide, so its corner is several kHz.

**Mechanism.** v2 (numba; the C++ core not yet): V2_RELSLIT (fp[58], cm): in a release window the corner uses the slit's
thickness (2 x area / width); V2_RELG (fp[59]): the source gain in a release window (a declared calibration: the transient
of the sudden release, Stevens 1998 ch. 7); with d57's V2_RELTAU 0.3 ms (the noise rises at once at a release).

**Tunnel check.** 1. d / t / b releases, both voices. 2. Source corner, gain, onset, gate, expansion, breath, voicing.
3. A burst as people make it. 4. Every stop release. 5. "dream" -> "bream", "down" -> "brown".

**Evidence** (`../d91/d91_quick.py`: her d in "a dough a dream a down a day"; bands 0.5-1.5 / -2.5 / -3.5 / -5 / -7 / -10
kHz re the vowel): today [-39, -53, -61, -57, -70, -75] centroid 2112 Hz. Not it: GATE_LO 0, RELTAU alone, RELSPAN, DIPLO,
more breath, expansion (all within 2 dB). Slit 2 cm + RELTAU: [-39, -53, -54, -48, -49, -51], 4531 Hz; + RELG 10:
[-40, -47, -39, -33, -34, -37], 5220 Hz; RELG 16: -35 / -29 / -30 at 2.5-7 kHz (the women's down). Her t (RELG 10):
-37 / -23 / -22. Voice onset after b / d (`../d91/d91_vot.py`): women 9-21 ms, hers 15-21: not the fault.
Clarity (d89 bench): today 0.308; RELG 10 0.305, RELG 16 0.266 ("gently down" now mostly heard; "but a dream" still
"perp-perp-reem").

**Reading.** The releases now have the women's spectrum (measured); Whisper does not move (its noise +-0.05). The ear decides.

**Heard.** User 21:55 on `listen/releases_her.wav` / `releases_him.wav` (slit 2 + RELTAU 0.3 ms + RELG 10): "B got
clicky in both." Dropped. Second try (the instant onset is the likely click; the normal 3 ms onset kept): slit 2 + RELG 3:
her d [-39, -53, -56, -48, -49, -52], centroid 4448 Hz (slit alone: 2964 Hz). User 22:09 on `listen/releases2_her.wav` / `releases2_him.wav`: "still clicky, both of them."
Dropped (two tries without a gain: stop). V2_RELSLIT / V2_RELG stay off; the release's click is to be understood before a
third try (the release window's source is switched on and off per sample: the likely click, not the corner).

**Trace.** `../d91/d91_quick.py` with the settings above; `../d89/d89_bench.py rel10 / rel16`; `d92_listen.py`.
