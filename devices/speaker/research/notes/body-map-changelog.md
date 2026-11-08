# Body map — change log (moved out of BODY-MAP.md on 2026-11-05)

- 2026-11-04: created from the code and today's measurements (M14 seal, M15 ringing, rs3 velum, ear check).
- 2026-11-04: knowledge layer added: 12 node files populated from all research notes since 2026-11-01 (anatomy audit,
  S1-S2, Stage A / B, Phase M / G, slice 1, M4-M15, Routines), with data sources, status and discoveries.
- 2026-11-04 (gap audit): listening log, parameter register (+ switches), data availability corrected.
- 2026-11-04 (full pass): engine-architecture read in full (S1-S2z, Stage A / B) and every remaining note; ~70 findings added to
  nodes; physics of hiss and burst; goal / acceptance (§7), shared functions (§8), recurring lessons (§9); couplings tagged
  measured / published / reasoned (§3); register extended to module internals and **all 67 checked values match the code**;
  hxoff / hxseal identified (deterministic renders).
- 2026-11-04 (completion pass, user: "not completely - you talked about a long review"): read in full what the first pass had
  skimmed — `notes/voice-research.md` (human layer added to 7 nodes; precedents and ceilings §10), `notes/performance-dynamics.md`, the
  Skipped / Compromised / Unverified sections of every audit, `audit-2026-11-01`, plan reviews, model-first plan, plan-G and slice-1
  steps, M5, control measurements, G-a diagnosis → new `map/open-items.md` (everything planned / unmet / compromised / unverified,
  with status); real-time budget alarm (~50× cost growth); register extended (audit hand-picked numbers, nose geometry); Jongman
  2000 found open.
- 2026-11-04 (what was left): **every numeric literal** in the 21 shipping modules read and classified (1 201; `map/code-literals.md`,
  rerun `prototype/code_literals.py`) — ~25 hand-picked numbers on the sound path added (per-note breath arch, perimeter slit,
  posterior gap, jet noise band 200 Hz-10 kHz, a duplicate 3.2 cm literal). **Six primary sources read first-hand**
  (`notes/sources-read-2026-11-04.md`): Jongman 2000 confirms M4 within 2 dB; Birkholz 2013's stop gestures (τ 15 ms → 92 ms) match
  our rtMRI 96 ms; Birkholz & Zhang 2025 radiate the voice bar with no tissue attenuation (shape fitted, level untested);
  Monson 2014 puts the 16 kHz octave ~−28 dB; Story & Vorperian 2018 give the female-body recipe; **Risse 2025 is ~600× slower
  than real time — the map's "100× faster" precedent was a 2026 talk, corrected.** The rest are paywalled / books (listed).
- 2026-11-04 (Stage K data, user: "don't make compromises … find a substitute"): every consonant-body gap checked
  (`notes/stage-k-data-2026-11-04.md`). USC 75 has **3D volumes** (35 men, 1.25 mm, held consonants incl. /l/, clench, yawn) besides
  the 2D video (all 75 downloaded): jaw, /l/, contexts, expansion and velum movement become measurable. Asked of the user:
  Westbury 1983, Kuehn & Moon 1998, Löfqvist & Yoshioka 1980 PDFs; any singing rtMRI.
- 2026-11-04 (paywalls substituted): Rothenberg 1968 for cavity expansion (our passive compliance ~1.0 ml/cmH₂O is in the
  measured range; active 6-10 ml missing); Ridouane et al. + Hoole & Bombien 2014 for glottal timing (our /st/ rule is wrong);
  Traser 2014 for the supine bias; velum closure force has no open substitute → rtMRI measurement.
- 2026-11-04: **Stage K plan drafted** (`notes/plan-stage-k-2026-11-04.md`): K0 measure (VocalTractLab edges first, jaw, expansion,
  velum, /l/ 3D, contexts, front cavity 3D) → K1 shape → K2 air → K3 sources → K4 > 5 kHz decision; criteria K-a…K-k.
- 2026-11-05 (stale-entry pass at the start of K0 continued): word judge 11-04 (ours 0.33) in 12 / 13; VocalTractLab
  marked "not a yardstick" in 12; USC holdings and M17 status in 08 / 12; Story & Vorperian marked read in 08; Stage K
  plan decisions marked answered.
- 2026-11-05 (M18, `notes/m18-rtmri-edges-2026-11-05.md`): **M17 invalid** (jaw share on an invalid measure; no audio → video
  offset: USC audio lags ~67 ms; velum patch could not follow a velum). New edge / intensity-deficit measures valid on
  sub004, fail the per-man checks in most men (jaw 12 / 23, velum 6, port 5) → no K0.2-K0.4 number enters the body.
  Routine 2: jaw from EMA, expansion from Rothenberg (published), rtMRI only for the velum bound — user decision. Nodes
  07 / 08 / 10 / 12, open-items updated.
- 2026-11-05 (M19, `notes/m19-mocha-jaw-2026-11-05.md`): jaw from EMA (MOCHA msak0, user upload): vowel and consonant jaw
  positions, share of closures 10-30 %, tip into closure 50 ms (vs M11 96 ms: open). Nodes 01 / 08 / 12, open-items.
- 2026-11-05 (M20, `notes/m20-tube-release-2026-11-05.md`): bench test of the release + per-sample singer record: clicks come from
  how closures are represented in time (volume path ahead of the gap at sealed releases; leak floor + per-chunk area
  changes in holds), not from the release physics. Node 09.
- 2026-11-05..08 (RUNS R1-R27, `notes/routine1-2-2026-11-07.md`): iteration 1 closed; method changed to two VTL benches
  (PLAN §5b); plan timing rebuilt from connected speech (R25) and smooth releases (R27) — both heard as better; velum
  vent found (R13); vowels vs NUS (R23); TADA read (D14). Nodes 01 / 07 / 08 / 09 / 10 / 11 / 13, parameters.
- 2026-11-08 (**full map audit and enforcement**, `notes/map-audit-2026-11-08.md`): the overview had stopped at ~R4 and nodes
  06-12 / registers at 11-04 although the 11-05..08 entry above says nodes were updated — they were not all. Overview, nodes
  01-13, parameters, open-items, code-literals brought up to the code and R1-R27; `PLAN.md` §4 status column now points to
  `BODY-MAP.md` §2. Stamps `Synced through: R27` + `prototype/map_check.py` (in `gate.py`) + required `- Map:` line in every
  run + `CONVENTIONS.md` paragraph + handoff step 4.
