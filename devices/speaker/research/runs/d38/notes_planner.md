# d38 working notes: how our planner works now (score.timeline + score.build)

- Timeline: syllables from the score. Each consonant gets a fixed HOLD (NUS-48E men medians; w 0.128 - 2x0.04, y, l 0.104, r 0).
  Onset consonants END at the note change (vowel onset on the beat). Coda + next onset squeezed to <= MAX_CONS (0.5) of the note.
- Vowels: targets in a 9-dim posture space (jaw/tongue/lips params), handed over by min-jerk with VV_TRANS; diphthongs glide.
- Consonants: an envelope per consonant = min(min-jerk rise over tin, fall over tout); tin/tout from EMA (MOCHA msak0) per
  articulator (lips 40/50 ms, tip 50/60, body 40/60 for 10-90 %, /0.507). Each chunk: x <- x + (target - x) * env, applied in a
  fixed order (closures last). Targets for most consonants computed from the current posture (GC.target(c, x)); r/j/w fixed
  postures (w with vowel-dependent tongue, WCOART 0.2).
- Same-articulator cluster rules (R21 HOLDWIN, R26 CLUSTER) exist but are OFF by default; on by default: d33 STOPSON (a stop
  keeps its hold before a sonorant), D26 R_AFTER_C 0.043, LIPAHEAD 2, WCOART 0.2, W_AREA 1; W_REL is 0 (the w releases at
  the EMA lip time).
- So: already an Ohman/overlay model with measured movement times. What it lacks (to check against literature):
  1. blending is in posture-parameter space, not in task space (constriction location/degree), except W_AREA (area interpolation).
  2. no per-gesture stiffness/dominance that differs by sound class (glides vs stops share EMA times per articulator).
  3. timing is fixed acoustic holds, not phasing between gestures (no coupling: onset C-V in-phase, coda anti-phase, C-center).
  4. no rate/note-length dependence of holds except the MAX_CONS squeeze; no stress/prosody effect on gesture size.
  5. targets reached fully (env 1) for every consonant; no undershoot model for short notes/fast rate.
