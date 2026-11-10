# Open-items register — everything planned, compromised or unverified, with its status now

Synced through: R30 (2026-11-08) — every row below checked against RUNS R1-R30 and the code defaults (`notes/map-audit-2026-11-08.md`).

**2026-11-10 (stage 0), rows touched by R36-R43 only; the other rows are as of R30 and are re-read when their stage opens:** the live engine is v2 — wall radiation is on in v2 (R37), active cavity expansion is built in v2 (R39), the jet law is split by place (R38) with gains still the old engine's (stage 1), the physics bench is moot (v2 replaced the tube it was meant to debug), cluster timing and the stop subsystem are stage 3. New: w heard as m (R43), noise sources 12-17 dB weak and t / k silent (R42 → stage 1), joins (R41 / R42 → stage 3).

Built 2026-11-04 from every Routine 1 audit (11-01, 11-01b, 11-02 Stage B, 11-03, 11-03b, 11-04, 11-04b), the self-audit of
11-01, Routine 2 (11-04 ×2) and the gap audit. Status: **open** · **fixed** (how) · **moot** (superseded) · **partly**.
Update in the same commit as any work that touches an item. Node in brackets.

## A. Planned parts never built
| Item | Since | Status |
|---|---|---|
| Valleculae (05) | S1 plan | open |
| Laryngeal ventricle (05) — extra formant ~3 kHz, ring | S1 plan | open |
| Interdental spaces (08) — zero < 2 kHz in /i/ | S1 plan | open |
| Sublingual cavity (08) — /r/ F3, /ʃ/ peak | S1 plan | open (evaluated 11-02: no measured gain then) |
| Two asymmetric nasal passages (10) | S1 plan | open |
| Wall radiation / voice bar (07) | S1 plan | **built, off** (R9, 11-05: tract + nose walls radiate, trachea excluded, `SPEAKER_WALLRAD`): +5-6 dB in leaking closures (further from the singers); its purpose needs sealed closures; seal + wall voice do not appear together in the run log (R1-R27). 11-04: Birkholz & Zhang 2025 radiate walls with no tissue attenuation and match voice-bar shape; level vs vowel untested → check against M4 depths |
| Lung volume and elastic recoil (03) | S2 plan | open |
| Jaw (08) | S3 plan | **open, no longer the main gap (R11, 11-05; R18 / R22, 11-07: the plan is).** 2D rtMRI tried 11-04 (M17, invalid) and 11-05 (M18: valid on sub004, fails across men) → **EMA measured (M19, MOCHA msak0, one man)**: vowel / consonant jaw positions, share 10-30 %. Not built: our targets are skull-frame positions, so a jaw changes no area unless it moves on its own clock (R11); what reached the tube — the constriction's own speed, 50 vs 96 ms — is now the default gesture times (R25) |
| Two-stage release (09) | S3 plan | open |
| R1:f0 formant tuning (08) | S3 plan | open (needed for high / female voices) |
| Melisma (01) | 11-03 | open |
| Larynx height driven by pitch / loudness (05) | S6 plan | open |
| Registers M1 / M2, falsetto, fry, ventricular folds (04) | S7 plan | open |
| Female / child / older bodies (08 + 04) | aim | open (tract scaling failed G-a.3; folds not scaled at all) |
| Active cavity expansion in voiced stops (07 / 09) | 11-04 | open; rtMRI measure (M17, M18) below resolution (≤ 1.2 mm, IQR wider) → Rothenberg 1968 published values proposed; Ohala & Riordan 1979: voicing dies 5-10 ms without it |
| Velum static support (10) | 11-04 | **built, off** (R10 / R14, `SPEAKER_VELSUP`): stops the 230 cm³/s vent in /t/ holds (R13: the default body vents), but the line got worse while closures leak → to be switched on with the seal as one subsystem. No measured bound: M17's "0.2 mm" invalid; M18 (6 validated men) median 0.25-0.56 mm, tail to 12 mm unchecked → eye check of the tail before a bound |
| /l/ side channels (08) | 11-04 | open; data 11-04: 3D /ala/ 35 men; Zhang & Espy-Wilson 2003 lengths / zeros |
| Published turbulence law for every jet incl. glottis (11) | 11-03 | **partly (R8, 11-05): tract jets use the 500 Hz speed state and the √A factor by default**; the glottis (aspiration) keeps Story's stand-in, place colour and the VTL-style tapers not built; the three declared gains and their held-out check not done |
| 3D / high-frequency layer (06) | S5 | open (decision on method pending) |
| **Physics bench** (VTL's "ada" plan into our tube, parts switchable; PLAN §5b) | 11-07 | **not built** — the place to find why the sealed tube clicks in the singer (R5 bench passes, R6 / R15 line misses) |
| **Cluster timing** (consonants with no vowel between: sequential coupling as in TADA, D14) | 11-08 | open: R21 and R26 were not heard as better; five sounds still shut after R25 (R25b) |
| Stop as one subsystem (velum held + seal + release + wall voice + burst noise) | 11-07 | open (PLAN §5b) |
| UI mockup | 11-02 | dropped for now (user 11-04) |

## B. Pass criteria never met or never tested
| Item | Status |
|---|---|
| Flow skewing grows with epilarynx narrowing (S2) | open — reversed (1.85 MRI vs 2.04 wide), metric suspect |
| F0-F1 crossings unstable only where the literature says (S2) | open — ours stronger than real (i→o blip) |
| Contact quotient up to ~0.7 in chest; firm postures (TA ≥ 0.4) | partly — layered cover oscillates at TA 0.4 (CQ 0.94); TA capped 0.27 |
| Snap p99 ≤ 5.2 at normal effort | open (6.6 / 5.3 at S2 close; gate PH 5.7 snap 8.9 on 11-04) |
| Brightening with loudness (4× too steep, S2s) | fixed at the S2 test (0.24 dB/dB after adduction 0.45); not re-measured on sung lines |
| Aspiration noise between harmonics ~6-8 dB weak (S2c) | open |
| Pitch range / intrinsic vowel pitch reversed (S3) | open |
| Onset rise at the fast end (50-70 ms vs VocalSet p10 51) | open (borderline) |
| Closed lips 150-200 Hz on MRI /a/ | fixed in Stage A (175 Hz) |
| Open glottis should RAISE F1 (ours lowers −12 %) | open, unexplained |
| Back-vowel F2 bandwidth (B2 46 vs 60 ± 15) | open (friction alone cannot widen it) |
| Sg3 ~12 % low | open |
| Nasal F1 damping, sinus zeros, N1 /n ŋ/ 1-3 % high, /m n/ zeros low | partly |
| Ring 2.4-3.3 kHz (10-25 dB weak 11-03; ~5 dB 11-04) | open, not re-measured with one method |
| Front vowels F2 8-13 % low; lips at the 5.03 cm² ceiling | open (front-of-mouth anatomy: rough wall, no teeth) |
| Dresden L3 area → sound (7 / 16, 9 / 16) | open — decision pending since 11-03 (curved cuts vs earlier 3D) |
| Dresden L2 / L1, G-a.4 technique switch | not run |
| Release shape / level, clicks (consonant-release stage) | **partly**: the clicks heard at t-l / t-r were a corner in the plan's release → decelerating release (R27, default, ear "mostly gone"); hold hiss and the sealed tube's ring (R14 / R15), the release level vs singers and physics steepness (R27: set by the physics) open |
| **Formant transitions into / out of each consonant** vs singers (a main place cue) | **never measured** (11-02). R23 (11-07) measured the vowels' middles on the NUS men (M25) and proposed CV F2 transitions as the next measure — not run |
| **AH F2 low** (~1030-1140 Hz vs NUS 1285-1678) | open (R23): one change on the plan bench proposed 11-08 (vowel target vs NUS) |
| **dh of "and the"** barely opens (0.0005-0.0012 cm²) | open (R25b, R26); the moon line is still not understood |
| Pitch on short notes ("sweet" 127 cents; worst notes 52 / 70 / 29 c at i0) | open (R1 / R7); see 02 |
| Scorecard line-end vowel reference (final /t/ reads +32 dB) | open (R8 / R12 / R16) |
| **Gate on today's body** | **re-run R28 (11-08): 25 pass / 10 fail (35 checks)**; vs the 11-07 gate only the lyric job moved — click events 26 → 67, snap 7.85 → 9.62 — with R25's gesture times (`SPEAKER_KINSRC=mri` gives 25 / 7.78; R27 makes no difference). **Open: the ear kept R25, the counter says clicks** |
| "down" pitch (−93 c in the old render) | fixed later (lyric pitch 13.6 c, 11-04) |
| Gate LT (VocalSet /a/ check) "fails to run" | **fixed (R28)**: the fetch script never downloaded the long-tone /a/ files; added; LT runs (2 bands outside, pass) |

## B1. Found at R28 (iteration-end)
| Item | Status |
|---|---|
| Lyric clicks 26 → 67 and snap 7.85 → 9.62 in the gate with R25's gesture times | **ear heard i2end (12:10): many artifacts on the moon's consonants → the counter was right on our body**; R29: base level 17 clicks (slow gestures) + ~9 from R25, singers 0.2-0.4 /s; loudest four = velum swing (R29b, ear pending); the rest at k / d / dh / l = closure / release (physics bench) |
| Velum swing time (`VPT`, hand-picked 35 ms; 100 ms assumed in R29b) | open: not measured (rtMRI velum, sung nasals); ear (R30): 0.10 s = fewer clicks but "very nasal"; `SPEAKER_VPC=1` centred version awaiting the ear |
| The moon's vowels 15-20 dB darker above 1.2 kHz than the NUS men's (450-1200 vs 1200-3500 Hz, crude, not vowel-matched; R30 lead) | open: not looked into (vowel colour, short notes) |
| Whisper looped on the row line at i2end ("O, O, O …", 0.00) while sells 0.50, moon 0.12 | open: the word judge is not a measure (R1, 12) |
| Worst note cents sells 126.5 → 33.0, row 47.2 → 28.9 at i2end (prediction: unchanged) | open: cause not investigated (the "sweet" note) |
| Score grid vs the singer's mean length (a line near a rounding edge stopped the render) | **fixed** (R28, `score.build`) |

## B2. Proposals agreed in principle, not done
- One anatomy record that scales folds, subglottis and nose with the tract (plan review 11-03b, slice 2) — not built.
- A physics test suite run like the gate (uniform tubes, Dresden L3, Story / Hanna, IAIF) — partly (S1 / S2 suites, gate).
- Slices 2-4 (woman, brightness, styles) — not started. Milestone G1's second half (a woman by anatomy alone) not started.

## C. Compromises still in the body (hand-picked or approximations)
- Posture LCA = IA 0.45 / TA schedule: calibrations against sourced targets (flow, NAQ, brightening), refitted several times.
- Two fold-strain models mixed: Titze & Story elongation rule for pitch, posture CTJ for adduction / gap.
- COLK one scale on a collision law whose contact-pressure ratio grows with pressure (measured: roughly flat).
- Titze 2002 pressures per slice / layer through area-equivalent widths; Galindo 2017 appendix unread; IF72 collision grafted.
- Motor-unit counts TA / LCA at the human lower bound; LCA uses TA's Kelvin constants; CT scaled.
- Steady-flow friction split at 5 Hz (choice); Blasius on a developing jet; no lower-airway resistance (~1 cmH₂O, unverified).
- Reflex held during onset; pressure-compensation slopes; anti-windup limits: control patches.
- One person's anatomy (Ruthven S4) for the geometry; vowel targets ih / ey / ae / ah / aw / uh mapped, not measured.
- Default effort 5.7 cmH₂O (user's taste) is below VocalSet singers: biases band comparisons (rms 14.2 at 5.7 vs 8.8 at 10).
- Closure floor A_CLOSED 0.01 (leaks; seal built but off).
- New since 11-04, declared in `parameters.md`: consonant gesture times from **one man's** connected read speech (`KIN_EMA`,
  MOCHA, R24 / R25; kind meas, one man — held-out check not possible); default pitch MIDI 50 (hand); `JET_SQA` 0.07 cm²
  (a normalisation at our /s/ area, not a fit); `A_TRUE` / `TSUB` and the release window of 5 time constants (num, R6 / R27).
- Hand-picked timing / geometry / gating numbers: see `parameters.md` (kind "hand"), incl. those added below.
- Code-literal audit (11-04, `code-literals.md`): 1 201 literals read; ~25 hand-picked numbers on the sound path were not on
  the map — notably the per-note breath arch (±15 %, peak at 70 %), the perimeter slit (2.5 cm, 1.5 cm²), the posterior gap
  0.3 × 0.3 cm, the jet noise band 200 Hz-10 kHz, and a duplicate 3.2 cm literal of EPI_LEN in singer (should reference it).

## D. Unverified sources and claims (read only via memory, abstracts, summaries or citations)
| Claim / source | Where used | Status |
|---|---|---|
| Holmberg et al. 1988 flow tables | flow targets (04) | **unread** |
| Titze 2002 Appendix A (closed-glottis pressures) | folds (04) | unread (not found open) |
| Stevens 1998 U³A^−2.5 and the critical Re 1800 | old noise source (11) | law confirmed second-hand; Re_c unread |
| Löfqvist & Yoshioka 1980 timing; Ridouane et al. | abduction (04) | **substituted 11-04**: Ridouane et al. + Hoole & Bombien 2014 read → s + stop = one peak; our per-obstruent rule wrong for /st/ |
| Fujimura 1962 nasal zeros | nasal checks (10) | teaching material only |
| Espy-Wilson 1992 (/r/, glides) | targets (01 / 08) | abstract only |
| Kahn 1976 / Selkirk 1982 (syllabification) | lyrics (01) | not read |
| Sundberg 1974 / Titze & Story 1997 epilarynx rule; "narrow epilarynx = twang / ring" | (05) | abstracts / citations |
| Fant's Rd formula, "modal male Rd ~1" | S2n diagnostics | memory |
| Mehta et al. excised contact ratio (via Lebacq) | (04) | secondary |
| Titze 2006 joint stiffnesses and muscle table (posture) | (04) | via the Zañartu lab's MATLAB transcription, book not read |
| CV transitions 25-48 ms | CV_TRANS floor (01) | cited, not read |
| Titze 1989 fold sex differences | (04) | cited |
| Flanagan & Cherry 1969; "used by Sondhi & Schroeter / VTL" | old noise (11) | memory |
| Story 2005 Tables (read), Story 2008 (data via code, spot-checked) | (08) | read / partly |
| Birkholz & Zhang 2025 wall model values | wall radiation (07) | **read 11-04**: no tissue attenuation; shape fitted, level untested |
| Dang 2016 (full PDF via a summarising tool) | velum (10) | read via summary; Table III inconsistent; open copy at JAIST repository found 11-04 |
| Westbury 1983 (cavity enlargement) | (07) | paywalled → **substituted by Rothenberg 1968 (read)**: passive compliance 0.4-0.7 ml/cmH₂O (ours ~1.0), active expansion 6-10 ml |
| Kuehn & Moon 1998 (velopharyngeal closure force) | (10) | paywalled, no open substitute with numbers → measure velum movement in rtMRI |
| Sung articulator kinematics (rtMRI of singing) | (01 / 08) | no open dataset found 11-04; speech kinematics + singers' timing (declared) |
| rtMRI tip estimates (eyeballed, one man) | (08) | superseded by M11 measurement (3 men) |
| Remez 1981 sine-wave speech; "VTL / TubeTalker sing clear words" | told the user | Krug 2021 found VTL TTS ≈ non-commercial synthesisers; Remez not checked |
| Monson 2014 (high frequencies) | (06) | **read 11-04**: 16 kHz octave ~−28 dB; HFE limens 1-6 dB |
| Krane 2005, Sinder 1999, Narayanan & Alwan 2000, Stevens 1998 ch. 2-3 | turbulence (11) | requested from the user (bot checks), unread |
| Jongman, Wayland & Wong 2000 | fricative reference (11) | **read 11-04** (`../notes/sources-read-2026-11-04.md`): agrees with M4 within 2 dB |
| Story, Vorperian et al. 2018 | body scaling (08) | **read 11-04** (Arizona copy): segment warping recipe; folds not scaled |
| Birkholz 2013 coarticulation (PLoS ONE, open) | (01) | **read 11-04**: weighted reference shapes (not dominance); τ 15 ms stops = our 96 ms |
| TADA (D14; English gestural model, non-commercial, attached by the user, never in git) | (01) cluster timing, gesture times | read 11-08 as a reference (RUNS R25 / R25b): ≈ 67 ms 10-90 % per consonant, sequential coupling in clusters; cited from there, not re-read for this audit |
| MOCHA-TIMIT msak0 (D9) as the source of the default gesture times | (01) | measured by us (R24, validated against M19); **one man, read speech, non-commercial**; sung times unknown |

Remaining unread and why: `../notes/sources-read-2026-11-04.md` (paywalls, a book, one Haskins report the tool cannot page to).

## E. Data caveats
- NUS-48E is an anonymous re-upload labelled CC BY: statistics only, never shipped (provenance caution).
- NUS hand labels sit ~20 ms from acoustic edges (durations biased ≤ 10 ms); bursts misplaced 20-40 ms → releases found in audio.
- NUS vs GTSinger disagree on liquids / glides (r 0.120 vs 0.060 s): r / w / y timing from acoustic trajectories (row).
- Timing is sex-independent in NUS (43 / 43 male medians inside the female IQR); r length is a singer / style choice.
- VocalSet is uncalibrated (within-file levels only); comparisons male /a/ only for many source checks.
- Release-shape reference small (n 6-17; p, k 1 each); recompute on all 96 NUS files.
- Measures with known blind spots: see `12-measures.md` and BODY-MAP §9.

## F. Process
- **USC 75 audio lags video ~67 ms** (M18): correct per file before any timing from it.
- **Render time (was "real-time budget", 2026-11-05):** the device renders offline (user), so speed is waiting time only.
  2026-11-04: the row line renders ~46× slower than its length (7.1 s audio in ~5.5 min, 2 cores, numba). No budget (user,
  2026-11-05: as long as needed).
- Data wiped between sessions (fetch each session); background jobs die at turn end; numba bakes globals.
- 2 CPU cores: renders ~5.5 min, gate ~10 min.
