# Speaker — Handoff

_Last updated: 2026-12-23. **Start with `research/SESSION_2026-12-22_23.md`** (aim, rules, where her voice stands, what waits for the ear, tools, lessons), then `CONVENTIONS.md`, then `research/runs/wd2/note.md`. Plan: `research/plans/long_run_plan_2026-12-22.md`. No default changed in that session: the gains wait for the user's ear. The older sections below and the earlier SESSION files are history._

## What it does
A Max for Live device that **generates a sung recording from typed lyrics**, offline (a generator, not a live singer).
The voice is **one physical singing body** (lungs, folds, larynx, tract, tongue, lips, velum, nose) whose parts
interact; nothing sampled or neural. Notes / rhythm later. Today it is an offline Python / numba prototype
(`prototype/`); the C++ engine and the device wait until the body sings understandable lines.

## Start of a new chat
1. `git fetch --depth=1 origin stage-b && git checkout -b stage-b FETCH_HEAD`.
2. Read `research/SESSION_2026-12-22_23.md` first, then `CONVENTIONS.md`, this file, `research/PLAN.md` (one page: aim, method, stages), `prototype/README.md`, the note
   of the stage in hand (`research/runs/<tag>/note.md`) and the map node of the part in hand (`research/map/`).
   `research/RUNS.md` (R1-R43) and `research/notes/` are history: read an entry only when something points to it.
3. For the current work: `sh tools/setup_cloud.sh` (models, VocalSet, fast core; about 15 minutes). For the older benches: the container is wiped between chats: `tools/setup.sh` in the tool's background mode (about 10 minutes for everything;
   the bench's eight sung files come first, so a fast bench works after ~2 minutes; `tools/setup.sh quick` stops there).
4. `cd prototype && python3 gate.py` (all pass expected, ~25 s).
5. Long jobs: the tool's background mode (not `&`, which dies). Never `pkill -f` a pattern that matches its own command.

## Current state
- **Method (user, 2026-11-10): derive the body, fit the skill; one question per batch; the ear per stage** (`PLAN.md` §3).
- **Step 4 closed 2026-11-14 (item 33): baseline `s4c_m`** (men 10.33 dB, gap +2.30, failing 2.2 %; women `s4c_w` +1.33, 7.1 %).
- **Live path:** `lyrics → score (plan) → g_* (geometry) → v2 (physics)`; everything else is in `prototype/archive/`.
  Settings that differ from code defaults: `prototype/body.json` (now `V2_DISP=0`, `V2_F0Q1=173`, `V2_ASP=9`, and since 3b
  closed `SPEAKER_PITCHMAP=1`, `SPEAKER_BREATH_P=5.7`, `SPEAKER_EAR_N=2`, `SPEAKER_OPEN_K=1.15`).
- **Scoreboard:** `python3 bench.py run <tag> --fast [--set NAME=VALUE]` (8 phrases, ~2 min) or without `--fast`
  (64 phrases + atlas; `--no-atlas`); `bench.py diff A B`; results in `research/runs/<tag>/`. **Baseline: `s9_base`**
  (since 2026-11-13, the clock fixed: 10.36 dB from the man; failing vowels 1.9 %; stop edges, test songs, 29.2; before it `b3c_m`). Songs 05 / 11 are for fitting, 15 / 20 only judge.
  `r43` (w / velar shapes) got no ear preference: off.
- **Gate:** `python3 gate.py` after every change to the body; `gate.py record` only when the plan or sound is meant to change.
- **Stage 1 stops (2026-11-10 evening):** the bench released every stop at the end of the man's label, but the men's labels
  hold closure + release; measured release points (b .85 d .77 g .68 p .78 t .54 k .60 of the label, `human_bench.REL_FRAC`,
  default) cut the stop-edge error on the test songs 80 → 34 dB and stops' distance 14.2 → 12.5 dB. Aspiration 9×
  → 28.8; session 2 preferred it 5-0 (default, a calibration with an open question); timing + source fixes 2-3 (kept).
- **Listening session 1 answered (16:14), read:** the bench distance does not rank phrases like the ear (rho +0.20, rule
  −0.6), nor the recognizer; R43 got no preference (stays off). The ear names consonant events — hiss at closures, cuts,
  missing p / t, wrong notes, muffled — and `prototype/stop_edges.py` measures all three stop faults on R43 against the men.
  Results: `research/listening/calib1.result.json`, `map/13-listening.md`.
- **What fails, by the atlas (R42) and stage 1:** fricatives' shapes and levels (s at the teeth edge, sh without a front
  cavity, f a long lip tube, z without flow), t k (no noise inside the labelled stop); vowels and d g l right alone but wrong in lines (the joins); w still heard as "m".

## Decisions (and why)
- Skill fitted to singers by constrained search, physics derived: the hand-written plan held most of the word gap, and
  the one automatic search so far (R42) was the most productive run in the log.
- Batches with one prediction, records written by the tool: per-run records cost more than the runs and still drifted.
- A gate with loud failures: `v2.py tube` / `bw` had printed nothing since R40 and nobody saw it.
- Environment switches stay as the override mechanism (`--set`), but the values in force live in `body.json` and are
  written into every scoreboard.
- Licences: NUS audio only on the private listening page, never in git; VTL (GPL), TADA and MOCHA reference only.

## Rejected approaches (do not re-propose)
- Neural / sampled singing; output EQ or filtering to hide artefacts; random-noise frication rules.
- Patching closures or the velum on full lines one switch at a time (R6-R17, R29-R35b).
- Overlay rules for clusters (R21, R26): the joins wait for one coupling design (stage 3).
- Whisper as the word judge; the recognizer alone as a line ranker; pressure ratios for velum venting.

## Known issues
- The bench's per-phone distance does not follow the ear at phrase level (session 1); use it for gross checks only.
- `map/open-items.md` is re-read only for rows touched by R36-R43; the rest is as of R30.
- `map/parameters.md` and `code-literals.md` describe the old engine's numbers; v2's constants are in `v2.py` and
  `body.json` (to be generated into the register when stage 1 declares its calibrated gains).
- The fast set is harder than the full set (11.8 vs 11.0 dB): compare fast with fast.
- `v2.synth` gives voiced stops their pharynx expansion only when the lung pressure is >= 0.9 x the phrase's highest: with
  a breath that follows the notes their holds go dead (S2 probe, 2026-11-11). Fixed 2026-11-11 (item 14): the guard reads the breath's envelope.
- Two of the nine ng tokens of the bench are silent at any lung pressure (JLEE 05 p04, VKOW 05 p03); our ng is 4-19 dB
  louder re its vowels than the men's (`runs/s6`). Step 5.
- The scoreboard's per-sound number is a median: with fewer than ~15 tokens read the tokens (`table.json`), not the number.
- **The woman's renders diverged** (`runs/b3`, cause in `runs/s7`); **repaired 2026-11-12 (revision 7 row 1, `runs/r7`):
  0 non-finite in 448 women's renders. A non-finite render now raises (`v2.NonFinite`); the bench writes it as silence,
  prints it and lists it in the scoreboard (`nonfinite`); the gate checks her held aa + h at 12.5 cmH2O.** `w1` / `p3` /
  `b3`'s women's numbers still hold such renders as "silent".
- **The woman's folds have the man's pitch and threshold** (`runs/s7` § 3): step 1b's scaling. Her breath's reference
  is therefore read from her own folds (203 Hz, revision 7); the fold question (step 8) owns the scaling.
- With `V2_ASP` 9 her h is about 7 dB over the man's at the same pressure (`runs/s7/held.txt`); her loudest renders are
  phrase-initial h's (crest up to 19.6, `runs/r7`). Step 4.
- The smoothed breath-noise source (revision 7) takes the voiced breath noise above 8 kHz down ~2 dB (gate re-recorded).
- The pitch map is per body: `renders/pitch_map_<body>.json` (female built 2026-11-12, `V2_BODY=female pitch_map2.py build`).
- **k (the vowel opening) is held at 1.15, not fitted** (`runs/s8`, revision 8): the objective falls to its bound and
  past it. In lines the F0-F1 lock sits near 0.77-0.80 × F1 at her top notes (held vowels: 0.88-0.90; people about
  0.9-1.0): close vowels at 400-450 Hz stay locked (13 of 17 at k 1.15; 5 at 1.30). Step 8.
- **The walls' test** (`s10_probe.py closed`, revision 10): sealed at the lips and the glottis the tract rings at
  174-190 Hz, 76-78 Hz wide, and its walls give 6.6-7.9e-4 cm⁵/dyn (people: 150-200, 75-100, 5.3-6.8e-4). A wall change
  that leaves these is not a candidate; the walls batch's values did (239-263 Hz, 139-148, 1.4-1.7e-3).
- **Voicing dies in the middle of our b d g holds** (0.1-1 kHz, middle third: −48.7 dB re the vowels, the men −18.3;
  voiced share 0.29 against 0.67; `s10_probe.py voiced`), and the expansion switches on as a step (a click: dh +26 dB).
  Both are in the body until the ear closes them (session 5; `V2_EXPSEAL=2 V2_EXP=12` gives −19.2 and 0.55, with
  `SPEAKER_VTGT=1` −18.1 and 0.64; `runs/st4d`).
- The burst of b d g is 5-10 dB under the singers' in both bodies, with or without st4-d (`s10_probe.py voiced`).
- **The stop-edge sum rewards any sound in a voiced stop's first 15 ms** (the step's ringing): for b d g read
  `s10_probe.py voiced` (share and level by thirds), not the sum.
- b's holds are dead after ng and between uw and iy at any expansion (`runs/s10` § 3); our walls have no cheeks.
- **Every bench phrase starts ~100 ms early** (the breath is up before the first label; `runs/a1` § 1, § 4): in the body.
  Batch a2 (the ear places the rise) missed 2 of 7 parts (`runs/a2`): with Fable. It is on both sides of every listening pair so far.
- Release-anchored measures (`asp_bynote.py`, P1's table) place their window on the singer's release: read p t k with
  `a1_probe.py align` (each voice on its own release) until `HB_RELTOK` is default.
- A difference of two class medians on the scoreboard can move 0.1 dB with no token moving (`runs/s8` § 2): read
  "unchanged" on paired tokens (`s8_probe.py paired A B`).

> **Reviewed by Fable, 2026-11-13 (item 26, plan revision 10, `runs/s10`):** the clock fix and revision 9 stand; items
> 23-24's reading of the voiced hold ("the dead voice bar is what leaves the body", "a laryngeal path is missing") and
> item 25's walls are corrected there.

## Next step

- **Current (2026-12-22):** `research/plans/long_run_plan_2026-12-22.md`; the items below are history.

- **Pending (user 2026-12-07 06:00):** "the whole pronunciation could be more human-like overall" — a later step after the d105 points are in (not now unless judged due).
1. **The plan (Fable 5.2, saved 2026-11-11 00:43): `research/plan-2026-11-11.md`.** Opus runs steps 1, 2, 3b, 4, 5, 6;
   at its stop points S1-S5 the running model writes the run note, updates this file and tells the user
   "Stop point N reached — switch to Fable for this decision". No body changes until step 4.
2. **S2 decided (Fable, 2026-11-11 01:15): plan revision 1.** Step 1a's two criteria were ill-posed and are withdrawn;
   the yardsticks are a gap table (ours − man per class and feature), validated by known damage on the men's files
   (≥ 80 % of touched tokens, ≤ 30 % of untouched). The ear decides what is kept. Background: `research/runs/y1/note.md`.
3. **Step 1 done (Opus, 2026-11-11 03:00).** (a) yardsticks: `prototype/yardsticks.py run <tag> [fast|full]` gives the
   gap table (ours − man per class / feature / phone), 19 of 21 known-damage checks pass (`runs/y1/note.md` § y1b);
   baseline table `runs/s1_c2_asp9/yard.json`; pairs log `listening/agreement.json` (nothing decides alone yet).
   (b) a woman's body: `V2_BODY=female`, `bench.py run <tag> --women` — the standing held-out test; `runs/w1`: gap +3.0
   vs the men's +2.6; **her pitch is flat, 83 % of vowels > 50 cents, p90 209** (evidence for step 3). (c) typed text:
   `prototype/typed.py`, `runs/typed`: glides / liquids get a third of the men's time.
4. **Step 2 done (Opus, 2026-11-11 04:20) → STOP POINT S1 reached: Fable decides step 3** (the fold decision; where the
   "muffled" fix goes). The three probes, each with a named cause:
   - **P1 aspiration** (`runs/p1/note.md`): not the band-pass skirt — at 1× the breath after p t k is ~21 dB short in
     both bands; v2 carries LeTalker's source exactly (pyLeTalker read). One constant serves h (11 dB short at 1×, 8 dB
     too loud at 9×) and the stops (21 short at 1×, 15 at 9×); our post-release noise is too bright. `V2_ASP` stays debt.
   - **P2 muffled** (`runs/p2/note.md`): **lung pressure** — 5.7 → 10 cmH2O moves 3-5 kHz +8 dB (past the men; ~7-8 would
     match), vowels' gap +2.2 → +0.8, nasals worse +2.2 → +4.6. The 0.5-1 kHz excess (+3.3) is a second, unmoved cause.
     The singer's larynx posture off brings vowels closer (+2.2 → +1.2).
   - **P3 pitch** (`runs/p3/note.md`): the Q map is strongly sublinear and vowel-dependent; three correction passes
     converge on the men (5 % failing) but **the woman's folds fall silent on her notes above ~330 Hz** (22 % failing;
     26 % at 10 cmH2O). Plan step 3's test "female-scaled folds hold the women's notes, p90 < 50" fails once the silent
     notes are counted (p90 34 on the notes that voice).
   New switches (defaults unchanged, gate green): `HB_P0`, `HB_PITCHFIX_N`, `V2_SING`, `V2_BODY`.
5. Setup note: `tools/setup.sh` now also fetches the Ruthven MRI masks (the gate failed without them in a fresh container).
   torch / transformers (the recognizer) were not installed this session; nothing in steps 1-2 needs them.
6. **S1 decided (Fable, 2026-11-11 02:40): plan revision 2** (`research/plan-2026-11-11.md`; run note `runs/s1/note.md`). **IF72 + Q stays through steps 4-6.** A probe on held vowels showed the
   woman's folds reach 525 Hz at 8 cmH2O and 646 at 12 on open vowels; her silent notes are close vowels sung above their
   F1 — F0 locks just under F1 (top note / F1 = 0.87-0.98) and opening the vowel lifts the ceiling one for one. Debt
   declared: the fold-tract coupling is stronger than in people (forbidden band 371 → 660 Hz).
   Probe `prototype/f1_lock.py`. **Next (Opus): step 3b** before step 4: 3b-1 lung pressure per note in
   `score` (the "muffled" fix), 3b-2 the pitch command through the body's own map, 3b-3 vowel opening with pitch;
   then a short listening page. Stop point S3 if a fitted number ends at its bound or the women still fail > 10 %.
7. **Step 3b-1 (Opus, 2026-11-11 03:05-03:45) → STOP POINT S2: prediction missed** (`runs/b1/note.md`). On the 32
   fit-song phrases the vowels' 2-8 kHz band is already +1.4 dB past the men at 5.7 cmH2O; every added cmH2O moves it
   further (6.5: +3.3, 8.5: +5.9 at 3-5 kHz); P2's −3.5 was the 8-phrase fast set. The two reference men differ by
   8-9 dB in that band (JLEE −3 / −5, VKOW +6 / +2). The steady excess is **0.5-2 kHz, +3.5 to +7.8 dB**, unmoved by
   pressure. 5 of the ear's 11 "muffled" notes name consonants. **Fable decides:** where "muffled" goes now (the
   0.5-2 kHz excess? consonants?), whether 3b-1 is dropped or the breath becomes a per-singer effort, and whether 3b-2 /
   3b-3 go ahead unchanged (likely: they do not depend on 3b-1; `pitch_map2.py` written, not run).
   Code kept, default off, gate green: `score.breath` (`SPEAKER_BREATH_P`), `b1_fit.py`.
8. **S2 decided (Fable, 2026-11-11): plan revision 3** (project doc `claude/speaker-plan-2026-11-11.md`; **first action
   (Opus): copy it over `research/plan-2026-11-11.md` and this item into the repo's HANDOFF**). 3b-1 as a brightness fit
   is dropped: 5.7 cmH2O stays, no per-singer effort. Re-read of `b1/grid.json`: the 0.5-2 kHz offset is on 31 of 32
   phrases with both men, and re that band the upper spectrum is short (2-3 kHz −4.6, 3-5 −5.3, 8-12 −8.4 dB): the
   reference band, not the pressure, was the problem. 3b-3 does depend on the breath (k would end at its bound at a
   constant 5.7), so the breath keeps its rise with pitch (s = 1.0 published, cap 15, nothing fitted) inside 3b-3.
   **Next (Opus): batch `m1`** (measuring only: is the offset the pulse, the resonances' loss while voicing, or the
   recordings' low end; prediction: the resonances) → **stop point S3 if a cause is named** → 3b-2 → 3b-3 → listening
   page → step 4. At most one body batch on "muffled" after `m1`; then step 4 regardless.
9. **Batch `m1` (Opus, 2026-11-11 03:25-03:45) → STOP POINT S3: a cause named, in the body** (`runs/m1/note.md`,
   `prototype/m1.py`; nothing in the body changed, gate green, baseline re-rendered as `runs/m1_base` = `s1_c2_asp9`).
   Two causes, C (room / recording) is out:
   - **The resonances are too sharp (B):** while voicing B1 50-80 / B2 60-80 Hz, at the floor of Hanna 2016's men
     *without* phonation (50-90); closed glottis B1 30-51, B2 37-49. On 380 vowels 0.5-1 / 1-2 kHz stand +4.1 / +3.0 dB
     over the men; H1−A1 −3.8 (open −5.1, close −1.4); H1−H2 right (−0.6).
   - **The pulse is too steep above 1 kHz:** the flow falls −16 to −17 dB/oct (Fant's modal −12); MFDR ×1.9 the one human
     reference, no leak. 2-5 kHz sits 5-6.5 dB short against the vowel's body (A1−A3 +4.6): "muffled" proper.
   **Fable decides:** which loss (and which source fault) is missing in the physics, whether the one allowed body batch
   takes B, the slope, or both, and how calibrations made on the narrow tract (ASP ×9, jet gains) are handled. Couplings:
   wider B1 should loosen S1's F0-F1 lock (good). Per-token balance flags cannot see a 5 dB offset (known damage); the
   medians can.
10. **S3 decided (Fable, 2026-11-11 14:50): plan revision 4** (project doc `claude/speaker-plan-2026-11-11.md`; **first
    action (Opus): copy it over `research/plan-2026-11-11.md` and this item into the repo's HANDOFF; save its appendix
    as `prototype/s3_probe.py` and its table as `runs/s3/note.md`**). A probe on held vowels (nothing in the repo
    changed) showed: the missing loss is the visco-thermal loss at the walls, ×2 (`V2_BL` 2.5 gives closed B1 / B2
    49 / 63 on aa and B1 77 on ii: Hanna's and Fujimura & Lindqvist's values; Hanna re-read: lips sealed, no
    radiation in their widths — with ours made lossless 2.5 gives 47 / 52, B3 36 short of 65 ± 20), but it moves 0.5-1 kHz only ~−1 dB and
    1-2 kHz ~−2; the slope above 1 kHz is the adduction (rest gap 0.05 → 0.015 cm²: −16 → −12 dB/oct, 2-5 kHz +4 to
    +8 dB); `m1` counted the +4 offset twice (re 100-500 Hz the men's 2-5 kHz gap is −0.9 / −2.6); wider resonances do
    **not** loosen the F0-F1 lock (woman's ii 0.82 → 0.78). **Next (Opus): batch `m2`**, the one body batch:
    (a) `V2_BL` calibrated on Hanna's closed-glottis table (expected 2.5), (b) `A_ADD` fitted to the men's 2-5 kHz
    (expected 0.028-0.035), judged on songs 15 / 20 and the women; prediction, pass and keep rules in revision 4.
    **Declared debt:** ~+3 dB at 0.5-1 kHz stays (the pulse closes ×1.9 fast for its size: the fold question, step 8);
    5-12 kHz will fall 5-8 dB (breath noise: `V2_ASP`, P1's debt). No gain is refitted in `m2`; steps 4 and 6 fit on
    the new tract. Then 3b-2 → 3b-3 → listening page (two extra pair sets: old vs a, old vs a + b) → step 4.
11. **Batch `m2` (Opus, 2026-11-11 14:45-16:10): missed; no default changed** (`runs/m2/note.md`, `prototype/m2_fit.py`;
    S3 probe saved as `prototype/s3_probe.py`, `runs/s3/note.md`; gate green, nothing recorded). (a) `V2_BL` 2.25 (not
    2.5) matches Hanna's neutral-vowel table with the lips sealed (46 / 58 / 72 Hz; B3 short at every value) and the
    phonating widths; on the bench it is not better: test songs +0.06, vowels +0.17, stop edges 28.8 → 32.9, women
    +0.16; 0.5-2 kHz ~1 dB toward the men, 2-12 kHz 2-4 dB away. (b) `V2_AADD` is not identified by the men: on the fit
    songs the baseline already sits on them at 2-5 kHz (−0.4 / −0.6), on the test songs 3-5 kHz is −4.1; tightening
    lifts 1-2 kHz with 2-5; best ~0.04 gains nothing → stays 0.05. **Not default: `V2_BL` 2.25 goes on the 3b
    listening page as one pair set (old vs new); the ear decides.** The cap holds: "muffled" waits for step 8 with the
    fold question. New switches (defaults unchanged): `V2_AADD`, `v2.impulse(rad=False)`. **Next (Opus): 3b-2** (the
    pitch map on the default tract), 3b-3, listening page, step 4.
12. **Step 3b-2 (Opus, 2026-11-11 15:45-17:10) → STOP POINT S2: prediction missed** (`runs/b2/note.md`). The body's
    pitch map (held vowels, 4.5-15 cmH2O, `pitch_map2.py`, `renders/pitch_map_male.json`) inverted per frame in
    `score.pitch_command` (`SPEAKER_PITCHMAP`, default 0). Men, 64 phrases, vowels failing (> 50 cents or silent):
    today's linear command + 1 pass 26.9 %; **map + 1 pass 8.7 %, p90 45** (predicted ≤ 5 % / ≤ 35); map, no pass
    35.9 % (predicted ≤ 15: the static map scatters in lines); map + 1 pass + breath s = 1.0 **7.1 %**, p90 41. The
    residual sits on 250-300 Hz notes (where ii / uu end at 5.7 cmH2O). The breath rule keeps the vowel bands within
    ±1 dB but moves the stop edges 29.1 → 43.2 dB at unchanged gains (test songs +0.18). **Fable decides:** accept the
    map at 8.7 / 7.1 % and go to 3b-3, or one batch on the in-line scatter; whether the breath goes in before step 4
    (stops then fitted on it). Nothing default changed; gate green. Pushed to `origin/stage-b` with `m2`.
13. **S2 after 3b-2 decided (Fable, 2026-11-11 20:30): plan revision 5** (`research/plan-2026-11-11.md`; run note `runs/s2b/note.md`,
    probe `prototype/s2_probe.py`). A probe on the 64
    phrases (in memory, nothing in the repo changed, gate green) reproduced `b2` and showed: **the breath did not cost
    the stops** — `v2.synth`'s expansion guard compares the pressure with the phrase's maximum, so voiced stops below
    the top note went dead; with the guard read from the breath's envelope and the pressure rising only above the
    reference note the stop edges are the map's own (test songs 28.9 against 29.1; `b2` had 43.2). The rule as coded
    fell to 2.9-3.9 cmH2O on low notes (onset threshold 3.88). A second ear pass gives **3.0 % failing, p90 16** (test
    songs 1.1 %); what one pass leaves sits where the second harmonic meets F1 (note / F1 0.45-0.55: 18 %, sharp) and
    under the lock. **Decided:** the map is accepted, no scatter batch; the ear's correction moves into `score`, two
    passes, for the bench and typed text alike; the breath goes in before step 4 as 5.7 x 2^(max(0, octaves above the
    reference note)), cap 15 (s = 1.0: Sundberg, Titze & Scherer 1993; floor and cap hand-picked, declared).
    **Next (Opus):** (1) the code of revision 5's table row 1, gate green without a re-record; (2) row `b2_ear2`
    (prediction: failing <= 4 %, p90 <= 25, stop edges test 32 +- 2, bands +- 1 dB) — holds: no stop; (3) 3b-3;
    (4) 3b closes, listening page; (5) step 4 on the map, the breath and two passes. Nothing default changed; gate green.
14. **Revision 5, row 1 done (Opus, 2026-11-11 21:00): the code, no physics changed; gate green, no re-record.**
    - `v2.synth`: the expansion guard reads the breath's envelope (`lung`'s shape ≥ 0.9 × its peak), not `Pl` against
      the phrase's max; identical at constant pressure (checked: same answer on 400 hold starts at 4.5 / 5.7 / 9 cmH2O).
    - `score.breath_frames`: `5.7 × 2^(s × max(0, octaves above F_REF))`, capped at `BREATH_CAP` 15 (floor and cap
      hand-picked and declared in the comment; s 1.0 published). Still off unless `SPEAKER_BREATH_P` is set.
    - `score.ear(go, cmd, target, mask, cps, f0_hi, n)`: the bench's pass moved unchanged; `SPEAKER_EAR_N` (default 0).
      `human_bench.render` uses it (passes: `SPEAKER_EAR_N` if > 0, else `HB_PITCHFIX_N`, default 1 = as before);
      `typed.py` now goes through `score.pitch_command` and `score.ear` (both off by default = renders as before).
    - `s2_probe.py` keeps the b2 rule as `breath_b2` for its rows B / C, and patches the new guard line.
    **Next (Opus): row 2, `b2_ear2`** = `bench.py run b2_ear2 --set SPEAKER_PITCHMAP=1 --set SPEAKER_BREATH_P=5.7
    --set SPEAKER_EAR_N=2` (64 phrases) + `b2_eval` / `stop_edges` / balance / diff against `b2_map1`; prediction in
    revision 5. Needs the NUS data (`tools/setup.sh`). (Pushed.)
15. **Row 2 `b2_ear2` (Opus, 2026-11-11 21:10-21:45): four of five parts hold, the vowel bands miss; no formal stop**
    (`runs/b2_ear2/note.md`; check row `runs/b2_ear1`; `runs/b2/eval.json`, `balance.json` gain both). Reproduces the
    probe's D2 / D1 to the decimal: **failing 3.0 %, p90 16** (fit 4.9 / test 1.1 %), stop edges 40.3 / **32.1**, stops'
    class +0.10, test songs' gap +0.0, scoreboard −0.35 dB vs `b2_map1`. **Missed: vowel bands ±1 dB** — they rise
    +0.4 … +5.8 dB from 0.5 to 12 kHz; **the breath's floor, not the second pass** (one pass within 0.3 dB): b2's rule
    darkened the low notes and hid the rise. Mostly toward the men (2-3 / 3-5 / 8-12 kHz), away at 1-2 (+2.7 → +3.8)
    and 5-8 (+0.5 → +3.4). Watch: ng +5.8 dB (9 tokens, the breath); nasals +0.05. Gate green; nothing default changed.
    **Open (asked of the user, 21:50):** revision 3's close rule for 3b says "the balance not worse in any band": the
    breath as decided already breaks it at 1-2 and 5-8 kHz, before 3b-3. Recommended: Fable decides (accept the
    breath's brightening as P2's physics and amend the rule, or not) before 3b-3 fits k on these settings.
    Data: `tools/setup.sh quick` done (the men's 8 files); the full fetch (women) was started and may not have finished.
16. **S2 after `b2_ear2` decided (Fable, 2026-11-11 22:35): plan revision 6** (`research/plan-2026-11-11.md`; run note
    `runs/s6/note.md`, probe `prototype/s6_probe.py`, its per-token output `runs/s6/tokens.json`: `s6_probe.py read`
    prints every table without a render). A probe per vowel token against the man's note (380 tokens, in memory, gate
    green) reproduced `b2_map1` / `b2_ear1` and showed: **at constant 5.7 cmH2O our voice darkens with the note and the
    men's does not** (gap at 3-5 kHz −2.0 dB under 175 Hz → −18.5 at ≥ 270 Hz, −11 dB per octave; 8-12 kHz −19); **the
    breath removes the tilt** (slope −0.5 / −0.1 / +0.8 dB per octave at 2-3 / 3-5 / 5-8 kHz, the gap's spread narrower
    in every band) and moves nothing under the reference note (0.0 dB). The median over all notes had been near the men
    because two opposite errors cancelled. The published rule both ways (falling below the reference, floor 4.5) puts
    the notes under 175 Hz 3-15 dB under the men: the floor stays.
    **Decided:** the breath is accepted as coded; revision 3's close rule ("not worse in any band") is replaced by the
    gap's slope against the note and its spread, the median only against the men's own spread; 1-2 kHz and 5-8 kHz
    are the declared debts uncovered (the pulse, step 8; `V2_ASP`, re-read at step 4); ng's +5.8 is a median over 9
    tokens (mean +2.1; two silent in every row; ours 4-19 dB too loud re its vowels) → step 5; one more pair set on
    the 3b page (constant 5.7 against the breath). Records done and pushed by Fable (revision 6's row 1; `score.py`: a
    comment only; gate green, no re-record). **Next (Opus):** (2) the by-note table in `m1.py balance`; (3) **3b-3 on
    these settings** (needs the women's files: `tools/setup.sh`, full); (4) 3b closes, listening page; (5) step 4.
17. **Revision 6 rows 2-3 (Opus, 2026-11-12 00:30-04:20) → STOP POINT S3: the women fail > 10 % at every k**
    (`runs/b3/note.md`; rows `runs/b3_*`; gate green, nothing default changed, no re-record). Rows 4-5 not started.
    - **Row 2 done:** `m1.py balance <tag> [--women]` writes `runs/<tag>/balance*.json` with the by-note table (five
      note bands, slope ± s.e., spread, both references, the men's spread); `m1.py bynote <tag | s6:A>` reads stored
      tokens; `m1.py rule <tag> [--const s6:A] [--prev <tag>]` checks revision 6's decision 2. Gives row D within
      0.20 dB on `b3_m0e1` (row D's settings re-rendered).
    - **3b-3 coded** (`SPEAKER_OPEN_K`, default 0): each vowel target opens toward the open vowel of its row (front →
      ae, back / central → aa) until F1 = k × its note (the span's top, smoothed as the breath). Men: 1 of 488 targets
      moves at k 1.15, scoreboard ±0.00, rule holds, failing 2.7 %. Women, fit songs, k 1.00-1.20: failing 28.8 /
      28.4 / 26.1 / 28.4 / 23.9 % (off 26.6); by the declared objective (vowel distance) k = 1.15, inside the bounds.
    - **Why it cannot reach 10 %:** (a) **the woman's folds diverge numerically while abducted** (h in 8 of 12, then
      s / sh / t; area ×10^50 in five samples: an explicit step past its stability limit on the hardening contact
      force) in 11 of 64 renders with the breath, 13 at constant 5.7; these hold 36-41 of the ~60 silent vowels on the
      fit songs; (b) on the clean phrases close vowels stay locked with F1 already 1.15-1.25 × the note (the lock needs
      k > 1.2 at her 5.7-7.5 cmH2O); (c) open vowels go silent at 300-450 Hz with F1 far above the note: **her folds'
      pressure ceiling** (female map: every vowel stops near 350 Hz at 5.7, 470 at 7.5, 610 at 10) against a breath
      that rises only above her reference note (312 Hz). At constant 5.7 she fails 36.5 % (breath: 24.7 %).
    - Built on the way: `renders/pitch_map_female.json` (3b-2 had tabulated only the man); `bench.py run --songs`;
      `human_bench.render` passes the singer's pitch to `score.build(pitch=)` and records `opening` and `health`.
    - **Fable decides:** the fold solver's divergence (a body change: the plan reserves it), whether 5.7 cmH2O is the
      woman's floor given her ceiling, and k (1.15 by the objective; the close vowels' lock wants > 1.2). Then 3b
      closes (row 4: body.json, gate re-record, baseline, map 03 / 04, listening page) and step 4.
18. **S3 after 3b-3 decided (Fable, 2026-11-12): plan revision 7** (`research/plan-2026-11-11.md`; run note
    `runs/s7/note.md` with `held.txt`, `trace.txt`, `women_by_note.txt`, `eval.json`, `scratch.diff`; probe
    `prototype/s7_probe.py`). Held shapes in memory and 64-phrase rows on a scratch copy; nothing in the body changed,
    gate green, no re-record.
    - **The divergences are three faults, none the folds' contact force.** (a) The breath noise at the glottis feeds
      itself: a flow ∝ Re² read from the same sample's flow; at `V2_ASP` 9 a negative swing over about half the flow
      grows 12 % per sample (h, s, sh, t: `b3`'s 11-13 renders). Re from the flow smoothed at 500 Hz: 0 of her 64
      non-finite, the men's row within 0.02 dB of `b3_m0`. (b) The tract cell where the piriform branches join passes
      the step's limit when it narrows, because the branch edge keeps the first frame's area (1 of 256): with the
      cell's area now, finite; men still within 0.02 dB, stop edges 31.5. (c) `score.pitch_command` extrapolates above
      the map's top to tension Q 225 (seen at 9-15 cmH2O only): to be bounded.
    - **On finite renders she fails 20.0 % (k off), 17.6 / 14.4 % at k 1.15 / 1.20, and it is the lock**: 49 of 74
      silent vowels are close vowels above 300 Hz (under 300 Hz: 6.8 %). At her 5.7-7.5 cmH2O the lock sits at
      0.69-0.80 × F1, out of k's reach.
    - **Her folds are the man's in pitch and threshold** (174 against 168 Hz at Q 1; aa tops at 351 against 328 Hz at
      5.7 cmH2O): step 1b scaled mass and stiffness alike. People: a woman needs 3.5 cmH2O at 350 Hz, a man 6.6
      (Titze 1992); ours 5.7 in either body.
    - **With the breath's reference read from her own folds (203 Hz, the man's tension at 195; no number fitted) and
      k 1.15: failing 11.1 %, her gap to the women +3.5 → +1.7 dB** (the men's own: +2.4); nasals +1.5 dB worse.
    **Decided:** the three repairs go in now, with a loud failure on any non-finite render; 5.7 cmH2O stays and the
    breath's reference is `F_REF × F0_Q1(body) / F0_Q1(man)` (declared debt: she sings as a man at the top of his
    range until step 8 scales her folds; one women's pair set on the 3b page checks it by ear); `b3`'s k is not
    accepted — 3b-3's fit runs again on the repaired body; step 8 gains the woman's fold scaling and the lock's depth
    at low pressure; step 4 re-reads `V2_ASP` on the repaired source, her h included.
    **Next (Opus), revision 7's table:** (1) the three repairs + the loud failure (men within ±0.1 dB of `b3_m0`,
    women 0 non-finite); (2) the breath's reference rule; (3) 3b-3's fit again (prediction: k 1.10-1.15, women ≤ 10 %;
    closes at ≤ 12 % if the rest is close vowels at 400 Hz and above; S3 if k at 1.2 or > 12 %); (4) 3b closes,
    listening page; (5) step 4. Needs the women's files (`tools/setup.sh`, full).
19. **Revision 7 rows 1-3 (Opus, 2026-11-12 12:40-15:00) → STOP POINT S3: k ends at its bound** (`runs/r7/note.md`;
    rows `runs/r7_*`; commits `125a891`, `fb517c0` on `stage-b`, pushed).
    - **Row 1 done, holds** (one narrow miss): `V2_ASPLP`, `V2_BRANCH` (inertance, viscous and boundary-layer halves),
      `SPEAKER_CMDTOP` (Q ≤ 5.0 × F0_Q1), all default 1 (0 = before); `v2.NonFinite` raised by `synth` / `save`
      (`V2_NONFINITE_OK=1` for probes); bench counts / prints / marks; gate `finite` (fails on the old code at 0.434 s).
      Men (`r7_m0` vs `b3_m0`): −0.02 dB, failing 3.0 %, p90 15.9, stop edges 40.2 / 31.5, 0 non-finite; **nasal −0.12,
      liquid/glide −0.13** (rule ±0.1; toward the men; scratch had −0.12). Women: 0 non-finite in all four rows.
      Gate re-recorded once (sound print moved above 4 kHz only, as predicted); gate green.
    - **Row 2 done, holds:** `score.breath_frames` reference `F_REF × F0_Q1(body) / F0_Q1(man)` (195 / 203 Hz;
      `SPEAKER_BREATH_REF=length` = 312). Women k off: **12.2 %** (s7b_wref 19.3). Ablation `r7_w0c0` (bound off): 19.8 %,
      4 non-finite = the scratch's — **the whole gain is the command's bound**.
    - **Row 3 → S3:** women, fit songs, k off / 1.00 / 1.05 / 1.10 / 1.15 / 1.20: vowel distance 9.69 / 9.49 / 9.37 / 9.37
      / 9.32 / **9.19** dB, failing 11.3 / 8.6 / 10.8 / 9.5 / 8.1 / **5.0 %**: the objective's minimum is the bound
      (flat: 0.13 dB from 1.15). At 1.15 on all 64: **8.2 %**, p90 40.5, her gap +1.41 dB (men's own +2.4), nasals +2.4.
    - **Fable decides:** k (1.20 at the bound, or 1.15 with the bound read as the low-pressure lock, step 8), whether the
      men's −0.12 / −0.13 counts; then row 4 (3b closes, listening page with the women's 312 / 203 pair set) and step 4.
      Not run: the 64 at k 1.20 (women, men), `m1.py balance --women`.
20. **S3 after 3b-3's second fit decided (Fable, 2026-11-12 16:30): plan revision 8** (`research/plan-2026-11-11.md`; run
    note `runs/s8/note.md` with `vowels_*.txt`, `paired.txt`; probe `prototype/s8_probe.py`). The rows `r7` left out
    were rendered with `bench.py` as it is (women and men, 64 phrases, k 1.15 and 1.20; a diagnostic row at k 1.30);
    nothing in the body changed, gate green, no re-record. Rows `runs/s8_*`, pitch in `runs/b2/eval.json` (renders are
    deterministic: `s8_wk115` = `r7_wk115` to the decimal). Records pushed by Fable.
    - **The bound's gain does not carry to the judge songs:** women failing at k 1.15 → 1.20, fit songs 8.1 → 5.0 %
      (7 vowels), test songs 8.4 → 7.9 % (1 vowel); all 64: 8.2 → 6.4 %, her gap +1.41 → +1.36 dB. The vowel distance
      cannot tell 1.15, 1.20 and 1.30 apart (9.32 / 9.19 / 9.21 dB, each step inside its bootstrap interval); failing
      falls past the bound (4.2 % at 1.30).
    - **The bound hides the lock's depth in lines, not low pressure:** close vowels at 400-450 Hz (11-12.6 cmH2O) fail
      13 / 11 / 5 of 17 at k 1.15 / 1.20 / 1.30; they release at F1 / note 1.30-1.34, so the lock sits near 0.77-0.80 ×
      F1 (held vowels 0.88-0.90; people about 0.9-1.0). Five more vowels fail at every k with the second harmonic on F1.
    - **Men unchanged at either k** (1 / 2 of 488 targets open; every class to two decimals; failing 2.7 %, p90 16.3).
    - **The men's two class moves** (`b3_m0` → `r7_m0`), paired per token: liquids +0.009 ± 0.005 dB, no token over
      0.3 dB (two medians, not a move); nasals −0.082 ± 0.015 dB, 11 of 108 tokens over 0.3 dB, all toward the singer
      (real, small).
    - Her bands by note (k 1.15): all inside the women's own spread; 5-8 kHz rises with her note (+6.1 dB per octave).
    **Decided:** k = 1.15, declared in `body.json` as held, not fitted, with its debt; the bounds stay 1.0-1.2; rows
    1-2 of revision 7 stand; "the men unchanged" is read on paired tokens (class mean within ±0.1 dB, no token over
    1 dB); step 8's item becomes the lock's depth in lines (test: the 17 close vowels at 400-450 Hz fail ≤ 3 at
    k ≤ 1.15); the listening page keeps four pair sets, the women's 312 / 203 set at k 1.15 on both sides.
    **Next (Opus), revision 8's table:** (1) her note bands in `m1.py` (the records are in); (2) 3b closes — `body.json`
    (the map, the breath with its reference rule, two passes, k 1.15), the closing rows from `body.json` alone
    (prediction: `s8_mk115` / `s8_wk115` to the decimal: men 10.38 dB, gap +2.35, failing 2.7 %, stop edges test 31.5 ±
    0.5; women 8.2 %, +1.41), gate re-recorded once, baseline named, the listening page, the discovery lines; (3) step 4.
21. **Revision 8 rows 1-3 (Opus, 2026-11-12 16:20-21:00): 3b closed; step 4 started → STOP POINT S2 after batch st4-a**
    (`runs/b3c/note.md`, `runs/st4/note.md`; `prototype/asp_bynote.py`, `prototype/st4_probe.py`).
    - **Row 1:** `m1.py balance / bynote --women` uses her own note bands (< 270 … ≥ 470 Hz); Fable's table to the decimal.
    - **Row 2, 3b closed:** `body.json` declares the map, the breath, two ear passes and k 1.15 (held, not fitted). The
      closing rows from `body.json` alone, `runs/b3c_m` / `runs/b3c_w`, **reproduce `s8_mk115` / `s8_wk115` to the
      decimal** (men 10.38 dB, gap +2.35, failing 2.7 %, p90 16.3, stop edges test 31.5; women failing 8.2 %, gap +1.41,
      0 non-finite; every class and phone identical). The gate's reference did not move on re-record (its lines do not go
      through 3b's path). Baseline → `b3c_m`. Discovery lines in map nodes 03 04 05 10 11 12. **Listening session 3**
      (`research/listening/s3b.json`, key `s3b.key.json`): 16 blind pairs, four sets (the breath, `V2_BL` 2.25, `V2_SING` 0,
      her 203 / 312), sent to the user as a zip; **not answered yet** — revisions 6 / 7's rules on the breath and 312 sets
      apply when it is (constant or 312 preferred in ≥ 3 of 4 → S2). **Answered 21:42:** the breath 4 of 4, her 203 4 of 4
      (both stay, no S2); `V2_BL` 2.25 2-2 and `V2_SING` 0 1 of 4 (defaults stay). 3b closed by the ear too.
    - **Row 3, step 4:** (1) P1's table by note: the men's numbers stand (h +8 / +16 dB, breath after p t k −16 / −14, flat
      with the note); **hers grow with her note** (breath after p t k +13 dB / octave at 3-8 kHz; h +14 / +20 at every note)
      — her pressure, written down for step 8. (2) **The closing probe:** the 10 ms frames are the release's error (gap
      opens twice as slowly, 3 ms early), not the closing hiss's; **our closure eases into the wall** (closing rate at
      contact 0.17 of peak, 9.6 ms at 0.01-0.1 cm²) where people's lips and tongue are near peak speed (Löfqvist & Gracco
      1997, 2002). (3) **Batch st4-a** (`SPEAKER_VTGT=1`, contact at the path's peak speed, default 0): stop edges test
      31.5 → **26.5**, fit 40.2 → 35.3 (t, p, k toward the men; t test 30.3 → 15.3), failing 2.7 %, 0 non-finite — but the
      **voiced closing edge got louder** (d fit +13 → +24 dB), the plan numbers missed (6.1 ms, 0.37), and the vowels moved
      −0.13 ± 0.05 dB paired (toward the singer, outside ±0.1). Not default.
    **Stop point S2 reached — switch to Fable for this decision:** is contact at peak speed the design for step 4 (with the
    voiced closing as its own question), do finer control frames come first, and which pairs does the ear get. The 3b page
    answers can come in before or after.
22. **S2 after st4-a decided (Fable then Opus, 2026-11-12 21:50 – 2026-11-13 01:50): plan revision 9** (`runs/s9/note.md`,
    probe `prototype/s9_probe.py`; Fable ran the first rows, Opus finished at the user's word when Fable's limit ran out).
    - **The sound's clock:** `v2.synth` defaulted to 100 frames / s while every plan is built at `v2.CPS` = 100.227; since
      R36 the sound ran 0.227 % behind its plan and the singer's labels (3.6 ms at the median stop, 15.7 at most). **Fixed
      (default `cps` = `CPS`)**: men stop edges all 34.2 → 28.9, test 31.5 → 29.2, failing vowels 2.7 → 1.9 %, vowels
      −0.06 dB paired; women gap +1.41 → +1.31, failing 8.2 → 6.8 %. Gate re-recorded once (sound print), green.
      **Baseline → `s9_base`** (= the probe's `s9_c` to the decimal). Compare only rows rendered after the fix.
    - **Contact at peak speed is the closing design**, in the form that keeps the EMA's gesture times:
      `SPEAKER_VTGT=1` (score) now = target moved out so contact is at share 0.5, the body stopped at its target, the
      travelled 10-90 % at the measured time (st4-a's form retired: its posture past the wall was inaudible). Men test
      29.2 → 25.3; women test 32.9 → 29.2 but b's closing +38 dB. **Default 0** until the voiced hold is repaired.
    - **The voiced closing's rise was the active expansion (R39) switching on as a step at the label's onset** (dh +26 dB
      at its onset, no closure at all); smoothing it removes the transient and shows **dead voiced holds**: the men voice
      75 % of a b d g hold, ours 14 %.
    - **Finer frames (2.5 ms) gain nothing once the clock is right**: they stay with step 7.
    **Next (Opus), revision 9's table:** batch **st4-b, the voiced hold** — the expansion starts at the plan's contact
    (the seal; the label onset for fricatives) and rises in two one-pole stages (no step); prediction in revision 9
    (onset peaks within +6 dB, b d g voiced ≥ 0.40 of the hold, d's hold within 10 dB of the men, stop edges test ≤ 29.2,
    vowels ±0.1); S2 if the holds stay dead with the onset fixed. Then `SPEAKER_VTGT=1` on it, both bodies, and the
    listening page (three sets: the clock, the path, the hold). Rows: run with `HB_EAR=0` (setup now installs the
    recognizer, which is slow and not in any compared row).
23. **Revision 9 rows 1-2 (Opus, 2026-11-13 01:50-03:10): st4-b and st4-c missed → two batches on the voiced hold without
    a gain: STOP (Routine 2 / stop point S2)** (`runs/st4b/note.md`, `runs/st4c/note.md`; probe `prototype/st4b_probe.py`).
    - `V2_EXPSEAL` (v2.synth, default 0): 1 = the expansion starts at the plan's seal and rises in two one-pole stages of
      EXPT / 2 (no step); 2 = the same, started EXPT / 2 before the seal (Westbury 1983: tongue root advancement begins
      before full closure). Both remove the onset transient (b d g −0.7 dB at the onset, the men +1.1; dh no longer +26).
    - **But the holds stay dead.** As built the folds vibrate in the hold at 0.3-0.5 of their vowel swing while the hold
      radiates 8-12 dB under the men; with the smooth rise at the seal (1) the folds stop within 15 ms (passive walls act
      tense: Westbury's ~10 ms); started early (2) they move again (0.38) and the sound still does not come back (d's hold
      −29 / −17 dB re the men, stop edges test 29.2 → 38.8). **The dead voice bar is what leaves the body.**
    - **The stop-edge measure rewarded the transient:** as built, d's closing matched the men only because the step's
      ringing filled the first 15 ms. Voiced closing-edge numbers since R39 hold that artefact.
    - Nothing made default; `s9_base` stays the baseline; gate green.
    **Next: a decision** (Fable when available, or Opus at the user's word): where the voice bar leaves the body — the
    walls' radiation (R37) and compliance (Stage A) against Westbury's tense / lax walls and Ishizaka et al. 1975's wall
    impedances; probe first (no body change), it touches node 07 and the vowels' bandwidths. `SPEAKER_VTGT=1` (the
    closing path) waits on it; the listening page of revision 9 decision 4 waits too (its third set needs the hold).
24. **Walls probe (Opus, 2026-11-13 05:15-06:10, `runs/wp/note.md`, `prototype/wall_probe.py`; nothing in the body changed,
    gate green).** On 12 b d g holds (the men there: −19.6 / −17.5 dB re their vowels at 15-30 / 30-50 ms):
    - **The hold's sound leaves through the walls** (walls alone −21.9 against all −21.5; lips 50 dB under, nostrils
      nothing), mostly the oral walls behind the closure (pharynx 7 dB under the walls' sum).
    - **No wall value holds voicing without the active expansion** (ours or Ishizaka's middles m 1.5 g/cm², C 2e-5:
      AC 0.08-0.09, 9-11 of 12 holds stop by 15-30 ms).
    - **Ishizaka's walls + the smooth early expansion (`V2_EXPSEAL=2`) keep the folds going** (AC 0.55 / 0.43, no step),
      but the late hold is 8.6 dB short (with the step 6 dB): **the laryngeal / neck path** (Dang et al. 2016: 69 % of
      word-medial voice bars) is not modelled.
    - **Ishizaka's walls move every vowel:** B1 +20-41 Hz (aa 30 → 50, Hanna 49; ii 50 → 91, F&L 77: toward people, m1's
      "too sharp"), F1 +33-42 Hz.
    **Next: a decision** — a walls batch (Ishizaka's values) judged on the vowels and the ear first; then the smooth
    expansion on it; then the laryngeal path (data first). `SPEAKER_VTGT=1` and revision 9's listening page wait on it.
25. **Walls batch, experiment (Opus, 2026-11-13 14:50-15:40, user's go; `runs/wl/note.md`; rows `runs/wl_m`, `runs/wl_w`).**
    `V2_WALL_M` / `V2_WALL_C` (v2, default unchanged = Stage A m 3.0, C 0.94e-5); the rows at Ishizaka's middles m 1.5,
    C 2e-5. Men (vs `s9_base`): all −0.08 dB paired, stops −0.38 (b, d), vowels −0.08, **nasals +0.19**; failing 1.9 →
    1.4 %, stop edges all 28.9 → 26.2; 0.5-1 kHz excess +4.2 → +4.7 (F1 up). Women (vs `s9_wc`): all **−0.29**, her gap
    +1.31 → **+0.9**, vowels −0.27, stops −0.24, **nasals +0.55**; failing 6.8 → 7.8 %; stop edges test 32.9 → 29.1.
    **Not default** (user: Fable's review and the ear decide). **Listening session 4** (`research/listening/s4w.json`,
    key `s4w.key.json`): 10 blind pairs — walls off / on (3 men, 3 women; one each nasal-rich) and the clock before /
    after (2 men, 2 women; old-clock women rendered as `s9_w0` with `cps=100` passed). Sent to the user as a zip; score
    the answers with `tools/listening_read.py`.
26. **Fable's review of items 22-25 (2026-11-13 17:30-20:30): plan revision 10** (`research/plan-2026-11-11.md`; run note
    `runs/s10/note.md`; probe `prototype/s10_probe.py`; rows `runs/s10_base`, `s10_e12`, `s10_f0`, `s10_fwl`, `s10_fwlsg`).
    Nothing default changed; gate green, no re-record; `s10_base` = `s9_base` to the decimal from a fresh checkout.
    - **The clock fix stands**, and with it revision 9's decisions 1-3 and 5 (every caller builds at `v2.CPS`; the old
      default also ran the areas late against the expansion's own timing).
    - **The walls batch is not default.** Sealed, our tract rings at 174-190 Hz, 76-78 Hz wide, and its walls give
      6.6-7.9e-4 cm⁵/dyn: inside Fant 1972 (150-200, 75-100) and Rothenberg 1968 (5.3-6.8e-4, lax). The batch's values:
      239-263 Hz, 139-148, 1.4-1.7e-3 — its F1 +34-46 Hz is that resonance, its wider B1 over-damped walls. Ishizaka's
      figures are the cheek's and the neck's, not a whole tract's average. Found on the way: `V2_WALL_M` also doubled
      the subglottal walls' resistance (`v2.SG_R`); fixed (identical at the default), and it moved nothing.
    - **The voice bar follows how much the cavity gives way.** Men's 64 with `V2_EXPSEAL=2 V2_EXP=12`: b d g holds'
      middle third −48.7 → **−19.2 dB** re the vowels (the men −18.3), voiced share 0.29 → **0.55** (0.67), no onset
      transient, d's hold −21 / −19 (the men −17 / −15; the walls batch −23 / −22), vowels +0.06 ± 0.04 paired, failing
      2.2 %. 16 ml passes the men. No missing path is needed; Rothenberg measured 4-15 ml (6-8 in speech).
      **Not explained:** the stops' distance +0.23 ± 0.13 dB worse at 12 ml; the stop-edge sum 28.9 → 35.4.
    - b: dead after ng and between uw and iy at any expansion (the cheeks, step 5's ng): open item, node 07.
    **Next (the running model), revision 10's table:** (2) **batch st4-d** — read the 18 stop tokens that moved > 1 dB in
    `s10_e12`, then fit `V2_EXP` (8 / 10 / 12 / 14 ml, bounds 6-15) on the fit songs' d g holds with `V2_EXPSEAL=2`
    (`s10_probe.py voiced`), judge on the test songs and the women's 64; prediction and S2 rule in revision 10;
    (3) `SPEAKER_VTGT=1` on it, both bodies, and the listening page (the hold, the closing path). **Session 4's answers**
    (`s4w`): score with `tools/listening_read.py`; the clock set by revision 9's rule; the walls set no longer decides the
    default (≥ 5 of 6 for the walls → one extra pair set, `V2_BL` 2.25, on the next page). Rows with `HB_EAR=0`.
27. **Batch st4-d and the closing path on it (Fable, 2026-11-13 18:40-21:45, the user's "continue here"; `runs/st4d/note.md`;
    `prototype/st4d_probe.py`; rows `runs/st4d_*`).** Nothing default changed; gate green, no re-record.
    - **Why the stops' distance fell at 12 ml:** not the amount, the form — at the release the rise's second stage is
      still filling and takes the burst's flow (short stops after a nasal: 3-8 kHz at the release −12 dB). A form whose
      command ends before the release (`V2_EXPSEAL=3`) kills the hold's last third instead: dropped.
    - **The amount is held at 12 ml, not fitted:** the declared objective runs to the grid's top (14 ml; bound 15); the
      median level and the voiced share cross the men's between 12 and 14.
    - **Form 2 at 12 ml:** men's test songs d + g mid-hold −33.0 → −5.3 dB re the men, share 0.30 → 0.63 (0.70); women
      mid-hold −44.2 → −24.4 (her singers −17.4), share 0.23 → 0.37 (0.60), her gap +1.3, 0 non-finite. Cost: vowels on
      the men's test songs +0.104 ± 0.068 (two tokens: the iy of "n b iy t" after a 34-40 ms b), burst on the fit songs −6 dB.
    - **With `SPEAKER_VTGT=1` on it (men, against `s9_base`):** stops −0.37 ± 0.20 dB paired, all −0.07 ± 0.03, stop
      edges all 28.9 → **26.2**, test 29.2 → **24.2**, b d g share **0.64** (0.67), mid-hold **−18.1** (−18.3), burst back
      to −10.2 / −4.9 (as built −8.7 / −5.3), failing 2.2 %. **Women:** holds 0.46 / −22.2, the rest within the noise (all
      +0.06 ± 0.03, her gap +1.4, failing 7.1 %), 0 non-finite.
    - **Listening session 5** (`research/listening/s5h.json`, key `s5h.key.json`): 10 blind pairs — the hold (as built
      against form 2 at 12 ml: 4 men's, 2 women's; two are the phrases with its costs) and the closing path (without /
      with `SPEAKER_VTGT=1`: 2 + 2). Sent to the user as a zip. **Rules:** the hold is kept unless "as built" is preferred
      in ≥ 4 of 6; the path is kept unless "without" is preferred in ≥ 3 of 4; either the other way → S2.
    **Next (the running model):** when session 5 is answered (`tools/listening_read.py s5h <answers>`): if both are kept,
    `body.json` gets `V2_EXPSEAL=2`, `V2_EXP=12` (held, not fitted, with its debts: the burst 5-10 dB short, the return
    after a short stop, b after ng) and `SPEAKER_VTGT=1`; the closing rows from `body.json` alone must give `st4d_m_vt` /
    `st4d_w_vt` to the decimal; gate re-recorded once; baseline named; map 07 / 09 stamped. Then step 4's remaining
    items (the plan's list; `V2_ASP`'s two jobs first, `runs/st4`). Session 4's answers by revision 10's decision 6.
28. **Listening session 4 (`s4w`) answered (user, 2026-11-14 00:15 UTC; scored by Opus): `research/listening/s4w.result.md`**
    (answers `s4w.answers.json`, per pair `s4w.result.json`). **Clock: 0 of 4 prefer the old clock** (4 no difference):
    revision 9's rule passes, the fix stands. **Walls: 1 new / 1 old / 4 no difference** (the "old" on the men's
    nasal-rich phrase). Notes: the woman's consonants artifacty and cutting out; h ("head") and s ("doesn't") silent in
    her phrases; "brushes" heard as "braces"; "dreamt" toward "bring". For the running model (Fable): fold into revision
    10's decisions; session 5 (`s5h`) is still with the user.
29. **a1 — the breath noise, one constant and two jobs (Fable, 2026-11-13 22:00 - 2026-11-14 03:30; `runs/a1/note.md`;
    `prototype/a1_probe.py`).** Nothing default changed; gate green, no re-record.
    - **`V2_ASP` stays 9, not split.** The 25 dB between h (too loud) and the breath after p t k (short) was mostly timing:
      the read window sat on the singer's release while ours released 13 ms later (on own releases 3-8 kHz is at the
      men's, 0.3-3 kHz −10 dB), and the h's excess is +22 dB at a phrase's start against +4 elsewhere.
    - **What is left (10-14 dB at 0.3-3 kHz) is the flow after a release**: 275 cm³/s through 0.12 cm² of glottis against
      707 through 0.42 in h; our folds only start when nearly shut, so a longer-open glottis gives the breath and takes
      the voice onset. Step 8, with its test in the note.
    - **Every phrase of the bench starts ~100 ms early** (our sound before the first label −5 … −12 dB re the vowels, the
      singers −33 … −46). `SPEAKER_ONSET=1` (pressure at the folds' threshold at the first label) silences it but makes the
      voice late (first phone +2.2 dB): missed, off.
    - **New switches, off:** `HB_RELTOK=1` (each p t k released at the singer's own burst: ours − singer 0 ms, stops
      −0.23 ± 0.16 dB; b d g keep `REL_FRAC`), `SPEAKER_ONSET`. Candidate: `SPEAKER_GL_READD` 60-65 ms (voice onset 52-53 ms
      against the singers' 53; now 42).
    **Next (the running model):** (1) **batch a2** — the breath's rise placed by the ear: in `score.ear`'s first pass
    measure our own voice onset against the first label (the first sound that needs the voice; a phrase-initial h rides
    the rise) and move the rise by the difference; prediction to write first, from `runs/a1` § 4 (before the label
    ≤ −30 dB, first 40 ms of a vowel-initial phrase within 6 dB of the singers' −8, first phone not worse, phrase-initial
    h within 8 dB). (2) Step 4's close on the ear's answers (item 27), with `HB_RELTOK=1` and the re-adduction grid
    55 / 60 / 65 ms on rows with the switches as they now are. Rows `a1_rt`, `a1_rt_c`, `a1_g65`, `a1_g80f` hold b d g
    released from the burst too: read their p t k only.
    **Session 4 read by revision 10's decision 6 (item 28):** the clock stands (0 of 4 for the old); the walls question is
    closed (1-1-4: no extra pair set). The user's notes there — her consonants cutting out, h silent in "head" (MPOL 11
    p07), s mostly silent in "doesn't" (NJAT 20 p05) — are not explained by a1 (her h measures loud, not silent): read
    those two tokens before step 5 / 6 plan her fricatives.
30. **Listening session 5 (`s5h`) read (Fable, 2026-11-14 16:00): `research/listening/s5h.result.md`, `runs/s5/note.md`,
    `prototype/s5_probe.py`.** No per-pair answers (the user's summary, then the four closing-path pairs heard again, not
    blind). Nothing default changed; gate green.
    - **The hold is kept** (`V2_EXPSEAL=2`, `V2_EXP=12`): "mostly the same"; "as built" had "a bit more articulation, but
      with more artifacts" (the click and the stronger burst, as measured).
    - **The faster closure is not kept** (`SPEAKER_VTGT=1` stays off): "cuts in sound and a bit glitchy or rather
      clicky". Measured: sudden cuts (> 20 dB within 6 ms) men 13 → 13 (the singers 0), **women 38 → 50** (her singers 3),
      mostly at a vowel's end; her bursts fewer with it. This overrides item 27's "with the closing path" rows as a
      candidate: the men's numbers there stand as measurements.
    - **Both versions cut where the singers never do**: open, stop point S2 for the closing path — a probe first (the
      room's tail in the recordings; the glottis opening before a voiceless closure; the voice running into the closure).
    **Next (the running model, Opus):** (1) batch a2 (item 29). (2) Step 4's close **without** `SPEAKER_VTGT`: `body.json`
    gets `V2_EXPSEAL=2`, `V2_EXP=12` (held, not fitted; debts: the b d g burst 5-15 dB short, the return after a short
    stop, b after ng), `HB_RELTOK=1`, the re-adduction time from the grid 55 / 60 / 65 ms (the singers' voice onset), and
    a2's rule if it holds; closing rows for both bodies from `body.json` alone, gate re-recorded once, baseline named.
    Expect the stops' class distance to be ~+0.2 dB worse than `s9_base` from the hold alone (`runs/s10` § 3): declared,
    accepted with the ear. (3) Then **stop: switch to Fable** for the cuts (S2) before step 5.
31. **Batch a2 — the breath's rise placed by the ear (Opus, 2026-11-14 15:55-16:30; `runs/a2/note.md`): MISSED (2 of 7
    parts) → stop, to Fable** (the user's rule for this session: a2 missing its prediction stops the work, no second
    design; step 4's close was **not** started). Rows `runs/a2_0` / `runs/a2_on` (men's 64, the hold + `HB_RELTOK=1`,
    `HB_EAR=0`). Nothing default changed; gate green; no re-record.
    - **Code (off):** `SPEAKER_ONSET=2` — in `score.ear`'s first pass the body hears its voice onset (first voiced frame of
      a ≥ 30 ms run, the ear's own Praat track) and moves the rise once by `t_voice − onset` (≥ 0); `score.breath(start=)`,
      `ear(rise=)`, `voice_onset`; each render's JSON has `rise`. Shifts 46-185 ms.
    - **Holds:** vowel-initial phrases (before the label −5 → −60 dB, singers −40; first 40 ms 0 → −3, singers −8; onset
      −66 → −6 ms), nasals (−41), h-initial before the label (−54); first phone −0.106 ± 0.089 dB paired; vowels
      −0.022 ± 0.015; failing 2.4 → 2.2 %; 0 non-finite.
    - **Missed:** glides / liquids before the label −23 dB (≤ −30; their voice still 26 ms early); the phrase-initial h
      −4.3 → −7.4 dB (singers −26; the voice after it now 46 ms late).
    - **Why:** the voice does not move one for one with the rise (the delay from pressure to voice depends on the pressure
      at the new place: +14 ms vowels, −11 glides, −16 nasals, +22 after h); the h's level is its own flow, not the
      rise's place; phrase-initial p / k lose burst pressure (+1.2 … +2.2 dB), since what matters there is the release.
    **For Fable:** whether the rise is placed by the ear at all (a repeated move; per first sound: the voice, the burst's
    pressure, the h from step 8), or the part that holds alone. **Then (the running model):** step 4's close as item 30
    (2) without `SPEAKER_VTGT`; the re-adduction grid 55 / 60 / 65 ms was not run.
32. **a2 decided (Opus 5.5 at the user's request, 2026-11-14 17:30): plan revision 11** (`research/plan-2026-11-11.md`;
    `runs/a2/note.md`'s last paragraph). Records only; nothing in the code changed.
    - **The rise is placed by the ear, per first sound (batch a3, `SPEAKER_ONSET=3`, to code):** for every first sound
      that needs the voice (vowel, nasal, glide / liquid, voiced fricative, b d g; the sound after a phrase-initial h) the
      ear moves the rise in **both** passes by what is left (no extra render); a phrase-initial **p t k holds its closure
      from the file's start to the singer's release**, rise as built (the closure's start is not heard in silence; the
      release is); voiceless fricatives as built. The h's level is step 8's (declared debt, ~18-22 dB at 0.3-3 kHz).
      a2 counts as a gain under the two-batch limit; a3 is the last design here; on a miss each class that misses stays
      as built (decided in advance). Prediction in revision 11.
    - **Step 4's close: the running model (Opus) runs it after a3:** the grid `SPEAKER_GL_READD` 55 / 60 / 65 (fit
      songs, objective of `runs/a1` prediction 4, ties → the shorter); `body.json` (the hold, `HB_RELTOK=1`, the
      re-adduction time, a3's rule; not `SPEAKER_VTGT`); closing rows for both bodies; gate re-recorded once; baseline;
      a listening page with two sets (the phrase's start; the p t k release and voice onset), each kept unless "as built"
      wins ≥ 4 of 6.
    - **The cuts: probe c1 first** (measuring only): every cut (> 20 dB in 6 ms) with its context, read against three
      causes — the room, the glottis not opening before a voiceless closure, the folds stopping at once as the closure
      takes their pressure; prediction ≥ 60 % of her cuts at vowels' ends into voiceless sounds / phrase ends with the
      glottis still shut, the room < 25 %. Then stop: the decider chooses the design before step 5.
    **Next (Opus):** revision 11's table, rows 1-5, then c1, then stop. Rows with `HB_EAR=0`; `a1_rt`, `a1_rt_c`,
    `a1_g65`, `a1_g80f`: read only their p t k.
33. **Revision 11's table run (Opus 5.5, 2026-11-14 17:35-20:40): a3, step 4 closed, c1 → STOP POINT S2: switch to Fable
    for the cuts before step 5.** Notes `runs/a3/note.md`, `runs/s4c/note.md`, `runs/c1/note.md`. Gate re-recorded once,
    green; baseline `runs/s4c_m`.
    - **a3** (`SPEAKER_ONSET=3`: the ear moves the rise in both passes): vowel-, nasal- and voiced-fricative-initial
      phrases land (onset +4 / −6 / −6 ms, before the label −60 / −52 dB; her +4 / −11 / −16). **Glides / liquids, after h
      and b d g do not follow the rise** (their onset stays put or jumps past the closure: her b d g +44 / +174 ms) and
      **p t k shut from the start made all 7 first phones worse**: those keep the rise as built (rule written first;
      b d g taken out after the women's row, my call). Vowels −0.017 dB paired, failing 2.4 %, 0 non-finite.
    - **Re-adduction grid** (fit songs): VOT 42 / 45 / 49 / 52 ms at 50 / 55 / 60 / 65 (singers 47) → **55 ms** (tie with
      60, the shorter); on the test songs 47 against 55 (declared).
    - **`body.json`**: `V2_EXPSEAL=2`, `V2_EXP=12`, `HB_RELTOK=1`, `SPEAKER_GL_READD=0.055`, `SPEAKER_ONSET=3`. Closing rows:
      men −0.03 dB re `s9_base`, stops +0.22 (the hold, declared), failing 2.2 %; women stops −0.34 re `st4d_we12`, 7.1 %;
      0 non-finite.
    - **Listening session 6** (`research/listening/s6c.json`, key `s6c.key.json`; sent as a zip): 12 pairs, the phrase's
      start (6) and the p t k release / voice onset (6), as built against the close. Each set kept unless "as built"
      wins ≥ 4 of 6 (then its switch comes out of `body.json`, baseline re-rendered). Score with `tools/listening_read.py`.
    - **c1, the cuts:** her 37 (singers 3): 31 at a vowel's end into a voiceless consonant, ~10 ms before the label ends;
      there the glottis is still adducted and starts to open (flow 74 → 116 cm³/s), its vibration collapses 4× within
      10 ms, the mouth still open (0.16 cm²); the room tail removes 1. Men 14 (0): 7 the same, 7 inside s / k / t into a
      closure. **Our folds stop as the glottis opens** (people's fade): the same fold fault as a1 / a3.
    **For Fable (S2):** the cuts — wait for step 8's folds, or a skill-side interim (the glottis opening later / slower
    before a voiceless consonant) — and whether step 5 starts before either; session 6's answers when they come.
34. **Fast mode (the user, 2026-11-14 22:00-22:10; Opus 5.5).** The user heard no progress from steps 3b-4 ("pretty
    unintelligible") and changed the method: **one step at a time; the running model makes the change, runs the bench
    once only to catch breakage (non-finite, the gate, an untouched sound worse by ~1 dB), sends the poem + one test line
    before / after; the user says better / same / worse; better or same → `body.json` + commit, then wait for the user's
    go.** No stop points, no listening pages, no prediction ceremony; a short note per step (`runs/st<N>/note.md`). A
    short Fable consult before a physics design (the fricative source, the joins, the folds). Sequence agreed: 1 timing,
    2 glides / liquids, 3 fricatives, 4 nasals, 5 joins (Fable first), 6 folds (Fable first). Render script for the
    user's songs: typed text through `lyrics.parse` → `score.build` → `score.pitch_command` → `score.ear` (2 passes),
    one gain for the whole song (an original 4-line poem + a test line; no singer material).
    - **Step 1, timing: nothing to change.** Measured properly (span from half-closed to half-open against the 48
      recordings' label medians) our consonants are near the singers' (l 104 vs 100 / 135, w 137 vs 118, n 109 vs
      77 / 101); `typed`'s "glides get a third" compared holds with labels. Only s is squeezed on short notes (96 vs 160).
    - **Step 2 (`runs/st2`), in `body.json`:** `SPEAKER_WLIP=0.25`, `SPEAKER_VELAR2=1` (R43's calibrations),
      `SPEAKER_LAREA=0.25` (new, g_cons: l's open area). Bench w 22.6 → 11.9 dB, l −2.3, ng −3.2. User: "better, not by a
      lot, but definitely improves intelligibility".
    - **Step 3 (`runs/st3`), in `body.json`:** `V2_JET=0.6`, `V2_JAQ=0.8`, `V2_JLAB=40` (new: a free jet leaving at the
      lip edge, blended by the lip opening's narrowness; f had no working source); `V2_NOISE_HI` switch (default 10 kHz).
      Bench fricatives −2.4 dB (f −8.3, s −2.9). User: "a bit better", "a bit clicky", "the S's quiet down the vowel
      hum". **Found: our fricative spectra rise with frequency** (s +23 dB over the men above 12 kHz and 9 dB short at
      4-8; sh +26-38 over above 8 kHz; f 10-17 over above 4 kHz): the noise is injected at the teeth edge and radiated;
      the front cavity does not shape it. Gate re-recorded; green.
    **Next:** the fricative source. **Fable is no longer available (user, 2026-11-17):** Opus designs and builds, no
    consults. Design written: `runs/st3b/note.md` (placement by exit-to-incisor distance, Strouhal-scaled source falling
    above f_c = 0.15 v/d, one law with three gains fitted on 1-12 kHz levels, a frozen-shape filter probe first, the
    band / centroid / atlas / click tests and what to listen for); waits for the user's go; then step 4 (nasals).
35. **CHIMERA beside v2 (`runs/cx1`, Opus 5.5, 2026-11-17; user: "compare ... see what ours does better").** CHIMERA
    (jamesondh/chimera-vocal-synth, MIT, Rust, prescribed glottal pulse) driven by `tools/cxrun` (clone it to
    /home/claude/ref/chimera, `cargo build --release` there, then build cxrun with `CARGO_TARGET_DIR` pointing at its
    target) and scored by `prototype/cx_probe.py` on our bench / atlas / band / click yardsticks (probe checked: its phone
    times and pitch, the bench's own numbers, the men's M4 centroids).
    Result:
    - Lines: CHIMERA gap +2.1 dB, ours +2.8.
    - Alone: both pass 28 / 38.
    - Ours better: stops, vowels alone.
    - CHIMERA better: nasals (+0.4 vs +2.8 in lines), liquids / glides in lines (l 8.4 vs 15.2), fricative shapes (it
      falls, its peaks low), clicks (0.88 / s vs ours 2.30, men 0.73).
    Takes:
    - st3b confirmed.
    - **New, before step 4:** test the momentum form (state L·U) and the exact kinetic-loss solve against our clicks
      (ours sit at vowel ends).
    - Step 4: its velum / nasal losses first.
    - Step 5: its gesture dynamics as the joins' model.
    No answer to aspiration's × 9; its Ishizaka walls were already rejected (`runs/wl`).
    Listening file `renders/cx/cx_listen_pairs.mp3` (ours then CHIMERA, four lines). Waits for the user's ear and go.
36. **Plan revision 12 (user "go", 2026-11-17): clean engine first** (`research/PLAN.md` §5):
    - The steps: C1 click causes → C2 fix at the causes → C3 the fricative source (st3b) → 4 nasals → 5 joins → 6 folds.
    - One pass mark per step, written first. No Fable.
    - **C1 done (`runs/clk`, measurement only):** 79 of 81 bench clicks come from the noise sources.
      - The jet noise makes 60, 49 of them while a stop closes or opens: v2 has no implosion taper or rise limit (VTL has both).
      - The aspiration makes 19, at the edges of s, k, t, p.
      - The flow solve, closures, folds and velum make 2: CHIMERA's flow methods are not needed for the clicks.
    - **Next, C2 (waits for the user's go):** the noise sources' gating (st3b part 4, aspiration too), judged by clicks
      ≤ 1.0 / s, nothing else > 1 dB worse, and the ear: cleaner, not softer.
37. **C2, the noise gating (`runs/c2`): pass mark NOT met.**
    - The code is in `v2.py` behind `V2_GATE` (default off, sound print unchanged).
    - Clicks: 2.30 → 1.68 / s (GATE=1) or 1.46 (+ VTL's lower taper, `V2_GATE_LO=0.15`); the mark was ≤ 1.0.
    - k gets about 3 dB worse in every variant (cause not found). The lower taper costs s / f 1.3-1.7 dB.
    - The vowel-end implosion clicks mostly went.
    - **The rest: jet noise chopped by each glottal pulse during voiced closings** (37 of 52 with the voice on, 24 in
      pitch-period trains). Candidates: the source law (critical Reynolds number, part of C3) and / or our closings'
      speed (step 5).
    - The listening file is `renders/cx/c2_listen.mp3` (as built / GATE=1 / + LO, four lines).
    - The user decides.
38. **The user's ear on C2 (2026-11-17):**
    - "the third option was always best": fewer clicks and artifacts, more organic and intelligible; s / sh a bit
      muffled.
    - Now the default in `body.json` (`V2_GATE=1`, `V2_GATE_LO=0.15`); gate re-recorded, green.
    - **New request, the pops:** `runs/pop` measured them (`pop_probe.py`). CHIMERA's p t k releases carry a
      low-band thump 8-20 dB stronger than ours; our b d g are louder than its.
    - Plan: C4 (releases) after C3, measuring the oral pressure in the closure and the opening rate first.
    - The men's label-based release measure is unusable (NUS labels end inside the voicing).
    - **Next: C3, the fricative source (`runs/st3b`)**, plus the critical-Reynolds noise law and clicks ≤ 1.0 / s as a
      pass mark.
39. **C3 step 0 (`runs/c3`, `fric_probe.py`, a frequency-domain filter probe on the plan's frozen shapes): the
    geometry fails.**
    - The incisors are not in the area function, only the source's position. s's exit is 0.12 cm behind them; s and sh
      have lips at 5 cm² unrounded; f has a 1.6 cm lip tube. So there is no front-cavity peak for any source position.
    - In the probe, an incisor gap of 0.15-0.3 cm², a space of 0.4-0.8 cm behind the teeth and lips of 1-2 cm² make s
      men-like (centroid 5.9-7.0 kHz, men 6.5).
    - Needs measured geometry (st3b part 2). Sources: the Dresden dataset (s3 host), Narayanan et al. 1995 (paywalled:
      the user could upload the PDF), the Ruthven masks if they hold fricatives.
    - Waits for the user.
40. **C3 built (`runs/c3`), behind switches, default off. Waits for the user's ear** (`renders/cx/c3_listen.mp3`).
    - Settings: `SPEAKER_FRONT=1` (the Dresden man's measured s / sh fronts), `V2_SRC=1` (Strouhal-corner source,
      continuous obstacle position), `V2_JET=0.92`, `V2_JAQ=1.9`.
    - Results: s and th pass the atlas (s 10.5 → 8.0, th 9.9 → 9.1); sh 10.2 → 8.3 (its top 12-20 kHz +17 dB: the 1D
      limit).
    - Clicks 0.87 / s (met); bench all −0.18 dB, fricatives −1.1 dB.
    - Open: f's geometry; the voiced fricatives' noise (z / v, lost with C2's instant fall); sh's top.
    - **numba caches module globals: pass switches read inside `run` as arguments.**
41. **C3 kept (the user's ear 2026-11-17: "the second version is clearly better").**
    - Now the default in `body.json`: `V2_SRC=1`, `SPEAKER_FRONT=1`, `V2_JET=0.92`, `V2_JAQ=1.9`. Gate re-recorded,
      green.
    - **The user's worst line:** "Give me the moon and the cold night" (the `moon` line), "the most unintelligible
      sentence ... sounds like maybe the formants swapping quite chaotically". It is dense: v, dh × 2, m, n × 3, l, k,
      d, t at 0.35 s per syllable, so it holds our open weak spots (voiced fricatives without noise, nasals, l).
    - Next: a phone-by-phone diagnosis of that line (measurement), then the fix in its order.

42. **d8 (`runs/d8`): the nasal murmur's cause is our hand-picked nose. A measured nose is behind `V2_NOSE=dang`,
    default off. Waits for the user's ear** (`renders/d8/*_{1_now,2_measured_nose}.wav`).
    - `nose_tf.py`: our network in the frequency domain (agrees with v2 frozen within 1-4 dB).
    - Not the cause: the port size, the mouth side branch, the loss.
    - d7's "as bright as a vowel" was inflated by our weak iy vowel. Measure the murmur re a following aa.
    - The fix: Dang & Honda s1 areas and sinuses (via VTL) with Dang's circumferences. Murmur re aa error 5.6 → 1.5 dB.
      m atlas distance in i-m-i 19.3 → 12.6. Bench −0.27 dB, nasals −0.83. Moon-line nasal F1 jumps 165 → 82 Hz.
    - Left: our nasal resonances are 30-60 Hz wide (the men's 126-424 Hz). 2-5 kHz still bright on the bench.

43. **d9 (`runs/d9`): the wobble after consonants is the folds' pitch. The measured nose is now the default; gate
    re-recorded.**
    - After fricatives our F0 runs −1.7 → +3.5 st within 30 ms (men 0.7 st), with F1 500 Hz off for 30-50 ms
      (`after_probe.py`).
    - Per glottal cycle, no ear (`d9_cycles.py`): the pitch sags 3-13 st whenever the folds stop colliding (abduction)
      or the tract narrows (oral pressure / load). Each cause is about half.
    - Next: plan step 6, the folds. First measure the pitch sensitivities against human values, then fix the folds.

44. **d10 (`runs/d10`, `d10_sens.py`): the folds' pitch sensitivities.**
    - Pressure: human-like (3.9 Hz per cmH2O; human 2-4).
    - Narrowed tract: about 20× too sensitive. A 0.1 cm² lip gives −3.7 st where pressure alone gives −0.2. At
      0.05 cm² the folds jump +8.7 st: acoustic entrainment of light folds.
    - Gap: they stop by adduction 0.8, so the onset / offset cycles are transients.
    - Pass marks for step 2 are in the note. Candidates: body-cover (Story & Titze 1995 + Titze & Story 2002 rules)
      or IF72 with tissue values.

45. **d11 (`runs/d11`): the body-cover fold (`V2_FOLD=bc`, probe switch) fails d10's pass marks.** It is worse when
    the mouth narrows (+4.8 st at 0.1 cm², +13.7 at 0.05) and below the human pressure sensitivity (1.2 Hz per cmH2O).
    - Both folds lose the pitch when they stop colliding under a narrowed tract. VTL's wall damping halves it.
    - The fold is now a parameter array passed to `run` (IF72 default, sound print unchanged).
    - Open:
      - the glottal air forces in the non-colliding regime
      - the walls' damping (measured values)
      - the men's voice-onset timing against the mouth's opening

46. **d12 (`runs/d12`): Titze 2002 pressures (`V2_GPRESS=titze`, probe) do not cure it.** The runaway follows
    collision: while the folds close every cycle the pitch holds within 1-3 st; once they stop, the narrowed tract's
    resonance captures them (+6 to +13 st). People phonate through a 2.5 mm straw (0.05 cm²) without this.
    - Next: rebuild the in-vivo straw case (Radolf et al. 2013; Horáček; Titze 2009) number by number.

47. **d13 (`runs/d13`, `straw_probe.py`): two body faults found by rebuilding the in-vivo straw case. Both are
    switches, default off; they wait for the user's ear** (`renders/d13/*_{1_now,2_fixed}.wav`).
    - **Bug:** the exit kinetic loss is charged twice at the lips and nostrils (contractions already telescope to it):
      `V2_RADKIN=0` charges it once.
    - **Rest gap:** the folds rest 0.05 cm² open (IF72 default); `V2_AADD=0` rests them closed. Then the straw matches
      the people (Ptrans 1044 vs 910 Pa, flow 125 vs ~120, collision kept).
    - Results: the pitch no longer jumps under a narrowed mouth. Bench −0.63 dB (stops −2.5, vowels −0.9).
      Fricatives +1.4 and f +7.5, because their noise levels were fitted with the bug; re-fit after the ear.

48. **d14-d16: the "alien" consonant leaps are the fast ear.**
    - d14: note glides were not it (user).
    - d15: measured against real words. Leaps inside voiceless consonants: 40 % above +3 st (men 6 %). "down"'s aw has
      no F2 glide (men 1500-1700 → 750-1150; ours flat ~1050). The plan reopens the mouth between t → d and t → l
      (~70 ms).
    - d16: with the ear off the folds hold through "gent-ly". The declared ear (50 ms, ×1.25 per pass) turns tracker
      misreadings into +6 to +14 st spikes. `SPEAKER_EAR_HUMAN=1` (d5) brings the bench to 5 % (men 6 %), moon leaps
      24 → 2, accuracy kept.
    - Waits for the user's ear: `renders/d16/*_{1_fixes,2_fixes_slow_ear}.wav`.
    - GTSinger English fetched and indexed (`gts.py`; DATA D3).
49. **d24-d27 (2026-11-19, the overnight run): switches, all off by default; the recommended set for listening:**
    `V2_RADKIN=0 V2_AADD=0 SPEAKER_EAR_HUMAN=1 SPEAKER_LOCUS=1 V2_EXP=3 SPEAKER_NVN=1 SPEAKER_VSET=low2 SPEAKER_VELTIP=1
    SPEAKER_GL_PEAK=0 SPEAKER_GL_READD=0.07 V2_GJET=1 SPEAKER_GLIDE_LIB=3 V2_JLAB=3.2 SPEAKER_R_AFTER_C=0.043 SPEAKER_DARKL=1`.
    d24 glottis open at the release; d25 the glottal jet by the fricatives' law (vowel HNR 24.7 dB, men 24.3); d26 r after
    a consonant; d27 the word bench (`d27_bench.py`, 41 words vs library men: 3.24 -> 2.77), vowels refitted at F0 <= 180 Hz
    with measured lip openings (Dresden MRI) and through the engine, diphthong ends from open syllables, w labial-velar,
    f level, dark coda l. Open (runs/d27/note.md): h 18-25 dB weak at a glottal source with the right spectrum, its audible
    part is the epilarynx jet, too bright (every jet's source spectrum is flat above fc after radiation); coda nasals barely
    pull the vowel's end (home -> hone?); nasal murmur formants; v / dh too voiced; VOT by place; w 5-8 dB quiet.

50. **2026-11-19 10:08, the user's ear on set I: "improved a whole lot"; "sweet" still sounds like "sleet"; "the" sounds
    the same in I and K.** Next (`research/SESSION_2026-11-18_19.md` §7): make set I the defaults (gate re-record), then
    sweet / sleet (the s -> w transition), home / hone, a verdict on J (brightness), h. Switch sets: `sets/*.env`.

51. **2026-11-19: set I is the default** (`prototype/body.json`, one entry per switch with kind / since / why; the user's
    ear approved it 10:08). `V2_EXP` 12 -> 3, `SPEAKER_GL_READD` 0.055 -> 0.07, `V2_JLAB` 40 -> 3.2; the rest new entries.
    Plans with no environment = plans with `sets/I.env` (hash-identical). Gate re-recorded; its held-vowel pitch at Q = 1
    is now 163.9 Hz (folds resting closed), was 160.9. `sets/I.env` still works (same values); J / K stay overrides.

52. **d28 (`runs/d28`): "sweet" -> "sleet", two switches, off, waiting for the ear** (`renders/d28/listen/*.mp3`).
    - `SPEAKER_FRONT_SHARE=1`: the s's measured front (C3) yields to later gestures as the tongue plan does; it had kept
      an l-like 0.1-0.2 cm^2 channel behind the w's rounded lips in "sweet".
    - `SPEAKER_LIPAHEAD=1`: look-ahead lip rounding for w through the lip-free consonants before it (men's s before w falls
      1060 Hz; ours 100-360 -> 410-640). Protrusion left out: it moves the engine's jet to a palatal cell (one-cell jet pick).
    - Set FL = I + both (`sets/FL.env`).

53. **d29 (`runs/d29`, long run): "sweet" -> "sleet" (FL still "sleet").** The men's cue is the s's end: s centroid before
    w 3700 Hz spoken / 4284 sung, before l 4721 / 5402 (cv 0.76 alone, spoken n 291); ours 4600-5340. Our rounding only
    narrowed the lips, which raises an s; protrusion lowers it. Switches (off): `V2_JTOL` (engine: jet at the front-most
    near-equal constriction), `SPEAKER_LIPAHEAD=2` (rounding with protrusion through the s), `SPEAKER_GLIDE_LIB=5/8/11`
    (w with protrusion 0.5/0.8/1.1 cm, d29_wprot), `SPEAKER_WCOART=0.2` (w anticipates a front vowel; men's locus 0.25).
    Sets `P8` (sung-matched s, bench 2.75) and `P11` (spoken-matched, 2.76); I 2.77. Waiting for the ear:
    `renders/d29/listen/{sweet,sw,sells}_I_P8_P11.mp3`.

54. **2026-11-19 18:00: set P11 is the default** (`body.json`; the user's ear 15:45: P11 is the only "sweet" that
    "starts to stop sounding like sleet", in the word and in "she sells sweet wine"; P8 no better than I). New entries
    `SPEAKER_FRONT_SHARE=1`, `SPEAKER_LIPAHEAD=2`, `V2_JTOL=0.25`, `SPEAKER_WCOART=0.2`; `SPEAKER_GLIDE_LIB` 3 -> 11.
    Plans hash-identical to `sets/P11.env`; gate re-recorded. "sweet swans swim in sweet wine" still "sleet" (d30).
    Decision (user, 17:52): the woman's body (`V2_BODY=female`) waits until the man's voice is finished.

55. **d30 (`runs/d30`): the fitted w's have a dark-l tongue** (lower pharynx pinched to 0.14-0.19 cm^2, mouth wider than
    /u/'s) — the formant fit bought F1 that way. `d30_wu.py` refits w as /u/'s glide with an open pharynx: `w_u6o`
    (lips 0.19, protrusion 1.17). Set **U** (`sets/U.env`, with `SPEAKER_LIPAHEAD=3`: protrusion leads): "sweet"'s
    level contour like the sung men's; bench 2.81 vs 2.76, word-initial w 8-16 dB too quiet. Waiting for the ear:
    `renders/d30/listen/*_P11_then_U.mp3`. Open: narrow-lipped sonorants too quiet in the engine, or uu too front.

56. **d31 (`runs/d31`): "home" -> "hone".** The men's ow glides DOWN in F2 (sung before m 1138 -> 938); ours rose
    (938 -> 1100, the men's "-own" shape): d27's held-vowel engine pass flipped ow's targets. Our m murmur was brighter
    than the men's n (the tongue behind the closed lips holds that fronted ow end). `SPEAKER_OWN=1` (off; `sets/OWN.env`):
    ow refitted to the men's sung ow before non-coronals (`g_ow_d31.json`): "home" F2 -> 961, F1 606 -> 417, murmur dark
    (-14.9 / -12.0 dB; men -15.8 / -10.0). Bench 2.76 (= P11). Waiting for the ear: `renders/d31/listen/*_P11_then_OWN.mp3`
    ("row" moves too; D21). The other diphthongs are not flipped: ay / oy fine; ey and aw glide too little (d31 note).

57. **2026-11-19 21:55, the user's ear:** OWN "home way better now" -> `SPEAKER_OWN=1` is the default (body.json; gate
    re-recorded). Set U: "overall improvement for sure, but W gets into trouble when changing fast from another
    consonant"; "we" still sounds a little like "lee". U stays a set (not default) until those two are fixed.

58. **d32 (`runs/d32`, broad run, night of 2026-11-19).** (1) Narrow lips are linear acoustics, not an engine loss.
    (2) **Our uu / oo / every fitted w are front-pinched** (0.19 cm^2 3 cm behind the lips, the place of an l) where
    Story's MRI /u/ has a big front cavity and a velar constriction; `d32_shape.py` fits formants + MRI shape (uu_s0.3,
    w_sp1.1). (3) The MRI-shaped w (W11) transitions smoothly (an earlier "jump" was a tracker artefact, corrected);
    its F3 is low (~2000-2080 vs the men's ~2400) and it loses "sweet"'s s darkening. `SPEAKER_W_AREA` (area-function
    transitions for w, off) changes little. Ear check: `renders/d32/listen/*_D_then_W11A.mp3`. (4) The default "we" w matches the men (formants, release
    speed ~40 ms vs 35). (5) h 20 dB quiet: slow glottal jet, the 0.30 cm^2 epilarynx; aperture alone gains ~4 dB.
    (6) aw matches the sung men; ey glides too little but the tongue cannot reach the men's F2 2048.
    (7) Story's MRI /u/ has F3 2084 in our engine (the /u/-shaped w's low F3 is the shape's); his /i/ reaches F2 1992,
    so ey's ceiling is our tongue's reach. Sets W11A (MRI w) and US (MRI uu + w) wait for the ear (`renders/d32/listen`);
    bench W11A 2.79 (defaults 2.76). Next for w: a shape prior from w itself (USC rtMRI, D7), not /u/.
    New switches, all off: `SPEAKER_USHAPE`(_W, _U), `SPEAKER_H_ADD`, `SPEAKER_W_REL`, `SPEAKER_W_AREA`. Defaults unchanged since 57.

59. **2026-11-20 20:07, the user's ear on the d32 A/B sets: "the B ... is an obvious improvement"** -> set US is the
    default (body.json: `SPEAKER_USHAPE=1`, `SPEAKER_USHAPE_W=w_sp1.1`, `SPEAKER_USHAPE_U=uu_s0.3c`,
    `SPEAKER_W_AREA=1`; plans identical to `sets/US.env`; gate re-recorded). Regressions heard, to fix next:
    - "sweet" sounds like **"kweet"** in "sweet swans swim in sweet wine" (a k-like event between s and w; suspect the
      new w's velar constriction taking the jet as the s releases (V2_JTOL picks among near-equal constrictions),
      and the s no longer darkening (5146 Hz at its end)).
    - the **l of "cold"** in "Give me the moon and the cold night" is weak.

60. **d33 (`runs/d33`, intelligibility run, 2026-11-20 evening).** New: an ASR intelligibility meter (`asr.py`,
    `asr_suite.py`: Whisper small.en, 14 sung lines; US 0.662 word accuracy; its errors match the user's ear).
    `SPEAKER_STOPSON=1` (off; set SO): stop + r/l/w/y clusters keep their measured holds (were cut to 20 ms): suite
    0.670, the pangram 0.56 -> 1.00; exposes the w's "kw" after t ("Twinkle" -> "Quinto"). The MRI-shaped w is a large
    win over the old w on w-lines (0.51 vs 0.28; old: "we will row" -> "Leelalorola"). Its F3 stays ~2000 in every refit
    (structural in our anatomy; needs measured w shapes). **Top engine item: voiceless stops have ~no release breath
    (p t k bursts 35-55 dB below the men's) and h is 20 dB quiet — one cause: D25's glottal-jet law gives the wide
    steady jet ~20 dB too little relative to vowel breathiness; LeTalker x9 had the level but a 6 kHz spectrum.**
    Listening: `renders/asr/listen/{n0,n7,n2,n1}_US_then_SO.mp3`.

61. **2026-11-21 02:07, the user's ear on SO: "an improvement"** -> `SPEAKER_STOPSON=1` is the default (gate
    re-recorded). Issues heard: l of "lazy" weak ("lady bug"), "jumps" ~ "junks" (m p -> n k: labial place again, as
    "home" -> "hone"), "Bright summer fields of yellow grain": "fields of yellow" an unintelligible wobble, "grace" ~
    "Greece", "how" ~ "w-eh", "twinkle twinkle" ~ "twin pill twin pill", "wonder" ~ "winder".
    **Scope (user, 02:08): the end goal is an engine that sings anything, male or female, in all ranges and with
    various formants / voice colours — not only the listed words.** A ~7 h run follows (d34+).

62. **d34 (`runs/d34`, the 7 h breadth run, 2026-11-21 02:10-): range, breath noise, voices, colours.**
    Defaults changed (body.json, gate re-recorded):
    - `SPEAKER_EAR_HI_K=1.5`: the ear's pitch tracker spans the notes it sings (callers passed 70-400 Hz). This was the
      "high-pitch ceiling": male held "ma" now A1-C5 within 60 cents (was F2-E4; C2 was -574 cents, G4 +607), female
      D3-E5 (was to E4). n3 at C4 ASR 0.62 -> 1.00.
    - `V2_GJRE=1200`, `V2_GJT=8`: a glottal jet above the critical Reynolds number (h, aspiration) is fully turbulent;
      D25's vowel-calibrated law x (1 + 8 (1 - (1200/Re)^2)). GJT fitted to the men's p/t/k aspiration (-19.7 dB, n 135;
      ours -25 -> -19.2). h -30 -> -14 dB, vowel HNR unchanged, ASR suite 0.670 -> 0.705.
    New (off unless set): `V2_VOICE` (continuous body 0 man .. 1 woman, `_T` / `_F` apart; `voices.json` bass .. soprano
    from Roers et al. 2009 fold lengths), colour knobs `V2_EPI_A`, `V2_LARYNX`, `SPEAKER_VIB_RATE/_SD`;
    `SPEAKER_OPEN_MODE=jaw` (resonance tuning by jaw opening, F2 kept); `V2_QB` (fold mass law, 1 = IF72);
    `V2_DIPLO` (dipole for jets leaving at the teeth line: t +6 dB); `V2_DIAG` (diagnostic: folds without acoustic
    pressure feedback). Fixed: the woman's teeth sat at the man's lip thickness; line renders never applied vibrato.
    Tools: `d34_range.py`, `d34_folds.py`, `d34_pitchacc.py`, `d34_ref_asr.py`, `d34_r.py`, `voices_demo.py`,
    `colours_demo.py`; `asr_suite.py` takes `SUITE_SHIFT`.
    **Main open problem: the soprano's pitch.** Suites: men 0.705, alto (+10 st) 0.628, soprano (+15) 0.350 (real altos
    0.8-0.9 with the same meter at those notes, `ref_asr.json`). Soprano pitch: 47 % of vowel frames within 50 cents,
    23 % more than 3 st off: under each vowel's F1 the folds lock, the ear pushes past and they jump to an upper mode
    (~2x). Removing the supraglottal acoustic pressure from the fold forces (V2_DIAG=2) removes the lock: it is the
    level-2 source-tract coupling (Titze 2008), too strong in our folds. Titze-Story mass law (QB 0) + more breath: in
    tune but voicing fails often. Next: a fold whose length / thickness / vibrating depth follow the pitch (Titze & Story
    2002 rules, archive/phys_glottis.ts_rules) with realistic phonation thresholds, then resonance tuning by the jaw.
    Rejected this run: `SPEAKER_EYN` (ey refit), a w with a back constriction and F3 2256 (heard as l again: "sleep",
    "Leelalorola"), longer r after stops, V2_GATE 2 + DIPLO on the suite (0.697).
    Listening: `renders/listen_d34/` (voices, range ladders, colours, breath A/B).
    **Later in d34 (defaults, body.json): resonance tuning by the jaw** — `SPEAKER_OPEN_MODE=jaw`, `SPEAKER_OPEN_JAW_MAX=2.0`,
    `SPEAKER_OPEN_K` 1.15 -> 1.35: soprano suite pitch within 50 c 0.47 -> 0.73 (> 3 st 0.23 -> 0.05), ASR 0.350 -> 0.452;
    alto and men unchanged; her held "ma" reaches G5. Listening: `renders/listen_d34/soprano_*_old_then_jaw.mp3`.
    **Bug fixed (default `SPEAKER_VLEAD=1`): a phrase-initial vowel was silent** (the voice starts ~0.25 s after t = 0;
    consonant onsets had a lead-in, vowels did not): 22 lines 0.622 -> 0.679 ("I love you", "Oh my darling").
    Also default: `SPEAKER_FLAP=1` (American flapping: "little", "lady"; 22 lines 0.679 -> 0.706) and `SPEAKER_SCLUST=1` (s + voiceless stop share one glottal opening: unaspirated, "stream"'s r heard).
    Rejected at the end: `SPEAKER_SCHWA=1` (0.706 -> 0.611).
    Meter: `asr_suite.py` `SUITE_SET=2` (8 public-domain lines; men 0.477) / `3` (all 22). `sing.py` sings anything.

63. **d35 (`runs/d35`, 2026-11-21 16:00-20:00): the wobble, the woman, the source.** The user (12:45): pitch wobble /
    jumps, worse up high; the woman "a womanly man"; "Amazing" -> "mazing". Found: the in-note hunting came from a
    STALE PITCH MAP (raw pitch +70..+250 cents off; the ear's large smoothed corrections hunted +-50 cents); the dives
    before voiceless consonants from the folds parting without cricothyroid tension; the woman's F1 too low / F2 too
    high vs real sung women; the source too pressed / bright. Defaults: pitch maps rebuilt, per voice type
    (`pitch_map_s<s>.json`), stamped with the body (`body_hash`, a warning when body.json changes: **rebuild maps after
    any body change**: `pitch_map2.py build`, `PM_BUILD=1 V2_VOICE=s ...`); `V2_ZIP` 0.03 (zipper closure, gate F0 at
    Q = 1 176.4); `V2_FEM_X` 0.89 / `V2_FEM_Y` 0.86 (her tract fitted to the library's sung women / men formant
    ratios); `V2_CTV` 1.0; `SPEAKER_EYN` 1; `V2_GWALL` 8. Rejected: the posterior leak for men (ASR) and the woman's
    chink at 0.035 / 0.012 (soprano ASR). Scores: men 22 lines 0.706 -> 0.725, soprano 0.436 -> 0.564 (pitch 0.73 ->
    0.87), alto ~0.61 (0.93). Tools: d35_wobble(_men).py, d35_pt.py, d35_source.py, d35_fratio.py, scratch/d35_*.
    Listening: `renders/listen_d35/`.
64. **d39 (`runs/d39`, 2026-11-23 12:38-, Opus 5.5): the click on the h, "words", planning steps 3-5.** The click on the h
    was in the defaults, not from d38's switches: `V2_GJT` 8 (d34) is stale since the geometric glottis (aspiration after
    p t k before open vowels 19 dB over the men; GJT 0 puts every context within ~5 dB); the h opened like an s (no
    breathy voice; `SPEAKER_H_ADD` 0.9 fitted to the singers' voicing through h); the tongue held the previous vowel
    through the h (`SPEAKER_VINPHASE=h`). "words" -> "wirth": the z had no hiss (`SPEAKER_VFRIC_ADD` 0.92 on
    `SPEAKER_VFRIC_SET=Z,ZH`, now possible with the geometric folds) and the d's tail squeezed it (`SPEAKER_HOMORG`:
    d / t hand over to their own z / s; same-place stop pairs are one closure). Also built, off: `SPEAKER_SONHOLD`
    (sonorants follow the vowel length, d38 cdur fits), `SPEAKER_VINPHASE=all` + `SPEAKER_VVIN` 0.28 (vowel moves with
    the onset; token-matched to the singers), `SPEAKER_LCLUS` (not in the candidate). Smooth meter 22 lines: D (G set)
    +0.065, E (+ VINPHASE all) +0.014; click flags on the listening lines A 32 -> D 3 / E 0. Defaults unchanged; the ear
    on `renders/listen_d39/*_A_C_D_E.mp3`; `sets/D39.env` = E. Tools: d39_hsing / hours / hvoice / coda / vvours / listen.
65. **d40 (`runs/d40`, 2026-11-23 22:07 - 2026-11-24, Opus 5.5): E default; "chwing"; vowel postures; organicity.** E (the
    d39 set) became the default by the user's ear. "Wing" -> "chwing": the typed-line renderer opened the glottis
    (PREBREATH) while the lungs rose from t = 0, so 150-250 ms of breath hissed through the w's lips before the voice
    (`SPEAKER_PREPHON`: folds first at a voiced start, the rise placed by the folds' own onset law). "Home ... range" ->
    "hung ... ring": our vowels are ~10 % more closed in F1 than the NUS men beyond a uniform 9 % size difference
    (`SPEAKER_VFIT40`: all postures refitted to their quality at our size, engine-corrected). Organicity (`d40_organic.py`,
    NUS men 1933 vowels vs ours): medians close, spread not — a third of the singers' notes are attacked from ~2.5 st
    below and slide up, others fall in from above, pitch wanders, notes ease off (-3.8 dB/s); ours start on the note, flat
    (`SPEAKER_ORGANIC`, 7 numbers fitted to the singers' quantiles incl. the vowel's first 120 ms; `SPEAKER_NDECAY` -3).
    All off; listening `renders/listen_d40/*_A_B_C.mp3`. Clarity rose with each (smooth +0.042 / +0.082 / +0.079,
    Whisper 0.560 -> 0.625).
66. **d41 (`runs/d41`, 2026-11-24, Opus 5.5): fixes + the start of gesture overlap.** B became the default. "home ->
    hung", "on -> round": D22's rule held the velum fully open between nasals (0.8 s of nasal vowels); `SPEAKER_NVN=2`
    makes the measured trough (+0.042 nats). The organic attack refitted by melodic step (rises 40 %, repeats 16 %, falls
    22 %). Gesture overlap: singers' vowels flow (F2 still moving ~70 ms after a consonant, bending ~110 ms before the
    next), ours plateau; slower consonants (`SPEAKER_SKIN`) matched it but cost -0.378 nats; a slow V-to-V move
    (`SPEAKER_VVO`, Ohman) did not produce it. Open: verify the measure before the next model. Listening
    `renders/listen_d41/*_A_B_C_D.mp3`.

67. **d42 (`runs/d42`, 2026-11-24, Opus 5.5): the harsh s / sh / h and the anTelope t.** NVN 2 and the organic attacks
    without wander became the default. Measured fricatives vs the NUS singers (`d42_fric.py`): the s 9 dB loud (a stale
    C3 calibration: d36's glottis made the vowels 6.6 dB quieter), sh / h / vowel tops flat to 16 kHz, the soprano's t
    burst bright above 11 kHz. Modelled: a second pole for the oral jet (V2_OPOLE), the glottal wall source refitted
    (V2_GWALL 1.4), the listener's radiation (V2_RADDIR). All off; listen_d42 A / B / C for the ear. Debts: z hiss,
    s front cavity, soprano front-tube resonance, f.

68. **d43 (`runs/d43`, 2026-11-25, Opus 5.5): the "its" click, "home" -> "hung", "range" -> "ring".** C of d42 became
    the default. The click: the t -> s hand-over let the vowel reopen the channel, and the incisors moved in 10 ms steps
    (SPEAKER_HANDOVER, V2_TEETHI). "hung / honk": the h after a nasal went silent (SPEAKER_H_ADDV 0.95, intervocalic h's
    smaller opening). "ring": the nose's coupling at the vowel's end (SPEAKER_VPSHIFT partial; the nose model open).
    All off; listen_d43 A / B / C for the ear.

69. **d44 (`runs/d44`, 2026-11-25, Opus 5.5): a learning run, no voice change.** C of d43 became the default. Built a
    corpus view + token tables + atlas over NUS, GTSinger (with the singer's paired speech), VocalSet, Libri, ours and
    VocalTractLab (installed, source cloned). Ranked gaps: the voice source (speech tilt), voiceless abduction timing,
    the h's level, the velum's contact margin, s / sh / f / v geometry, bursts / closures. rtMRI velum tracking not done.

70. **d45 (`runs/d45`, 2026-11-25, Opus 5.5): d44's fix batch.** Source fit: no change (d44's claim corrected).
    Glottis around voiceless consonants (SONVOICE, GL_READD 0.03), h as breathy voice via the posterior gap (PGAP 0.1,
    H_ADDV 0.8), velum contact margin 0.2, z / initial h refits under the gap. Whisper 0.580 -> 0.631, nats +0.117,
    clicks 10 -> 5. All off; listen_d45 A / B (men) for the ear.

71. **d46 (`runs/d46`, 2026-11-26, Opus 5.5): the unstable pitch.** d45's batch became the default. Note-holding and
    tuning meters (d46_pitch / d46_tune) vs NUS + GTSinger: our averages sit inside the singers'; the organic attacks
    (one 0.23 s decay) left short notes off pitch. SPEAKER_ORG_ARRIVE 0.5 (off) ties the decay to the note's length.
    listen_d46 A / B / C (men) for the ear.


72. **d47 (`runs/d47`, 2026-11-27, Opus 5.5): carry-over between notes.** Organic attacks off by the user's ear (B,
    default). Singers' note changes measured (`d47_trans.py`, NUS + GTSinger, 5 274 changes): falls 110 ms before the
    vowel, 45-55 ms; rises at the onset, 110-180 ms. SPEAKER_F0SHAPE2 (2nd-order per change, fitted in 3 passes) +
    SPEAKER_F0FRESH match timing / speed; falls' overshoot short; Whisper -0.07 on four lines. listen_d47 A / B (men).

73. **d48 (`runs/d48`, 2026-11-28, Opus 5.5): "its fleece", "hong ... ring".** The artifact is the f: the whole lip tube
    narrowed rang near 10 kHz (centroid 10.4 vs singers 6.7). SPEAKER_LDGEOM 0.5 (VTL's labiodental: lips under the
    incisors, 0.5 cm constriction) + V2_JLAB 1.5: f at the singers' level and shape, clarity level. Nasals: a phone
    recognizer hears our m / n right; ours-only: an l before the m of "home", rigid sinuses (V2_SINWALL ports VTL's
    walls), slow release, ng -> n. Ow refit (VFIT48) rejected. listen_d48 A / B / C (men).

74. **d49 (`runs/d49`, 2026-11-28, Opus 5.5): "hung", "its fleece".** C became the default. "home" -> "hung": d37's VOPEN
    loaded after d40's size fit and hid d40's ow1n / oo / oy0; SPEAKER_VOPEN_SKIP restores them (default; smooth +0.095,
    7 / 0 lines, Whisper +0.03). "its fleece": a dark s (SPEAKER_FRONT_K 0.65 fitted) and a 25-30 ms hole at the s -> f
    join from M11's cluster wait across articulators (SPEAKER_FFHAND halves it). listen_d49 A / B / C (men).

75. **d50 (`runs/d50`, 2026-11-28, Opus 5.5): hiss map, j, Old, hum.** The user's "too high hiss" is a top layer above
    16 kHz in every sound (glottal jet noise + voice pulse), not the s's middles / edges; the z is too voiced. The j
    was a closure with a sliver of noise: SPEAKER_AFFR (default; Whisper +0.033, clicks 5 -> 3). "Old": the posture
    path's F3 dip. Port position (V2_VPFRAC) not the hum's cause. listen_d50 A / B (men).

76. **d51 (`runs/d51`, 2026-11-28, Opus 5.5): all the open steps.** Our vowels next to nasals were fully oral (A1-P0),
    the singers' nasal through (SPEAKER_VNAS fitted, for the ear). Defaults: OWL ("Old"), VFHOLD (voiced fricatives' own
    lengths), XART 2 (recoverability timing for the s -> f join), GPOLE3 (steeper glottal noise: h, top layer):
    Whisper 0.600 -> 0.699. Two-sinus nose (V2_SINUS=ms) improves the murmur's shape, not the meters: for the ear.
    listen_d51 A / B / C / D (men).