# s7 — stop point S3 after 3b-3: why the woman's renders diverge, and what her folds can sing (Fable, 2026-11-12)

**Question.** `runs/b3` left three things: the woman's renders diverge while her folds are held open (read there as the
fold model's explicit step on the contact force); her folds stop at a pressure ceiling (350 Hz at 5.7 cmH2O); k. Which
part of the body diverges, is the ceiling hers or the model's, and what do the women's numbers look like on renders
that stay finite?

**Stage.** 3b, stop point S3. Decisions: plan revision 7 (`research/plan-2026-11-11.md`).

**How.** Nothing in the repo's body changed; gate green. Held shapes: `prototype/s7_probe.py` (makes its variants from
`v2.py`'s text in memory; outputs `held.txt`, `trace.txt`). The 64-phrase rows: `bench.py run` on a scratch copy of the
prototype with the three lines of `scratch.diff` behind switches (`V2_ASPLP`, `V2_BRANCH`, `S7_FREF`), all with the map,
the breath (5.7, s 1.0, cap 15) and two ear passes, `HB_EAR=0`. Pitch: `eval.json` (b2_eval's summaries, keys `s7*`);
by note and vowel type: `women_by_note.txt`. The rows' renders are not kept.

**Reading.** Sections 1-3; decisions in plan revision 7.

## 1. The divergences: three faults, none of them the folds' contact force

| # | where | what happens | seen | the repair tested |
|---|---|---|---|---|
| 1 | the breath noise at the glottis (`v2.run`, the aspiration source) | The noise is a flow, (Re² − Re_c²) × noise, moved from the trachea into the tract, with Re read from the glottal flow of the same sample. When the noise flow is negative and more than about half the glottal flow, it raises the pressure drop, which raises the flow, which raises Re²: the flow grows 12 % per sample (`trace.txt`: 700 → 2600 → 10⁶ cm³/s while the folds still sit at 0.003 cm; they are thrown apart afterwards). At `V2_ASP` 9 the noise flow in her h on aa is 9-14 % of the flow (sd), about twice the man's share (5-8 %). | h, s, sh, t (`b3`'s 11-13 blown renders of 64). MPOL 11 p02 at 3.21 s reproduced; with the repair none of her 64 is non-finite (one crest of 24). Held aa + h on her body diverges at 8, 10, 12.5 cmH2O; at `V2_ASP` 1 never (to 15) | Re from the glottal flow low-passed at 500 Hz — the smoothing the jet speed already has (Birkholz 2014); no new number |
| 2 | the tract cell where the piriform fossae join (cell 5) | The side branches' inertance is built once, from the tract's first frame. When that cell narrows (0.14 cm², ow → k on a k-opened vowel) its volume shrinks and the branch edges do not slow down: the cell's own resonance passes the explicit step's limit (ω dt ≈ 1.9 → > 2) and its pressure alternates and grows ×1.25 per sample; the pulse then throws the folds > 1 cm. | 1 of 256 women's renders at her pressures (MPOL 11 p06, k 1.15, at 2.035 s) | the tract cell's half of the branch inertance from its area now (as every tract edge has it): finite, crest 6.1 |
| 3 | the pitch command above the map's top (`score.pitch_command` + `ear`) | On a note the body cannot voice at that pressure the inversion extrapolates the row's end slope: command 12-40 kHz, tension Q 225 (the map was measured to Q 5.3). At that stiffness the folds' own explicit step does fail. | only in the what-if rows of § 3 (9-15 cmH2O): NJAT 15 p07 traced; 2-4 of 64 there | not tested: the command bounded by the map's own range |

`b3`'s reading (the explicit step on the hardening contact force) describes the last five samples, after the folds have
already been thrown past each other; in faults 1 and 2 the cause sits upstream.

**Held vowel with an h (0.4-0.7 s), `held.txt`:** her aa diverges at 8 and 12.5 cmH2O as it is, and is finite to 15 with
the smoothed source. What the smoothing does to the sound: the man's h −0.3 … −0.5 dB at 5.7 cmH2O (−1.7 at 12.5), a
voiced vowel unchanged below 5 kHz; her h at 5.7 falls 3-6 dB (it was already half-way into the runaway: flow sd 71 →
46 cm³/s). Her h on aa stands ~7 dB over the man's at 0.5-2 kHz at the same pressure (step 4's question, with
`V2_ASP`).

**The men, 64 phrases** (`b3_m0` = the row without the repairs):

| row | repairs | scoreboard vs `b3_m0` | failing | p90 | stop edges fit / test | non-finite |
|---|---|---|---|---|---|---|
| `b3_m0` | — | — | 3.0 % | 15.9 | 40.3 / 32.1 | 0 |
| `s7_m0` | 1 | −0.02 dB, no sound moves ≥ 0.3 | 3.0 % | 15.8 | 40.4 / 31.6 | 0 |
| `s7b_m0` | 1 + 2 | −0.02 dB (classes −0.12 … +0.04), no sound moves ≥ 0.3 | 3.0 % | 15.9 | 40.2 / 31.5 | 0 |
| `s7_mk120` | 1, k 1.20 | ±0.01 vs `s7_m0`; 2 of 488 targets move | 2.7 % | 16.2 | — | 0 |

## 2. The women on renders that stay finite (her rule: breath rising above 312 Hz)

| row | repairs | k | failing (fit / test) | silent of 425 | vowel distance fit / test, dB | gap to the women, all / vowels | non-finite |
|---|---|---|---|---|---|---|---|
| `b3_w0` (Opus) | — | off | 24.7 % (26.6 / 22.7) | 97 | — | — | 2 (+ 9 squashed) |
| `s7_w0` | 1 | off | 20.0 % (18.9 / 21.2) | 74 | 11.90 / 14.40 | +3.5 / +2.9 | 0 |
| `s7_wk115` | 1 | 1.15 | 17.6 % (18.9 / 16.3) | 60 | 11.60 / 13.83 | — | 1 (fault 2) |
| `s7b_wk115` | 1 + 2 | 1.15 | 16.2 % (16.2 / 16.3) | 52 | — | +3.2 / +2.3 | 0 |
| `s7_wk120` | 1 | 1.20 | 14.4 % (14.0 / 14.8) | 45 | 11.43 / 13.54 | +2.9 / +1.9 | 0 |

By note and vowel type, `s7_w0` (close = iy ih uw uh):

| note | close vowels: n, failing | the others: n, failing |
|---|---|---|
| < 300 Hz | 41, 12 % | 105, 5 % |
| 300-350 | 35, 54 % | 93, 8 % |
| 350-400 | 16, 50 % | 60, 12 % |
| 400-450 | 17, 100 % | 42, 14 % |
| ≥ 450 | 6, 100 % | 10, 50 % |

- **Most of her silence is the F0-F1 lock after all**: 49 of the 74 silent vowels are close vowels above 300 Hz (74 such
  vowels in the set). S1's reading stands; `b3`'s "mostly not the lock" was the blown renders.
- **The opening works on the lock but too little at her pressures**: failing 20.0 → 17.6 → 14.4 % at k 1.15 / 1.20, the
  vowel distance falling with it; lowest at the bound. The close vowels at 300-350 Hz do not move (19 → 16 silent at
  1.15): their F1 is already 1.15 × the note. The female map says why: at 5.7 cmH2O ii stops at 254 Hz = 0.69 × its F1
  (0.80 at 7.5, 0.86 at 10, 0.93 at 15), so at her breath the lock would need k 1.25-1.45.
- **The ceiling costs the open vowels a few points** (5 % failing under 300 Hz, 8-14 % from 300 to 450).

## 3. Whose ceiling

- The two pitch maps are the same in Hz: Q = 1 gives 168 Hz (man) and 174 Hz (woman); at 5.7 cmH2O aa tops at 328 and
  351 Hz, at 7.5 at 442 and 472. Step 1b scaled her folds' masses and stiffnesses both with length, which leaves their
  pitch where the man's is. People's folds are higher by the length ratio (Titze 1989: 1.6, with a second factor 1.2).
- So the man's ceiling at 5.7 cmH2O is 1.7 × his reference note (195 Hz) and hers 1.12 × her reference (312 Hz).
- Against people (Titze 1992: threshold = 0.14 + 0.06 (F0 / F0s)² kPa, F0s 120 Hz men, 190 Hz women): a woman needs 3.5
  cmH2O at 350 Hz, a man 6.6; our folds, in either body, 5.7. At 470 Hz: 5.2 / 10.9 / ours 7.5. **Her model folds have a
  man's threshold, a little eased.** The ceiling is the model's scaling, not a woman's and not the breath's floor.

**What-if: her breath counted from her folds' own pitch.** The breath's reference is the men's median note, 195 Hz, i.e.
tension Q 1.13 on the man's folds. The same tension on her folds as built is 195 × 180.3 / 173 = 203 Hz, not 312. With
the breath rising above 203 Hz (9-15 cmH2O on her notes; `S7_FREF=203`; no number fitted):

| row | repairs | k | failing (fit / test) | silent | gap to the women: all / test / vowel / nasal | non-finite |
|---|---|---|---|---|---|---|
| `s7b_wref` | 1 + 2 | off | 19.3 % (16.2 / 22.7) | 61 | +2.1 / +2.4 / −0.6 / +2.7 | 4 (fault 3 on the one traced) |
| `s7b_wrefk115` | 1 + 2 | 1.15 | **11.1 %** (10.4 / 11.8) | 27 | **+1.7** / +1.9 / −1.1 / +2.4 | 2 |

- Pressure alone does not release the lock (close vowels above 300 Hz: 46-76 % failing, as before) but it cures the open
  vowels (300-400 Hz: 5 %); **pressure and the opening together** bring the close vowels at 300-400 Hz to 9-12 %.
  What is left sits on close vowels at 400 Hz and above (13 of 17 at 400-450) and in the two diverged renders.
- Her overall gap to the women falls from +3.5 to +1.7 dB (the men's own gap is +2.4), the test songs more than the fit
  songs; nasals get worse by 1.5 dB (the breath's effect on nasals, as on the men: step 5).

## How the predictions fared
**Prediction** lines, each written before its rows:
- Repair 1: women 0 non-finite — held on `s7_w0` and `s7_wk120`, **missed on `s7_wk115`** (fault 2, found by it).
  Men within ±0.1 dB, failing ≤ 4 %, stop edges 32 ± 2 — held.
- Women, repair 1, k off: failing 13-17 % — **missed (20.0 %)**. I took `b3`'s clean-phrase rate as the whole; the blown
  phrases were not a random sample of her vowels. Under 300 Hz ≤ 5 % — missed by little (6.8 %); above 300 Hz ≥ 25 % —
  held (26.9 %).
- Both repairs: 0 non-finite — held at her pressures (`s7b_wk115`, `s7b_m0`), **missed in the what-if rows** (fault 3).
  `s7b_wk115` 17.6 ± 1 % — missed (16.2: the repaired phrase).
- What-if, k off: failing ≤ 18 % — missed (19.3). With k 1.15: ≤ 12 %, close vowels above 300 Hz under 30 % — held for
  the total (11.1 %); the close vowels hold to 400 Hz and miss above.

## Not done
- Faults 1 and 2 are tested as two lines in a scratch copy; the viscous and boundary-layer halves of the branch edge
  still use the first frame's area there. Fault 3 has no tested repair.
- The what-if rows' other diverged renders (PMAR 05 p04 at an s, PMAR 05 p07 at k → hh, PMAR 15 p06 at an ih onset)
  are not traced.
- The women's bands by note (`m1.py balance --women`) on any of these rows: not read.
- Sung pressures of women against pitch: not read (only the threshold formula).

## Sources
- Titze 1989, "Physiologic and acoustic differences between male and female voices", JASA 85: 1699-1707 (the length
  ratio 1.6, a second factor 1.2).
- Titze 1992, "Phonation threshold pressure: a missing link in glottal aerodynamics", JASA 91: 2926-2935 (the
  threshold formula; F0s 120 / 190 Hz).
- Zhang 2021, "Contribution of laryngeal size to differences between male and female voice production", JASA 150:
  4511 (not read; the first reading for the fold-scaling question).
- Birkholz 2014 (the 500 Hz smoothing of the jet speed, already in `v2.run`).
