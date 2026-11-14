# 04 Vocal folds and laryngeal posture

Synced through: R40 (2026-11-09) — checked R1-R27: the folds, posture and abduction timing are unchanged; the aspiration stand-in is still in place (R8 left the glottis on Story's source).

## Human
- Self-oscillating layered folds (body-cover); five muscles (CT, TA, LCA, IA, PCA) set strain, adduction, stiffness
  (Titze & Story 2002; Titze & Hunter 2007). Registers M1 / M2 (Henrich 2014).
- Contact pressure in vivo ~1.0 / 1.8 / 3.8 kPa soft / normal / loud; flow kept near constant by firmness following
  pressure (Zhang 2015).
- Interaction with the tract: Level 1 (flow skew by tract inertance) and Level 2 (pressures change the vibration); strong
  with a narrow epilarynx (Titze & Story 1997; Titze 2004). F0 / F1 crossings cause jumps.
- Voiceless sounds: folds abduct from the oral closure, widest 0-10 ms (Ridouane) / 10-30 ms (Löfqvist) before release.

## Data we hold
| What | Numbers | Where | Status |
|---|---|---|---|
| VocalSet brightness vs level (male /a/) | kazoo bands, brightening per dB (ours 4× too steep) | `prototype/vocalset_brightness_vs_level.py`, engine-arch S2k-S2s | verified (measured) |
| VocalSet NAQ vs level (IAIF) | singers' curves | `s2_vocalset_naq.py`, S2w | verified |
| Contact pressure in vivo | above | engine-arch S2j/S2q | summary |
| Glottal timing at voiceless stops | Ridouane, Löfqvist | `m8-stop-organs` | summary (Löfqvist numbers unverified) |
| Singers' VOT | t 46.9 ms / p 23.9 / k 39.4 | M8 | verified |

## Our model
- `phys_glottis.py` layered cover (`TRI` 5: 12 sections × 5 layers + body), Titze 2002 pressures, collision scaled to
  measured contact pressure (`COLK` 0.03), posture from muscles (`posture.py`, `glottis_posture.py`: LCA = IA 0.45, TA
  0.2), firmness follows breath (`TA_SCHED`), motor-unit ripple (`mu_pool.py`), abduction at voiceless consonants.
- Aspiration: filtered-noise flow source on Re (stand-in; see 11).
- Status: built (S2 closed 2026-11-02).

## Discoveries
- 2026-11-01 S2 series: kazoo traced to the source (closure + tract feedback), not the tract; layered cover needed for
  soft contact + singer-like 5-9 kHz; collision softened to measured contact pressure (hard bounce raised the pitch floor
  ~35 %); adduction 0.45 (0.5 closed the folds at once).
- Carried known issues: brightening 4× too steep with loudness; clicks / thump at normal level on low notes; snap p99
  6.6 / 5.3 vs ≤ 5.2; no breathy regime; onset rise 40-50 ms (singers p10 51 ms).
- 2026-11-04 M8: abduction peaked mid-closure and cut the aspiration → timing moved to the published shape; /t/ VOT fitted
  (47 ms), /p/ 57-65 vs 24 ms fails.
- 2026-11-04 M14: a sealed closure stops voicing by pressure (physical) unless the cavity expands (missing, see 07 / 09).
- 2026-11-04 code-literal audit: posterior-gap flow uses a hand-picked 0.3 × 0.3 cm slit; posture stiffnesses are Titze 2006
  via the Zañartu MATLAB transcription (book not read).
- 2026-11-04 glottal opening in clusters (Ridouane et al.; Hoole & Bombien 2014, both read, `../notes/stage-k-data-2026-11-04.md`): /s/ + stop = ONE peak
  during the fricative (unaspirated stop); n fricatives → n peaks; peak at ~1.1 of the occlusion for /p/, later for /t k/.
  Our score gives every voiceless obstruent its own opening → "stream" gets an aspirated /t/: wrong, Stage K item.
- 2026-11-05 R8 (reading): the high-frequency noise after a /t/ release is mostly the **aspiration at the glottis** (VOT 47 ms),
  which R8 left on Story's stand-in (only the tract jets got the published law) → the same law at the glottis is the open
  half of that item (see 11).
- 2026-11-05 R13 / R14 (glottal inflow in holds, cm³/s): voiceless /t/ 399 (abducted glottis), voiced b 128, d 107-112; with the
  velum held /t/ falls to 203 as the pressure builds (details in 03).
- 2026-11-05 R15: in every sealed closure voicing stops (b d g voiced share 0.9-1.0 → 0.0, singers 0.5-0.9) — the folds lose
  their transglottal drop; the voice must be carried by the walls / cavity expansion (07), not by the folds. Not changed
  since: seal is off.

- 2026-11-09 R36-R40 (engine v2): IF72 two-mass (rectangular glottis) made the voiced sound ~15 dB too bright at 4-12 kHz; with a
  **triangular glottis** (rest gap 0 at the front, g0 at the back, so closure travels along the fold) −26.6 → −38.9 dB re loud level
  (VocalSet men −36.2) and pitch −7...+14 cents with one Q calibration (no reflexes). Same lesson as S2b-2 on the old engine.
- 2026-11-11 (plan step 1b, `runs/w1`): **a woman's body by anatomy alone** (`V2_BODY=female`: fold length × 1/1.6,
  Titze 1989; mass, stiffness, rest gap with length; tract Vorperian 2011; airways × 0.87). Glottal flow swing 209 vs 289
  cm³/s; F0 at Q = 1 167.7 vs 160.9 Hz. On the NUS women's notes she sings **flat, more so the higher the note**
  (−36 cents below 250 Hz → −178 above 400 Hz; 83 % of vowels > 50 cents off): the linear Q → F0 map breaks at Q ≈ 2-3.
  Evidence for step 3 (fold decision) and P3.
- 2026-11-11 P3 (`runs/p3`): **the Q command has a ceiling.** F0 grows much slower than Q (male /a/, 5.7 cmH2O: Q 2 → 285 Hz for a
  346 Hz target; Q 3.2 → 345 for 554) and depends on the vowel (/i/ tops out at ~270-300 Hz, near its F1). Three open-loop
  correction passes converge wherever the note is reachable (men: 5 % of vowels > 50 cents or silent); above ~330-430 Hz the folds
  **stop voicing** when Q is pushed (the woman's body: 11 of 54 vowels silent, 22 %); 10 cmH2O does not rescue them.
- 2026-11-11 S1 (`runs/s1`, `f1_lock.py`): **the ceiling is the vowel's F1, not the folds.** On held vowels the woman's folds voice to
  525 Hz (/a/, 8 cmH2O) and 646 (12); every shape stops just under its own F1 (top / F1 0.87-0.98; /i/ 320 for F1 366), and moving
  /i/ /u/ toward /a/ lifts the top note with F1. At 20 cmH2O /i/ jumps from 371 to 660 Hz: no note in between. Same in the man and
  in the speech posture. Debt: the fold-tract coupling holds F0 below F1 more firmly than in people. Plan: vowel opening (3b-3).
- 2026-11-11 m1 (`runs/m1`, `m1.py pulse`): **the pulse is too steep above 1 kHz.** Held aa at 7.76 cmH2O / 141 Hz: AC 510 mL/s
  (human 507), OQ 0.55 (0.63), MFDR 1013 L/s² (544: ×1.9), no leak (23 mL/s); the flow spectrum falls −15.5 to −17 dB/oct over
  0.5-4 kHz (Fant's modal −12). On sung vowels 2-5 kHz sits 5-6.5 dB short re the vowel's 0.5-2 kHz (A1−A3 +4.6), while H1−H2
  is right (−0.6). With the narrow resonances (map 06) this is the "muffled" voice. To stop point S3.
- 2026-11-11 s3 / m2 (`runs/s3`, `runs/m2`): **the rest gap at full adduction sets the source slope.** IF72's "normal"
  0.05 cm² carried into the triangular glottis (R40) gives a flow falling −16 dB/oct above 0.5 kHz; 0.03 → −14.8,
  0.015 → −12 (Fant's modal). Tighter adduction also sharpens the pulse (MFDR / AC 2.05 → 3.1 per ms; the one human
  1.07) and lifts 1-2 kHz with 2-5. Fitted on the men (`V2_AADD`, m2): not identified — the men's 2-5 kHz differs by
  4 dB between the fit and the test songs; the best point (~0.04) gains nothing. Stays 0.05; returns with styles (step 8)
  against measured flow. Wider tract resonances do **not** loosen the F0-F1 lock (woman's ii 0.82 → 0.78).
- 2026-11-11 b2 (`runs/b2`): **the body's own pitch map**, held vowels, 4.5-15 cmH2O (`renders/pitch_map_male.json`):
  usable tops at 5.7 cmH2O ii 244, uu 298, aa 328 Hz; at 15 ii 299, aa 549 (F0 stays under F1). Inverted per frame it
  lands held notes within −11 … +38 cents (linear Q: +48 … −357), but in lines it scatters (no correction pass: 36 %
  of vowels > 50 cents, p90 131; one pass: 8.7 %, p90 45; with the breath rising with pitch 7.1 %). Off by default
  (`SPEAKER_PITCHMAP`); to stop point S2.
- 2026-11-11 s2b (`runs/s2b`): **the second harmonic on the first resonance.** After one ear pass, vowels with note /
  F1 0.45-0.55 fail 18 %, sharp (held uu / eh through the inverse +20 to +40 cents at 0.46-0.50); the map's grid is too
  coarse to carry the crossing; a second pass removes most of it (two passes + the breath: 3.0 % failing, p90 16).
- 2026-11-12 s7 (`runs/s7`): **her folds have the man's pitch and threshold.** 174 against 168 Hz at Q 1; aa tops at 351
  against 328 Hz at 5.7 cmH2O: step 1b scaled mass and stiffness alike with length, which leaves the pitch. People:
  a woman needs 3.5 cmH2O at 350 Hz, a man 6.6 (Titze 1992); ours 5.7 in either body. Step 8.
- 2026-11-12 r7 (`runs/r7`): above the map's last usable point the inverted command extrapolated to Q 225 (measured to
  5.3) and the folds' step failed; the command and the ear are bounded at Q 5.0 × F0_Q1 (`SPEAKER_CMDTOP`, default 1).
  That bound carries the whole of her 19.3 → 12.2 % (ablation `r7_w0c0`).
- 2026-11-12 s8 (`runs/s8`): **the lock's depth in lines.** Her close vowels at 400-450 Hz (11-12.6 cmH2O) fail 13 / 11 / 5
  of 17 at k 1.15 / 1.20 / 1.30 and release at F1 / note 1.30-1.34: in lines F0 locks near 0.77-0.80 × F1, against
  0.88-0.90 on held vowels at the same pressures and about 0.9-1.0 × R1 in people (Joliveau, Smith & Wolfe 2004). Why
  deeper in lines (neighbours lowering F1, the note arriving from below): not traced. A second residue at every k: five
  vowels at F1 / note 1.87-2.22, 115-447 cents sharp (the s2b crossing, in her body). Step 8's test: the 17 fail ≤ 3 at
  k ≤ 1.15.
- 2026-11-12 **3b closed** (plan revision 8): `body.json` declares the map (`SPEAKER_PITCHMAP` 1), two ear passes
  (`SPEAKER_EAR_N` 2) and the vowel opening `SPEAKER_OPEN_K` 1.15, **held, not fitted** (the objective is flat 1.15-1.30
  and falls to the bound 1.2). Men failing 2.7 %, p90 16; women 8.2 %, p90 40.5.
- 2026-11-14 c1 (`runs/c1`): **the folds stop within ~10 ms when the glottis starts to open for a voiceless consonant**,
  with the mouth still open: her vowel-end cuts (31 of 37 cuts) show vibration 0.088 → 0.022 cm² while the flow rises
  74 → 116 cm³/s. People's voice fades through the opening. The same fault as a1 / a3: ours vibrate only when nearly shut.

## Couplings
- Reads 03 (Psub), 05 / 06 (supraglottal pressure: tract load), 01 (posture, CT plan, abduction), 02 (reflex).
- Drives 06 (glottal flow = the source), 11 (glottal jet → aspiration), 09 (flow into a closure).

## Open questions
- Onset types (soft / hard / breathy) as physics (pressure vs adduction timing): not modelled or measured.
- **Liveliness never re-measured on this engine:** micro-flicker of harmonics (real 0.2-0.95 dB), swells inside notes
  (±1-3 dB), body moving with pitch, brightness with loudness were measured on the OLD tube engine only
  (`../notes/performance-dynamics.md`, 2026-10-31); `perf_analysis.py` / `harm_analysis.py` should be rerun on the physical singer.
- Breathy / female regimes; registers M1 / M2 and transitions; ventricular folds (styles).
- Aspiration from the glottal jet with the published turbulence law (replace the stand-in).

## Full history (from `../notes/engine-architecture.md`, read in full 2026-11-04)
**Fold model lineage (why it is what it is)**
- S2a (11-01): IF72 two-mass (Birkholz 2011 Table 1), triangular glottis, chink, Bernoulli + pressure recovery (Avanzini 2006),
  implicit inside the network. Threshold onset 3.46 / offset 1.69 cmH₂O (pass); **F0 vs Psub −0.04 Hz/cmH₂O (fail: linear
  springs)**; CQ 0-0.46; H1-H2 −2.7 → +8.5 dB with adduction; brightness 0.80 dB/dB; AC flow ~2× typical.
- S2b: body-cover (Story & Titze 1995; Titze & Story 2002 rules; constants checked against pyLeTalker GPL — numbers only).
  **Epilarynx finding:** the narrow MRI epilarynx (0.2-0.5 cm² over ~3 cm) changes the glottal load a lot (AC 941 → 599).
  Fails: F0 vs Psub, amplitude ~linear in pressure, narrow LCA range.
- S2b-2: **dynamic (bowing) strain** π²w²/(4L) through the published stress-strain curves → F0 vs Psub −0.4 → +0.4.
  Triangular glottis: MFDR 2.9e6 → 1.1e6, tilt −4.6 → −18 dB. **Neural ripple** (`mu_pool.py`, Titze 1991 / Fuglevand 1993):
  jitter 0.29 % (VocalSet 0.23-0.30) — pitch micro-movement now from the muscles.
- S2b-3/4: "rough, like a person who can't sing" = TA tension ripple; measured firing rates (Luschei 1999: ~24/s) made it
  worse; fixed with the **Kelvin fibre twitch** (Titze 1996, canine TA constants, Hunter 2004: twitch peak 19 ms vs measured
  22-32) and **real motor-unit counts** (Santo Neto & Marques 2008: CT 431, IA 268; TA / LCA 268 lower bound) → jitter 0.24 %,
  shimmer 2.8 %, HNR 27.0 dB, flicker near the low end, coherence still too high.
- S2d: **five-muscle posture** (`posture.py`, Titze & Hunter 2007 CAJ/CTJ dynamics, Alzamendi geometry; checks: LCA closes in
  66 ms vs 75, PCA opens ~40 vs 50); sliced bowing fold (`tri` 2); contact quotient is EGG-type (any contact): 0.26-0.41.
  Source slope chosen LCA = IA 0.5 for Fant's ~−12 dB/oct.
- S2e: tissue stiffening (cover k(D + 100D³), collision 3k(p + 500p³)) → F0 vs Psub **2.0 Hz/cmH₂O (pass)**. **Note-to-note
  loudness / brightness jumps:** CT changes posture (posterior gap 2.3 → 0.5 mm² over CT 0-0.4): high notes tighter /
  brighter — real singers regulate by ear (→ 02).
- S3b: **closure snap** measure (p99/median of > 6 kHz level, 2 ms frames; VocalSet 2.3-5.2, ≤ 6). **Core trade-off:** more
  adduction = longer contact (less kazoo) but snap (buzz); real chest voice has long contact without snap. Pitch ceiling
  ~170-176 Hz from CTJ joint limits (strain ~0.18).
- S3c: published TBCM (Galindo 2017 / Alzamendi 2022, `tri` 3) not better than slices → the limits are not the slice
  approximation. **Titze & Story elongation rule (eq. 55)** opens the range: /a/ 128 → 333 Hz.
- S3f/g: onset click = strongly **subcritical** oscillation (no breathy non-contacting regime above 0.5 mm half-gap).
  Steady-flow friction bug fixed (→ 06) → level range ~44 dB above threshold; **adduction-led soft onset** (ADD_ONSET 0.12 s,
  breath 0.45 s): onset 60-70 ms.
- S2h: "folds swing 2× too far" = lax TA 0.2; firm postures lock up (CQ 1.0, tiny flutter) — the S3b trade-off in sharp form.
  Human references (PMC10497319, one male: Psub 7.76, AC 507 mL/s, OQ 0.63, MFDR 544 L/s²).
- S2i: **Zhang 2015**: real voices keep mean flow ~100-200 mL/s by tightening with pressure → `TA_SCHED` firmness follows
  breath.
- S2j: hard collision was a bounce (pitch floor 124-149 Hz, contact 8-26 × Psub); `COLK` 0.03 → floor 113 Hz, CQ ~0.4.
- S2k: soft contact + one longitudinal mode = every slice shuts at full speed (+12-20 dB at 4-13 kHz); hard contact brakes
  the mode but raises F0 → **contact must be local** → S2l sectioned fold (`tri` 4, 12 sections, tension-coupled; ~10× faster).
- S2m: closure speed vs DeJonckere & Lebacq 2020 (collision / peak 0.45, in range): not the cause.
- S2n/S2o: **kazoo is mostly the source**: opening alone 9-13 dB brighter than LF; tract feedback +10-15 dB more, set by
  **epilarynx width** (MRI /a/ +10-16 dB; 1.0 cm² +6-7; uniform 3 cm² ≤ +2) = real source-tract interaction ("twang").
- S2q: in-vivo contact pressure 1.03 / 1.77 / 3.76 kPa at 73 / 82 / 93 dB (Díaz-Cádiz 2019 Hertz fit) = ~2.6 × Psub;
  ours 0.5-2.4 kPa. Contact damping and in-vivo linear law: not the cause.
- S2r: **layered cover** (`tri` 5, 5 layers): bands near VocalSet (5.2-6.6 kHz −47.2 vs −49.7); firm postures oscillate
  again; new swell-peak instabilities (period doubling).
- S2s: **brightening 4× too steep** with loudness (1.1-1.2 dB/dB vs VocalSet 0.26); cover viscosity no effect (removed);
  firm folds at slack CT period-double → TA capped 0.27.
- S2t/u/v: flow brightens 2-4× faster than the opening (inertance + acoustic loading: transglottal pressure ~3× its mean at
  the steepest drop); closure simultaneous along the fold (≤ 0.37 ms); MFDR ~2× singers (Björkner 2005 baritones).
- S2w: **IAIF pipeline** (`iaif.py`, validated 0.94-1.17); VocalSet NAQ soft 0.154 / loud 0.103, −0.0053 per dB; ours
  0.099 → 0.057 (1.5-2× too pressed).
- S2x: **lever test: only adduction moves NAQ** → LCA = IA 0.45 (gap ~0.3 mm, "flow phonation"): brightening 0.24 dB/dB
  (target 0.26), NAQ on the singers' curve; flows 224-344 mL/s. User: 0.45 better.
- S2y/z: "throat crackle" = single-cycle pops at note changes from the firmness stepping per chunk → TA ramped per row.
  **S2 closed 2026-11-02** (passing list and carried items in the handoff / 04 above).

## Real-singer liveliness references (VocalSet, measured 2026-10-31, `ref_analysis.json`)
| VocalSet sung excerpts | residual flicker 0-1 / 1-2 / 2-4 / 4-8 kHz dB | coherence | jitter / shimmer / HNR |
|---|---|---|---|
| male straight (33) | 0.16 / 0.35 / 0.59 / 1.01 | 0.10 / 0.16 / 0.13 / 0.09 | 0.48 % / 2.8 % / 23.1 dB |
| male vibrato (32) | 0.32 / 0.52 / 0.88 / 1.25 | 0.01-0.09 | 0.74 % / 4.9 % / 16.3 dB |
| female straight (27) | 0.17 / 0.38 / 0.51 / 0.86 | 0.14-0.30 | 0.30 % / 1.8 % / 30.2 dB |
| female vibrato (27) | 0.35 / 0.56 / 0.82 / 1.41 | 0.01-0.20 | 0.45 % / 2.8 % / 25.7 dB |
- Brightness rises 0.75-0.99 dB per dB of level in sung excerpts (breathy ~0.1); slow swells inside notes 2.1-2.7 dB (std);
  vibrato 5.8-6.6 Hz, 16-53 c; drift 5-9 c. (Band definitions differ from S2e's 0.26 dB/dB at 4.5-8 kHz re 80-1000 Hz.)
- Our physical engine (S2b-4, held /a/): jitter 0.24 %, shimmer 2.8 %, HNR 27, flicker 0.13 / 0.31 / 0.58 (low end),
  coherence 0.33-0.86 (too coherent). Not re-measured on sung lines since.

## Human — from `../notes/voice-research.md` (2026-10-31 survey; secondary sources, status: summary)
- Fold length 17-21 mm men / 11-15 mm women (Zhang 2016; Titze wider: 17-25 / 12.5-17.5); F0 scales with membranous length,
  male / female factor ~1.6 (Titze 1989); speaking F0 ~129 Hz men / ~201 women; children > 300; fold length vs height r 0.76.
- Layers (Hirano): epithelium + superficial lamina propria = cover (mucosal wave); ligament = transition; TA = body; lamina
  propria ~1 mm. **Full mid-fold closure needs TA activity, not only arytenoid adduction** (Zhang 2016): weak TA → leakier,
  breathier (aging).
- Muscles: CT stretches / thins (pitch up, lighter); TA shortens / thickens (longer closed phase, chest); LCA / IA close the back
  (less breathy); PCA opens.
- Phonation types: breathy (high OQ, strong H1, aspiration > 2 kHz), modal, pressed (H2 > H1, flat tilt), falsetto / M2,
  fry / M0 (20-70 Hz, mean ~50, period doubling). Registers M0-M3; switching = pitch jump + contact change (Roubeau, Henrich &
  Castellengo 2009); sopranos carry M2 down to ~C4; "mixed" = M1 / M2 with resonance adjustments.
- Pulse: main excitation = MFDR at closure (loudness, from Psub); OQ shapes the first harmonics; abrupt closure −6 dB/oct in the
  derivative; return phase Ta = low-pass near 1/Ta.
- Micro-irregularity: healthy jitter ~0.5 %, MDVP pathology 1.04 % jitter / 3.81 % shimmer; HNR 21-25 dB. Aspiration noise is the
  strongest breathiness cue (Klatt & Klatt 1990); diplophonia natural at phrase ends; creak where pressure falls at low pitch.
- Loudness: +6-9 dB per pressure doubling (Titze 2013), 8-9 trained men (Sundberg, Titze & Scherer 1993), ~9 men / 11 women
  untrained; mouth-output slope −12 dB/oct soft → −3 loud; singers roughly double pressure per octave.
- Women: fuller closure in men, H1 re F3 peak 9.6 dB lower in men (Hanson & Chuang); women breathier (CPP, H1-H2), aspiration
  more persistent; Klatt: female voices much harder to synthesise.
- Life stages: infant single-layer lamina propria, ligament ~age 4, mature after adolescence; boys' F0 falls ~1 octave (12-15 y);
  older: bowing, leak, tremor, more jitter. Testosterone thickens folds (−6.4 semitones in 12 months); estrogen does not raise
  an adult's pitch.

## Liveliness measures that only ever ran on the old engine (`../notes/performance-dynamics.md`)
- Real (3 MTG clips + VocalSet): level swells in held notes ±1-3 dB; brightness per dB inside notes +1.44 (classical soprano) to
  ≈ 0 (pop): style-dependent; vibrato cycle-to-cycle variation rate 4-11 %, extent 18-69 %.
- **Body moving with pitch** (harmonic pulsing with vibrato out of step with pitch, 0 = fixed body): real 0.29-0.95 below 2 kHz;
  old engine 0.03-0.36 (≈ fixed filter). On the physical engine this should EMERGE from source-tract interaction and moving
  formants — never measured. `harm_analysis.py` is the tool.
- Harmonic flicker 10-20 Hz: real 0.7-1 dB per harmonic, independent (coherence 0-0.3).
