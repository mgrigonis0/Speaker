# 04 Vocal folds and laryngeal posture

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

## Couplings
- Reads 03 (Psub), 05 / 06 (supraglottal pressure: tract load), 01 (posture, CT plan, abduction), 02 (reflex).
- Drives 06 (glottal flow = the source), 11 (glottal jet → aspiration), 09 (flow into a closure).

## Open questions
- Onset types (soft / hard / breathy) as physics (pressure vs adduction timing): not modelled or measured.
- **Liveliness never re-measured on this engine:** micro-flicker of harmonics (real 0.2-0.95 dB), swells inside notes
  (±1-3 dB), body moving with pitch, brightness with loudness were measured on the OLD tube engine only
  (`performance-dynamics.md`, 2026-10-31); `perf_analysis.py` / `harm_analysis.py` should be rerun on the physical singer.
- Breathy / female regimes; registers M1 / M2 and transitions; ventricular folds (styles).
- Aspiration from the glottal jet with the published turbulence law (replace the stand-in).
