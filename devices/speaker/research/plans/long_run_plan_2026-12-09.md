# Long run plan: copy real singers, then learn the controls (2026-12-09)

User 10:31: "we've been having another dull run for a while without much Improvement. could you make a plan for a
long run?"

## Why the recent runs gave little

- We tune one number at a time against one measure. The ear rewarded few of them (vowel refit, breath, fold gap,
  consonant share); many measured gaps (the f's noise, word-final lengths, the d's burst) were not heard at all.
- We never found out **where the limit is**: in the physics (the tube and folds can't make a real voice) or in the
  controls (the hand-written rules move them wrongly). Every run guesses at one of the two.
- sp1 showed what moved the ear most in speech: the whole movement over time (pitch, timing, the spectrum never holding
  still), not single numbers.

## The idea

1. **Copy synthesis.** Take real sung phrases and find, frame by frame, the controls of our own model that reproduce
   them: tongue, jaw and lips (posture), pitch, fold closure, breath, loudness. Then render our engine with those
   controls and listen next to the original.
   - If it sounds real: the physics is good enough, and the fault is the rules. Go to step 2.
   - If not: the physics is the limit, and we know exactly which part (the comparison shows where it misses).
2. **Learn the controls.** Train a small network (as sp1) from lyrics and notes to those control tracks, on the copied
   phrases of many singers. The engine stays the physical model; only its steering is learned. That is the user's
   "employ this in our model through training".

## Added (user 11:57): "a deep research and methodical testing of humanising the voices"

**Research track (R), alongside B-C** (it needs little CPU):
- R1. A literature review of what makes synthetic singing (and speech) sound human, from perceptual studies, singing
  synthesis and voice science: pitch (vibrato's rate / depth irregularity, onset and offset of notes, preparation and
  overshoot, drift, micro-pitch), timing (consonant placement against the beat, note onsets), source (jitter,
  shimmer, breath, closure varying with loudness and pitch, onset types), spectrum over time (formant transitions,
  movement inside vowels, tilt with loudness), phrase level (loudness arcs, breaths between phrases, phrase-final
  decay). Each factor: what was shown, its size in real voices, and how strongly listeners react (papers read in full
  where the work hangs on them; citations checked).
- R2. Each factor measured on the real singers (VocalSet) and ours with the analysis we already have (sp1-sp4 tools),
  so we know which factors we lack and by how much.
- R3. A ranked list: factors we lack, ordered by (listeners' reaction in the literature) x (how far ours is from
  real).

**Methodical testing (T), after R3** (and on the learned controls of E):
- Each factor as a ladder (today, 1/3, 2/3, full, as the rulebook says), on one fixed test set: the same two phrases,
  man and woman, so results compare across factors.
- **Blind:** the files in each batch carry letters in a random order; the key is kept in the repo and shown after the
  user's verdict, so the ear judges sound, not labels.
- Batches of 3-4 factors, so each listening round is short. A fixed short score sheet (which is most human; any
  artefacts).
- Kept factors are then combined, and the combination is checked once more against the single best ones.

## Stages (about 12 h, plus R and T: about 18 h in all)

| Stage | What | Time |
|---|---|---|
| A | Data: VocalSet (CC BY 4.0, commercially safe) sung phrases with their d105 alignments; man / woman | 0.5 h |
| B | Inversion: the d114 fast model made time-varying; per 10 ms frame, fit posture to the real envelope (WORLD), with smoothness over time, the vowel prior and the aligned phone as anchors; pitch taken from the recording; breath and closure from aperiodicity and H1-H2 | 3 h |
| C | Copy synthesis: render 4-6 phrases per voice with the copied controls; measure against the originals (envelope over time, the sp1 / sp2 points); **listening files: original / copy / today's rules** | 2 h |
| D | (only if C is close) learn the controls from lyrics and notes: data from all copied phrases; same network type as sp1 | 4 h |
| E | Learned controls on the Row song, ladder: rules → 1/3 → 2/3 → learned; checks: gate, Row bench, clarity | 1.5 h |
| R | Research (R1-R3), alongside B-C | 4 h |
| T | Blind ladders of the top factors, in batches (rounds wait for the user's ear) | 3-4 h |
| F | Report (repo, project) and listening files | 0.5 h |

## Decision point

After C, the copy-synthesis files go to the user. If the copy is far from the original, D-E are replaced by tracing
the physics gap that C shows (stated then, with its own plan).

## Stop rules

- Nothing becomes a default without the user's ear; the learned controls arrive as a ladder.
- Commercially safe data only for anything trained (VocalSet; Ghosthack: analysis only).
- If the inversion cannot fit the real envelopes within the real singers' spread (stage B), stop and report: that is
  itself the answer to "physics or rules".
- Commit and push after every stage.
