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
- Mean note-change shape (n 93): 10-90 % 45 ms, overshoot +22 % at +55 ms, preparation -9 %; up-steps scoop.
- Vowel change done at the consonant's release: singers 61-89 %; ours (renders of the men's phrases, token-matched) 62 %
  vs 71 % at stops, 41 % vs 67 % at nasals.
- Sung "word(s)" (GTSinger n 52): w 145 ms, -2.5 dB re vowel, pitch half-way at its middle; ours 128 ms, -8.7 dB, old pitch.
- Same-note sonorants dip in pitch (nasals -46 c, l -17 c); glides are mainly a source event (Hunt 2009).
- Onset clusters: the liquid after an obstruent shrinks (fl's l 78 vs 114 ms alone).
Proposal (awaiting the user's go): (1) pitch change on the syllable's first voiced consonant, fitted 2nd-order shape;
(2) the w opened / lengthened as sung; (3) note-length-dependent sonorant holds; (4) in-phase vowel movement through the
onset consonant; (5) liquid shortening in clusters. Each a switch, default off, judged by ear.

**After the research (user "go", 2026-11-23 01:28): steps 1-2 as switches, default off.**
- `SPEAKER_F0SHAPE=1` (score.note_f0; used by line_probe.render_ours and typed.py): each note change is centred 23 % into
  the new syllable's first voiced onset consonant (else 20 ms before the vowel inside a voiceless onset, else at the vowel),
  shaped as the library's mean change: down 2nd-order, 10-90 % 40 ms, 35 % overshoot; up 0.78 fast (2nd-order, damping
  0.7) + 0.22 slow (100 ms); preparation 6 % (down) / 20 % (up) 70 ms before the midpoint. Checked on "than words": the
  change's midpoint now 0.803 s inside the w (was a step at the vowel, 0.840).
- Found while calibrating the w: after a coda nasal the velum stayed fully open (1.09 cm^2) through the whole w and shut only
  at the vowel (VP_LEAD 40 ms + VP_TRANS): our "than words" w was a nasal w at the n's level. `SPEAKER_VPSON=1` centres the
  velum's raising on the onset of a glide / liquid that follows a nasal directly (the SEAL rule's obstruent case, no new
  number): w level re vowel -10.7 -> -6.4 dB (singers -2.5, IQR -7.0..+2.8).
- `SPEAKER_WHOLD=0.145` (sung w length, GTSinger "word(s)"). `SPEAKER_WOPEN` (lip opening scale) tried: x2 only -6.4 ->
  -5.3 dB, x3 -5.1; left at 1 (the lips are not the bottleneck).
- Listening: renders/listen_d38/{words,mary}_{men,soprano}_A_B_C.mp3 (A defaults, B + F0SHAPE, C + VPSON + WHOLD).
  Whisper (noise, not the judge): "words" heard as "we" in B and C for both voices (A: "Will" / "we").
