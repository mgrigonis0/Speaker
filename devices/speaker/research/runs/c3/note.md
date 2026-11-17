# c3 — C3 step 0: the filter the fricative source sees (Opus 5.5, 2026-11-17)

**Question.** (st3b's step 0.) With the plan's own geometry, does any source position give the men's fricative peaks?
If not, the geometry is fixed first.

**Prediction.** (st3b.) The s peak lands in 4-8 kHz and sh's in 1-4 kHz with the source at the incisors. If not, the
geometry is wrong.

**Method.** `prototype/fric_probe.py`. The plan's mid-consonant area function (aa-C-aa, as the atlas builds it) is
frozen. A flat series pressure source sits at the incisor edge, at the exit, or by the st3b rule. The radiated
spectrum is computed in the frequency domain: lossy cells, rigid glottal end, baffled-piston load. Checked on an ideal
17.5 cm tube: first peak 500 Hz = c / 4L (0.0 %). Results: `filter_probe.json`.

**Reading.**
- **No source position gives a front-cavity peak.** s, z: the loudest band is 12-20 kHz, centroid 5.7 kHz. sh: 8-20 kHz
  with the source at the incisors. f, v: 8-12 kHz. The men's s peaks in 4-8 kHz, sh in 1-4.
- **Why: the incisors are not in the area function.** The plan's s ends:
  - constriction 0.07-0.08 cm²
  - then one cell of 1.36 cm²
  - then the lip tube at 5.03 cm² for 1.7 cm

  In sh the same (5.03 cm² lips, no rounding). The front cavity therefore has no outlet narrowing and does not
  resonate.
  - The teeth enter v2 only as the source's position. There is no incisor gap (upper to lower edge) in the airway.
  - s's exit sits 0.12 cm behind the incisor edge, so there is no space behind the teeth.
  - f's lip tube is 1.6 cm of 0.10 cm².
- **What would fix it, tested in the probe** (the geometry varied by hand, the st3b source low-pass at 2.1 kHz on;
  for sensitivity only, not as values):
  - add an incisor gap of 0.15-0.3 cm² at the incisor edge, a space of 0.4-0.8 cm behind it (exit moved back,
    0.6 cm²) and lips 1-2 cm²
  - s then becomes like the men: 4-8 kHz loudest, the others −8 to −14 dB, centroid 5.9-7.0 kHz (men −14.7 / 0 /
    −3.7 / −13.8, 6.5 kHz)
  - sh with an incisor gap 0.1 and lips 2 cm² peaks at 5.7 kHz; the men's 4.1 needs its longer front: rounding,
    protrusion, the sublingual space
- **Geometry is the larger half of the fault:** a source change alone cannot make the peak.

**What this needs.** The st3b design's part 2, from measurements, not fitted to the men's spectra. The values needed:
- the incisor gap's area as the jaw closes
- the s / sh constriction exit's distance behind the incisors
- the lip opening, protrusion and sublingual space for s, sh, f

Possible sources:
- (a) the Dresden Vocal Tract Dataset (3D tracts of a man and a woman, needs `s3-eu-west-1.amazonaws.com` allowed)
- (b) Narayanan, Alwan & Haker 1995, JASA 98:1325 (MRI area functions of s sh f th z v, 4 speakers); not reachable
  here (paywall; the ICSLP 1994 PDF did not load)
- (c) the Ruthven masks, if their frames hold fricatives (not labelled by phone)

Waits for the user.

- Map: 11 / 05 (the incisors are not in the area function; no front-cavity resonance), a discovery line.
