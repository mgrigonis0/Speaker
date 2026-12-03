# d74: one jaw, with the tongue and lips compensating (training stage 1)

**Question.** The Jaw knob turns "party" into "par-teh" and "music" into "meaowsic" (d73), and high notes open "oo"
toward "ow" by themselves (the d34 note rule: F1 >= 1.35 x the note, the tongue riding down with the jaw). Do real men
keep their close vowels while the jaw opens and the pitch rises, and by how much does the tongue make up for the jaw?

**Data.** VocalSet (Wilkins, Seetharaman, Wahl & Pardo 2018; CC BY 4.0, Zenodo 1442513): 11 men, five vowels (a e i
o u) in scales, arpeggios and long tones, straight / vibrato / slow forte / slow piano. Commercially safe (RULEBOOK).
Fit on men 1-8; men 10-11 held out; man 9 (a countertenor: falsetto) left out.

**Prediction.** Men's i and u keep F2 (front stays front, back stays back) as the pitch rises, and F1 rises less than
our d34 rule lifts it; the fit lands on a tongue compensation well above 0 (the d61 / d34 rules are 0), so the Jaw
knob at 1 cm keeps "ee" and "oo".

**Mechanism under test** (`score.jaw_posture`, SPEAKER_JAWC_T >= 0 turns it on; off = today's sound, checked
identical): one jaw, the larger of the Jaw knob and what the note needs; the tongue rises inside it by JAWC_T x the
jaw's drop and the lips close back by JAWC_L x their part (task dynamics, Saltzman & Munhall 1989; bite-block vowels,
Lindblom, Lubker & Gay 1979). Searched with it: OPEN_K, OPEN_JAW_MAX, OPEN_ABOVE (the note rule's three numbers).

**Measurement** (`d74_measure.py`, the same for VocalSet and our renders): Praat AC pitch, Burg formants (5 below
5 kHz), held semitones only, >= 40 ms of steady frames. Compared as each singer's (and our) change from his own lowest
notes, so body size and the method's bias cancel; pitch in absolute semitones.

**Search** (`d74_search.py`): random restarts, random jumps of several numbers at once, a worse step sometimes kept
early (annealing); the randomness only in the search. Every winner re-checked: rendered again, the held-out men, the
22-line Whisper suite, and the user's ear.

**Tunnel check** (RULEBOOK tunnel-vision check, before a run over an hour):
1. Not one part's settings: the question is how the brain splits a jaw opening between jaw, tongue and lips, the
   mechanism d73 found missing, and it changes every vowel on every note, knob or no knob.
2. Ruled out by d73: the body's physics (target, command and sound agree at Jaw 0). Not looked at here: the vowels'
   own targets at low pitch (fitted in d40 / d27), lip rounding beyond the opening, the larynx rising with pitch.
3. A quality version keeps vowel identity across the range the way trained singers do, opening only where the note
   needs it (Sundberg; Joliveau, Smith & Wolfe 2004). This step moves there.
4. The whole device: every vowel on every note, and the Jaw knob.
5. The user heard d73's Jaw pair (it reproduced his "teh"); this is the first fix on the problem.

**Evidence.**
- The men (`d74_vocalset.json`, change from their notes on MIDI 46-51): i keeps F2 to MIDI 62 (-0.01) and drops a
  little at the top (-0.07 at 66), its F1 rises +0.16..+0.31 (log); u F1 +0.11..+0.26, F2 +0.05..+0.18; e F1 up, F2
  flat. Their base vowels: a 663 / 1054, e 499 / 1608, i 312 / 1862, o 528 / 808, u 432 / 906 Hz.
- Our nearest targets by the same measurement (`d74_vmap_detail.json`): a = aa, e = eh, i = ii, o = oo; u measured
  nearest ow1 / uh (VocalSet's sung Italian u is open, F1 432), compared on our uu (the user's "oo"): the change from the
  base is compared, not the base.
- The search (`d74_search.json`, 56 renders x 32 notes): chain 0 started at today's rule and never left it (loss
  24.8-25.7, tongue compensation stuck at 0); the random restarts found the valley: chain 1 0.833, chain 2 0.922,
  chain 3 10.0. Loss against tongue compensation: 0 -> 25, 0.3 -> 14, 0.4 -> 10, 0.53 -> 5.9, 0.74-1.0 -> 0.8-1.0.
- Almost all of today's loss is the Jaw check (ee / oo at Jaw 1 cm move 0.43 / 0.40 in log F1); the note rule alone
  fits about as well as today (0.77 vs 0.72): i at MIDI 66 F1 +0.58 today vs the men's +0.31, the winner +0.21, but
  the winner over-opens i at MIDI 60 (+0.34 vs +0.16).
- Winner A: JAWC_T 0.79, JAWC_L 0.55, OPEN_K 1.43, OPEN_JAW_MAX 1.73 cm, OPEN_ABOVE 1.75. Winner B: 0.97 / 1.0 /
  1.0 / 1.25 / 1.34 (the Jaw knob then does almost nothing to ee / oo).
- Re-checks (`d74_check.json`; loss, lower is better): held-out men today 27.0, A 2.55, B 2.88; notes one semitone
  lower / higher than the fit's: A 0.74 / 1.22 (today 25.1 / 25.3); 1.6 s notes A 0.83 (today 24.9).
- The user's words at Jaw 1 cm (`d74_words.json`, Burg on the vowel's middle): party's ee today 564 / 1543, A 403 /
  1739 (Jaw 0: 372 / 1849); music's oo today 542 / 1157, A 401 / 1233 (Jaw 0: 337 / 1051).
- Whisper, 22 lines, word accuracy (each line clipped at 0: two of today's lines loop "run run run..."): Jaw 0 today
  0.526 = A 0.526 (the suite sits on MIDI 45-55: the same files); Jaw 1 cm today 0.334, A 0.575; the suite 10
  semitones up today 0.514, A 0.505 (the same within a word or two).

**Reading.** Brain, as d73 said. With the tongue rising inside the jaw by about four fifths of the jaw's drop and the
lips closing back by about half, "ee" and "oo" stay themselves at Jaw 1 cm, the speech recogniser reads Jaw-1 lines as
well as Jaw-0 lines (0.33 -> 0.58), and the held-out men agree. The note rule's own numbers move little and fit the men
about as well as today: the high-note gain is in ee on the top notes only. Not touched by this rule and left over: e
and o open more in the men than in ours on high notes (o's F2 +0.13..+0.35 there, ours less); a mechanism beyond the
jaw (the larynx, the lips' rounding), not looked at here.

The randomness method worked here: the chain from today's setting stayed in today's valley for all 13 steps; two of
three random restarts found the much better one, and the winners held on men, notes and lines the search never saw.

**Pass criteria** (agreed 2026-12-03): 1 ee / oo recognisable at Jaw up to 1 cm: yes (formants, Whisper 0.58).
2 open toward the men on high notes: about as close as today overall, ee on the top notes closer, ee at C4 over-opens.
3 no drop in the Whisper suite: none (low suite identical, high 0.514 / 0.505). 4 the user's ear: pending.

**Correction (found when saving the default).** The scripts' "today" had OPEN_JAW_MAX 1.2 cm; the body's default was
2.0 (body.json, d34). It only matters where the note needs more than 1.2 cm of jaw (ee near the top notes): chain 0's
start, `d74_check.json`'s "today" row and the listening pairs' first halves at G4 are a capped today. The Jaw-knob
results (MIDI 48), `d74_words.json` and every Whisper suite (run with the body's real defaults) are unaffected.

**Heard.** User 2026-12-03 08:51: "yeah, B versions sound better" (the second halves = winner A); 08:52 "yes, save.
go": winner A is the default (body.json SPEAKER_JAWC_T 0.792, JAWC_L 0.553, OPEN_K 1.426, OPEN_JAW_MAX 1.735,
OPEN_ABOVE 1.753; render 2026-12-03a, preview tables regenerated, core 2026-12-03c). Files: `listen/party_jaw1_A.wav` (the user's line at Jaw 1 cm, today | A) and `listen/high_moon_A.wav`
(a line climbing to G4 at Jaw 0, today | A). Not in git (wav).

**Trace.** VocalSet takes -> `d74_vocalset.py` (`d74_measure.py`) -> `d74_vmap.py` -> `d74_search.py fit` ->
`d74_search.py check 2` -> `d74_words.py`, `d74_listen.py`; Whisper via `prototype/asr_suite.py` tags d74_today,
d74_A, d74_today_j1, d74_A_j1 (d46_rend), d74_today_hi, d74_A_hi (SUITE_SHIFT=10). Off by default: SPEAKER_JAWC_T=-1.
