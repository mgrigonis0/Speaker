# st3b — the fricative source: design (Opus 5.5, 2026-11-17; Fable no longer available, so no consult)

**Question.** One source design for every fricative: where it sits, its spectrum, how levels are set, the test.
**Prediction.** (Design only, nothing built.) The pass table under "The test" below, written before building.
**Reading.** Waits for the build (the user's go; the CHIMERA comparison, `runs/cx1`, comes first).

**Fault (st3).** Our s / sh / f spectra rise with frequency and have no front-cavity peak. In dB re the vowel at
1-4 / 4-8 / 8-12 / 12-20 kHz:

| | men | ours (st3) | ours − men |
|---|---|---|---|
| s | −36.7 / −22.8 / −26.8 / −37.6 | −38.2 / −31.6 / −20.4 / −14.3 | −1.5 / −8.8 / +6.4 / +23.3 |
| sh | −17.9 / −20.9 / −29.4 / −43.4 | −21.6 / −15.0 / −3.8 / −5.3 | −3.7 / +5.9 / +25.6 / +38.1 |
| f | −37.5 / −39.6 / −39.7 / −44.5 | −45.5 / −30.5 / −26.1 / −27.9 | −8.0 / +9.1 / +13.6 / +16.6 |

## What v2 does now (read in `v2.run`)
1. **Source spectrum:** white noise, Butterworth-2 band-pass 200 Hz-10 kHz, so the pressure source is flat to 10 kHz.
   The output is d/dt of the lip flow (+6 dB / oct). A flat source behind a short front cavity therefore rises
   about 6 dB per octave. The higher front-cavity modes (s: about 3 × the first) come out louder than the first.
2. **Place:** two source types, chosen by a hand-picked ramp. The dipole at the teeth edge gets weight
   w = (exit − teeth) / 0.4 cm. The quadrupole, (v/c)² × JAQ, sits at the edge after the narrowest cell, or at the lip
   edge × JLAB 40. s's exit is 0.14 cm behind the teeth, so s gets w = 0.35, a blend that was never designed.
   Both positions are integer cell edges (`kteeth`, `kmin + 1`), so the source jumps an edge when the narrowest cell
   changes.
3. **Gating:** the source switches on `ucon > 0` (the same sample's flow: on/off within each voicing cycle in z, v). It
   uses a linear area ramp 0.5 → 0.3 cm². The speed is low-passed from |flow|, so backflow also counts. No onset
   smoothing. These are the likely click sources.
4. **Geometry the source sees:** s's exit is almost at the incisors, so the exit-teeth chamber is missing. sh has
   lips at 5 cm², no rounding, and no sublingual space, so its front cavity is open and short (peak 7 kHz, men 3).
   f is a 1.5 cm lip tube of 0.1 cm². Its compliance and inertance resonate around 5-7 kHz, the f rise.

So both source and filter are wrong. Fixing the source alone (the st3 NOISE_HI scan) flattens the spectrum but gives
no peak. Fixing the filter alone keeps the rise.

## The design (one rule for every frication noise in the tract; the glottis' aspiration is not touched)

### 1. Where the source sits
Definitions, per sample, from the area function:
- **The constriction:** the narrowest oral cell, extended over the neighbouring cells with A < A_min + 0.2 cm²
  (Birkholz 2014; VTL code reads the same).
- **The exit x_sep:** the downstream end of the constriction (flow separation).
- **D:** the distance from x_sep downstream to the incisor edge (`teeth`, already per frame). D is negative when the
  exit is at or in front of the incisors.

There are three cases, as in Birkholz 2014, *Interspeech/ISSP*, Table 1:

| case | when | where | which phones |
|---|---|---|---|
| **obstacle** | 0 < D ≤ 2 cm | at the incisor edge: the jet hits the teeth | s z sh zh, t d bursts |
| **wall** | D > 2 cm | 0.25 cm downstream of x_sep | k g bursts, any back constriction |
| **free / labial** | D ≤ 0 (exit at or past the incisors) | 0.15 cm downstream of x_sep, at the lip radiation edge if that lies past the opening | th dh, f v, p b bursts |

Rules:
- **The position is continuous.** A source between two edges is split onto both, linearly by distance, as Birkholz
  and VTL do. A moving articulator then moves the source smoothly, with no jumps between cells.
- **The cases blend smoothly.** A raised-cosine blend over D ∈ [0, 0.3] cm between free and obstacle, and over
  [1.8, 2.2] cm between obstacle and wall. The 0.3 / 0.4 cm widths are declared hand-picked: they set no level,
  only how fast the type changes. The same blend weight crossfades the gains and the spectra.
- **One law and one source kind for all three cases:** a series pressure source. The quadrupole (v/c)² form and `JLAB`
  are removed. Their job (f) is the free / labial case with its own gain.
- **The front cavity does the rest.** The source sits inside it: from the exit to the lip opening for the obstacle
  case, from the source to the opening for the others. The network gives its resonances, and the zero from the
  exit-to-teeth segment, with nothing added (Stevens 1998 ch. 8; Shadle 1985).

### 2. The geometry the rule needs (front cavity), measured, not tuned
The rule only gives the men's peaks if the cavities are human. The builder first checks three shapes against our own
anatomy source, the Ruthven rt-MRI masks (`g_anatomy`), on their s / sh / f frames:
- **s:** the exit-to-incisor distance and the lip opening. Today the exit is 0.14 cm behind the incisors.
- **sh:** lip protrusion and rounding (the opening area), and the sublingual space. The sublingual space is added as
  extra front-cavity area, as Espy-Wilson et al. 2000 did for the front cavity and the Southampton fricative thesis
  found sufficient for ʃ.
- **f:** the labiodental channel's length. It should be the short lower-lip-to-incisor-edge channel with the upper
  lip clear, not a 1.5 cm lip tube.

What gets changed: the targets in `g_cons`, as articulator positions, not areas.

### 3. The spectrum: Strouhal-scaled, falling above its corner
- Wide-band white noise (high-pass 200 Hz only), then a **first-order low-pass per sample** with a time-varying
  corner:
  - **Lingual (obstacle and wall):** f_c = 0.15 · v / d. Here d = √(4 A_min / π) and v is the jet speed below
    (Birkholz 2014, after Stevens). Our s: v ≈ 36 m/s, A 0.05 cm² → d 0.25 cm → f_c ≈ 2.1 kHz.
  - **Free / labial:** f_c = 6 kHz, essentially flat (Birkholz 2014; Badin 1989 via VTL).
- **Level normalised to keep the source's rms:** scale by √(f_ref / f_c). The spectral density below the corner then
  goes as v⁵·d, which is Strouhal scaling (total power ∝ v⁶, spread over a band ∝ v/d), so it is not a new number.
- **Slope above the corner:** −6 dB / oct in pressure (first order, Birkholz). After the +6 dB / oct of radiation, the
  radiated spectrum is flat above f_c except where the front cavity puts its peaks. That is the men's shape.
  - **One declared alternative:** second order, −12 dB / oct (what VTL's code uses: s / sh 5 kHz, f 8 kHz, velar
    800 Hz, t / d 1.5 kHz).
  - It is chosen once, on the fit material, by the band test below, and only if first order leaves 12-20 kHz more
    than 10 dB over the men on s and sh.
- **If both orders still leave 12-20 kHz high,** the remainder is the 1D tube's limit (known issue; no cross-modes).
  Then the next physical step is Narayanan & Alwan 2000's distributed dipole: the source spread from the exit to the
  teeth, whose phase spread cancels the upper modes. No output EQ (rejected approach).

### 4. Amplitude, gating and clicks
- **Speed:** v = the outgoing flow at the exit, clipped at 0 (`max(u, 0)`, not `|u|`), then low-passed at 500 Hz
  (unchanged, Birkholz 2014). The instantaneous `ucon > 0` gate is removed, so voicing no longer chops the source on and off.
- **Law, unchanged:** p_s = G_case · ρ v² (v / c) √(A / 0.07) · noise, the same law as today's dipole (Stevens U³A^−2.5).
- **Area tapers:** smooth (raised-cosine) instead of the linear 0.3-0.5 cm² ramp. The source fades out between 0.5
  and 1.0 cm² (VTL). VTL also fades it in below 0.15 cm² during implosions. We keep VTL's onset filter for that job instead:
- **Onset filter:** the amplitude may rise only with a 3 ms time constant on √amplitude. It may fall at once (VTL,
  `calcNoiseSample`; it kills the noise burst during a stop's implosion).

### 5. How the levels are then set
- **Three gains** replace `V2_JET`, `V2_JAQ`, `V2_JLAB`: `G_obs`, `G_wall`, `G_free`.
- **Each is fitted once on the men's atlas** (a-C-a), as the level in **1-12 kHz** re the vowel:
  - G_obs on s and sh **jointly**, with one gain. sh is louder than s only through its bigger front cavity, so this
    is a geometry check: if one gain cannot land both within 3 dB, the cavities are wrong. Do not split the gain.
  - G_free on f and th jointly.
  - G_wall on the k release (no velar fricative in English).
- **Plausibility check (not a constraint):** Birkholz's ratio is obstacle 10 : wall 5 : labiodental 3.
- **What is fitted and what is predicted:** only levels are fitted. The band shapes, centroids, z / v / zh / dh and
  the women are predictions.
- Declared in `body.json` as calibrations with this note as their source. The old three switches are removed from
  `body.json`.

## The test (the design is judged by these, written before building)

**Step 0, before any engine change: a filter probe.** Freeze the mid-hold area function of s, sh, f and th from the
plan. Inject flat pressure noise at (a) today's source edge and (b) the new rule's point. Read the radiated spectrum
in the four bands.
- This separates filter from source.
- If (b)'s first front-cavity peak is not near the men's for s (4-8 kHz band max; centroid 6.6 kHz) and sh (1-4 kHz
  band max; centroid 4.1), part 2's geometry is fixed first.
- Validate the probe before trusting it: its quarter-wave peak for a uniform 2 cm tube must be within 3 % of c/4L.

**Band shapes per phone against the men** (atlas, men, the four bands above, ours − men):

| check | pass |
|---|---|
| s, sh, f, th: every band | within ±6 dB of the men |
| s | 4-8 kHz is its loudest band |
| sh | 1-4 kHz is its loudest band |
| f | 1-12 kHz flat within 6 dB |
| s centroid | 6.6 kHz ± 1 |
| sh centroid | 4.1 kHz ± 1 |
| f centroid | 4.9 kHz ± 1.5 (M4) |
| **held out:** z, v (voiced, not fitted) | bands within ±8 dB |
| **held out:** women's s centroid, no refit | 8.1 kHz ± 1 |

**Atlas and bench:**
- Distances: s ≤ 8.8, sh ≤ 7.3, f ≤ 9.1 (the men's p90s). th and z no worse than st3.
- Levels within 3 dB after the fit.
- Fast bench against `st3_m`: nothing else worse by about 1 dB, 0 non-finite, gate green (re-recorded once; the sound
  is meant to change).
- Clicks in the song (the st3 counter) ≤ 22, the pre-st3 count; st3 had 31.

**What you'll listen for** (poem + test line, before / after):
1. **s is a focused hiss in the middle of the treble.** Not a sizzle or whistle on top, not "tss".
2. **sh is clearly darker than s.** "she sells" should be two different sounds.
3. **s no longer drowns the vowels.** The song should not get quieter around the s's at the same playback gain, and
   s should not be the loudest thing.
4. **No clicks** at the starts and ends of s, sh, f, z.
5. **f is soft and breathy,** flat and weak like a breath through the teeth, not a hiss. th is weaker than s.

## Build order (one fast-mode step, one listen)
0. The filter probe; geometry (part 2) if it fails.
1. The source rule, the spectrum and the gating in `v2.run`, behind one switch (`V2_FRIC2`, default off, until the
   user's ear keeps it).
2. The three gains on the atlas.
3. The test table above, then the bench, then the render for the user.

**Cross-check, CHIMERA** (jamesondh/chimera-vocal-synth, MIT, Rust FDTD; read 2026-11-17). It uses the same
structure: a constriction source about 0.9 cm downstream of the narrowest point, and a teeth obstacle source weighted
smoothly by the distance behind the incisors (0.15-0.5 cm in, fading out at 2.6-4 cm). Its spectra are band-limited
with a 2nd-order low-pass: constriction 350-2600 Hz, teeth 1.2-5 kHz. All its weights are smooth, because "toggling =
audible noise bursts". It has a chain-matrix H(f) of the same network as a test oracle, our step 0. Its log,
experiment 11: sh's front cavity got the mid-oral area law (about 5 cm²) and peaked about 1 kHz low. A narrower law for
the space ahead of the tongue tip (the dental arch, sublingual) raised it and fixed "sheet" heard as "feet" in the male
voice. That is part 2's sh check.
Its sibilants err the other way from ours (s centroid 4.7 kHz against 7.4 for the women it is compared to). Its
corners are therefore no target, but they bound the second-order alternative from below.

Sources: Birkholz 2014 (ISSP; placement, f_c = 0.15 v/d, gains); VocalTractLab backend `TdsModel.cpp` (GPL, read only:
split source, 2nd-order filter, onset filter, tapers); Stevens 1998 ch. 3 and 8; Shadle 1985; Narayanan & Alwan 2000
(IEEE TSAP 8, distributed dipole); Espy-Wilson et al. 2000 (JASA, sublingual space as front-cavity area).
