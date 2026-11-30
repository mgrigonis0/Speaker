# d59 — a closure's release into a fricative on the same organ (2026-11-30 19:46-, Opus 5.5)

**Evidence.** User: "still tweet wine" (18:15), "g in range still almost unheard" (05:31). d58: in "in sweet" the n's
contact is held through 60 of the s's 85 ms, then bursts open (a t).

**Question.** Does handing a closure over to the fricative that follows on the same organ (task dynamics, as t -> s
already did) bring back the s of "in sweet" without new clicks?

**Prediction.** The s after n sounds (2-8 kHz near the first "sweet"), "tweet" goes; the j of "range" (d -> zh) and "on
the" (n -> dh) open too.

## Model
score.py SPEAKER_CLOSFRIC (off by default): every closure (stop or nasal) whose hold ends where a fricative on the same
organ starts hands over (the d43 hand-over: the closure's pull fades, the fricative's rises across the boundary).
Generalises HOMORG's d / t -> s / z (and d52's affricates). Closure -> closure stays excluded (d39's "antelope" click).

## Results (D59C vs D57A, the 22 suite lines; `d59_trace.py`, `d58_sspec.py`)
| join | shut frames before -> after | 2-8 kHz in the fricative |
|---|---|---|
| sw n>s "in sweet" | 6/9 -> 1/9 | 70.1 -> 81.8 dB (the first "sweet" 85.3) |
| sw n>z "swans swim" | 6/6 -> 0/6 | 63.4 -> 65.1 |
| m5 n>dh "on the" | 3/5 -> 0/5 | 62.4 -> 77.2 |
| m5 d>zh the j of "range" | 1/5 (wobbling) -> 1/5 | 66.3 -> 78.5 |
s re vowel (4-8 kHz) after n: sw -72 -> -26 dB, n5 -37 -> -16 (singers ~ -19).
Smooth clarity -2.580 -> -2.558 (m5 +0.32, row +0.20, sw +0.14; m6 -0.12, m4 -0.10). Whisper 0.668 -> 0.644 (volatile).
Clicks 5 -> 5: m6 gone, new m5 at 2.02 s = the j of "range" at its release (x6.0; an affricate's burst, or a click: for
the ear). Not checked yet: women.

**Mechanism.** A closure's contact break must come from the gestures actually acting on that organ. With the nasal's
virtual target (past the wall) and the fricative's near-closed slit blended, nothing opened a nasal; the hand-over
makes the fricative take the organ over from the closure, for nasals as for stops.

**Tunnel check.**
1. A missing mechanism added (a nasal has no release); one rule for all closures, not a fix for "sweet".
2. Places: plan (this), the release burst (the new m5 click: the d's release model into a narrow zh), the s's spectrum
   in lines (d58: body too low, top unfading, vowels dull), not yet touched.
3. Complete: every contact's making and breaking from the organ's combined gestures; the release's air (d57, k / p) too.
4. Every n / m / t / d / k / g -> fricative join on the same organ, every line; women not yet checked.
5. The user hears it now (whole lines, renders/listen_d57/*_men_A_C.mp3).

**Reading.** Prediction right on the plan: the s of "in sweet" sounds (-72 -> -26 dB re vowel), "on the" and the j of
"range" open. One new click at the j of "range". Default waits for the user.

**Heard.** User 20:05: "Sweet wine now s is heard. Good." Everything more or less intelligible except "home home on
the range" (not sure of the words). Whisper agrees: D57A "FOMO MUNGER INTRO THE BEAR ON THE ANTALOPEL", D59C "Fononongva
intweva birongva antelope" (home -> fo, on the range -> nongva).
