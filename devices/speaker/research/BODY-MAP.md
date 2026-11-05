# Speaker — the body map (living document; started 2026-11-04)

**Rule (user, 2026-11-04 20:45 / 20:53):** "always keep a mental note of how the whole process works" … "every time something
new gets added or you make a discovery when building something, the map gets populated". This file is the overview; the
**knowledge lives in the node files `map/01..12`** (human physiology with sources, the data we hold, our model, a dated
discovery log, couplings, open questions); how to add: `map/README.md`.
Every proposal names where it sits on this map and which couplings it touches; every result updates the map (status,
couplings found). Routine 1 and 2 check it. If the map and the code disagree, the code is measured and the map fixed.

## 1. The chain (one body; arrows = what drives what)
```mermaid
flowchart LR
  subgraph CONTROL["Control (the singer's plan and reflexes, 100 Hz chunks)"]
    SCORE["score: notes, lyrics, gesture times"]
    EAR["ear: pitch + loudness reflexes"]
  end
  LUNGS["lungs: breath pressure Pl"] --> SUB["subglottal tree"]
  SUB --> GLOT["glottis: folds + posture (CT TA LCA IA PCA)"]
  GLOT --> TRACT["1D tract: pharynx, epilarynx, piriform, oral cavity"]
  TRACT --> LIPS["lips: radiation"]
  TRACT --> VEL["velum: port + membrane"] --> NOSE["nose + sinuses: radiation"]
  JAW["jaw (MISSING)"] -.-> TONGUE["tongue"] --> TRACT
  JAW -.-> LIPSHAPE["lip shape"] --> TRACT
  WALLS["yielding walls"] <--> TRACT
  TRACT -- "flow through narrow openings" --> JET["jet noise (stand-in law)"] --> TRACT
  GLOT -- "glottal flow" --> ASP["aspiration (stand-in)"] --> TRACT
  TRACT -- "pressure loads the folds" --> GLOT
  LIPS --> SOUND(("sound"))
  NOSE --> SOUND
  WALLS -. "voice bar (OFF)" .-> SOUND
  SOUND --> EAR
  SCORE --> LUNGS & GLOT & TONGUE & LIPSHAPE & VEL
  EAR --> LUNGS & GLOT
```

## 2. Parts: what each one is, what it reads, what it drives
| Part | State / physics | Reads | Drives | Status |
|---|---|---|---|---|
| Score | notes, phones, gesture envelopes (rtMRI speeds, singers' closure times), velum, abduction | lyrics, MIDI | every articulator target per chunk | partial: speech kinematics; overlay rules |
| Ear / reflexes | pitch reflex (130 ms delay), loudness loop (157 ms); integrate only on consonant-free stretches | radiated sound | CT command, breath pressure | built |
| Lungs | pressure source Pl (phrase onset 0.45 s) | score, loudness loop | subglottal pressure → everything downstream | built (no volume, no recoil) |
| Glottis | layered-cover folds (12 × 5), contact, posture from 5 muscles, ripple | Psub, Psupra (tract), posture | glottal flow = voice source; abduction at voiceless sounds | built; aspiration a stand-in |
| 1D tract | transmission line, 176.4 kHz, ~47 cells; losses (sqrt(f) to 8 kHz), Borda-Carnot at narrowings | areas per cell, flows | pressures / flows everywhere; back-pressure on the folds | built; valid < ~5 kHz |
| Contact (M14) | closed cells pass no flow, open continuously | true open area | pressure build-up behind closures | built, OFF |
| Walls | mass-spring-damper per cell (yield) | cell pressure | absorb volume; would radiate the voice bar | built; radiation OFF |
| Velum | port area + Dang drum-head membrane | score, pressures | nasal coupling, transvelar voice bar | membrane has no static support |
| Nose | nasal tract + sinuses, radiation | velum | nasal murmur | built; N1 high |
| Jet noise | statistical source, speed from 5 Hz mean flow, law ρv²(v/c) | flow through narrowings | hiss, part of bursts | stand-in; published: 500 Hz, v³√A, place colour |
| Tongue / lips | geometric outline → area function; virtual targets beyond the wall | score | all areas | built; no jaw; no /l/ side channels |
| Radiation | lips + nostrils (piston) | exit flows | the sound | built; no 3D above 5 kHz |

## 3. Couplings that matter
Tag: **[M]** measured in our body (with where), **[P]** published / measured on people, **[R]** reasoned from physics, not yet
measured here.
- **Tract ↔ folds** [M]: the vowel shape loads the folds and pulls the pitch (articulated glides swing pitch ~±130 c before
  feed-forward, Stage B); F1 crossing 2·F0 pulled F0 165 → 188 Hz (S3d); epilarynx width sets the feedback on the glottal
  flow (+10-16 dB MRI vs ≤ 2 dB wide tube, S2o) [P: Titze & Story 1997, Titze 2004/2008].
- **Breath ↔ pitch** [M]: +2 → +3.2 Hz/cmH₂O (S2e, S2z) [P: 0.5-6]; compensation in the singer.
- **Breath ↔ loudness / brightness** [M]: +7 dB per doubling of excess pressure (S2z) [P: 8-9]; brightening 0.24 dB/dB
  (S2x) [P: VocalSet 0.26].
- **Firmness ↔ breath** [P: Zhang 2015] [M: TA_SCHED keeps flow human; firm folds at slack CT period-double, S2s].
- **CT ↔ posture ↔ brightness** [M]: CT narrows the posterior gap (2.3 → 0.5 mm²), so high notes come out tighter and
  brighter (S2e); singers regulate by ear [P].
- **Constriction ↔ voicing** [M]: at /s/ the glottal drop collapses (0.11 cmH₂O) and voicing stops by itself (11-03 probe);
  a voiced constriction lowers F0 ~−130 c (/ð/, Stage B).
- **Closure → pressure → voicing** [M]: a sealed closure brings oral pressure to lung pressure (M14); voicing stops unless
  the cavity expands — expansion [P textbook / R], not built.
- **Closure pressure → velum membrane → nose** [M]: with a seal the membrane bulges 2-14 cm³ and vents into the nose (rs3).
  Any seal needs a supported velum [R].
- **Closure → release → jet + front cavity** [M]: built pressure + opening rate make the burst; a 5 Hz jet speed leaves it
  bare (M14); the front cavity rings at 14-18 kHz in the 1D tube (M15). Transient ∝ opening rate × √P [P: Massey].
- **Voiceless stops** [P: Löfqvist, Ridouane; M: M8]: abduction timing ↔ intraoral pressure ↔ aspiration (VOT).
- **Nasal → following oral stop** [M]: velum open into the stop vented the pressure (M8, 4.13 s) → VEL_SHUT; with the seal
  the nasal flow + membrane made the 4.13 s spike chain (rs1).
- **Jaw → tongue + lips** [P: rtMRI images; M10; EMA M19]: closures are made by jaw + tongue together; without the jaw the
  tongue moved ~10× too fast and ~4× too far (M10). The jaw does 10-30 % of a closure (M19, one man). Jaw not built.
- **Tongue / hyoid → larynx** [P]: intrinsic vowel pitch (+4-5 % for close vowels) comes from tongue / hyoid pull; ours is
  reversed (S3e). Not built.
- **Nasal coupling → pitch** [M]: coupling the nose changed per-note pitch errors (M6).
- **Control rate ↔ physics** [M]: 10 ms chunk steps made artefacts five times (wall flow, firmness, CT compensation, area
  path, releases); anything faster runs per sample inside the chunk.
- **Body size → everything** [R]: tract scaled for women, folds / subglottis / nose not (plan review 11-03b).

## 4. Each audible feature ← the parts that make it
| Feature | Made by |
|---|---|
| Pitch, vibrato | CT command, reflex, breath, tract load |
| Vowel colour | tract areas (tongue, lips, larynx height), losses, piriform |
| Loudness / brightness | breath, fold contact, epilarynx |
| Voice bar in b / d / g | folds + cavity expansion + wall / velum radiation |
| Stop burst | seal + pressure (lungs, glottis) + release rate (tongue, jaw, tissue) + front cavity + jet |
| Aspiration (t, p, k) | glottal abduction + glottal jet noise |
| Frication (s, sh, f, th) | narrow opening (tongue / lips, teeth) + jet law + colour by place + > 5 kHz acoustics |
| Nasal murmur | velum + nose |
| /l/, /r/ | tongue shape (side channels for /l/), transitions |
| Consonant edge softness | all of the above together (see `consonants-whole-view-2026-11-04.md`) |

## 5. Nodes
01 control · 02 ear · 03 breath · 04 folds · 05 lower tract · 06 acoustics · 07 walls · 08 articulators · 09 closures ·
10 velum / nose · 11 turbulence · 12 measures · 13 listening log · parameter register — files in `map/`.

## 5b. Constraints on the whole
- Real time in Max for Live on an Intel Mac (C++ port, Stage E): the 1D core at 176.4 kHz is the budget; full 3D is out;
  any added layer must fit. The offline prototype is ~40x slower than real time (numba) — real cost not yet measured in C++.
- Licence: VocalTractLab is GPL. **Not a yardstick any more (user 2026-11-04 22:53, after K0.1)**: read only to see how a
  published method was implemented; every criterion comes from real singers and MRI.

## 6. Change log of the map
- 2026-11-04: created from the code and today's measurements (M14 seal, M15 ringing, rs3 velum, ear check).
- 2026-11-04: knowledge layer added: 12 node files populated from all research notes since 2026-11-01 (anatomy audit,
  S1-S2, Stage A / B, Phase M / G, slice 1, M4-M15, Routines), with data sources, status and discoveries.
- 2026-11-04 (gap audit): listening log, parameter register (+ switches), data availability corrected.
- 2026-11-04 (full pass): engine-architecture read in full (S1-S2z, Stage A / B) and every remaining note; ~70 findings added to
  nodes; physics of hiss and burst; goal / acceptance (§7), shared functions (§8), recurring lessons (§9); couplings tagged
  measured / published / reasoned (§3); register extended to module internals and **all 67 checked values match the code**;
  hxoff / hxseal identified (deterministic renders).
- 2026-11-04 (completion pass, user: "not completely - you talked about a long review"): read in full what the first pass had
  skimmed — `voice-research.md` (human layer added to 7 nodes; precedents and ceilings §10), `performance-dynamics.md`, the
  Skipped / Compromised / Unverified sections of every audit, `audit-2026-11-01`, plan reviews, model-first plan, plan-G and slice-1
  steps, M5, control measurements, G-a diagnosis → new `map/open-items.md` (everything planned / unmet / compromised / unverified,
  with status); real-time budget alarm (~50× cost growth); register extended (audit hand-picked numbers, nose geometry); Jongman
  2000 found open.
- 2026-11-04 (what was left): **every numeric literal** in the 21 shipping modules read and classified (1 201; `map/code-literals.md`,
  rerun `prototype/code_literals.py`) — ~25 hand-picked numbers on the sound path added (per-note breath arch, perimeter slit,
  posterior gap, jet noise band 200 Hz-10 kHz, a duplicate 3.2 cm literal). **Six primary sources read first-hand**
  (`sources-read-2026-11-04.md`): Jongman 2000 confirms M4 within 2 dB; Birkholz 2013's stop gestures (τ 15 ms → 92 ms) match
  our rtMRI 96 ms; Birkholz & Zhang 2025 radiate the voice bar with no tissue attenuation (shape fitted, level untested);
  Monson 2014 puts the 16 kHz octave ~−28 dB; Story & Vorperian 2018 give the female-body recipe; **Risse 2025 is ~600× slower
  than real time — the map's "100× faster" precedent was a 2026 talk, corrected.** The rest are paywalled / books (listed).
- 2026-11-04 (Stage K data, user: "don't make compromises … find a substitute"): every consonant-body gap checked
  (`stage-k-data-2026-11-04.md`). USC 75 has **3D volumes** (35 men, 1.25 mm, held consonants incl. /l/, clench, yawn) besides
  the 2D video (all 75 downloaded): jaw, /l/, contexts, expansion and velum movement become measurable. Asked of the user:
  Westbury 1983, Kuehn & Moon 1998, Löfqvist & Yoshioka 1980 PDFs; any singing rtMRI.
- 2026-11-04 (paywalls substituted): Rothenberg 1968 for cavity expansion (our passive compliance ~1.0 ml/cmH₂O is in the
  measured range; active 6-10 ml missing); Ridouane et al. + Hoole & Bombien 2014 for glottal timing (our /st/ rule is wrong);
  Traser 2014 for the supine bias; velum closure force has no open substitute → rtMRI measurement.
- 2026-11-04: **Stage K plan drafted** (`plan-stage-k-2026-11-04.md`): K0 measure (VocalTractLab edges first, jaw, expansion,
  velum, /l/ 3D, contexts, front cavity 3D) → K1 shape → K2 air → K3 sources → K4 > 5 kHz decision; criteria K-a…K-k.
- 2026-11-05 (stale-entry pass at the start of K0 continued): word judge 11-04 (ours 0.33) in 12 / 13; VocalTractLab
  marked "not a yardstick" in 12; USC holdings and M17 status in 08 / 12; Story & Vorperian marked read in 08; Stage K
  plan decisions marked answered.
- 2026-11-05 (M18, `m18-rtmri-edges-2026-11-05.md`): **M17 invalid** (jaw share on an invalid measure; no audio → video
  offset: USC audio lags ~67 ms; velum patch could not follow a velum). New edge / intensity-deficit measures valid on
  sub004, fail the per-man checks in most men (jaw 12 / 23, velum 6, port 5) → no K0.2-K0.4 number enters the body.
  Routine 2: jaw from EMA, expansion from Rothenberg (published), rtMRI only for the velum bound — user decision. Nodes
  07 / 08 / 10 / 12, open-items updated.
- 2026-11-05 (M19, `m19-mocha-jaw-2026-11-05.md`): jaw from EMA (MOCHA msak0, user upload): vowel and consonant jaw
  positions, share of closures 10-30 %, tip into closure 50 ms (vs M11 96 ms: open). Nodes 01 / 08 / 12, open-items.
- 2026-11-05 (M20, `m20-tube-release-2026-11-05.md`): bench test of the release + per-sample singer record: clicks come from
  how closures are represented in time (volume path ahead of the gap at sealed releases; leak floor + per-chunk area
  changes in holds), not from the release physics. Node 09.

## 7. The goal, principles and acceptance (what everything is for)
- **Aim (user, 2026-11-03):** the most organic and best engine possible — clear words and a voice as close to real as can
  be, across a wide variety of singers (sex, age, style, pitch range). The plan is a means; the aim outranks it.
- **Principles:** structure from physics and anatomy; variety by changing the body and the technique, never refitting per
  voice; three legitimate number kinds (measured on people / measured control from singers / few declared calibrations
  validated held-out); judge the whole on whole sung lines vs real recordings, then the user's ears; generalisation test
  (fit on some singers, validate on held-out singers and on women by changing only anatomy).
- **Acceptance ladder:** (1) the user hears the words ("row" as row); (2) consonants and vowels in the singers' ranges on
  spectrograms; (3) a woman by anatomy alone; (4) styles by technique; (5) real time in Max for Live.
- **Old-engine lesson (2026-10-31):** "the realism ceiling lies in dynamics and micro-irregularity rather than in static
  spectra" (voice-research) — movement (overshoot into notes, vibrato 5.5-7 Hz ±50-60 c, jitter ~0.5 %) is what makes it sing.

## 8. Shared functions — one physics touched from several nodes (keep ONE owner each)
From `plan-review-2026-11-03b.md` (user's guess confirmed), still true:
| Function | Touched in | Owner it should have |
|---|---|---|
| Vowel shape (articulators → areas) | 08 vowels, 09 consonant blending, 01 diphthongs, 05 technique, scaling, resonance tuning | 08 |
| Body size (sex / age) | tract scaled (08); subglottis and nose by a fixed factor; **folds not scaled at all** | one anatomy record for all nodes |
| The larynx | pitch (04), abduction for voiceless (01 / 04), larynx height (05), registers (later) | 04 posture driven by one score |
| Timing | consonant holds (01), pitch inside consonants (01 / 02), breath and loudness reflexes (02), vibrato | one score / clock (01) |
| Noise | aspiration (04), frication and bursts (11), all "flow through a narrowing placed by geometry" | 11, one law |
| Acoustic fidelity | S1 MRI vowels, Stage A losses, Dresden, 3D (06) | 06, one validation suite |

## 9. Recurring lessons — how this project goes wrong (from every audit, 2026-11-01 → 11-04)
1. **Stale numbers after a physics change**: suites not rerun, docs quote old passes (11-01 twice) → regression gate after
   every engine change; map entries dated.
2. **Measures that stop meaning what they say**: middle-60 % cents hid note changes; whole-phrase snap hid close-vowel snap and
   later counted real fricative noise; the 5 Hz probe flow could not show a seal; the click counter is fooled by one spike;
   C7 written wrong. → every measure states what it can and cannot see; check it on real singers first.
3. **Part numbers reported as progress while the sound got worse** (noise chain 11-03; Stage B "done" with unintelligible
   words). → whole line, spectrogram and the user's ears first.
4. **Steady tests used to predict phrases** (band levels, pitch plans): they did not. → judge on renders.
5. **Comparing unlike things**: steady noise-free tones vs singers with breath noise (7-29 dB error); word-final VC vs CV.
6. **Hypothesis stated as finding** before testing (flows 2× high, area-grid flip, closure speed, velum as spike cause).
   → say "hypothesis" until measured; test the cheapest discriminating case first.
7. **Patch chains on one symptom** (noise 11-03: 7 patches; clicks 11-04: ~13 steps) → two-patch limit, Routine 2, read how
   working systems do it (VocalTractLab sat unread for a day).
8. **Shared function built in several places** (§8) → one owner.
9. **Chunk-edge steps** (10 ms control) created artefacts at least six times (wall flow, firmness, CT compensation, area
   path, releases, near-closed cells in holds — M20) → anything faster than 10 ms runs per sample inside the chunk; check every new per-chunk quantity.
10. **Process**: background renders die when a turn ends; numba bakes module globals at compile time; data is wiped
    between sessions.

## 10. Precedents and ceilings (from `voice-research.md`)
- **Real-time precedent (corrected 2026-11-04 after reading the paper):** Risse, Hélie & Silva 2025 (Frontiers) is ~600× SLOWER
  than real time ("10 min for 1 s"; no losses, no nose, no consonants). The ~100× faster-than-real-time C++ solver with a Max/MSP
  demo is Risse's later talk (LMA, 1 Sept 2026; body-cover + time-varying Webster; no paper yet). It shows the simple fold + tube
  family can run live, not that our layered cover + branched network + jets can. Relevant to Stage E and to the 3D question.
- **Ceiling of the family:** VocalTractLab's fully articulatory TTS reached intelligibility / naturalness on par with
  non-commercial synthesisers, below commercial ones (Krug, Stone & Birkholz 2021); control is the hard part (expert tuning).
- 2026-10-31 verdict (old formant engine): "consonant intelligibility, not vowel tone, will be the weakest link" — it was.
- Levels of realism: formant synth → parametric glottis + tube (Pink Trombone, SPASM) → self-oscillating folds + tube (ours) →
  full articulatory 3D (offline).

## 11. Open items
Everything planned and never built, criteria never met, compromises and unverified sources, with status: `map/open-items.md`.
**Real-time budget alarm:** one voice ran at 0.95× real time on 11-01; the row line now renders ~46× slower than real time
(cost grew ~50×, untracked) — see open-items F.
