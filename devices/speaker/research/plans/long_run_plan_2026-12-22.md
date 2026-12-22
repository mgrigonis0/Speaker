# Long run plan (2026-12-22, ~24 h before the user's plan ends)

User 2026-12-22: "I need you to construct as long a run as possible with the aim to improve and improve, and keep
improving the device". Runs only after "go". All standing rules hold (`research/SESSION_2026-12-03_22.md`).

## The limit to plan around
Nothing becomes a default without the user's ear, so the run's pace is set by how often the user listens. The run
therefore works ahead: every item ends in a blind ladder (key in the repo), and while one ladder waits, the next item
is built on today's defaults. The user listens when they can (ideally every few hours), answers per ladder, and the
chosen steps are made default at the next check-in.

## Order
**A. Swap test (lr8, `swap_plan_2026-12-16.md`), first, ~2 h.** Which real layer moves ours toward human:
performance (pitch, loudness), timbre (envelope) or breath (aperiodicity). 6 blind files per voice (or the man alone).

**B. Prepare all three follow-ups in parallel while A waits** (cheap first steps, so the winner can move at once):
- B1 performance: measure the real singers' moment-to-moment pitch and loudness (note onsets, drift inside a held note,
  the pitch-loudness link, phrase-level loudness arcs; VocalSet Row + other VocalSet lines) against ours; build the
  biggest missing piece as a model rule in `score.py`; ladder.
- B2 timbre: the envelope gap per vowel and per sex, ours vs real (whole 0.3-4.5 kHz), traced to tract causes (as lr4
  did for the fossae); the largest one as a body change; ladder.
- B3 breath: aperiodicity by band and over a note (onsets, ends), ours vs real; the largest gap as a source change;
  ladder.
After A's verdict, the winning branch gets the rest of the run; the others stop after their first ladder.

**C. Measured gaps already known, in between (each one ladder):**
- the man's 0.5-1.6 kHz 2-5 dB too full (lr4);
- her "ly ... down" closure 110 ms vs the singers' 60 (lr6);
- the weak r after t in "stream" (lr6).

**D. If A says only the whole real voice sounds human:** stop single settings; write up what a different engine would
need (a separate decision for the user), and spend the remaining time on C.

## Rhythm
- A check-in every 2 hours (scheduled task in this session) continues from git log and the run notes.
- Every step: run note with the bold parts, gate passes, commit and push.
- Every ladder: random letters, key in the repo, files sent; nothing default until the user's words.
- At the end (or when the plan nears its end): a report in `research/plans/` and the project, with the waiting
  ladders listed, and `research/SESSION_*.md` + `HANDOFF.md` updated so any later chat can pick it up.
