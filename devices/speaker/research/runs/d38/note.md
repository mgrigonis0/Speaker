# d38 — research: how the movement and timing between sung sounds is planned (2026-11-23 00:32-, Opus 5.5)

**Question.** The user: research long, not a few look-ups. What makes the planning layer (how one sound becomes the next,
and when) human in singing, and where does ours fall short? No engine change in this run.

**Prediction.** The weak part is the planning layer behind single sounds; the literature and our own singer library will
show specific, measurable timing / overlap differences that single-sound fixes could not reach.

**Reading.** Full write-up: `research.md` (findings 1-6, proposal 7, sources). Notes: `notes_sources.md`,
`notes_planner.md`. Measures on NUS-48E sung (`prototype/d38_cdur.py`, `d38_f0trans*.py`; outputs `cdur.txt`,
`f0trans*.txt`):
- Note changes across a sonorant consonant are half done 32 ms into it (23 %), complete by its middle; 10-90 % in 65 ms.
  Ours: a pitch step at the vowel onset, the onset consonant sung on the previous note (checked on "than words can").
- Sung sonorant consonants lengthen with the note (onset w 116 -> ~150 ms, coda l 116 -> 203 ms); ours: fixed holds.
- Overshoot ~35-45 c and preparation ~20 c around note changes (upper bounds, vibrato included); ours: none.
- Literature: vowel movement happens during the consonant (Lofqvist & Gracco 1999; TADA in-phase onsets); ours: 120 ms
  hand-over centred on the vowel onset (hand-picked, flagged).
Proposal (awaiting the user's go): (1) pitch change on the syllable's first voiced consonant with a fitted 2nd-order
transition; (2) in-phase vowel movement through the onset consonant; (3) note-length-dependent sonorant holds;
(4) C-centre cluster timing. Each a switch, default off, judged by ear.
