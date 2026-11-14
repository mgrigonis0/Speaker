# 09 Closures — contact, pressure, release

Synced through: R33 (2026-11-08) — "Our model" checked against `score.py` / `singer.py` defaults (R5-R6, R12-R15, R27).

## Human
- A closure is tissue contact (zero area). Pressure behind it builds to about the subglottal pressure (Massey 1994 §2.1;
  his model uses 9 cmH₂O).
- Release: area grows ~100 cm²/s labial / alveolar, ~25 velar (Massey 1994 §2.3 / §2.6, from Fujimura; **verified**); the
  area rises fast, pauses, rises again; the burst is the flow during the pause (Hanson & Stevens 2000); transient 1-3 ms,
  ~15-20 dB below the following vowel (Massey §3.2).
- Real releases keep most of their > 2 kHz energy after the first 4 ms (noise follows at once).

## Data we hold
| What | Numbers | Where | Status |
|---|---|---|---|
| Singers' release (NUS men, M5) | t: rise 9 ms, duration 32 ms, level −8.9 dB re vowel [−13.3..−5.9]; k −8.5; p −6.7 | `renders/m5_release_reference.json` | verified |
| Release shape (share of > 2 kHz energy in first 4 ms of 12) | real medians t .24, d .33, b .38 (n 6-17 per stop; all-96-file recompute pending) | `renders/m14_release_shape_real.json`, `m14_contact_check.py` | verified (small n) |
| Release HF (10-20 vs 2-10 kHz) | see 06 | M15 | verified |
| Edge steepness at consonant boundaries (0.3-8 kHz, dB / 5 ms) | real: b fall 3.5, t fall 6.3, r fall 1.9, s rise 10.3, t rise 8.9 | `../notes/routine2-2026-11-04b.md` | verified (measured) |
| VocalTractLab full line | releases b .50 / d .24 / t .00; levels −22 / −18 / −10 dB; clicks 0 | `tools/vtl/`, `renders/vtl_row_full.mp3` | verified (measured) |

## Our model
- Closure floor `A_CLOSED` 0.01 cm² (leaks 40-142 cm³/s per stop) by default. M14 contact element (`SPEAKER_CONTACT=1`, off):
  flow 0 at contact, opens continuously (true open area, momentum-form inertance, implicit losses). Release per sample at
  the published rate (`SPEAKER_RELTIME`, acts only with the contact element). Glottal abduction timing (04), velum shut at
  stops (10).
- **True areas per sample** (`SPEAKER_TRUE=1`, R5 / R6, **off**): the score is also built at 10 × the chunk rate (1 ms frames,
  `TSUB` 10); the solver moves areas, volumes and inertances together per sample (cubic Hermite, monotone slopes); floor
  `A_TRUE` 1e-4 cm² inside (lips keep 0.01 for their radiation); a boundary next to a cell at ≤ 1.1e-4 is contact (no flow).
  R5 bench passes, R6 / R15 line misses (below).
- **Release shape in the plan** (`SPEAKER_RELSMOOTH=1`, R27, default): after a stop release the opening rises as
  A1 (1 − exp(−rate (t − t_off) / A1)): initial slope = Massey's rate (100 lab / alv, 25 velar cm²/s), asymptote = the
  post-release shape A1, no corner; window 5 A1 / rate. The older linear rise capped at A1 stopped dead after 4-5 ms.
- Lip / nostril exit jet loss (`SPEAKER_LIPEXIT=1`, R12, default; see 06).
- Status: built behind switches; **default body leaks through the floor; the seal is built and off**.

## Discoveries
- 2026-11-04 M13: the 0.01 cm² floor is a hole: 40-140 cm³/s through every "closed" stop; pressure stays low.
- 2026-11-04 M14: seal → 0 flow, pressure near lung; releases become bare bursts ~20 dB too strong (hiss late, 11).
- 2026-11-04 S2: under a seal the velum membrane bulges (10); the "gently" /t/ after /n/ makes a +44 dB spike.
- 2026-11-04 edges: several consonant edges 2-6× steeper than singers (b closure, r, t closures, s / t of "stream").
- Whole view: soft real edges need voice bar + gradual contact + immediate noise together.
- 2026-11-04 K0.1 / M16 (`../notes/m16-k01-vtl-edges-2026-11-04.md`): the clicks are 1-ms 2-8 kHz spikes at stop releases, 6-14 dB above the singers' p90
  (b, t ×3, d ×2); closures sit inside the singers. VocalTractLab is spikier (17 / 34 boundaries over p90): not a yardstick.
- 2026-11-05 M20 (`../notes/m20-tube-release-2026-11-05.md`): bench (same solver, straight tract): the seal's +11 dB release comes
  from the closed cells' VOLUME path (10 ms, grows from the chunk start) running ahead of the per-sample gap: a sealed
  growing pocket both sides rush into, then a ~11.7 kHz ring. Leak + smooth path −1.9 dB; seal with fixed volume +3.7 dB,
  HF −22.7 dB (inside singers). Tied-volume and peeling patches worse (reverted). Default singer: 2-8 kHz bursts INSIDE
  /t/ holds at chunk edges (leak floor + per-chunk area changes of near-closed cells, ±40 %).
- 2026-11-05/08: closures leak through the 0.01 cm² floor (M23: /d/ 92 % of its flow leaves by the lips; /b/ 0.14 →
  0.61 cmH₂O with the lip exit loss, R12). The seal (true areas, R6 / R15) holds but the line clicks and rings in holds
  (cause unknown; R16's probe void). The plan's release stopped dead after 4-5 ms (rate → 0 in one frame): **a
  decelerating release (Massey's initial rate, asymptote = the post-release shape) removed the heard clicks** at t-l,
  t-r (R27, default).
- 2026-11-05 R5 (bench): closures as true areas moving per sample: stable, pressure behind = lung (5.72 cmH₂O), release −1.7 dB
  re vowel (sealed with the old paths +10.8, fixed volume +3.7, leaking −1.9), silent hold, 10-20 kHz re 2-10 kHz −6.8 dB.
- 2026-11-05 R6 (singer, `SPEAKER_TRUE=1`): **miss** — edges over p90 9 → 17 / 26, words 0.33 → 0.11, spikes at both releases
  (t out 53, d out 69); the 1 ms geometry was checked and is as designed, so the fault is in how the seal meets the rest of the
  body (bench: no folds, velum, jet, walls, controller).
- 2026-11-05 R13 (probe M23, mean flows over holds, cm³/s glottis in / lips + nostrils out / velum membrane): b 128 / 54 / −31;
  **t 399 / 304 / 230**; d 107 / 98 / 18; d 112 / 50 / 14; n 170 / 170 / 1; m 134 / 135 / −1 — the /t/ is vented through the
  velum, /d/ leaks out of the mouth (92 %). R10's "no venting" withdrawn (a pressure ratio hid it).
- 2026-11-05 R14 (velum held): membrane flow in /t/ 230 → 0.2, /t/ centroid 0.68 → 3.81 kHz (first noise on the stops), /d/
  closure min −18.9 → −44.8 dB — but hold windows far too loud (t hf +6 dB re vowel; singers −27..−18): the 0.01 floor
  becomes a jet at held pressure; edges over p90 +5 → off.
- 2026-11-05 R15 (seal + velum held): closures deep (b min −38.8, d −52.4; VTL −45 / −53), out-flow in holds < 10 cm³/s,
  **but** edges 18 / 10 / 18, hold windows loud above 2 kHz with no air leaving (sound made inside the sealed tube),
  voicing stops in every closure (b d g 0.9-1.0 → 0.0). R16's "instability at the /g/ of Give" and the moon line's "+186 dB"
  were scorecard / probe faults (void). R17 (slit term) much worse. Routine 2 stopped C3b: method → the physics bench (the
  tube grown toward the singer one element at a time), **not built**.
- 2026-11-08 R28: the gate's lyric job gives the same 67 click events / snap 9.62 with `SPEAKER_RELSMOOTH=0` as with it on (the
  smooth release changes nothing the gate counts; the rise from 26 follows R25's gesture times, 01).

- 2026-11-08 R31: the user hears a click on every consonant of the moon (i2vpc). The same plan through VTL's physics has about a
  fifth of our clicks (1.3 vs 7.0 /s at 6-20 kHz; 0.8 vs 3.5 at 2-8 kHz; singers ~0) → **the consonant clicks are mostly our
  physics**, not the plan. The physics bench (VTL's plan into our tube, elements one at a time) is where to find which part.

- 2026-11-08 R32: no single physics switch removes the consonant clicks (jet, velum, abduction, lip exit, HFX); with the true
  areas (`SPEAKER_TRUE=1`) the moon line does not render at all (NaN from the start). The clicks are pulse-by-pulse tube acoustics
  at the moving constriction (06).
- 2026-11-08 R33 (per-boundary record): the k click of "cold" is made at the moving velar constriction (HF jump ~0 dB from the
  glottis to mid-tract, rising from section ~27-36 of 47 toward the lips), not at the source; the term is not found yet; the lumped
  kinetic loss is ~20 % of all clicks (06).
- 2026-11-13 s9 (`runs/s9`, plan revision 9): **the posture past the wall is not heard; the speed at contact is.** st4-a's
  target twice as far and the same command with the body stopped at its target sound alike (vowels −0.001 dB paired,
  d's closing ±1 dB); contact at the path's peak speed with the EMA's gesture times kept takes the men's stop edges on
  the judge songs 29.2 → 25.3 (`SPEAKER_VTGT=1`, default 0 until the voiced hold is repaired). **Our voiced holds are
  dead:** the men voice 75 % of a b d g hold (Praat, 2 ms frames), ours 14 % (43 % with the fast closure); hold level
  10-16 dB under the men.
- 2026-11-13 st4-d (`runs/st4d`): **the closing path on the repaired hold** (`SPEAKER_VTGT=1` with `V2_EXPSEAL=2`, 12 ml; off
  until the ear): a closure made at speed seals sooner and the pressure has the hold to build in — the burst the smooth
  expansion took comes back (b d g, fit songs, −14.9 → −10.2 dB re the men; as built −8.7). Men against the baseline: stops
  −0.37 ± 0.20 dB paired, stop edges test 29.2 → 24.2, no onset click (+2.0, the men +1.1). Her body: within the noise.
- 2026-11-14 a1 (`runs/a1`): **the bench men release p t k earlier than `REL_FRAC`** (three other men): p 0.56-0.60 of the
  label (0.78), t 0.35-0.51 (0.54), k 0.53-0.56 (0.60); per token the scatter is ~20 ms under any rule. `HB_RELTOK=1` takes
  each p t k release from the singer's own burst (ours − singer 0 ms, |3|): stops −0.23 ± 0.16 dB paired. b d g keep
  `REL_FRAC` (their low band agrees with it). Off until step 4 closes.
- 2026-11-14 s5 (`runs/s5`, listening session 5): **the faster closure is heard as cuts and clicks** (the user). Sudden cuts
  (> 20 dB within 6 ms): men 13 without / 13 with, the singers 0; women 38 / 50, her singers 3, mostly at a vowel's end; her
  bursts fewer with it. `SPEAKER_VTGT=1` is not default. Both versions cut where singers do not: open (the room's tail, the
  glottis opening before a voiceless closure, the voice running into the closure).

- 2026-11-14 **step 4 closed** (plan revision 11, `runs/s4c`): `body.json` gets the voiced hold (`V2_EXPSEAL=2`, 12 ml,
  held), the singer's own p t k releases on the bench (`HB_RELTOK=1`) and the glottis' re-adduction after a voiceless
  release 55 ms (`SPEAKER_GL_READD`, fitted on the fit songs: VOT 45 against the singers' 47; on the test songs 47 against
  55). Not the faster closure (session 5). Men −0.03 dB re `s9_base`, stops +0.22 (the hold, declared), failing 2.2 %;
  women stops −0.34 re `st4d_we12`, failing 7.1 %; 0 non-finite. Debts: the b d g burst 5-15 dB short, the return after a
  short stop, b after ng, the cuts at vowels' ends (c1).
- 2026-11-14 c1 (`runs/c1`): **the cuts at vowels' ends are not the closure** (the tract still 0.16 cm² at the cut) and
  not the room (3 % of hers): the folds stop as the glottis opens. The men's few cuts inside s / k / t are into a closure.
## Couplings
- Needs 03 (pressure), 04 (abduction, voicing stop), 07 (expansion, voice bar), 08 (geometry, jaw, tissue), 10 (velum
  sealed and supported), 11 (noise at release), 06 (front-cavity ring).

## Open questions
- **Why the sealed tube that passes the bench (R5) clicks and rings in the singer (R6, R15)** — the first element that breaks
  it is to be found on the physics bench (VTL's "ada" plan into our tube, elements added one at a time): not built.
- **The stop as one subsystem** (velum held + seal + release + wall voice + burst noise, PLAN §5b): never run together.
- Tissue contact that grows / peels gradually (contact area vs force); jaw share of the release.
- Two-stage release (Hanson & Stevens) from the geometry.

## Full history (from `../notes/engine-architecture.md`, read in full 2026-11-04)
- Stage B engine (11-02): closures need A > 0 (1e-3 made lip radiation unstable → implicit radiation, wall coupling scaled,
  explicit losses capped: stable to 1e-4, results independent of 1e-3 vs 1e-4). A_CLOSED 0.01 chosen then (later found to
  leak, M13).
- B(a)3: Hermite area path overshot below the closure area at every closure onset / release; clipping stepped the wall flow
  → one-sample clicks (150× median at /ŋ/ release) → monotone (Fritsch-Carlson) slopes.
- Slice 1: stop release before a following consonant; first r after voice onset.

## Burst chain (from `../notes/physics-hiss-burst-2026-11-03.md`)
Closure (voiceless: folds abducted, pressure to ~Psub; voiced: smaller) → release: U ≈ A_c(t) √(2P/ρ), radiated p ∝ dU/dt
(Massey eqs. 2.1, 2.10-2.11), 1-3 ms, ~15-20 dB below the vowel → **frication** from the jet at the opening (23-45 ms, Chen)
→ **aspiration** from the glottal jet. (a) The transient needs no new source (network + pressure + opening speed);
(b) the frication after it is the same jet source as fricatives; (c) aspiration is the glottal jet. Place cues (alveolar
~4.5 kHz; velar 1.7 and 5 kHz) come from the front cavity. Transient ∝ opening rate × √P.
- Our releases (11-03, chunk resolution) opened at 13-71 cm²/s, median 25 (Massey 100 lab/alv; Chen 2011 100 / 50 / 25 lip /
  tip / body).
- Interactions: closure leak ↔ closure depth ↔ burst fuel; release speed ↔ burst level (speed must come from measured data).
