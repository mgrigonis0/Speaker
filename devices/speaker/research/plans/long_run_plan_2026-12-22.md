# Long run plan (2026-12-22, revised the same day)

**Revised 2026-12-22 17:16, user: "yes, update, and since you can use multithreading, use it to you heart's content"**
(the answer to: update the plan to this aim and start the swap test, or keep the plan as written). This part is in
force; the first version is kept below as history. Standing rules unchanged (`research/SESSION_2026-12-03_22.md`).

## Aim
**Someone who has never heard the device understands a line we never tuned on, and believes a person sang it.**
Clear words first, then human feel.

## Why it changed
- The words are far from done: on Row (d108, 2026-12-07) Whisper got 1.00 of the words from the median real singer, 0.56
  from our man, 0.33 from our woman. Noisy, and not measured again after the stop fix (lr6). The first version had no
  step for words.
- Nearly every recent verdict was on one line. A gain there may not carry over.
- Most small steps toward the real singers were heard as "today".
- Correction to the old notes: lr1's "copy today" (liked) had only the singer's note pitches and timing under today's
  rules (`lr1/copy_synth.py`: `y_today = voice.sing(text, notes)`), not the singer's fine pitch or loudness. It is not evidence
  that those matter. Open; the swap test asks it.

## Order
**A. Swap test, the man first** (`swap_plan_2026-12-16.md`, run `lr8`). Two files added, because the timbre swap also
carries the singer's consonants: real envelope only in the held vowels; real envelope only in the consonants and joins.
8 files.

**B. Words, in parallel with A** (run `wd1`). Word clarity of today's defaults, man and woman, on Row and on a **fixed set of
new lines never tuned on**, each heard by the same recogniser. Then the misses grouped by sound and place, the largest
group traced to its cause in the body. The recogniser finds candidates; the ear decides.

**C. The branch the ear picks in A** gets the rest of the run. If only the all-real file sounds human: stop
single settings and write up what a different engine would need, for the user to decide.

## Status (2026-12-23)
- A: 8 files made (`lr8`), **waiting for the user's ranking**. C waits for it.
- B: done for the woman as far as single settings and posture searches go: 40 fresh lines -1.72 -> -0.58 log p / token (`runs/wd2/note.md`). Blind ladder posted, waiting.
- Next, in order: (1) the user's verdict on her ladder, then defaults; (2) the hum of m and n, 10-13 dB too full at 600-900 Hz in both voices, cause unknown; (3) m heard as n before open vowels (the move out of the lips);
  (4) the man's 3.4-4.2 kHz excess.

## Rules for this run
- A change goes to the ear only if it shows on the new lines too, not only on Row.
- Known small gaps (his 0.5-1.6 kHz, her "ly ... down", the r in "stream") are dropped unless A or B points at them.
- New lines are for judging only. A line used for tuning leaves the set.

---
# First version (history)

_Written about 24 h before the user's plan ends._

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
