# Speaker — the body map (living document; started 2026-11-04)

**Where things live (2026-11-05):** vision and plan `PLAN.md` · data `DATA.md` · run log `RUNS.md` · this map + `map/` ·
history `notes/INDEX.md`.

**Map synced through: R43 (2026-11-10).** Checked against the code defaults on `stage-b` and every run in `RUNS.md`
(`notes/map-audit-2026-11-08.md`). This stamp is machine-checked: `python3 prototype/map_check.py` (also run by `gate.py`) fails
when it is older than the newest closed run in `RUNS.md`, or when a node (or register) named in a run's `Map:` line is
stamped older than that run. **A run is not closed until its `Map:` line in
`RUNS.md` says what changed here (overview and nodes) — or why nothing did.**

**Rule (user, 2026-11-04 20:45 / 20:53):** "always keep a mental note of how the whole process works" … "every time something
new gets added or you make a discovery when building something, the map gets populated". This file is the overview; the
**knowledge lives in the node files `map/01..13`** (human physiology with sources, the data we hold, our model, a dated
discovery log, couplings, open questions); how to add: `map/README.md`.
Every proposal names where it sits on this map and which couplings it touches; every result updates the map (status,
couplings found). Routine 1 and 2 check it. If the map and the code disagree, the code is measured and the map fixed.

## 1. The chain (one body; arrows = what drives what)
```mermaid
flowchart LR
  subgraph CONTROL["Control = the plan (holds most of the word gap, R18 / R22) + reflexes, 100 Hz chunks"]
    SCORE["score: notes, lyrics, consonant gesture times (connected-speech EMA, R25), smooth release (R27)"]
    EAR["ear: pitch + loudness reflexes"]
  end
  LUNGS["lungs: breath pressure Pl"] --> SUB["subglottal tree"]
  SUB --> GLOT["glottis: folds + posture (CT TA LCA IA PCA)"]
  GLOT --> TRACT["1D tract: pharynx, epilarynx, piriform, oral cavity"]
  TRACT --> LIPS["lips: radiation + exit jet loss (R12)"]
  TRACT -- "oral pressure: vents 230 cm3/s in /t/ holds, no static support (R13)" --> VEL["velum: port + membrane (support built, OFF)"] --> NOSE["nose + sinuses: radiation"]
  JAW["jaw (NOT BUILT: with skull-frame targets it changes no area, R11)"] -.-> TONGUE["tongue"]
  JAW -.-> LIPSHAPE["lip shape"]
  TONGUE --> CLOS["closures: leak floor 0.01 cm2 (seal built, OFF)"] --> TRACT
  LIPSHAPE --> CLOS
  WALLS["yielding walls"] <--> TRACT
  TRACT -- "flow through narrow openings" --> JET["jet noise (sqrt-A law, 500 Hz speed, R8)"] --> TRACT
  GLOT -- "glottal flow" --> ASP["aspiration (stand-in)"] --> TRACT
  TRACT -- "pressure loads the folds" --> GLOT
  LIPS --> SOUND(("sound"))
  NOSE --> SOUND
  WALLS -. "voice bar (OFF, R9)" .-> SOUND
  SOUND --> EAR
  SCORE --> LUNGS & GLOT & TONGUE & LIPSHAPE & VEL
  EAR --> LUNGS & GLOT
```

## 2. Parts: what each one is, what it reads, what it drives
| Part | State / physics | Reads | Drives | Status |
|---|---|---|---|---|
| Score | notes, phones, gesture envelopes; **consonant times per articulator from connected speech** (EMA: lips 40 / 50, tip 50 / 60, body 40 / 60 ms close / open, 10-90 %; one man, read speech — default since R25); holds anchored on singers' closure times; first onset before its vowel (R7); stop release decelerates from Massey's rate (R27); default score from text: 0.347 s per syllable, last 0.69 s, one pitch (NUS, R3); velum, abduction | lyrics (CMU dict), MIDI | every articulator target per chunk | partial: speech kinematics; moon line still unclear (AH F2, dh of "and the", clusters); cluster hand-over (R26) and hold take-over (R21) built, **off** (ear: not better / cuts) |
| Ear / reflexes | pitch reflex (130 ms delay), loudness loop (157 ms); integrate only on consonant-free stretches | radiated sound | CT command, breath pressure | built |
| Lungs | pressure source Pl (phrase onset 0.45 s) | score, loudness loop | subglottal pressure → everything downstream | built (no volume, no recoil) |
| Glottis | layered-cover folds (12 × 5), contact, posture from 5 muscles, ripple | Psub, Psupra (tract), posture | glottal flow = voice source; abduction at voiceless sounds | built; aspiration a stand-in |
| 1D tract | transmission line, 176.4 kHz, ~47 cells; losses (sqrt(f) to 8 kHz), Borda-Carnot at narrowings **and at the lip / nostril exit (R12, default)** | areas per cell, flows | pressures / flows everywhere; back-pressure on the folds | built; valid < ~5 kHz; slit resistance in every section (R17) built, **off** (made the line much worse) |
| Closures | every "closed" cell keeps a 0.01 cm² floor (solver needs A > 0) → **leaks 40-140 cm³/s per stop** (M13 / M23: /d/ 92 % of its flow leaves by the lips); release opening per sample at Massey's rate (100 lab / alv, 25 velar cm²/s) and decelerating into the post-release shape (R27, default) | true open area per cell | pressure build-up behind closures (t / d 2.5-3.8 cmH₂O; /b/ 0.61 after R12, lung is 5.7) | **leaks by default.** Seal (M14 contact `SPEAKER_CONTACT`; true areas per sample from 1 ms frames `SPEAKER_TRUE`, R5 bench passes, R6 / R15 line misses) built, **off**: holds, but the line clicks and rings (cause unknown) |
| Walls | mass-spring-damper per cell (yield) | cell pressure | absorb volume; radiate the voice bar | built; radiation of tract + nose walls (R9, trachea excluded) built, **off**: +5-6 dB in leaking closures |
| Velum | port area (swing time 35 ms, hand-picked: 0 ↔ 1.09 cm² = ~30 cm²/s; **measured 0.07 s 10-90 %, on the nasal's edges: R34, switch `SPEAKER_VPM`**; port per sample `SPEAKER_VPS`) + Dang drum-head membrane; support during stop holds (R10 / R14) | score, pressures | nasal coupling, transvelar voice bar; **the loudest vowel clicks of the moon sit on the port's swings (R29)** | **default body vents 230 cm³/s through the membrane in /t/ holds (R13)**; support stops it (0.2 cm³/s) but the line got worse while closures leak → **off** |
| Nose | nasal tract + sinuses, radiation | velum | nasal murmur | built; N1 high |
| Jet noise | statistical source: ρv²(v/c) at obstacles × the published √A factor (normalised at /s/, 0.07 cm²), jet speed from the flow low-passed at 500 Hz (R8, default); gains 0.19 / 0.10 fitted on men's s / f | flow through narrowings | hiss, noise right after releases (only once pressure is held, R14) | stand-in for the tract jets' source level; no place colour; **aspiration at the glottis keeps Story's stand-in** (same law there not done) |
| Tongue / lips | geometric outline → area function; virtual targets beyond the wall | score | all areas | built; no jaw (R11: targets are in the skull frame, so a jaw changes no area unless it moves on its own clock); no /l/ side channels (/l/ is a 0.1 cm² midline gap); vowels inside the NUS sung ranges except **AH F2 ~1030-1140 vs 1285-1678 Hz** (R23) |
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
- **Closure → pressure → voicing** [M]: a sealed closure brings oral pressure to lung pressure (M14, R5); voicing stops in
  every sealed closure (R15: b d g voiced share 0.9-1.0 → 0.0; singers 0.5-0.9) unless the cavity expands or the walls
  radiate — expansion [P textbook / R], not built; wall radiation built, off (R9).
- **Closure pressure → velum membrane → nose** [M]: **even without a seal** the unsupported membrane vents 230 cm³/s in
  /t/ holds = 11 cm³ of displacement (R13; a pressure ratio had hidden it, R10 withdrawn); with a seal it bulged 2-14 cm³
  (rs3). Support during holds stops the vent (R14). The basis is anatomy (a raised velum lies on the posterior pharyngeal
  wall, R10; a real velum moves < 1 cm³, R13); the rtMRI velum measurement (M17) was invalid (M18), so there is no measured bound.
- **Closure leak ↔ lip exit ↔ oral pressure** [M]: the lips' 0.01 cm² floor was an open pipe at DC (radiation load has no DC
  resistance): /b/ held 0.14 cmH₂O; the exit loss raised it only to 0.61 (R10, R12) — another path is open (R13: /d/ 92 %
  of its flow leaves by the lips).
- **Closure → release → jet + front cavity** [M]: built pressure + opening rate make the burst; with the jet speed from a
  500 Hz state (R8) the stops carry noise right after the release only once the pressure is held (R14: /t/ centroid 0.68 →
  3.81 kHz, singers 0.86-4.37); the front cavity rings at 14-18 kHz in the 1D tube (M15). Transient ∝ opening rate × √P
  [P: Massey].
- **Held pressure + closure floor → jet** [M]: with the velum held and the pressure up, the 0.01 cm² floor of every "closed"
  cell becomes a jet at full pressure (v ≈ 3000 cm/s) and hisses through the hold (R14: /t/ hf −32 → +6 dB re vowel);
  sealing removes the air but not the loud hold (R15: sound made inside the sealed tube).
- **Plan ↔ physics** [M, ear]: the same movements through VocalTractLab's physics are "cleaner and a bit more
  understandable"; VTL's own plan on our timing gives the words (R18, R22). **The plan holds most of the word gap, the
  physics the cleanliness** → every plan change is judged on the plan bench (PLAN §5b).
- **Gesture time ↔ syllable length** [M]: slow read-VCV gestures (0.19 / 0.24 s) took more than a 0.35 s sung syllable and
  squeezed the vowels; connected-speech times (R24) made "sells" "way more understandable" (R25).
- **Cluster timing ↔ vowel room** [M, ear]: the sounds still shut after R25 are all in same-articulator clusters with no
  vowel between (R25b); TADA couples them sequentially (D14). The hand-over rules built so far (R21 across vowels, R26 in
  clusters) were not heard as better — open.
- **Release shape in the plan ↔ clicks** [M, ear]: the opening grew at Massey's rate for 4-5 ms and then stopped dead (a
  corner); replacing it by a decelerating rise removed the heard clicks (R27). The steepness through VTL's physics did not
  change: it is set by the physics, not by the plan (R27, R20).
- **Physics → consonant clicks** [M, ear]: same plan, VTL's physics ~5 × fewer clicks than ours (`click_probe2.py`, R33; singers ~0): made in our physics at moving narrow passages — the velum port gating the nose (loudest four, R33) and the oral constrictions (term not found; lumped kinetic loss ~20 %).
- **Velum swing → clicks** [M, ear]: the port goes 0 ↔ 1.09 cm² in 35 ms; on the moon the four loudest clicks (+23...+31 dB) are inside
  vowels on those swings; a 100 ms swing removes them (R29b) but sounds "very nasal" to the user (R30: the port stays open longer; `SPEAKER_VPC` centres the swing). The swing time was never measured.
- **Voiceless stops** [P: Löfqvist, Ridouane; M: M8]: abduction timing ↔ intraoral pressure ↔ aspiration (VOT).
- **Nasal → following oral stop** [M]: velum open into the stop vented the pressure (M8, 4.13 s) → VEL_SHUT; with the seal
  the nasal flow + membrane made the 4.13 s spike chain (rs1).
- **Jaw → tongue + lips** [P: rtMRI images; M10; EMA M19]: closures are made by jaw + tongue together; without the jaw the
  tongue moved ~10× too fast and ~4× too far (M10). The jaw does 10-30 % of a closure (M19, one man). Jaw not built:
  our targets are positions in the skull frame, so a jaw carrying tongue and lower lip changes no area unless it moves on
  its own clock (R11); the part of M19 that reaches the tube is the constriction's own speed — tip 50 ms (EMA, sentences)
  vs our old 96 ms — now taken as the default gesture times (R24 / R25).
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
| **Word clarity** (the aim's first step) | **the plan first** (consonant gesture times, targets, cluster timing: 01, 08), then the physics' cleanliness (closures, release, jets: 09, 10, 11, 06) — R18, R22, R25 |
| **Clicks at releases** | the release's shape in the plan (R27) + how closures are represented (floor leak / seal, 09) + physics steepness (R27) + the velum's swing (10, R29) |
| Stop burst | seal + pressure (lungs, glottis) + release rate (tongue, jaw, tissue) + front cavity + jet |
| Aspiration (t, p, k) | glottal abduction + glottal jet noise |
| Frication (s, sh, f, th) | narrow opening (tongue / lips, teeth) + jet law + colour by place + > 5 kHz acoustics |
| Nasal murmur | velum + nose |
| /l/, /r/ | tongue shape (side channels for /l/), transitions |
| Consonant edge softness | all of the above together (see `notes/consonants-whole-view-2026-11-04.md`) |

## 5. Nodes
01 control · 02 ear · 03 breath · 04 folds · 05 lower tract · 06 acoustics · 07 walls · 08 articulators · 09 closures ·
10 velum / nose · 11 turbulence · 12 measures · 13 listening log · parameter register — files in `map/`.

## 5b. Constraints on the whole
- **Offline generator (user, 2026-11-05):** the device renders a recording from the lyrics and settings; it does not sing
  live. There is **no real-time requirement**; render time: as long as needed (user, 2026-11-05).
  Finer control (per-sample closures), finer grids and a 3D high-frequency layer are allowed when they earn their place.
- Licence: VocalTractLab is GPL (read only, not a yardstick); MOCHA-TIMIT (D9) non-commercial: statistics only.

## 6. Change log
Full history: `notes/body-map-changelog.md`. **Recent changes of this overview** (newest last; add a line here with every
run that changes a part, a coupling or a status — the `Map:` line of the run says which):
- 2026-11-05 (R1-R17, iteration 1 and the start of 2): jet law √A + 500 Hz (R8), lip exit loss (R12) default; seal, velum
  support, wall radiation, slit built and **off** (R6 / R9 / R14 / R15 / R17); velum vent found (R13); jaw analysed (R11).
- 2026-11-07 (R18-R23): split tests — the plan holds most of the word gap; vowels vs NUS singers (AH F2 low).
- 2026-11-08 (R24-R27): connected-speech gesture times (R25) and smooth stop release (R27) default; cluster rules (R21, R26)
  off; TADA read (D14).
- 2026-11-08 (R28, iteration-end render + full gate on today's body, first time since R12): scorecard i2end and 35 gate checks
  (25 pass / 10 fail); against the 11-07 gate only the lyric job moved (clicks 26 → 67, snap 7.85 → 9.62) and the diagnostic puts
  it on R25's faster gesture times, not R27's smooth release. Two shipping-path faults fixed: the grid of the score now follows the
  mean length the singer uses (a line near a rounding edge stopped the render), and the gate's own check; the fetch gained the
  VocalSet long tones the gate's LT check reads.
- 2026-11-08 (R29, the moon's consonant artifacts through our physics): the user hears many on i2end; a validated click probe (`click_probe.py`) finds 26 clicks (singers 0.2-0.4 /s; 17 with the slow gestures, R25 adds ~9). The loudest four are velum swings (the port goes 0 ↔ 1.09 cm² in 35 ms, hand-picked): a 100 ms swing (`SPEAKER_VPT`) removes them (ear pending); the rest sit on oral closures / releases (k, d, dh, l) = the physics-bench question.
- 2026-11-08 (R30, the nasal sound of the slow swing): the user hears `sc_i2vpt_moon` as "very nasal" (clicks fewer). The 0.10 s swing kept its far end and so held the port open 0.83 s of the moon's vowels against 0.49 s; `SPEAKER_VPC=1` centres it (same mean port area, crossing clicks 12 → 3, two strong clicks remain); ear pending. Lead: the line's vowels read 15-20 dB darker above 1.2 kHz than the singers' (not yet looked into).
- 2026-11-08 (R31, a click on every consonant): the user hears one at every consonant of the moon; the same plan through VTL's physics has about a fifth of our clicks (singers ~0) → the consonant clicks are mostly **our physics** (closures / releases / velum, 09-10); next is the physics bench.
- 2026-11-08 (R32, physics bench by switching parts off): no part removes the consonant clicks (jet noise off even adds some); they are single voice pulses passed with 12-30 dB more high frequencies by the tube while a constriction moves; `SPEAKER_TRUE` does not render the moon. The side-by-side tube test against VTL's tube is the next step (needs VTL rebuilt).
- 2026-11-08 (R33, Routine 2 + per-boundary probe): the click probe was invalid on our body (it fired on ordinary voice pulses; counts ~2.5 × too high; `click_probe2.py` fixed, singers 0, ours ~3 /s, our plan in VTL ~0.5). The four loudest clicks are the velum port gating a sounding nasal branch (flow cut within 0.5 ms; swing time hand-picked, to come from data); the oral ones are made at the moving constriction (lumped kinetic loss ~20 %; Birkholz 2007 / 2024 distributed loss is the published form).
- 2026-11-08 (R34-R35b, the velum from data): MOCHA's velum coil (msak0): the real swing is 0.07 s 10-90 % (ours 18 ms) and sits on the nasal's edges (ours 40 ms outside). The measured swing (`SPEAKER_VPM`) plus the port moved per sample (`SPEAKER_VPS`) remove three of the four velum clicks; one (after "me") survives both → two-patch limit on the velum, back to the port's physics near closure. Ear pending.
- 2026-11-08 (R36, engine v2): the whole physics layer rebuilt in one consistent per-sample design (`prototype/v2.py`, old engine untouched): uniform tube exact, moon 0.81 clicks /s with everything on (old 2.96, our plan in VTL 0.54), 0.27 /s without the displacement flow of shut cells (the k of "cold"). With real seals the closures are silent (no voice bar): the cuts are the next piece. Ear pending.
- 2026-11-09 (R37, v2 losses + voice bar): √f friction + wall heat conduction bring v2's bandwidths to B1 30-37 / B2 37 Hz (Hanna 45 / 60) and the hiss down 5 dB (still ~10 dB bright: the IF72 source). The voice bar does nothing because voicing stops within ~20 ms of every seal: active cavity expansion (Rothenberg 1968) is the missing piece.
- 2026-11-09 (R38, v2 noise by place): the teeth-obstacle source only where the jet meets the teeth, a free jet elsewhere: the short hisses at g / dh / d-dh are gone (ear: "short hisses where the consonant is not an s"); /s/ is now 6-12 dB weak and fricatives too bright (v2 gains still the old engine's).
- 2026-11-09 (R39, v2 active expansion): the pharynx enlarges 8 ml (τ 80 ms, Rothenberg 1968) in voiced obstruent holds: voicing now continues through the d of "and the" (glottal AC 9-52 % → 55-75 % of the vowel's); the dh after it stays nearly silent (its plan constriction barely opens); expanding a sealed cavity before the breath is up makes an implosive click (gated).
- 2026-11-09 (R40, v2 triangular glottis): closure zips front to back: voiced 4-12 kHz −26.6 → −38.9 dB (singers −36), pitch within −7...+14 cents; the consonant transients now stand out against the darker voice (clicks 0.81 → 1.88 /s with unchanged absolute levels): dh frication and the k's closure-side jet burst are next.
- 2026-11-09 (R41, the human bench; user 18:08 "you need ... recordings of live humans ... to measure how much the engine is able to recreate what an actual human is saying"): v2 sings 64 phrases real men sang (NUS-48E) with their phones, times and pitch; compared phone by phone (log-mel distance) and by a phone recognizer trained on human speech. Ours 11.0 dB from the man vs 8.0 man to man; the recognizer hears 35 % of our phones right vs 72 % of theirs. Worst: w (heard b / p), hh (heard f / x), f, t, sh (heard s), k (heard t), d (heard t); every class has 5 ms jumps ~10 dB beyond the men's. Not yet checked against the ear (all old renders sit near the floor).
- 2026-11-09 (R42, the sound atlas; user 20:39 "find sounds for each vowel and consonant ... see if our engine is capable of producing them, and if not, what to do"): every sound of six NUS men as a reference; v2 in a-C-a / alone and in lines; graded against the men's own spread. 13 pass, 10 pass alone but fail in lines (vowels, d g l: the joins), 14 fail alone — mostly consonants too quiet or silent. A search over simple shapes (place fixed) says: **plan** for w (lips shut instead of narrowed), ng, m, v, s, ch, jh; **physics** for f, th, z, sh, hh (noise sources too weak) and t, k (burst / aspiration too weak).
- 2026-11-10 (R43, the plan's w and velar shapes from the atlas; ear 12:59: the atlas's better w / s shapes sound closer): w lips 0.07 → 0.25 cm² (declared calibration on the atlas) and velar contacts kept on the velum, in front of the velopharyngeal port (they had run past it next to /a/, cutting the nose off: ng silent), root not pushed into the pharynx. Held-out lines: w gap +13.2 → +2.9 dB, ng +5.1 → +2.9, overall 11.0 → 10.8; the recognizer still does not hear a w (now "m"). Behind switches until heard.
- 2026-11-08 (map reconciliation, `notes/map-audit-2026-11-08.md`): this overview, the "Our model" sections of nodes 01 /
  06-12, the parameter register and the open-items register brought up to the code; stamps and `prototype/map_check.py` added
  after the overview had not been revisited since 2026-11-05.

## 7. The goal, principles and acceptance (what everything is for)
- **Aim (user, 2026-11-03):** the most organic and best engine possible — clear words and a voice as close to real as can
  be, across a wide variety of singers (sex, age, style, pitch range). The plan is a means; the aim outranks it.
- **Principles:** structure from physics and anatomy; variety by changing the body and the technique, never refitting per
  voice; three legitimate number kinds (measured on people / measured control from singers / few declared calibrations
  validated held-out); judge the whole on whole sung lines vs real recordings, then the user's ears; generalisation test
  (fit on some singers, validate on held-out singers and on women by changing only anatomy).
- **Acceptance ladder:** (1) the user hears the words ("row" as row); (2) consonants and vowels in the singers' ranges on
  spectrograms; (3) lyrics typed in the Max for Live device render a clip (offline); (4) a woman by anatomy alone;
  (5) styles by technique; notes / rhythm input later (`PLAN.md` §2).
- **Old-engine lesson (2026-10-31):** "the realism ceiling lies in dynamics and micro-irregularity rather than in static
  spectra" (voice-research) — movement (overshoot into notes, vibrato 5.5-7 Hz ±50-60 c, jitter ~0.5 %) is what makes it sing.

## 8. Shared functions — one physics touched from several nodes (keep ONE owner each)
From `notes/plan-review-2026-11-03b.md` (user's guess confirmed), still true:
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
11. **Probes used before they were validated** gave at least five wrong readings (2026-11-05..08): the scorecard's phone
    window and vowel reference (R2, R7b), a pressure ratio that hid a 230 cm³/s vent (R10, R13), a mean-flow probe state
    (M22, R12), an outlier threshold that fired on the voice onset (M24, R16), and R17 built on that. → validate on a known
    case first (CONVENTIONS); a probe's reading never overrides the ear. (R29: the gate's click counter missed the moon's clicks that the ear
    heard — 1 ms frames, 18 dB — and R25 was kept on the plan bench's physics, not ours; `click_probe.py` was validated on singers first — and R33 found it invalid on our body anyway: a probe must also be checked on a known case of the system it measures.)
12. **Coupled parts added to the full line one at a time** each made it worse (R6 → R17, five runs, nothing heard) → two
    benches (PLAN §5b): plan changes on the plan bench, physics changes on the physics bench, subsystems judged together.
13. **The map's overview was not revisited for three days of runs** (found 2026-11-08: the nodes got dated lines, the chain,
    parts table and couplings did not; the 11-05 restructure had moved the overview's change log out and the run template
    said "map nodes" only) → stamp + `prototype/map_check.py` in the gate + a required `Map:` line closing every run.

## 10. Precedents and ceilings (from `notes/voice-research.md`)
- **Speed precedent (corrected 2026-11-04 after reading the paper; speed is now only waiting time):** Risse, Hélie & Silva 2025 (Frontiers) is ~600× SLOWER
  than real time ("10 min for 1 s"; no losses, no nose, no consonants). The ~100× faster-than-real-time C++ solver with a Max/MSP
  demo is Risse's later talk (LMA, 1 Sept 2026; body-cover + time-varying Webster; no paper yet). It shows the simple fold + tube
  family can run fast, not that our layered cover + branched network + jets can.
- **Ceiling of the family:** VocalTractLab's fully articulatory TTS reached intelligibility / naturalness on par with
  non-commercial synthesisers, below commercial ones (Krug, Stone & Birkholz 2021); control is the hard part (expert tuning).
- 2026-10-31 verdict (old formant engine): "consonant intelligibility, not vowel tone, will be the weakest link" — it was.
- Levels of realism: formant synth → parametric glottis + tube (Pink Trombone, SPASM) → self-oscillating folds + tube (ours) →
  full articulatory 3D (offline).

## 11. Open items
Everything planned and never built, criteria never met, compromises and unverified sources, with status: `map/open-items.md`.
Render time: the row line takes ~5.5 min for 7.1 s on 2 cores (2026-11-04); no budget (user: as long as needed).
