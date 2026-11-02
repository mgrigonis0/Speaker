# Plan review (2026-11-02): where to bunch stages, and what slowed S2

_Proposal, not yet agreed. Asked by the user: bunch steps where it is logical, to build faster without lowering quality._

## What slowed S2 (evidence from this repo)

- 32 S2 status sections. Most late fixes were artefacts first caught by ear, not by a test: the note-change pop (firmness stepped per 10 ms chunk), the vowel-change buzz (wall flow stepped per chunk), the reflex/compensation steps. Three bugs of the same class.
- A comparison-method mistake cost a detour (S2z valley claim: steady sims without breath noise vs recordings with it).
- One decision per turn, each waiting for a "go", including steps whose outcome was already fixed by agreed pass criteria.
- Ad-hoc measurement scripts per question; each phrase render ~95 s, each config change rebuilds the pitch map (~6 min); 2 CPU cores.

## Proposed stage grouping

| Now | Proposed | Why it is logical | Quality guard |
|---|---|---|---|
| S1 remainder (losses, missing side cavities) | **A. Tract losses only** (small, now) | The loss split must be calibrated on a fixed shape (MRI vowels vs Hanna 2016) before shapes start changing | Hanna B1–B3, S1 suite, sung /a/ vs VocalSet |
| S3 articulators + S1 side cavities + the consonant *geometry* part of S4 | **B. Articulation** | S3 already outputs side-cavity sizes; adding valleculae/ventricle/interdental/sublingual separately in S1 would be redone in S3. Closures for stops and nasals (m, n, ng via the existing nose) are geometry, not noise. S3's "listening check (lyrics)" needs consonants anyway: with sonorants (m n l r w j) real lyrics can be sung at B's end | Per-part offline criteria (MRI formants, R1:f0 tuning, singer's formant cluster, nasal zeros, transition durations); one listening check at the end |
| S4 noise sources + S5 3D layer | **C. High frequencies + noise** | Fricative and burst spectra live at 4–10 kHz, where the 1D tract is invalid (S5); validating fricatives on the 1D tract and again after the 3D layer is double work. The 3D layer needs cross-section shapes, which B produces | Published fricative/burst spectra and levels, 3D transfer functions for /a i u o/; listening check with full lyrics |
| S6 performance + S7 extended phonation | **D. Styles** | Style presets are registers, adduction, larynx height, false-fold constriction: S7's mechanisms are the presets' ingredients | VocalSet per style |
| S8 C++ + Max for Live | **E. Port**, with the **UI mockup moved forward** (done alongside B) | The port must wait for stable physics (A–C) or it is redone; the UI mockup needs only the user's taste decisions and the list of controls, and CONVENTIONS require it approved before any final build | Offline C++ = Python tests, allocation test, click test |

Not bunched (would cost quality): A with B (no fixed reference left to calibrate losses); the port before C (physics still moving); dropping stage-end listening checks.

## Process changes (bigger speed-up than the grouping)

1. **One regression gate**, run after every engine change, one command, one pass/fail table: S1 suite, S2 suite, phrase render (cents, snap, click events, 100 Hz buzz at vowel changes, buzz at note changes), sung /a/ LTAS vs VocalSet, IAIF NAQ vs singers. Artefacts get caught before the user listens.
2. **Chunk-step detector:** a test that checks every control passed to `simulate_bcm_chunk` for jumps at chunk edges (three bugs of this class so far).
3. **Measurement rule:** comparisons with recordings use the full singer (aspiration, ripple, reflexes), never bare steady sims.
4. **Approval per stage, not per step:** agree a stage's plan and pass criteria once; then the steps run without a "go" each, stopping only for listening checks, taste decisions, or a failed criterion that needs a design choice. (Changes the CONVENTIONS rule "one decision at a time": user's call.)
5. Run independent renders/sweeps concurrently (2 cores: up to ~2×).
