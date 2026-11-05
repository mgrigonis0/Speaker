# M20 — bench test of the tract at a stop release, and where the clicks come from (2026-11-05)

Measurement only; nothing in the body changed (one solver option was tried and reverted, below). Tools:
`prototype/m20_tube_release.py` (bench) → `renders/m20_tube_release.json` (the bench wavs are local only: `*.wav` is
git-ignored; re-render with the script);
`prototype/m15_dbg_render.py` (per-sample record of the real singer, "your boat gent-ly", default and `SPEAKER_VEL=0`).

## 1. Bench: same solver, plain tract
Straight 17 cm tract, 3 cm² (neutral vowel), nose and piriform off, closure of 2 cells ~2 cm behind the lips (/t/),
the singer's fold rules and posture, lungs 5.7 cmH₂O, folds abducted to the singer's voiceless-stop gesture, release at
Massey's 100 cm²/s. Measures with the singers' code: M5 level re the following vowel, M15 10-20 kHz re 2-10 kHz, peak
radiated dU/dt in 3 ms vs the quasi-steady estimate rate × √(2P/ρ).
| Variant | level re vowel (dB) | 10-20 kHz re 2-10 (dB) | peak / estimate (dB) |
|---|---|---|---|
| seal, linear area path in the chunk | +13.4 | +7.2 | +19.0 |
| leak (today's default floor 0.01), linear | +12.6 | +4.5 | +18.7 |
| **seal, singer's smooth (Hermite) path** | **+10.8** | +7.0 | +15.0 |
| **leak, singer's smooth path** | **−1.9** | −6.1 | −4.9 |
| seal, closed cells keep their open volume (only the contact gap closes) | +3.7 | **−22.7** | +5.6 |
| seal, 25 / 400 cm²/s | −1.7 / +24.6 | | ∝ rate, as Massey |
| seal, one closure cell / 2× finer grid | +8.5 / +8.6 | +5.1 / +6.1 | |
| seal, cells peel 3 ms apart (back first / front first) | +14.3 / +17.1 | +11.8 / +11.9 | |
Singers (NUS men, M5): /t/ −8.9 [−13.3..−5.9]; 10-20 kHz −13.5..−18.6 (M15); Massey: −15..−20. Pressure behind the
seal 5.72 cmH₂O = lung (the seal works). The bench vowel is soft (5.7 cmH₂O, neutral tube): levels re vowel read a few dB
high for every variant alike.

**Per sample (seal, smooth path):** at the instant the walls part, air flows *in* at the lips (−21 cm³/s) for ~0.15 ms
before the jet from behind arrives, and the front of the mouth then rings at ~11.7 kHz (±1.6 × 10⁶ cm³/s², 0.5 ms). After
0.5 ms dU/dt is smooth and near the quasi-steady estimate. The sealed cells' **volume** follows the 10 ms area path and
starts growing at the chunk start, before the gap opens (the per-sample release time) — a sealed, growing pocket at very
low pressure that both sides rush into.

**Tried and reverted (two-patch limit):** (1) cell volume tied to the true opening per sample (`cvol`): +16.8 dB, worse —
the new volume still opens faster than air can enter through the inertance of the narrow gap; (2) peeling the contact
cell by cell: worse. A finer grid barely changes it → not a resolution artefact.

## 2. The real singer, default (no seal), per sample
Strongest 1-ms 2-8 kHz spikes in "your boat gent-ly": **1.279 s (+25.6 dB) = inside the /t/ hold of "boat", 11 ms
before its release**, plus 1.59 s and 1.963 s (not yet traced). With the velum membrane off the 1.279 spike is larger
(+30 dB): the membrane (venting 260 cm³/s into the nose during the hold, unsupported) is not the cause; it relieves.
The 2-8 kHz bursts during the hold come at **chunk edges** (1.277, 1.287 s): while the pressure behind the floor-leaking
closure is high (the 0.01 cm² floor jets 50-120 cm³/s, M13), the near-closed cells next to it change area by up to ±40 %
per 10 ms chunk (0.015 ↔ 0.021 cm², geometry re-computed per chunk), i.e. the leak jet's inertance and resistance jump
at every chunk edge.

## 3. What it means
- The click is **not one thing**: (a) in holds, the leaking floor + per-chunk area changes of near-closed cells (default);
  (b) at releases with the seal, the closed cells' volume path running ahead of the opening (bench and singer). Both are
  how closures and near-closures are represented in time — the recurring "chunk-edge" lesson (BODY-MAP §9.9) and the
  missing "tissue at the contact" part (whole view link 4).
- The release physics itself is fine where the representation is consistent: leak + smooth path −1.9 dB, seal with
  fixed volume +3.7 dB / HF −22.7 dB.
- Next (proposal, user decision): one designed change "closures in the body per sample" — contact geometry, gap,
  cell volume and the near-closed cells' areas all moving per sample from one articulator state (not the 10 ms frame),
  judged on the bench first (fixed criteria: level re vowel inside singers ±3 dB on a singer-level vowel; HF inside
  singers; no in-hold spikes over the singers' p90) and then on the line. Not another patch on the current path.
