# d99: the "g" after a nasal into an obstruent ("song so"): the velum shut too fast

**Question.** The user 02:56 on d98: "now there's the same artifact after g on song. you probably duct taped instead of
figuring out where it comes from". Where does it come from?

**Prediction.** At "song so" the tract seals completely for a moment (velum shut, tongue not yet open), the pressure
builds and releases as an inserted g / k.

**Mechanism.** `d99_ng.py` (v2 trace): per 5 ms around each ng's release, the velum port, the oral tract's narrowest
open area and the pressure drop at it. Found: the velum's rise into a following obstruent used VP_TRANS = CV_TRANS (35
ms, a tongue time; "the velum's own time is not measured", R29b) even with SPEAKER_VPM (R35's measured speed applied only
to the vowel path). Fix: SPEAKER_VPT_OBS (new, s; unset = as before) = 0.139, the measured swing (MOCHA EMA, R35:
10-90 % in 70 ms).

**Tunnel check.** 1. Every nasal into an obstruent, both voices. 2. Velum speed, its centre, the margin, the learned
offsets, the tongue's release. 3. A velum at its own speed. 4. Every nasal + obstruent join. 5. "the same artifact after g".

**Evidence.** Her "song so" at the release (0 / +5 / +10 / +15 ms): port 1.12 / 0.41 / 0.41 / 0, oral gap 0 / 0.012 /
0.012 / 0.077 cm^2, pressure drop 0.14 / 0.14 / **3.33** / 1.72 cmH2O (the burst). The same before d97 (RNDLAR 0, d96's
vowels: 3.19) and in the man (3.57): older than d97 / d98. Not it: the learned offsets (VBADJ off: 3.33), the margin
(VPMARGIN 0: 0.31 but the port still 0.07 at 0.08 cm^2). VPT_OBS 0.139: port 0.67 / 0.46 / 0.46 / 0.25, pressure 0.26 /
0.22 / 0.19 / 0.19, the port shut at a 0.17 cm^2 gap (1.27, the s's own build-up); the man 0.03 at +10 ms. d98's fix was
a separate real fault (the length jump at "sing a").

**Reading.** The artifact is an inserted stop from a velum faster than a velum; the measured speed removes it.

**Heard.** User 2026-12-06 03:03: "ok, B is better now" -> body.json SPEAKER_VPT_OBS 0.139; render 2026-12-06b.

**Trace.** `d99_ng.py` (with the settings above); `d99_listen.py`.
