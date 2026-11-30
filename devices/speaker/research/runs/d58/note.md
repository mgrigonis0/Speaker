# d58 — Routine 2 on "tweet wine" and the harsh s (2026-11-30 19:00-, Opus 5.5)

**Evidence.** User 18:15: "In like 40 hours of run time its still tweet wine. The s's are way too sharp and hissy in high
end." Earlier: "its fleece - no change", "still tweet wine". Line sw = "sweet swans swim in sweet wine".

**Question.** Where in the body do "tweet" and the harsh s come from?

**Prediction.** Two candidates: the hiss source's top end (too flat) or the whole voice's high-frequency balance.

## 1. The s, ours (D57A, 22 lines, n 24) vs the sung men (GTSinger 730, NUS 179), `d58_sspec.py`
- **"in sweet" has no s.** That s sits 72 dB under its vowel in 4-8 kHz (singers ~ -19). The other s after n (n5) -37.
- The tract through "in sweet" (sw, 10 ms frames): the n's tongue contact stays shut (0.001-0.002 cm^2) for 60 of the s's
  85 ms, then opens at 2.60 s with a burst into ~20 ms of hiss: n, a t, w = "tweet". Same after the n of "swans"
  (n z s: shut 50 ms). After a t (sweet|swans) the s opens at once (the stop's release model opens it).
- Cause (score.py, KIN_MRI): a nasal's target lies beyond the wall (a virtual target) and its contact break is anchored
  at the label's end computed for the nasal alone. The next s, on the same tongue tip, is already pulling it toward a
  near-closed slit, so the blend stays past the wall long after the n's end. Stops are opened by the release model;
  nasals have no release, so nothing opens them. This hits every n / m -> fricative join, not only "sweet".
- **The harsh s (median spectra re its 4-8 kHz):** ours is louder at 2-5 kHz (+5..+9 dB re GTSinger), weaker at 8-10 kHz
  (-7 dB), and flat from 16 to 20 kHz where the singers fall 10-15 dB (+5..+7 dB at 18-20 kHz). Our vowels are 10-15 dB
  duller than the singers at 6-16 kHz. So our s has its body too low and an unfading top over a dull voice: a fizz on
  top, no 8-10 kHz "ss". A held s ("a sea") alone has the singers' top-end slope: the flat top comes from the s's in
  lines (coarticulated shapes), not from the hiss source. Which of these three the ear calls "sharp and hissy" is for
  the user.
- s onset (rise -20 -> -3 dB): ours 12-29 ms, singers 12-18 ms: not a burst, except where the closure is held (above).

**Mechanism.** (1) Missing: a nasal's release. The contact break of a closure followed by a gesture on the same organ
is computed without that gesture. (2) The s spectrum in context: the body of the hiss too low (a long front cavity or
lip rounding carried into the s) and the vowels' 6-16 kHz too dull.

**Tunnel check.**
1. The 40 hours searched settings of single parts (gesture timing, the burst). This step traced the named word through
   the whole chain (plan -> tract -> sound) and found a missing mechanism instead.
2. Places: the plan (closure timing: found), the hiss source (a held s is right: ruled out for the top end), the tract
   shape in context (the low body: not yet traced), the vowels' high end (measured dull, cause not traced), radiation
   (not looked at).
3. A complete version: every closure (stop or nasal) releases where the next gesture breaks the contact, computed on the
   real combined tongue path; the s's shape set by the s, with only the lip rounding a singer really carries over.
4. The nasal release affects every n / m before a fricative or a vowel on the same organ: the whole voice.
5. Two strikes passed on this complaint; this is the Routine 2 run.

**Reading.** Prediction wrong. "tweet" is not the hiss: in "in sweet" the s never sounds, because the n's closure is
held through it and then released like a t. The s's harshness is a balance problem in context (low body, unfading
top, dull vowels), not the hiss source.

**Heard.** Pending: nothing changed yet.
