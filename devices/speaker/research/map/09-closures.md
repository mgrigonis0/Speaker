# 09 Closures — contact, pressure, release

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
- Closure floor `A_CLOSED` 0.01 cm² (leaks 53-142 cm³/s) by default. M14 contact element (`SPEAKER_CONTACT=1`, off):
  flow 0 at contact, opens continuously (true open area, momentum-form inertance, implicit losses). Release per sample at
  the published rate (`SPEAKER_RELTIME`). Glottal abduction timing (04), velum shut at stops (10).
- Status: built behind switches; default leaks.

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

## Couplings
- Needs 03 (pressure), 04 (abduction, voicing stop), 07 (expansion, voice bar), 08 (geometry, jaw, tissue), 10 (velum
  sealed and supported), 11 (noise at release), 06 (front-cavity ring).

## Open questions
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
