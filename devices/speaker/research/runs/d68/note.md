# d68 — the coronals fitted to English (a) vs the hard base (b) (2026-12-01 08:08-, Opus 5.5)

**Evidence.** d67 (landmark-aligned): next to back / mid vowels the reals' F2 rises 160-250 Hz toward t d n s z, ours
hardly. User 08:08: "I wanna compare a and b so do both and let me hear".

**Question.** Which do the ears prefer: coronals fitted to real English, or the hard base with the same fit under it?

**Prediction.** (a) is closer to the reals by meter; the ear decides.

## Fit (`d68_cfit.py`; static: each coronal's target on each vowel, t d n just at the release)
Real dF2 targets (Hz; mean CV / VC, median of GT speech / sung, NUS): t -26 / +183 / +188 (front / back / mid), d -73 /
+232 / +177, n -51 / +248 / +158, s -114 / +216 / +164, z -217 / +207 / +110, dh -215 / +8 / +99.
Locus weight per group (SPEAKER_LOCUSW), tip on the ridge (ALVPLACE 1.4), CBODY 0: rms 187 -> 106 (stops, w 1.0),
192 -> 111 (n, 1.0), 234 -> 176 (s z, 1.25), 118 -> 69 (dh, 0.25). The dorsal guard caps the stops' / n's above
w 0.75; the mid vowel (ah) stays near 0 where the reals rise +160-190: the locus body itself (not only its weight) is
the next free part.
(a) = ALVPLACE 1.4 + LOCUSW fitted + CBODY 0; (b) = the same + CBODY -1. Audition renders/words/a_english, b_hard.

**Mechanism.** The coronals' own tongue body is pulled too little (and the hard body pulls it back further).

**Tunnel check.**
1. A fit of the existing locus model to real transitions, at the corrected place; its limit found (the body's position).
2. Places: the locus bodies, the dorsal guard, the nasal hum (next), l r y g b p (next).
3. Complete: every consonant's own body and lip pull fitted to the landmark transitions.
4. Every t d n s z dh.
5. The user compares (a) and (b).

**Reading.** The ear prefers the hard base over the English fit alone.

**Heard.** User 08:18 (stanza 1, default | a | b): "I like b, the hard fit".

**Trace.** Static targets for the fit. Stanza 1 clicks: (a) / (b) add 1.140 s (x5.5-6.9) and strengthen 1.515 s (x7.7-8.0;
default x4.5 at 1.521): both are t releases ("a time", "time to"). Per-sample trace (b vs default): after the release
the tip's opening jumps 0.15 -> 0.28 cm^2 in 2 ms (default: 0.14 -> 0.29 over 10 ms), and a second narrowing (0.25
cm^2, cell 29) appears behind it from the fronted body. V2_RELTAU 0.3 ms: no change; the stop weight 0.75: 1.140
weaker (x4.7), 1.515 stronger (x9.5). Open: the release's geometry at the ridge.
