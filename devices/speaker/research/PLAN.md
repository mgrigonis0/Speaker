# Speaker — aim, method and stages (live)

Status: **method agreed by the user 2026-11-10 14:48** ("I agree" to the three decisions of
`notes/review-2026-11-10.md`). Replaces the iteration plan of 2026-11-05 and its two-bench rule
(`notes/plan-2026-11-05-iterations.md`, history). Render time: as long as needed. The device waits until the body sings
understandable lines; it then starts from a C++ port of the frozen `v2` kernel.

## 1. Aim (user, 2026-11-03 / 11-05)
Type lyrics, get a sung recording, from **one physical singing body**: clear words and a voice as close to real as can
be; later other sexes, ages, styles, then notes and rhythm. The plan is a means; the aim outranks it.

## 2. Ladder (judged in this order)
1. **The words are heard**: the user understands fresh lines; on the scoreboard our distance to a man approaches the
   distance between two men.
2. **Every sound sits in the men's range**, alone and in lines (the atlas).
3. The device: lyrics typed in Live → a rendered clip.
4. A woman's voice by anatomy alone; styles by technique; notes / rhythm.

## 3. Method
**Derive the body, fit the skill.**
- The body's structure and physical constants come from published physics and measurements on people (`v2.py`;
  number kinds a and c of CONVENTIONS). No random generators, no per-sound rules in the physics, no output filtering.
- The **skill** — each sound's target shape, the gesture times, how neighbours overlap — is control "measured from real
  singers" (kind b). It is **fitted to recordings by constrained search**: within anatomical bounds, on some men / songs,
  and judged on the others. A fitted value that ends at its bound is reported as a gap in the physics, not accepted.
- Every fitted or calibrated number is declared in `prototype/body.json` (value, kind, since, why, fitted on what).

**The scoreboard** (`prototype/bench.py`): v2 sings phrases real men sang, with their phones, times and pitch; per sound
the distance to the man beside the distance between two men, a recognizer of human speech, and every sound alone against
the six men's range. Songs 05 and 11 are for fitting, songs 15 and 20 only judge. Fast run (8 phrases, about 2 minutes)
while working; full run (64 phrases + atlas) to close a stage.
- The scoreboard is **checked against the ear** in a listening session (`research/listening/`). Rule set before
  listening: the distance may decide small changes on its own if its rank correlation with the user's closeness ratings
  is −0.6 or stronger on at least 12 phrases. Until then, and for anything large, the ear decides.

**One question per batch.** The unit of work is a question answered by a designed batch (a scan, an ablation grid, a
search) with **one prediction written first**. Its record is `research/runs/<tag>/`: `note.md` (question, prediction,
reading: three short parts, by hand) and `scoreboard.json` / `diff.txt` (by the tool, with the settings and commit).
Two batches on one question without a gain on the scoreboard or to the ear → stop, Routine 2.

**The ear per stage.** The user agrees a stage and its pass criteria once, listens on a page when it closes (blind
pairs, buttons, answers saved as data), and decides what is kept.

**The gate** (`prototype/gate.py`, under a minute) after every change to the body: known cases (uniform tube, losses,
vowel pitch), the plan and the sound unchanged unless meant, the records in step.

## 4. Stages
| Stage | Content | Passes when |
|---|---|---|
| **0 Foundation** | scoreboard, gate, listening page, live code apart from the archive, one settings file, setup in one command | restructured code reproduces the stored R41 / R43 numbers; gate green; listening session 1 answered |
| 1 Noise sources | joint calibration of the few source gains (teeth dipole, free jet, aspiration, burst) on sounds alone from three men | f th z sh hh s and t k inside the men's range alone; the other three men and the test songs improve; the ear |
| 2 Targets | the R42 shape search made general: every sound that fails alone, fitted within anatomical bounds | every sound passes alone; lines not worse |
| 3 Joins | one coupling design for neighbouring gestures (as in TADA) replacing the overlay rules; its few times fitted on the fit songs | the sounds that are right alone and wrong in lines pass in lines on the test songs; the ear on full lines |
| 4 Own timing | lines from typed text, no man's timing | the ear understands fresh lines |
| later | C++ port of the frozen kernel; a woman's body; notes / rhythm | |

## 5. Now
- **Stage 0** built 2026-11-10; listening session 1 read 16:14: the scoreboard's distance **does not follow the ear**
  (`runs/stage0/note.md`), so it decides nothing alone; R43 stays off. The ear names consonant events: hiss at closures,
  dead holds (cuts), weak releases (missing p / t), wrong notes. Measured on R43 (`prototype/stop_edges.py`): all three.
- **Stage 1** open (`runs/stage1/note.md`): two source faults fixed (default, not yet heard); gain fit not default.
  Proposed re-aim: the stop as one subsystem (quiet closing, a hold that is not dead, a release burst), judged by the
  edge measures against the men and by sound-level listening items; fricative shapes after.
- **Planning brief for the next steps:** `brief-2026-11-11.md` (user 11-11 00:33: gather, re-evaluate, plan with Fable 5.2).
- **The plan in force: `plan-2026-11-11.md`** (Fable 5.2, from the brief; 8 steps, stop points S1-S5 for Fable).
  Step 1 (yardsticks, no body change) started 2026-11-11: `runs/y1/note.md`; 1a missed its prediction → S2 → plan revision 1 (yardsticks as a gap table, validated by known damage).
  Steps 1-2 done 2026-11-11 04:20 (`runs/y1`, `w1`, `typed`, `p1`-`p3`): stop point S1, the fold decision (Fable).
- State: `../HANDOFF.md`. Body: `BODY-MAP.md`, `map/`. Data: `DATA.md`. Runs R1-R43: `RUNS.md` (history).
- **Fast mode (user, 2026-11-14; HANDOFF item 34)** replaced the stop points of `plan-2026-11-11.md`: one step at a
  time; the user's ear on a before / after decides; the bench only catches breakage.

### Revision 12 (2026-11-17, user "go"): clean engine first
**Why.**
- **CHIMERA beside v2 (`runs/cx1`):** our consonants are articulated better but come out dirty. We click at 3× the
  men's rate, mostly at vowel ends. Our fricative noise sits above 8 kHz. CHIMERA's are clean but too soft.
- **The user's ear:** "if we could get the same clarity as chimera, then I would like ours better".
- So the dirt is in the engine (the physics' cleanliness), not in the skill.
- The old order (nasals, then joins, then folds last) left the likely biggest source of dirt, the folds' cut at a
  vowel's end (c1), for last.
- Fable is no longer available: no outside review. So each step gets **one pass mark written before it is built**
  (the guard against duct tape), kept short.

**Order (replaces fast mode's 4-6):**

| step | what | pass mark (written first) |
|---|---|---|
| **C1. Causes of the clicks** | measurement only, no change to the body: every click of the fast bench assigned to its mechanism by switching candidates off and by the physics at the click (folds stopping, a closure or release, the noise switching, the velum, the flow solve) | ≥ 80 % of our clicks have a named cause; the count per cause decides C2's order |
| **C2. Fix the clicks at their causes** | **Done** (`runs/c2`, user's ear: the third option; `V2_GATE=1`, `V2_GATE_LO=0.15` in body.json): clicks 2.30 → 1.46 / s; the rest are pitch-pulsed jet noise in voiced closings → C3's source law / step 5. C1 (`runs/clk`): 79 of 81 clicks come from the noise sources (jet 60, aspiration 19), 49 while a stop closes / opens. So: the noise sources' gating (st3b part 4: taper below 0.15 cm², 3 ms rise limit, outgoing flow, smooth gates), aspiration included. The flow-solve methods and the folds are not implicated | clicks ≤ 1.0 / s on the bench (men 0.73, CHIMERA 0.88, ours 2.30); no stop, nasal or fricative more than 1 dB worse; the ear: cleaner, **not softer** |
| **C3. The fricative source** | `runs/st3b` as designed | st3b's own test table |
| **C4. Releases (the pops)** | all stops (user 2026-11-17: "b consonant too, g also? probably more"); `runs/pop`: p t k releases lack a low-band thump (CHIMERA's 8-20 dB stronger). Measure first: oral pressure in the closure, the opening's rate; a burst detector for the men that does not lean on labels | written at the step |
| 4. Nasals | CHIMERA's lead first (velum / nasal losses) | written at the step |
| 5. Joins | gesture dynamics; keep our articulation's sharpness | written at the step |
| 6. Folds (the rest) | whatever C2 did not need | written at the step |

**Kept:** derive the body, fit the skill. No output filtering. Every new number declared. Gate after every body change.

## 6. Which organ makes what
| Organ (map node) | Makes in the sound | Weight for words |
|---|---|---|
| Lungs (03) | loudness; the pressure behind every consonant | indirect |
| Vocal folds (04) | pitch, voice quality, voiced vs voiceless, breath noise after p t k | high |
| Larynx height / lower throat (05) | the singer's ring, vowel colour | low for words, high for realism |
| Tongue (08) | vowels (F1, F2); places of t d n s z sh l r k g | **highest** |
| Jaw (08) | carries tongue and lower lip; vowel openness | medium |
| Lips (08) | rounding; p b m f v w | medium-high |
| Teeth (08 / 11) | the obstacle that makes s and sh loud and sharp | high for s, sh |
| Velum and nose (10) | m n ng; keeps oral pressure for stops | medium |
| Walls (07) | voice during b d g closures; vowel damping | medium |
| Air jets (11) | all hiss: s f sh th h; noise after releases | **high** |
| Closures (09) | silence + pressure, then the release | medium |
| Tract acoustics (06) | resonances; everything above 5 kHz | high for vowels |

The state of each organ lives in `BODY-MAP.md` §2 and the node's "Our model".
