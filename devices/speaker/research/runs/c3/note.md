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

## Sources for the geometry (2026-11-17, after the user opened every website)
- **Dresden Vocal Tract Dataset** (Birkholz et al. 2020, Sci. Data 7:255, CC0), now in `/home/claude/data/dvtd`:
  - one man and one woman, f s sh ç x l + 16 vowels
  - 3D tracts **with the teeth** (`s?-maxialla.stl`, `s?-mandible.stl`; inner surfaces)
  - the speaker's own recording
  - the flow-driven noise of the 3D-printed replica at 6 powers (`-noise-*.wav`, `-noise-psd.txt`)
  - measured / calculated transfer functions

  **Band shapes** (1-4 / 4-8 / 8-12 / 12-20 kHz, re the loudest band; centroid 1-10 kHz):

  | | shape | centroid |
  |---|---|---|
  | s, replica, subject 1 | −12.9 / 0 / −2.6 / −7.0 | 6.7 kHz |
  | s, replica, subject 2 | −9.9 / 0 / −2.7 / −3.4 | 6.6 kHz |
  | s, NUS men | −14.7 / 0 / −3.7 / −13.8 | 6.5 kHz |
  | sh, replica, subject 1 | 0 / −6.9 / −20.9 / −21.7 | 3.0 kHz |
  | sh, NUS men | — | 4.1 kHz |

  So a real tract with its teeth, blown with air, makes the men's s peak, and sh lower: geometry is the cause.
  The replicas' f is darker than the men's (2.0-2.9 kHz against 4.9). Their own recordings are brighter (7.7-8.7):
  the replica's lip region may not carry f. To check.
- **Yoshinaga 2018** (PhD thesis, Osaka, open). Table 3.1: CT of a Japanese man's sustained /s/ (teeth visible in CT), in
  cm and cm²:
  - back cavity 2.1 × 14
  - constriction 0.10 × 1.0
  - space behind the incisors 0.69 × 0.5
  - between the incisors 1.52 × 0.1, below the upper incisor 0.89 × 0.1
  - lip cavity 2.0 × 1.4

  Table 3.2: the s → sh series with the tongue-to-teeth distance 0-9 mm. In our 1D probe, Table 3.1's front still
  peaks at 11.7 kHz (centroid 6.4). This is to be read against the Dresden replicas: a Japanese [s], or the 1D
  limit above the lip cavity's cross-mode (7.3 kHz in his Table 3.3).
- **USC 75-speaker 3D** (CC BY; held asa, asha, afa, atha; 35 men, 40 women): many speakers, but the teeth are
  invisible in MRI.
- **Next:**
  - Area functions of the Dresden man's s, sh, f (from the STL, teeth included). The 1D probe with the st3b source
    must reproduce his replica's noise spectrum: the check of the probe and the source together.
  - Then the plan's s / sh / f front (incisor gap, space behind the incisors, lip opening, sh's rounding and
    sublingual space) from his geometry, scaled to our anatomy.
- **From the Dresden paper** (PMC7406497, read 2026-11-17 with the user's permission):
  - s1 = the man (39, 1.85 m, a phonetician); s2 = the woman (32, a trained singer).
  - Teeth: plaster casts from dental impressions, laser-scanned and placed into the MRI by affine transforms.
  - The noise: a fan and tank feeding a 3D-printed subglottal horn, 500-3000 mW, recorded 30 cm in front and 30 cm to
    the side, at 48 kHz.
  - Hard PLA walls.
  - The authors' caveat: the replicas' f is the weakest case, "overly smoothed vocal tract geometries" at the
    constriction distorted its noise; the area of the critical constriction is "very important" for a realistic
    noise spectrum. Fricatives pooled: identified 64.4 % (man's replica) vs 82.6 % (his own); woman 35.6 vs 65.8 %.
  - **So: use the man's s and sh** (replica = target). For f use his own recording (`-reference-sound.wav`), not the
    replica.
