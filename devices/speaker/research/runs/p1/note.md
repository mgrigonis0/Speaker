# p1 — step 2, probe P1 of `plan-2026-11-11.md`: why aspiration × 9? (2026-11-11 03:00-03:35)

**Question.** Is the × 9 aspiration calibration buying energy on the skirt of LeTalker's 300-3000 Hz band-pass, since
the stop holds it was tuned on are measured at 3-8 kHz (plan hypothesis, from reading `v2.py`)?

**Prediction (plan).** About half of the 19 dB is the skirt: at 1× the breath after p t k is short mainly in 3-8 kHz
and close in 0.3-3 kHz; a broadband source within 6 dB of the published level would match the × 9 stop-edge result
and improve hh by ≥ 1 dB.

**Readings** (no body change; the session-2 renders at 1× / 9×, 12 phrases; 19 h-bearing phrases rendered at 1×,
`runs/p1_asp1`; the man's own release time for both, breath = 10-40 ms after it):
1. **Breath after p t k, ours − man (n 28):** 1×: **0.3-3 kHz −21.5 dB, 3-8 kHz −20.0 dB**; 9×: −14.8 / −10.3. Short in
   *both* bands alike → **the skirt hypothesis is "not this".** And × 9 (+19 dB nominal) buys only +7 / +10 dB there.
2. **The published source is implemented exactly.** pyLeTalker 0.1.0 (PyPI, the Python port of LeTalker, read):
   u_noise = (Re² − 1200²) × n, n band-passed 300-3000 Hz (2nd order), innovation variance (4e-6)² / 12 per sample at
   44.1 kHz, Re = ρ U / (μ L) — all as v2 has them. No unit slip.
3. **h, n 21:** at 1×, ours − man 1-10 kHz −1.4 dB (right overall) but **0.3-3 kHz −11.0 dB**, and ours is much brighter
   (power-weighted mean frequency 5.4 kHz vs the men's 2.4): our h's high band is the glottal jet-noise source, not
   aspiration. At 9×: 0.3-3 kHz **+8.0**, 1-10 kHz **+18.1** — the calibration overshoots h to fill the stops.
4. **Colour after the release** (5-30 ms, 1-10 kHz mean frequency): men p 2.2, t 4.8, k 2.4 kHz; ours p 3.7, t 6.9,
   k 5.1 kHz at both 1× and 9×. The men's noise is breath coloured by the vowel's resonances; ours is dominated by
   high-frequency noise at the opening edge.
5. **Our glottal flow** (4 phrases): h 370-810 cm³/s through 0.40-0.44 cm²; 0-40 ms after p t k releases 160-450 cm³/s
   through 0.21-0.31 cm²; vowels 110-130 cm³/s. Plausible for a man; not compared with a published value (none read).

**Named cause (partial).** One aspiration constant is asked to serve two things that differ by ~10 dB: at the published
level our aspiration is ~11 dB short in h and ~21 dB short after p t k. The extra 10 dB at the stops follows the law
itself (∝ Re², so ∝ U²): our flow after the release is about half the flow in our h (−6 dB) and the window catches its
rise. × 9 splits the difference: h +8 dB too loud in its band, p t k still −15 dB. Separately, the brightness of both
(h and the post-release noise) is the jet source at the glottis / the opening edge — the fricative subsystem (step 6).

**Not run:** the broadband-source test of the plan. Its premise (energy missing mainly above 3 kHz) is contradicted by
reading 1; a spectrum change cannot close a deficit that is the same in both bands.

**For the next steps.** `V2_ASP` stays 9 (the ear preferred it) and stays listed as debt: it is not explained within
6 dB. What would explain it: (a) the men's glottal opening at the release (published area / flow of aspirated stops) vs
ours 0.21-0.31 cm² — step 4 (stops); (b) whether LeTalker's level was ever validated on recorded aspiration (it was
written for breathy vowels) — a literature question; (c) the bright jet noise at the glottis in h — step 6. A woman's
body will move this constant (Re ∝ U / L): read it on `--women` when it changes.
