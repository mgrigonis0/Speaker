# Speaker engine architecture: the full physical model

_2026-11-01. Replaces the "upgrade the tube" plan. User decision: "go with the full version"; no microphone modelling, no breath intakes. Basis: `research/anatomy-audit.md` (parts 1 and 2)._

## Principle

Every sound property comes from a modelled body part obeying physics, with parameters taken from published anatomy and physiology, and every stage is checked against published measurements before it is listened to. No pre-shaped pulses, no statistical patches, no fitted constants standing in for a process.

**What still has to be approximated.** Named up front, each with the method, its accuracy, and how we check it:

| Where | Why not exact | Method | Check |
|---|---|---|---|
| Sound above 4–5 kHz (3D modes) | Full 3D simulation isn't real-time | A 3D layer on the 1D core (option chosen in stage S5 by measuring cost vs accuracy) | Against 3D results/data for /a, i, u, o/ (Blandin, Arnela) |
| Fold tissue | Continuum (FEM) folds aren't real-time | Lumped body-cover model (three-mass / triangular body-cover) with muscle rules | Published F0/CQ/MFDR/threshold-pressure behaviour |
| Turbulence | CFD isn't real-time | Noise sources driven by computed flow, area, Reynolds number and obstacle position | Published fricative/aspiration spectra and level laws |
| Articulators | Real tongue is a muscular hydrostat | Geometric articulator model → area function + length | Published area functions (MRI) and formants |

Everything else (lungs, trachea, glottal flow, tract, walls, losses, nose, side cavities, radiation) is modelled directly.

**Licensing.** VocalTractLab (the nearest existing full system) is GPL-3.0 ([PyPI](https://pypi.org/project/VocalTractLab/)). We implement from the published papers; VTL may be installed locally only as a **measurement reference** (compare transfer functions and outputs), never copied into the device.

## Signal chain (one voice, every sample)

```
 lungs (pressure P_L, volume V_L, elastic recoil)          <- breath/effort control
   │
 subglottal tract: trachea ~12 cm ≈2.5 cm² + bronchial horn to the lungs' compliance
   │           (effective length ~19.5 cm men / 16.0 cm women; Sg1-3 must emerge)
 GLOTTIS: body-cover vocal folds (3-mass or triangular), muscle-driven (CT, TA, LCA, IA, PCA)
   │      glottal area A_g(t) incl. posterior chink;  flow U_g from P_sub, P_supra, A_g
   │      (kinetic + viscous terms, collision), aspiration from flow/Reynolds
 epilarynx tube (+ laryngeal ventricle cavity, false folds as a constriction / later oscillator)
   │
 pharynx ── piriform sinuses (2), valleculae
   │
 velopharyngeal port (area set by velum) ──► nasal tract (two passages, asymmetric)
   │                                              + paranasal sinuses (Helmholtz resonators)
   │                                              + nostril radiation
 oral tract (area function from articulators; length varies with larynx height and lip protrusion)
   ├─ interdental spaces (side branches, articulation-dependent)
   ├─ sublingual cavity (side branch when present)
   └─ noise sources at constrictions/obstacles (teeth, lips) from local flow
   │
 lips: radiation load from the current lip area and frequency
   │
 + 3D high-frequency layer   + wall vibration (every section: mass-spring-damper) radiating weakly
   │
 output pressure (mouth + nose)
```

## Numerical method

- **Time-domain transmission-line / finite-difference model** of the branched tube (Maeda 1982; Birkholz 2004–2007 style), not Kelly-Lochbaum. Why:
  - it supports per-section wall impedance, frequency-dependent viscous/thermal losses ([Birkholz & Jackèl 2004](https://tu-dresden.de/ing/elektrotechnik/ias/stks/ressourcen/dateien/forschung/publikationen/birkholz-2004-eusipco.pdf?lang=en)), kinetic losses at constrictions, and branching;
  - it allows a time-varying section count and length, which Kelly-Lochbaum handles badly;
  - glottal flow solved in the same equations gives Level-1 interaction for free.
- **Rate:** internal oversampling as needed for stability (target 2–4× 44.1/48 kHz). The fold model uses its own sub-steps.
- **Size and cost (estimate):** about 40 tract + 20 subglottal + 25 nasal sections + about 8 side-branch/resonator elements ≈ 100 elements × a few dozen operations × 2–4× oversampling ≈ 10–40 M operations per second per voice. Real-time in C++ on one core (prototype first in Python/numba as before, then the same algorithm in C++ per CONVENTIONS).

## Stages, each with pass criteria fixed before building

**Grouping (user decision 2026-11-02, `research/plan-review-2026-11-02.md`):** **A** tract losses (S1 remainder, on the fixed MRI shapes) → **B** articulation (S3 + the S1 side cavities + consonant geometry: closures, nasals, sonorants; one listening check with sung words) → **C** high frequencies + noise (S5 + S4) → **D** styles (S6 + S7) → **E** port (S8); the UI mockup runs alongside B. The stage texts below keep their pass criteria.

**S1 — Acoustic core** (no voice yet; measured with impulses).
- Branched transmission line; walls (Ishizaka 1975 / Fant 1972 / Hanna 2016 values); viscous/thermal losses; radiation from lip area; subglottal tract; nasal tract with velum and sinuses; piriform, valleculae, ventricle, interdental branches; glottal boundary from A_g(t) (driven by a test area waveform).
- Pass:
  - closed-glottis bandwidths F1 35–90 Hz, F2 50–90 Hz (Fujimura & Lindqvist; Hanna);
  - closed-lips resonance 150–200 Hz (Fant 1972);
  - open-glottis F1 up-shift and widening of the right size (Birkholz 2019; Barney: up to 13 %);
  - Sg1–3 near 550/1330/2180 Hz (male) and 660/1510/2430 Hz (female), visible as pole-zero pairs with an open glottis (Lulich 2012);
  - nasal coupling: F1 attenuation and zeros in the published ranges (Sundberg 2007; Dang & Honda);
  - side-branch zeros: piriform 4–5 kHz (Dang & Honda 1997), interdental below 2 kHz in /i/ (Honda et al.).

**S2 — Living glottis** (first listen).
- Lungs (P_L, volume, recoil); body-cover folds with muscle rules (Titze & Story 2002; five-muscle scheme); interactive flow; collision; chink; flow-driven aspiration.
- Pass:
  - self-oscillation with a realistic phonation threshold;
  - F0 rises with CT and with P_sub (theory 0.5–6 Hz/cmH₂O);
  - SPL +8–9 dB per doubling of excess pressure (Titze & Sundberg 1992);
  - contact/closed quotient: M1 up to ≈70 %, M2 < 50 % (Henrich);
  - flow skewing that grows with epilarynx narrowing (Titze 2004);
  - brightness-per-dB inside the VocalSet range (0.75–0.99 dB/dB) emerging, not imposed;
  - harmonic flicker and coherence in the VocalSet ranges emerging from the physics (the 1/f patch removed);
  - F0–F1 crossing produces audible instabilities only where the literature reports them.
- **Listening check.**

**S3 — Articulators.**
- Geometric model: jaw, tongue body/tip/root, lips (rounding/protrusion), velum, larynx height → area function, length and side-cavity sizes. Coarticulation and kinematics with transition durations in the published range (CV transitions ≈25–48 ms; two-stage release).
- Pass: vowel formants vs published MRI area functions/formants; R1:f0 tuning reachable (Joliveau); a singer's formant cluster reachable with low larynx + ventricle + pharynx widening.
- Listening check (lyrics).

**S4 — Noise sources for consonants.** Flow- and geometry-driven sources (Stevens; Shadle; Birkholz 2014). Pass: published fricative/burst spectra and levels. Adds m/n/ng through the velum, and the full consonant set.

**S5 — 3D layer.** Compare multimodal (few modes), 2D waveguide mesh and precomputed-3D options on accuracy and cost; implement the winner. Pass: high-frequency transfer functions vs published 3D results for /a, i, u, o/. Listening check (1D vs 3D A/B).

**S6 — Performance control on the physical controls.**
- Effort → P_L and adduction; vibrato as CT activation modulation, with larynx height following physically; phrase/note shaping (Sundberg/KTH rules, messa di voce data).
- Style presets as physiological settings (registers, adduction, larynx height, velum, false-fold constriction).
- Pass against VocalSet per style.

**S7 — Extended phonation.** Ventricular-fold oscillator (distortion/growl), vocal fry, register breaks.

**S8 — Real-time C++ engine and the Max for Live device** (CONVENTIONS: header-only C++17, offline tests on Linux, UI mockup first).

## Measurement tools carried forward

`perf_analysis.py`, `harm_analysis.py`, `ref_analysis.py` (VocalSet / vocobox references), `audit_tests.py`, plus new per-stage tests. Every stage reports against fixed pass criteria before any listening.

---

## S1 status (2026-11-01): acoustic core built and measured

Code: `prototype/phys_tract.py` (network, simulator, anatomy builders), `prototype/s1_tests.py` → `renders/s1_tests.json`; figures `renders/s1_open_glottis.png`, `renders/s1_nasal_coupling.png`. Internal rate 176.4 kHz, sections ≥ 0.2 cm. All cases below run in seconds in numba.

| Test | Target (source) | Old tube engine | S1 core | Verdict |
|---|---|---|---|---|
| Uniform 17.5 cm tube, no walls | 477/1430/2385/3340 Hz (quarter-wave + end correction) | – | 476/1435/2393/3354 | pass |
| Closed lips, lowest resonance | 150–200 Hz, BW 75–100 (Fant 1972; Fujimura & Lindqvist 1971) | 974 Hz | **194–196 Hz, BW 94** | pass |
| Closed-glottis F1 bandwidth, half-open vowels | ~35 Hz (F&L 1971) | 140–240 | 27–35 | pass (slightly low) |
| Same, close vowels at realistic F1 (290–330 Hz, constriction 0.1–0.17 cm²) | ~70 Hz (F&L 1971) | 220–530 | **65–102** | pass |
| Closed-glottis F2 bandwidth | 50–90 Hz (Hanna 2016) | 120–830 | 22–102 (back vowels ~25–35) | partial: too narrow for back vowels |
| Opening glottis | F1 up (≤ 13 %) and wider; subglottal pole-zero pairs (Birkholz 2019; Barney; Lulich) | none | F1 +3 %, BW 30 → 51 Hz; pole-zero pairs at ~1270 and ~1950 Hz; F1 of /a/ split next to Sg1 | pass (qualitative) |
| Subglottal resonances | ♂ 554±42 / 1327±77 / 2179±126; ♀ 660±47 / 1513±69 / 2426±101 (Lulich 2012) | none | ♂ 576 / 1252 / 1914 (wall identified on these); ♀ **635 / 1424 / 2191 (validation, not fitted)** | Sg1–2 pass, Sg3 ~12 % low |
| Piriform zeros | 4–5 kHz (Dang & Honda 1997) | yes | dips 4.12 and 5.15 kHz | pass |
| Nasal coupling on /a/ | F1 attenuated; nasal pole-zero pairs; sinus zeros ~450 / 1000 / 1500 Hz (Sundberg 2007; Dang & Honda) | none | pole-zero pairs 950–1300 and 2300–2900 Hz; F1 only ~1 dB weaker; sinus zeros faint | partial: re-test with nasal murmurs in S4 |
| Laryngeal ventricle (~3 kHz, Honda) | – | – | moved to S3: it comes from the larynx geometry, not a side tube | – |

**Physical parameters and where they come from:**
- Wall m = 2.0 g/cm², r = 1100 dyn·s/cm³, in-vacuo 30 Hz: derived from Fant's closed-tract resonance and bandwidth, then checked by the closed-lips test.
- Wetted perimeter: round for wide sections, a slit of 2.5 cm width for constrictions, ~15 cm in the nasal passages (mucosal surface), summed branch perimeters in the lungs (Weibel).
- Heat conduction included.
- Tracheal/bronchial wall 0.43 g/cm²: identified on male Sg1–3, validated on female, total wall inertance ~630 kg/m⁴, inside the 500–2000 range fitted by Hanna et al. 2018.

**Open items carried forward:**
- Back-vowel F2 bandwidths low. Candidates: real cross-section perimeters (from the S3 geometry), cheek/teeth losses, and head-mounted radiation instead of an infinite baffle.
- Sg3 low: bronchial geometry/wall detail.
- Nasal F1 damping and sinus zeros: verify against nasal murmurs in S4.
- The vowel shapes are still the old engine's fitted cosines. S3 replaces them, and their F1s sit higher here because the walls now raise F1, as they do in real tracts.

---

## S2a status (2026-11-01): folds, interactive flow and lungs inside the S1 network

Code: `prototype/phys_glottis.py`, `prototype/s2_tests.py` → `renders/s2_tests.json`; preview `prototype/s2_listen.py` → `renders/s2a_preview.mp3`. Vowel /a/ (male), 176.4 kHz, one 0.6 s case ≈ 2 s.

**What S2a is:**
- Ishizaka & Flanagan (1972) two-mass folds, with the parameter set and tension scaling q of Birkholz et al. (2011, Table 1):
  - masses, springs, collision springs (3k);
  - damping ratio rising with the contact fraction;
  - triangular prephonatory glottis, so contact closes from the front gradually.
- A parallel posterior chink.
- Nonlinear interactive flow (no linearisation): Bernoulli to the minimum area, pressure recovery at the tract entrance (Avanzini & Maratea 2006 eqs. 3–5), van den Berg viscous term, air inertance. Solved implicitly inside the network.
- Lungs as a pressure source behind the Weibel tree.

**Not yet in it:**
- The body layer and the Titze & Story (2002) muscle rules (constants not yet read).
- IF72's cubic spring stiffening.
- Flow noise.
- Lung volume and recoil.
- Physiological fluctuation sources.

| Test | Target (source) | S2a | Verdict |
|---|---|---|---|
| Self-oscillation | – | yes, from 3.5 cmH₂O | pass |
| Phonation threshold | onset ~3–5 cmH₂O, offset lower (Titze 1988; Plant et al. 2004) | onset 3.46, offset 1.69 | pass |
| SPL vs pressure | +8–9 dB per doubling of excess pressure (Titze & Sundberg 1992) | 11.8 dB per doubling of P_sub; 7.2 dB per doubling of P_sub − 0.8·onset | partial (depends on the excess definition) |
| F0 vs P_sub | 0.5–6 Hz/cmH₂O | **−0.04** | **fail**: linear springs; needs amplitude-dependent stiffness (IF72 cubic terms / Titze–Story) |
| F0 vs tension | monotonic | q 0.7/1/1.4/2 → 100/145/196/281 Hz | pass |
| Closed quotient | M1 up to ~70 %, M2 < 50 % (Henrich) | 0–0.46 over the adduction range, 0.24 at default | partial: the pressed end does not reach heavy M1 |
| Adduction → H1−H2 | rises from pressed to breathy | −2.7 → +8.5 dB, flow 108 → 548 cm³/s | pass (direction and span) |
| Brightness per dB over a pressure sweep | 0.75–0.99 dB/dB (VocalSet swells) | 0.80 | pass, emerging (indicative: real swells also change adduction) |
| Flow magnitudes at 8 cmH₂O | Holmberg et al. 1988 tables (not yet read) | mean 264, AC 697 cm³/s, MFDR 1.0e6 cm³/s² | suspect: AC flow looks ~2× typical adult male; check against Holmberg |
| Flow skewing | rises with epilarynx narrowing (Titze 2004) | speed quotient ~2.3–2.5 where measurable | not yet tested against epilarynx; metric fails on some pulses |
| Flicker/coherence | VocalSet ranges | not measured: no fluctuation source yet | open (S2b: neural muscle-activation fluctuation, Manríquez et al. 2019) |

**S2b needs:**
- Body-cover three-mass constants: Story & Titze 1995 Table I, plus the Titze & Story 2002 rules for body mass and stiffness. Available sources:
  - LeTalker code and its instructions (Story, free with credit) — the arizona.edu link redirects to a wpmucdn host and needs the user's approval;
  - Avanzini 2006 (read): G = 0.2, R = 3, H = 0.2, T = T₀/(1+0.8ε), D = D₀/(1+0.2ε), z_n = (1+a_TA)T/3, convergence and mass/stiffness formulas for two masses;
  - arXiv 2108.01115 (read): posture, Kelvin tissue model, five muscles.
- IF72 nonlinear spring coefficients.
- Holmberg 1988 flow tables.

---

## S2b status (2026-11-01): body-cover folds under muscle control

Code: `phys_glottis.py` (`ts_rules`, `simulate_bcm`), `s2b_tests.py` → `renders/s2b_tests.json` (old fitted /a/) and `renders/s2b_tests_story96.json` (MRI /a/ of Story, Titze & Hoffman 1996). The S2a suite was also rerun on the MRI /a/: `renders/s2_tests_story96.json`.

**Sources for the model:**
- Story & Titze 1995: three masses, body + cover.
- Titze & Story 2002: rules from CT/TA/LCA activation to strain, thickness, depth, nodal point, stresses (passive stress-strain curves of cover, ligament and muscle, plus active TA stress), masses, stiffnesses, coupling.
- Titze 2002 appendix: intraglottal pressures with flow detachment and contact.
- Constants checked against Story's LeTalker as repackaged in pyLeTalker 0.1.0. That package is GPL-2.0, so it was used for the published numbers only; no code was taken. Running it as a test oracle was blocked in this environment.
- Collision: LeTalker has none. Added here with the IF72 convention: 3k spring, damping ratio +1 in contact.
- Prephonatory adduction: the Avanzini-reported rule x02 = 0.25 L0 (1 − 2 aLC). The provenance of this rule is uncertain.

**Finding 1 — epilarynx (new):** the narrow MRI epilarynx (0.2–0.5 cm² over ~3 cm) changes the glottal load a lot.
- AC flow at 8 cmH₂O: 941 → 599 cm³/s (S2b) and 697 → 514 (S2a).
- Onset pressure: ~5 cmH₂O in both models.
- The old fitted shapes have 1.2 cm² there. The epilarynx belongs in the S3 geometry, but S2 must be tested on measured shapes.

| Test (MRI /a/) | Target | S2a two-mass | S2b body-cover | Verdict |
|---|---|---|---|---|
| Onset / offset | ~3–5 / lower | 5.1 / 2.0 | 5.3 / 1.8 | edge of range |
| F0 vs P_sub | +0.5–6 Hz/cmH₂O | −1.0 | −0.4 | **fail, both** |
| Max area vs pressure | sublinear, ~0.1–0.3 cm² in speech | 0.14 → 0.61 (4–22 cmH₂O) | 0.19 → 0.87 | **fail: amplitude grows ~linearly** |
| SPL per doubling P_sub | 8–9 dB of excess | 11.3 | 7.6 | definition-sensitive |
| Brightness per dB | 0.75–0.99 | 0.63 | −0.15 | S2a near, S2b fail |
| CT → F0 | rises | – | 125 → 153 → 184 → 299 Hz | pass |
| TA → F0 | rises at low CT (Titze & Story) | – | 87 → 153; no phonation at aTA ≥ 0.4 | partial: operating range too small |
| LCA | phonation over a wide range | – | only aLC ≈ 0.5 phonates | **fail**: adduction rule or missing contact physics |

**Diagnosis:** two gaps remain.
1. Tension does not depend on vibration amplitude. The published stress-strain curves are applied only to the static (posture) strain, not to the extra stretch of a fold that bows sideways, so larger swings don't raise stiffness and F0 can't rise with pressure. Titze 1989 explains the 2–6 Hz/cmH₂O rise through this kind of amplitude-dependent tension.
2. The adduction and contact physics are too crude to give a wide LCA/TA operating range.

**Next:**
- Feed the dynamic strain of the bowing fold (geometric elongation ≈ (8/3)(x/L)²) into the same published stress-strain curves at every step.
- Revisit adduction from posture (arXiv 2108.01115 arytenoid kinematics, already read).

### S2b, step 2 (2026-11-01): bowing strain, triangular glottis, neural ripple

**Dynamic strain:**
- A fold bowed sideways in its first string mode is longer by π²w²/(4L).
- That strain goes through the same published stress-strain curves, and the string stiffness terms are recomputed every step.
- Effect: F0 vs P_sub goes from −0.4 to +0.4 Hz/cmH₂O. It now rises, at the low edge of 0.5–6. Amplitude still grows ~linearly.

**Triangular glottis** (Birkholz 2011; TBCM areas, Alzamendi 2022 eqs. 7a–b — the same geometry):
- Closure zips from the front instead of the whole rectangular slit closing at once.
- Collision acts on the mean penetration, with the IF72 3k convention.
- Forces use the Titze 2002 formulas on area-equivalent half-widths. This is an approximation; Galindo 2017's appendix is unread.
- On the MRI /a/ at 7 cmH₂O, with vocal-process half-widths 0.04/0.03 cm:
  - MFDR 2.9e6 → 1.1e6 cm³/s²;
  - tilt −4.6 → −18 dB;
  - brightness now rises with pressure (−20 → −17 dB over 5–10 cmH₂O).

**Neural ripple** (`mu_pool.py`):
- Titze 1991's motor-unit model, in the Fuglevand 1993 pool form, for CT/TA/LCA (100 units each).
- Twitch contraction times: TA 32 ms (Alipour-Haghighi 1987), LCA 32 ms, CT 93 ms (scaled from posture response times, Vahabzadeh-Hagh 2019).
- Firing rates 30–60 Hz (laryngeal single units). This is a matched choice, not a measured pool constant.
- ISI CV 0.2.
- Activation CV: CT ~1–1.4 %, TA/LCA ~3.5 %.

**Preview** `renders/s2b_preview.mp3` (with ripple) vs `s2b_preview_steady.mp3` (no ripple), MRI /a/, VocalSet-like swells:

| Measure | VocalSet male long tones, straight (quartiles) | with ripple | no ripple |
|---|---|---|---|
| jitter (Praat, %) | 0.23–0.30 | **0.29** | 0.10 |
| shimmer (%) | 1.2–2.4 (excerpts 2.4–3.7) | 3.8 (high) | 0.8 |
| HNR (dB) | 25.5–29.4 | 24.2 | 51.7 |
| fine pitch movement > 12 Hz (cents) | 1.55–2.3 | **1.4** | 0.3 |
| drift < 3 Hz (cents) | 7.8–13.3 | 9.0 | 8.4 |
| harmonic flicker 0–1k / 1–2k / 2–4k (dB) | 0.15–0.28 / 0.43–0.60 / 0.61–0.85 | 0.05 / 0.16 / 0.31 (3–5× low) | ~0.03–0.06 |
| residual coherence across harmonics | ~0.05 (independent) | 0.5–0.7 (moves together) | ~1.0 |
| band levels re 0–1 kHz: 1–2k / 2–5k / 5–10k (dB) | −7.7 / −13.6 / −32.5 (5–10k range −40…−26) | −2.5 / −16.7 / −35.4 | same |

**Reading:**
- Pitch micro-movement and jitter now come from the muscles and sit inside the VocalSet range.
- Harmonic flicker is still too small and too coherent: one source moves the whole spectrum together, while in real voices each harmonic flickers independently.
- The documented missing source is turbulent flow noise at the glottis (aspiration) — next.

### S2b, step 3 (2026-11-01): the roughness

**User verdict on `s2b_preview`:** the rhythm is better, but "a little rough, like a person who can't sing".

**Diagnosis** (`/tmp` runs, each muscle's ripple alone; Praat jitter / shimmer / HNR):

| Ripple source | Jitter | Shimmer | HNR |
|---|---|---|---|
| CT only | 0.07 % | 0.9 % | 46 dB |
| LCA only | 0.22 % | 1.9 % | 31 dB |
| TA only | 0.28 % | 3.7 % | 26 dB |

- The TA tension ripple is the cause.
- Taking the TA ripple out of the fold-shape rules (nodal point, depth) made it worse (shimmer 4.9 %). So it is the tension itself.

**Firing-rate correction:**
- Measured laryngeal single-unit rates in phonation are ~24/s typical, ~30/s maximal, ~6/s at onset (Luschei et al. 1999). The 30–60 Hz used before came from breathing-related spectra.
- With the measured rates, the TA activation CV rises to ~9 % and the render becomes rougher: jitter 0.95 %, shimmer 5.2 %, HNR 16 dB.
- So the pool model with measured rates **overpredicts** perturbation. Titze 1991's own model predicts 0.2–1.2 %, which brackets this.

**What smooths muscle tension in a real larynx, and is missing here:**
1. The viscoelastic tissue dynamics: the modified Kelvin model with series/parallel/activation time constants (Hunter et al. 2004; Titze 2006; the tissue constants are in 2108.01115 Table IV, but the time constants are only in Titze 2006 / Hunter 2004).
2. The real number of motor units per muscle (not found yet).
3. The fold model's oversensitivity to stiffness. This is the same weakness as the narrow TA/LCA operating range and the ~linear amplitude growth.

**Needed:** Hunter, Titze & Alipour 2004 (PMC1550351) and Titze & Hunter 2007 (PMC6371396) — PMC is behind a captcha from here — or Titze 2006, *The Myoelastic Aerodynamic Theory of Phonation*.

`mu_pool.py` now carries the measured rates. The preview in `renders/` was made with the old rates.

### S2b, step 4 (2026-11-01): tissue twitch and real motor-unit counts

The user supplied Hunter, Titze & Alipour 2004 and Titze & Hunter 2007.

**Twitch:**
- Titze's (1996) modified Kelvin fibre model, canine TA constants (Hunter 2004 Tables II–III): activation time 0.01 + 0.05ε s, series time constant 0.044 s (parallel 0.050 s acts on strain rate).
- Driven by an impulse per spike, the cascade peaks at 19 ms, close to the measured TA twitch of 22–32 ms. So it replaces Fuglevand's limb-muscle twitch spread, whose RCT = 3 had put the strongest TA units at ~11 ms — faster than any measured TA twitch. Those fast units made most of the ripple.
- LCA uses the TA constants (twitch 29 ms). CT is scaled ×2.92 (posture-time ratio).

**Unit counts** (Santo Neto & Marques 2008):
- Human intrinsic laryngeal muscles have 268 (IA) to 431 (CT) motor units; TA has the smallest units.
- CT = 431; TA and LCA = 268 (lower bound, pending their own counts).

`renders/s2b_preview2.mp3` (same score as s2b_preview):

| Measure | VocalSet male straight long tones | s2b_preview (old) | **s2b_preview2** |
|---|---|---|---|
| jitter | 0.23–0.30 % | 0.29 % | **0.24 %** |
| shimmer | 1.2–2.4 % (excerpts 2.4–3.7) | 3.8 % | **2.8 %** (slightly high) |
| HNR | 25.5–29.4 dB | 24.2 | **27.0** |
| fine pitch > 12 Hz | 1.55–2.3 cents | 1.4 | 2.7 (slightly high) |
| drift < 3 Hz | 7.8–13.3 cents | 9.0 | 13.2 |
| harmonic flicker 0–1k / 1–2k / 2–4k | 0.15–0.28 / 0.43–0.60 / 0.61–0.85 dB | 0.05 / 0.16 / 0.31 | **0.13 / 0.31 / 0.58** (near the low end) |
| residual coherence | ~0.05 | 0.5–0.7 | 0.33–0.86 (still too coherent → aspiration noise) |
| bands 1–2k / 2–5k / 5–10k re 0–1k | −7.7 / −13.6 / −32.5 dB | −2.5 / −16.7 / −35.4 | −2.6 / −16.6 / −35.3 |

### S2c (2026-11-01): the singer's ear (brought forward from S6)

**User verdict on s2b_preview2:** natural but not musical. Measured, the notes were 29–45 cents off the scale, because each note was set by a CT level rather than a pitch, and each note crept up 12–17 cents with its swell.

`prototype/singer.py`:
- **Pitch map:** the engine's own F0 vs CT activation, measured by simulation (TA 0.2, LCA 0.5, 7 cmH₂O): 0 → 125.7 Hz, 0.3 → 156.7, 0.6 → 189.9. It is monotonic except one point at 0.5.
- **Feed-forward:** each note starts at the CT level that sings its pitch.
- **Pitch-shift reflex:**
  - integral correction of the CT command on the heard F0, delayed 0.13 s (latency 100–150 ms; Burnett et al. 1998; Hain et al. 2001; Larson et al. 2000);
  - integral time 0.2 s (settles within ~0.5 s; Larson et al. 2001);
  - errors over 150 cents are left to the feed-forward.
- **Chunked simulation:** `simulate_bcm_chunk` keeps state between 10 ms chunks and is bit-identical to the single-call simulator. The motor-unit ripple is applied as a ratio to the commanded activation.

**Results:**

| | target | with ear | without ear |
|---|---|---|---|
| Tuning, D3 / E3 / C3 | 0 | +2 / +2 / +2 cents | −2 / −2 / −2 |
| Start → end drift | – | −7 / −15 / −7 | +18 / −2 / +18 |
| Within-note pitch spread, 5–95 % | VocalSet male straight: 30–73 (long tones), 29–63 (excerpts) | 18–29 | 20–38 |
| Jitter / shimmer | 0.23–0.30 % / 1.2–2.4 % | 0.26 / 2.1 | 0.26 / 2.2 |

The within-note spread is already narrower than the VocalSet singers'. What was unmusical was the tuning and the creep.

Open: a slight downward sag at the end of each note, because the delayed loop lags the falling swell.

### S2c, "buzzy" (2026-11-01)

**User verdict on s2c_singer:** in pitch, but a bit buzzy.

**Comparison:** VocalSet male singers on /a/ at the same pitch (frames at 125–170 Hz from `scales/straight/*_a.wav`, 10 singers). Harmonic-peak envelope in dB re the strongest harmonic, medians (IQR):

| band (Hz) | 100–300 | 300–600 | 600–1000 | 1000–1500 | 1500–2000 | 2000–3000 | 3000–4000 | 4000–6000 | 6000–9000 | noise between harmonics 1.2–4 kHz |
|---|---|---|---|---|---|---|---|---|---|---|
| VocalSet /a/ | −13.7 (−16.9…−10.5) | −7.1 | 0 | −14.4 (−15.4…−10.7) | −32.7 | −18.3 | −25.7 (−31.6…−22.2) | −44.3 (−46.9…−37.3) | −44.4 | −20.6 dB (−24.5…−13.5) |
| s2c_singer | −21.5 | −12.8 | 0 | **−2.2** | −37.5 | −20.8 | **−20.2** | **−35.3** | −43.2 | **−28.7** |

**Diagnosis:**
- Lows ~7 dB weak.
- 1.0–1.5 kHz **12 dB too strong**: F1 and F2 of the speech MRI /ɑ/ sit close together. Singers' /a/ is darker (lower larynx, more pharynx), which is S3 geometry.
- 3–6 kHz 5–9 dB too strong: closure too sharp and/or missing high-frequency losses (no head/3D radiation; S5).
- Too clean between harmonics: 8 dB too little noise.

Together: thin, nasal-bright, very pure. That is "buzzy" (kazoo-like).

**Aspiration noise** (Story's LeTalker model — Reynolds number on the glottal width, Re_c = 1200, band-limited 300–3000 Hz noise flow scaled by Re² − Re_c², LeTalker's level) is now in `phys_glottis.simulate_bcm_chunk` and on in `singer.py`. Its effect:
- noise between harmonics: none;
- harmonic flicker coherence 1–4 kHz: 0.48/0.33 → 0.0/0.14, now like VocalSet (~0.05);
- 0–1 kHz flicker: still low.

So the level is far too low to fill the spectrum.

### S2d (2026-11-01): source of the buzz — posture and the bowing fold

**1. Five-muscle posture** (`prototype/posture.py`): Titze & Hunter 2007 CAJ/CTJ dynamics with Kelvin tissue forces.
- Direction cosines: T&H Table 1. Geometry and masses: Alzamendi Table I.
- Joint stiffnesses (Titze 2006 eqs. 3.14–3.19, 3.47–3.53) and per-muscle tissue constants: from the Titze 2006 transcription in the Zañartu lab's published MATLAB code; numbers only.
- Ours: joint damping in the published k(x + t·ẋ) form, and the arytenoid-collision penalty.
- Checks:
  - 100 % LCA closes the vocal processes in 66 ms (T&H: 75 ms).
  - 100 % PCA opens in ~40 ms (50 ms); maximum opening within the published angles.
  - 100 % CT strain is +0.18 — possibly low, unverified.
- `glottis_posture.py` feeds the posture's strain, vocal-process gap and posterior glottal opening (as the chink) into the fold rules. This replaces the hand-picked x0.

**2. Bowing fold** (`phys_glottis._slices`, `tri = 2`):
- The membranous fold is clamped at both ends, so its first mode is a half-sine along the length — the same shape the dynamic-strain term already assumed.
- The glottis is computed in 12 slices, each with its own Titze 2002 pressures; forces and collision enter as modal forces.
- Closure now zips from the ends to the middle instead of the whole slit shutting at once.

**3. Contact quotient corrected:** the "closed quotient" compared with Henrich earlier counted only full closure, while Henrich's is an EGG contact quotient (any contact). Measured as contact: 0.26 (LCA/IA 0.5) to 0.41 (0.8). Real M1: 0.4–0.6.

**4. Source spectrum** (glottal flow, 0.5–4 kHz):

| Variant | Slope | Flow H1–H2 |
|---|---|---|
| Rigid block, hand x0 | −14.5 dB/oct | 7.6 dB |
| Slices, LCA/IA 0.5 | −12.8 | 12.6 |
| Slices, LCA/IA 0.7 | −8.6 | – |
| Slices, LCA/IA 0.8 | −10.4 | – |

- The classic modal slope is ~ −12 (Fant), so the singer uses LCA = IA = 0.5. This is a performance setting chosen against that documented target.
- Strong adduction gives a pressed, buzzy source.

**5. `renders/s2d_singer.mp3`** vs VocalSet /a/ at the same pitch (dB re strongest harmonic):

| Band | VocalSet median (IQR) | s2c (rigid block) | **s2d** |
|---|---|---|---|
| 100–300 | −13.7 (−16.9…−10.5) | −21.5 | **−16.1** |
| 300–600 | −7.1 (−10.9…−3.5) | −12.8 | −11.3 |
| 1000–1500 | −14.4 (−15.4…−10.7) | −2.2 | −7.1 (tract) |
| 2000–3000 | −18.3 | −20.8 | −17.8 |
| 3000–4000 | −25.7 (−31.6…−22.2) | −20.3 | −19.7 (tract?) |
| 4000–6000 | −44.3 (−46.9…−37.3) | −35.4 | **−38.0** |
| 6000–9000 | −44.4 | −43.2 | −44.6 |
| noise between harmonics | −20.6 | −28.6 | −26.2 |
| crest factor | 7.09 dB | 6.65 | **7.08** |

- Tuning: +2/+3 cents. Jitter 0.35 %, shimmer 1.8 %.
- What remains is mostly the tract: 1–1.5 kHz (the speech /ɑ/) and 3–4 kHz (epilarynx/F4 region). These belong to S3 geometry and S5 losses.

### S2e (2026-11-01): "the buzz comes with loudness"

**User:** the buzz comes from loudness, probably louder = brighter.

**Measured:**
- Band growth per dB of level, re 80–1000 Hz, VocalSet male messa (inside notes): 1–2k 0.43, 2–3k 0.28, 3–4.5k 0.51, 4.5–8k **0.26** (IQR 0.13–0.52).
- s2d: −0.2 / 0.29 / 0.53 / **0.76**.

**Tissue stiffening added:**
- Cover springs k(D + ηD³), η = 100 cm⁻²; collision 3k(p + 500p³) (Story & Titze 1995 eqs. 2–6, via a third party's extracted notes; matches IF72's η values).
- Effect: F0 vs P_sub 1.0 → **2.0 Hz/cmH₂O** (inside 0.5–6). Amplitude per doubling ×1.87: slightly sublinear, still too steep.
- High-band growth: 0.76 → 0.61, still ~2× the VocalSet median.

**Own error removed:** the legato pressure dip to 30 % between notes was an unsourced test choice. Now 85 %.

**Main finding:** the loudness and brightness jump from note to note.
- In s2f: D3 ≈ 41–45 dB, E3 ≈ 47–51 dB, C3 ≈ 33–38 dB, at the same breath pressure.
- Reason: changing pitch with CT also changes the posture. Higher CT means a smaller posterior gap (2.3 → 1.0 → 0.5 mm² over CT 0 / 0.2 / 0.4) and a thinner fold, so high notes come out tighter, louder and brighter, and low notes leaky, quiet and dark.
- Real singers keep level and timbre steady across notes. They regulate loudness by ear (loudness-shift reflex, latency ~157 ms, Bauer et al. 2006) and scale pressure and adduction with pitch.

**Side effect of the stiffening:** with pitch now more pressure-dependent, notes sag 24–39 cents as the swell falls, because the reflex lags.

**Open:**
1. Loudness regulation and pitch-pressure compensation in the singer (performance control).
2. Excess high-band growth at high amplitude.
3. Pitch range from CT alone is narrow: 104–165 Hz over CT 0–0.6.

### S2f (2026-11-01): the singer's loudness ear

`singer.py`:
- **Loudness-shift reflex** (latency 157 ms, Bauer et al. 2006): integral correction of lung pressure in the dB domain (engine slope 11.7 dB per doubling of P_sub). The target is the first note's level plus the planned swell.
- **Feed-forward:** each note's pressure for equal loudness, from short simulations. Each note's CT is found by secant search at the pressure it will actually be sung at.
- **Voice-range limit:** a note's pressure is capped so its pitch stays reachable with CT ≥ 0.03 at the swell peak. Low notes come out quieter, as in voice range profiles.
- **Pitch-pressure compensation:** CT is offset for the measured 2 Hz/cmH₂O within a note.
- The pitch correction resets at each note.

**`renders/s2g_singer.mp3` vs s2f:**

| | s2f | s2g | VocalSet |
|---|---|---|---|
| Note levels D3 / E3 / C3 (dB) | 42.4 / 48.8 / 36.0 | 48.2 / 47.8 / 43.0 | – |
| Tilt per note (dB) | −15.2 / −12.6 / −18.6 | −15.7 / −14.5 / −18.6 | – |
| Tuning (cents) | +8 / +7 / +11, sags −24…−39 | +3 / 0 / +6, start→end 0 / +1 / −14 | – |
| Band growth per dB, 1–2k / 2–3k / 3–4.5k / 4.5–8k | −0.11 / 0.39 / 0.64 / 0.60 | −0.38 / 0.39 / 0.78 / **0.31** | IQR 0.16–0.47 / 0.22–0.75 / 0.16–0.62 / **0.13–0.52** |
| Bands 1–1.5k / 3–4k / 4–6k (dB) | – | −8.0 / −20.9 / −39.5 | −14.4 / −25.7 / −44.3 (IQR −46.9…−37.3) |
| Crest factor | – | 7.1 dB | 7.09 dB |

The top band now grows with loudness as in real singers. What remains is 3–4.5 kHz growth and level, and the 1–1.5 kHz excess — both in the tract's frequency region (S3/S5).

### S2g / S3a (2026-11-01): clicks, kazoo, first articulator tier

**User on s2g:** still kazoo-ey; clicks at each note change. Asked that the next step be included in the build.

**Clicks — fixed.** Pressure, CT and the posterior gap all switched in one 10 ms block at note changes. Now each cross-fades over 70 ms (trained singers execute pitch intervals in ~60–70 ms). The high-frequency spike at a note change dropped from 29× to under 6× the median, with tuning unchanged.

**Kazoo — measured, not yet solved.**
- Formant frequencies match VocalSet male /a/ (LPC medians F1/F2/F3 650/1037/2623 Hz; engine 643–789 / 1044 / 2493).
- Peak heights over H1 do not. VocalSet A1 15.6 dB (IQR 12.2–17.4), A2 5.7 (1.3–7.1). Engine s3a: A1 7.7, A2 10.2.
- So F1 is weak and F2 strong and sharp: a nasal/kazoo signature.
- Documented causes:
  - a short contact phase (0.26 vs M1 0.4–0.6), so the open glottis damps F1;
  - F2 bandwidths too narrow (S1 open item: 22–35 vs 50–90 Hz).
- A TA/LCA sweep moves CQ to 0.43 at TA 0.4 / LCA–IA 0.6. Single-F0 A1/A2 are too sensitive to harmonic alignment (±5 dB) to tune on, so they were not used to pick settings.

**S3 tier 1 — vowel substrate** (`vt_model.py`):
- Mean diameter plus 2 PCA modes rebuilt from the 10 MRI vowels of Story, Titze & Hoffman 1996 (Story & Titze 1998 method; 2 modes explain 88 %).
- Singer's lower tract (Mainka et al. 2015, 13 male classical singers): larynx −8 mm, hypopharynx +21.9 % area, epilarynx unchanged.
- On /a/ this alone moves F3/F4 from 2651/3085 to 2460/2910 Hz: the singer's-formant clustering emerges.
- Render: `renders/s3a_singer_aa.mp3`. Bands vs VocalSet: 2–3 kHz −16.6 (in range); 3–4 kHz −34.9, now below the IQR (energy moved into the 2–3 kHz cluster); 1–1.5 kHz −6.2 (still 8 dB high).

**S3 next step, built** — moving tract (`singer.sing` with (midi, dur, vowel) notes):
- The area function is interpolated per 10 ms chunk with 120 ms vowel-to-vowel movement.
- The pitch map and feed-forward are computed per vowel.
- Breath pressure equalises loudness only within ±30 % (close vowels are intrinsically quieter).
- `renders/s3b_vowels.mp3` (a–e–i–o–u):
  - a, e, o, u sing within 12 cents;
  - **/i/ fails:** −223 cents, 16 % unvoiced, high-frequency bursts at its transitions.
  - /i/ is the vowel with F1 lowest and nearest to F0 harmonics and the narrowest oral constriction. That points at the F0–F1 interaction regime (Titze 2008 instabilities) or at the per-chunk area update.

### S3b (2026-11-01): buzz vs kazoo trade-off; pitch ceiling

**User on s3a:** good, but still a bit buzzy.

**New calibrated measure — closure snap.** The 99th-percentile / median ratio of the >6 kHz level in 2 ms frames:
- VocalSet male scales / messa / forte: 2.3–5.2, and never more than 6× the median.
- Engine: modal (s3a, s3e) 3.75 — in range; mid (LCA/IA .55, TA .3) 6.0; chest (.6/.4) unstable in performance; Alzamendi Table IV posture set 8.9.

**Pitch-averaged spectral envelope** (dB re H1, singer /a/, mean over 4 CT levels), RMS error vs VocalSet median:
- chest 5.7–6.4;
- mid 7.1–7.4;
- modal 7.4–8.1.

**The trade-off:**
- More adduction gives a longer contact phase, which strengthens F1 relative to F2 (less kazoo) — but the closures snap (more buzz). The modal setting is the reverse.
- Real chest voice has long contact *without* the snap. The current fold mechanics cannot produce both. This is the core open problem of the source.
- The approximations most likely responsible:
  - Titze 2002 pressures applied per slice;
  - the IF72 collision convention;
  - stepwise contact damping. A smooth version was tried and made it worse; reverted.

**Pitch ceiling:**
- With the current posture, full CT gives about 16–18 % strain, and F0 saturates near 170–176 Hz even in a uniform wide tube. On /i/ it is near 110–116 Hz, which is why /i/ cannot reach F3.
- Real voices: modal range about 2 octaves, and close vowels slightly *higher* F0 than open ones (intrinsic vowel pitch).
- Strain is capped by the CTJ joint stops (Titze 2006 eqs. 3.47–3.53: translation 1.5 mm, rotation 0.2 rad) together with stiff passive fold tissue.
- Alzamendi Table IV's ligament/mucosa ε₂ = −0.3 looks like a sign confusion (their code comments flag it). With the Titze values, strain is still capped at ~0.18.

**Reverted** to the last stable posture (`renders/s3e_aa.mp3`: in tune, no snap). The "i" in the vowel phrase is still broken (−217 cents).

**Next (sourced):** replace the approximations in the contact/force/rule chain with the published triangular body-cover implementation (Galindo 2017 / Alzamendi 2022: `modelTBCM`, `modelTBCMforces`, `CalcBodyCoverParameters` in the Zañartu lab's MATLAB code, numbers and equations only). Then re-test closure snap, contact quotient, pitch range and intrinsic vowel pitch against the same measures.

### S3c (2026-11-01): published TBCM tried; pitch range opened

**Published triangular body-cover model** implemented as fold mode `tri = 3` (`phys_glottis._tb_*`):
- Galindo 2017 / Alzamendi 2022 equations from the Zañartu lab code: block geometry, closed-form collision over the contact length, contact damping continuous in the contact fraction, region-wise pressures, η = 100 / 500 cm⁻², ζ 0.6 / 0.1 / 0.1 + 1, body shear modulus 1000 Pa.
- Result on /a/, mean over 4 CT levels: modal contact quotient 0.27 (slices 0.25); F1/F2 envelope 7.3 / 11.9 (slices 6.3 / 10.7); envelope RMS error 8.3 dB (slices 7.1); F0 106–191 Hz.
- The chest setting does not oscillate at all.
- **It is not better than the slice model,** so the limits are not the slice approximations. It stays in the code for comparison; the singer uses `tri = 2`.

**Pitch ceiling: cause and fix.**
- The posture model's CTJ limits cap fold strain at ~0.18, so F0 stays below ~190 Hz.
- With the Titze & Story (2002) elongation rule (eq. 55; the rule these fold models were built and validated with), and adduction and the posterior gap still taken from posture, F0 vs CT 0…0.8 is:
  - /a/ 128 → 333 Hz (~1.4 octaves);
  - /i/ 91 → 257 Hz;
  - /u/ 118 → 265 Hz.
- The singer now uses this rule. Open: "intrinsic vowel pitch" comes out reversed — /i/ is lower than /a/ at equal CT, while real voices are ~4–5 % higher.

**Singer:**
- Each note's own breath→pitch and pitch→CT slopes are now used for the pressure compensation; the /a/ value had over-corrected /i/.
- The reflex correction is limited to ±0.08 CT (anti-windup).

**Renders:**
- `s3f_aa.mp3`: D3 / E3 / C3 at +3 / +1 / 0 cents. Snap 3.89 (VocalSet 2.3–5.2), with a few spikes at the loudest swell peaks.
- `s3f_vowels.mp3`: a / e / i / o / u at +5 / −3 / **−41** / −1 / −8 cents (/i/ was −217). Snap 6.8, with spikes at the /i/ transitions, where CT jumps 0.35 → 0.6 within 70 ms.

### S3d (2026-11-01): vowel transitions

**Moving tract:** the area function now interpolates per sample within each chunk. The wall-motion volume flow (Maeda 1982 continuity term, dV/dt = ΔA·dx/T) is included, instead of stepping the shape every 10 ms. CT feed-forward and note pressure follow the same 120 ms trajectory as the tract.

**Remaining /i/ → /o/ spikes** (high-band snap ~11 vs VocalSet ≤ 5.2) are not a stepping artifact. They come from F0–F1 interaction:
- Over the first quarter of the movement, F1 rises 293 → 396 Hz and crosses 2·F0 (330 Hz at E3).
- F0 is pulled from 165 to 188 Hz and the level surges ~10 dB.
- The spikes vanish at constant breath pressure, i.e. when the pressure drop toward the louder /o/ (P 7 → 4.9 cmH₂O) does not coincide with the crossing.
- Instability at F1–harmonic crossings is documented (Titze 2008). Its strength here, together with /i/ singing 12–18 % lower than /a/ at equal CT (real voices +4–5 %), suggests the coupling is stronger than in real voices.
- Real singers manage F1 against the harmonics with the jaw, tongue and lips (formant tuning). That belongs in the articulator controls, the next build.

### S3e (2026-11-01): /i/ fixed at the source — the 1996 MRI /i/ was a near-fricative

**Finding:** /i/ was 20–23 dB weaker than /a/ at equal CT and lung pressure, with half the glottal flow (mean 132 vs 262 cm³/s). The cause was the shape itself: the 1996 /i/ palatal constriction is 0.094 cm². At a sung flow of ~250 cm³/s that channel drops ~2–3 cmH₂O, which a real sung vowel does not. Controller patches (more pressure for /i/) could only trade this for pitch errors (−70 c) and spikes.

**Evidence:**
- Ten VocalSet male singers (straight scales, F0 140–200 Hz) sing /e i o u/ within a few dB of /a/ (medians: e +0.3, i −0.7, o +0.1, u +2.3 dB).
- The same speaker re-imaged in 2002 (Story 2008, JASA 123:327) has a 0.35 cm² /i/ constriction. Data from the Zañartu/Alzamendi TBCM code (`getMaleVocalTract_Story2008.m`), spot-checked against the paper's Table I.

**Change** (`vt_model.py`):
- The substrate PCA now uses both sessions (21 shapes; two modes 86 %).
- Each sung vowel uses the session whose formants are closer to the singers' (Praat, F0 100–165 Hz): /a/ from 1996 (633/1063 vs real 650/1060 Hz); /e/ (2002 /e/), /i/, /o/, /u/ from 2002.
- `sung(name)` returns the vowel with the singer's lower tract.
- Bug fixed: the pitch-map cache was keyed by vowel name, so a changed shape reused a stale map. It is now keyed by a hash of the area function.
- The phrase uses one grid at the vowels' mean length. Per-vowel length (lip protrusion, larynx height) needs a moving grid and comes with the articulator controls.

**Result:**
- At equal CT and P: /i/ flow 256 vs 258 cm³/s (was 132); level −12 dB (was −23); pitch −3.6 % vs /a/ (was −14 %).
- `s3f_vowels`: a / e / i / o / u at +5 / −8 / −1 / −2 / −5 cents; levels 45 / 44 / 39 / 49 / 39 dB; snap 3.69 (VocalSet 2.3–5.2).
- `s3f_aa`: +2 / +1 / 0 cents, snap 3.98, no spikes.

**Open:**
- One ~80 ms +1 semitone blip at i→o, where F1 crosses 2·F0 (marginal HF spike).
- Raw /i/, /u/ output is still 12–15 dB below /a/ at equal effort (singers ~0 dB). The loudness plan covers 6 dB of it.
- Intrinsic pitch is still slightly reversed. The real +4–5 % is largely physiological (tongue/hyoid pull on the larynx), so it belongs in the articulator coupling.

### S3f (2026-11-01): onset click traced to the fold model

- Phrase onset rise (-30 → -6 dB): ours 22 ms; ten VocalSet male singers 51/119/260/524 ms (p10/25/50/75). This is a hard attack, heard as a click.
- Added: breath-pressure onset/release ramps (0.25 s) and pre-phonatory adduction from a breathing posture (`BREATH`). These are physiological, but they do not change the rise. Voicing still switches on within ~25 ms.
- Cause, measured (/a/, CT 0.3):
  - The oscillation is strongly subcritical. Onset is at ~3.6 cmH₂O, and at onset the glottal area swing is already half its 7 cmH₂O value, with the level only 10 dB lower. Real voices have ~30 dB between threshold and normal.
  - Oscillation only exists for vocal-process half-gap < ~0.5 mm. At 0.65 mm it stops even at 7 cmH₂O, so there is no breathy, non-contacting oscillation for a soft onset to start from.
- Next: the fold model's soft-phonation range (S2 fold geometry/losses). Pass criteria: phonation up to ~1–2 mm half-gap with rising threshold (excised-larynx data), a level range ≥ 25 dB from threshold to normal pressure, and onset rise inside the VocalSet range.

### S3g (2026-11-01): steady-flow friction fixed; adduction-led soft onset

Probe script: `prototype/s3g_soft.py` (replaces the temporary /tmp scripts of S3f): `growth` / `linear_threshold` (small-motion growth rate after a kick at fixed pressure), `ramp` / `scan` (onset/offset on a 0→10→0 cmH₂O ramp), `level_range`, and `report` (per-note cents, closure snap, onset rise).

**Bug found:** the S1 boundary-layer wall resistance (evaluated at 1 kHz for the formant bandwidths) was also applied to the *mean* airflow. In the 0.2–0.3 cm² /a/ epilarynx and lower pharynx that is ~9× the Poiseuille value, in the wide sections ~250×. At a 1 mm vocal-process half-gap and 7 cmH₂O, the mean supraglottal pressure was 4.2 cmH₂O (real open vowels ≈ 0), leaving ~2 cmH₂O across the folds. Wider gap → more flow → less drive, so the threshold climbed roughly with the gap squared.

**Fix** (`phys_glottis.DC_FC`, `_rdc`, both `simulate_bcm` and `simulate_bcm_chunk`, switch `dcfix`): each tube branch's flow is split by a 5 Hz one-pole low-pass. The fast part keeps the 1 kHz boundary-layer resistance (S1 bandwidths unchanged); the slow part gets steady pipe friction, Poiseuille or Blasius turbulent, whichever is larger. The chunked simulator carries the low-pass state (`Ulp`); the singer passes it across chunks. Result at 1 mm / 7 cmH₂O: supraglottal mean 0.77 cmH₂O, and Psub ≈ lung pressure (the subglottal tree's DC drop also vanished; real lower-airway resistance would give ~1 cmH₂O at these flows: not modelled).

**Small-motion threshold vs half-gap** (CT 0.3, /a/):

| half-gap | 0 | 0.25 | 0.5 | 1.0 | 1.5 | 2.0 mm |
|---|---|---|---|---|---|---|
| before | 2.6 | 1.9 | ~5 | ~20 | — | — |
| after | 2.2 | 1.7 | 2.2 | 5.5 | >11 | — |
| after, uniform 3 cm² tract | | | | ~5 | ~6 | ~7.5 |

Excised larynges phonate with 3 mm vocal-process gaps (Hoffman et al. 2012), and human excised PTP barely depends on posterior gap (Mau et al. 2011); Titze's (1988) threshold rises linearly with half-width. With the narrow MRI /a/ epilarynx, 1.5–2 mm still does not phonate: the narrow tube adds damping at high flow. Not yet explained. Low-frequency boundary-layer friction is one candidate (the fixed 1 kHz value is ~2.6× too large at F0, real friction ∝ √f), but a 300 Hz split test was inconclusive.

**Level range** (modal posture, CT 0.3): 64 dB at 1.5, 84 at 1.75, 100 at 2, 114 at 3, 128 at 7 cmH₂O, i.e. ~44 dB from threshold to normal (was ~10 dB). Pass (≥ 25 dB).

**Onset:** with adduction and pressure ramping together (0.25 s each), the glottis stays too wide to phonate until the pressure is nearly full, and voicing still snapped on. Now adduction leads (`ADD_ONSET` 0.12 s, BREATH → POSTURE), then the breath ramps over `ONSET` 0.45 s through threshold, so the level follows pressure through the soft range. The pitch reflex is held during the onset ramp: the voice starts flat at low pressure (a scoop the singer expects), and integrating that error had left the first note ~40 cents sharp.

**Results** (`renders/s3g_aa.mp3`, `s3g_vowels.mp3`; A/B old→new `s3g_onset_ab.mp3`):
- Onset, voiced part: −36 → −6 dB in 60–70 ms (was 30 ms); steepest 10 ms step 8 dB (was 12). VocalSet −30 → −6 dB: 51/119/260/524 ms (p10/25/50/75), so inside the range at its fast end. The rise barely changes with a longer breath ramp (0.45 vs 0.6 s): it is set by the steep level-vs-pressure just above threshold.
- Pitch: aa −0.6 / −0.4 / +1.3 cents; vowels −6 / −2 / −1 / −3 / −3 cents.
- Snap (`s3g_soft.snap`, same measure on the old mp3s): aa 5.34, max 6.7 (old 5.18 / 5.9); vowels 3.66, max 6.1 (old 5.28 / 7.7). VocalSet 2.3–5.2, max ≤ 6.

**New problem exposed:** with the full transglottal pressure the folds swing too far. At 7 cmH₂O: mean flow 381 cm³/s, AC flow 786, peak area 0.38 cm² (was 262 / 538 / 0.30). Reference values quoted from memory, **not yet checked against the paper**: male speakers at normal loudness ~190 mean, ~330 AC (Holmberg et al. 1988 — tables still unread, as noted in S2a), peak area ~0.2 cm². If they hold, the fold amplitude is ~2× too large; the S2a note "flows ~2× high" would be the same problem, partly masked by the friction bug.

### S2h (2026-11-01): S2 re-audit on the singer's fold configuration

Code: `prototype/s2_suite.py` (the S2 criteria on the configuration the singer uses: posture-mode gap/chink, Titze & Story strain, slices tri = 2, `vt_model.sung('aa')`), `mask_flow_metrics` (flows through a ~1.1 kHz zero-phase low-pass, as a Rothenberg mask / inverse-filter study sees them). Results `renders/s2_suite_dcfix.json` (with the S3g friction fix), `s2_suite_nofix.json`. The older `s2_tests.py` / `s2b_tests.py` test superseded configurations (rigid block, hand x0) and need the old engine's shape cache.

**Human reference values used (verified from the search results, not memory):** one male at normal pitch and loudness: Psub 7.76 cmH₂O, F0 133 Hz, AC flow 507 mL/s, open quotient 0.63, minimum flow 23 mL/s, skewing 1.55, MFDR 544 L/s² (PMC10497319, Table V, participant S2). One subject's sustained /a/: AC ~610 mL/s, MFDR ~645 L/s² (PMC3539821, Table III). Modal mean flow ~100–200 mL/s (Holmberg et al. 1988, as summarised by voicescience.org). The Holmberg 1988 tables themselves are still unread.

**Singer posture (LCA/IA 0.5, TA 0.2) at 7 cmH₂O, through the mask filter:** AC 787 mL/s, MFDR 1273 L/s², mean 378 mL/s, open quotient 0.72, contact quotient 0.22, no full closure. Threshold onset 3.25 / offset 1.05 cmH₂O (pass); F0 +1.9 Hz/cmH₂O (pass); SPL +8.9 dB per doubling of Psub; peak area grows with exponent 0.87 (near-linear).

**Finding:** the "folds swing ~2× too far" is mostly the lax TA 0.2 posture. LCA 0.5–0.7 / TA 0.4 at 7 cmH₂O gives AC 348–367, MFDR 473–558, open quotient 0.47–0.51, mean 138–169, minimum ≈ 0: close to the human values. The MFDR/AC ratio (~1.5 at 182 Hz) matches the human ~1.07 at 133 Hz once scaled by F0, so the pulse shape is right; the posture was not.

**Why the firm posture can't be used yet: the lock-up.** At TA ≥ 0.4 (and at TA 0.45 already at 7 cmH₂O for high CT) the folds lock: contact quotient 1.0 with a tiny ~200–250 Hz flutter (AC < 30 mL/s), and there are pockets with no oscillation (e.g. LCA 0.5 / TA 0.35 / CT 0.05, all pressures). In a phrase (LCA/IA 0.6, TA 0.4) the singer's loop drives through these: notes −159…+535 cents, snap p99 15–17. This is the S3b "long contact without snap" problem in its sharp form.

**Diagnostic (reverted, not adopted):** in `_titze_forces`, with both masses closed, the medial pressure on both masses is the mean (Psub + Pe)/2. Giving the lower mass Psub and the upper mass Pe (the subglottal pressure prying the lower margin open) lets LCA 0.6 / TA 0.4 phonate at 4 cmH₂O for CT 0.05–0.3 (AC ~125 mL/s), but not at CT 0.55. So that convention is part of the lock-up, not all of it. Adopting it needs Titze (2002) Appendix A read for the closed-glottis case.

**S2 status:** pass: threshold, F0 vs Psub, SPL slope, jitter/fine pitch (S2b), source slope (S2d), brightness per dB in the top band (S2f). Fail: contact quotient/flows at a stable posture (lock-up), adduction operating range, amplitude ~linear in pressure, flow skewing vs epilarynx (speed quotient 1.08 MRI vs 2.32 wide: reversed, metric suspect), harmonic flicker near the low end, F0–F1 crossings stronger than real.

**Next (needs sources):** contact physics, read before building: Titze 2002 Appendix A (closed-glottis pressures), Story & Titze 1995 collision, and published contact models for pressed phonation (e.g. Galindo/Zañartu TBCM contact; Hertz-type tissue contact). Then: effort-dependent adduction (soft voice laxer, as Holmberg reports higher leak flow in soft voice; plan S6 item "effort → P_L and adduction"), and re-render.

### S2i (2026-11-01): fold firmness follows breath pressure

**Source:** Zhang 2015 (JASA 137:898; 3D phonation model): real voices keep mean glottal flow near-constant, ~100–200 mL/s (normal range 60–340, averages 120–200; Hirano 1981, Holmberg et al. 1988, Stathopoulos & Sapienza 1993), by tightening approximation as subglottal pressure rises, plus stiffening at high pressure. Strong medial compression does not phonate at moderate pressure (high threshold). The same paper's contact model is Ishizaka–Flanagan-type, tuned to Jiang & Titze (1994) contact pressures. Titze 2002 Appendix A could not be found open (the baillement.com copy omits it), so the closed-glottis pressure convention stays as it was.

**Reading of S2h:** the lock-up at firm settings and low pressure is largely this physical high threshold. The defect was the singer holding one posture at every pressure.

**Calibration** (`out/cal_*.json`; LCA/IA 0.6, CT 0.05/0.3/0.55, P 2–10 cmH₂O, mask-filtered mean flow): the TA that keeps mean flow in 120–200 mL/s without leaving the oscillating range is TA 0.20 / 0.28 / 0.37 / 0.47 at 3.5 / 5 / 7 / 10 cmH₂O (`singer.TA_SCHED`). At 10 cmH₂O flow stays ~230 mL/s even at TA 0.5 (Zhang: lengthwise stiffening needed). LCA/IA 0.6 instead of 0.5: LCA 0.5 has dead pockets (e.g. TA 0.35, CT 0.05).

**Singer:** the posture TA follows the actual breath pressure each 10 ms chunk (`ta_of`), with posture tables interpolated over `TA_GRID`; motor-unit ripple stays on top. Pitch map, note pressures and pitch-pressure slopes use the same rule. The log now carries mean glottal flow and TA per chunk.

**Results** (`renders/s2h_aa.mp3`, `s2h_vowels.mp3`; A/B vowels S3g → S2h `s2h_vowels_ab.mp3`):

| | S3g (fixed TA 0.2, LCA 0.5) | S2h | target |
|---|---|---|---|
| mean glottal flow per note, mL/s | ~380 at 7 cmH₂O (steady) | aa 115 / 142 / 44; vowels 91 / 181 / 242 / 163 / 118 | 60–340, avg 120–200 |
| snap p99 (max), aa / vowels | 5.34 (6.7) / 3.66 (6.1) | 4.51 (5.1) / 4.12 (5.3) | 2.3–5.2 (≤ 6) |
| note medians, cents | within 6 | aa −1 / −1 / +4; vowels −10 / −9 / −1 / +4 / −15 | ±10 |
| within-note pitch spread p5–p95, cents | 18–29 (S2c) | 25–98 (aa 30–44) | VocalSet 30–73 |
| vowel phrase time > 25 / > 50 cents off | 0.19 / 0.10 | 0.34 / 0.08 | – |
| onset rise (−30 → −6 dB) | 50–60 ms | 40–50 ms | 51–524 (p10–p75) |

**Open:** the soft low C3 (pressure capped at 3 cmH₂O) runs at 44 mL/s, below the normal range; /uu/ median −15 cents; onset rise slipped just below the VocalSet p10; firmness-on-pressure makes pitch follow the swell (more within-note movement, mostly inside the VocalSet spread); the closed-glottis pressure convention is unverified (Titze 2002 App. A unread).

### S2j (2026-11-01): collision stiffness set by measured contact pressure

**User on the S2i tests:** vibrato better; open throat better ("throat open a bit more"); looser folds maybe a bit better; all three together "in the right direction" but the kazoo buzz remains. The last note of the /a/ phrase started ~25 dB low and rose: an engine limit, not a performance choice.

**Cause of the low-note dip:** the pitch floor. With CT fully relaxed, F0 was 124–149 Hz (TA 0.2, 3–7 cmH₂O); C3 (131 Hz) could only be reached by dropping the breath to ~3 cmH₂O, just above threshold, and the loudness ear then pulled the level back up. Turning collision off brought the floor to 104–109 Hz, at the folds' lowest natural mode (96 Hz): the contact was acting as a hard bounce.

**Measurement:** peak mid-fold contact pressure (collision force over contact height, at the mid-membranous point where in-vivo sensors sit) was 8–26 × Psub, 3–25 kPa. Measured: excised human larynges 0.51–0.88 × Psub up to ~60 cmH₂O (Mehta et al., as cited by Lebacq et al.); live humans ~0.4–3.2 kPa (Hess et al. 1998; Verdolini et al. 1999), 1–5 kPa in other in-vivo studies.

**Change:** the IF72 / Story & Titze collision law 3k(pen + 500 pen³) is scaled by `singer.COLK` = 0.03 (the existing `colk` argument): 0.16 / 0.79 / 1.40 × Psub at 4 / 7 / 10 cmH₂O (CT 0, TA 0.2). The ratio still grows with pressure (the cubic term), where the measured ratio is roughly constant: the law's shape is an open item.

**Effect at TA 0.2, 7 cmH₂O** (`s2_suite.sim(..., colk=)`): pitch floor 149 → 113 Hz; contact quotient 0.22 → ~0.4; mean flow 376 → 151–216 mL/s; AC 787 → 450–594 mL/s. Human flows now come at the plain posture, so the S2i firmness schedule (which had compensated for the hard contact) is reduced to TA 0.12 / 0.20 / 0.30 at 3.5 / 7 / 10 cmH₂O. Firm postures (TA ≥ 0.37 at CT 0.3) no longer oscillate with the soft contact: they had been sustained by the bounce.

**Renders** (`renders/s2j_*.mp3`; plain, and with vibrato 5.8 Hz ±65 c plus open throat = larynx −16 mm, hypopharynx +45 %):
- /a/ plain: notes +2 / +1 / +4 cents; levels −2.3 / −2.8 / −4.0 dB, last note starts at −3.8 dB (was ~−25); flows 192 / 164 / 197 mL/s; snap 2.89 (max 3.3; was 4.5 / 5.1).
- /a/ vibrato + open throat: −8 / −4 / +5 cents; snap 2.67.
- vowels plain: +5 / −1 / −8 / −1 / +1 cents; snap 4.28; /i/ and /u/ run at the pressure cap (11.2 cmH₂O), flows 310 mL/s, /u/ 11 dB below /a/.
- vowels vibrato + open throat: /o/ −26 cents, /a/ −16.

**Open:** pitch ceiling ~180–210 Hz at LCA/IA 0.6 (no oscillation above CT ~0.7); contact-pressure growth with Psub; close vowels weak (pressure cap, high flow); median pitch with vibrato off by up to −26 cents on /o/.

### S2k (2026-11-01): the kazoo bands; why one collision law can't pass both tests

**User:** still kazoo, located at ~5.2–6.6 kHz and a harsh part at ~12 kHz.

**Measured** (`/tmp`-style probe kept as the method: harmonic peaks in bands re the strongest harmonic, frames at F0 120–170 Hz; 22 VocalSet male /a/ straight scales and long tones fetched with `tools/fetch_references.sh`'s zip reader):

| band (Hz) | VocalSet median [IQR] | s3g (hard contact, LCA 0.5) | s2j (soft, LCA 0.6) | s2k (soft, LCA 0.5) | s2k with hard contact |
|---|---|---|---|---|---|
| 4000–5200 | −44.3 [−46.3…−37.7] | −37.0 | −23.3 | −22.7 | −34.4 |
| 5200–6600 | −49.7 [−50.2…−42.2] | −49.9 | −33.2 | −38.1 | −50.8 |
| 9000–11000 | −54.4 [−56.8…−52.9] | −47.3 | −32.1 | −29.4 | −48.5 |
| 11000–13000 | −57.9 [−63.3…−54.6] | −50.3 | −32.3 | −30.2 | −50.3 |

Harmonic-vs-gap contrast is also ~2× VocalSet in these bands (harmonics too clean).

**Findings:**
- LCA/IA 0.6 (S2i) closed the posterior gap (chink 0.0071 → 0.0006 cm²): ~+10 dB at 4–13 kHz in steady tones. Reverted to 0.5 (`singer.POSTURE`); with soft contact 0.5 has no dead pockets over CT 0–0.7, TA 0.12–0.3, P 3.5–10, and the ceiling rises to ~190–205 Hz. Firmness schedule re-fitted: TA 0.12 / 0.27 / 0.33 at 3.5 / 7 / 10 cmH₂O.
- The soft, measured-pressure collision (COLK 0.03) adds 12–20 dB at 4–13 kHz in the phrase. With the hard collision the 5.2–6.6 kHz band matches VocalSet.
- So contact pressure + pitch floor (want soft) and high-band level (want hard) cannot both pass with one collision law on a fold that moves as one half-sine shape. With soft contact nothing slows the fold as it closes, so every slice shuts at full speed; with hard contact the first slices to touch brake the whole mode and the zipper ends gently, but the bounce raises F0 and contact pressure.
- Real folds deform locally: the touching part stops while the rest keeps moving, so closure spreads along the length. The model's single longitudinal mode cannot do that.
- Steady-tone radiated band levels (dB re 80–1000 Hz) did not predict the phrase renders; judge on renders with the harmonic-peak measure.

**Proposed next (not built):** give each slice its own masses, coupled along the length by the fold's tension (a string of body-cover sections, so contact is local), keeping the published per-slice pressures, the posture and muscle rules, and the measured contact pressure. Pass: contact pressure 0.5–0.9 × Psub; 4–13 kHz bands within the VocalSet IQR (+3 dB); pitch floor ≤ ~110 Hz at 7 cmH₂O; contact quotient 0.4–0.6; flows in the human range; phrases in tune.

### S2l (2026-11-01): sectioned fold and sqrt(f) wall losses

**Sectioned fold** (`phys_glottis` `tri = 4`: `_ms_step`, `_ms_deriv`, `_ms_area`; singer `TRI = 4.0`): each fold is NSLICE = 12 sections along its length, each with lower/upper cover and body masses (per-length shares of the Titze & Story masses, shear springs, coupling and damping), coupled along the length by the fold's tension, T = (k − k_shear) L / π² from the same published fibre stresses (cover tension acts on cover-minus-body displacement, as the cover spring does in the body-cover model). Clamped at both ends. Per section: Titze 2002 pressures for its own areas, collision 3k(pen + 500 pen³)·colk on its own penetration, contact damping. Dynamic strain from the actual shape. Checks: lowest natural frequency 119.4 Hz vs 118.6 Hz for the lumped model (extra modes along the length at 222, 262 Hz); with the hard collision the voice matches tri = 2 (172 vs 173 Hz, same flows). ~10× faster than tri = 2.

**sqrt(f) wall losses** (`HF_FC`, `HF_MULT`, `hffix`, state `hfst`): above 1.5 kHz each branch flow and each section pressure is split into bands (one-pole low-passes at 1.5 / 4 / 8 kHz); the viscous resistance and the thermal conductance of each band get √(f/1 kHz) = 1.58 / 2.38 / 3.32 ×. Below 1.5 kHz unchanged (S1 bandwidths). Effect 2–4 dB at 5–13 kHz in steady tones. (A crude test with the 1 kHz value replaced by 5 kHz everywhere gave far more, but also changes the validated low-frequency bandwidths.) The S1 simulator `phys_tract.simulate` does not have these bands.

**Steady tone, CT 0.3, TA 0.2, 7 cmH₂O, soft contact (harmonic-peak bands re strongest harmonic):** 5.2–6.6 kHz −43.7 (tri 2: −40.5) → −46.3 with sqrt(f) losses (VocalSet −49.7, IQR −50.2…−42.2); 11–13 kHz −46.5 → −50.8 (−57.9); 4–5.2 kHz −26 → −28 (−44.3).

**Phrase** (`renders/s2l_aa_plain.mp3`, `s2l_aa_vibthroat.mp3`): notes −5 / +2 / +1 cents, flows 195 / 162 / 240 mL/s, snap 4.37; bands 4–5.2 −26.5, 5.2–6.6 −40.4, 9–11 −33.3, 11–13 −35.6 (s2k: −22.7 / −38.1 / −29.4 / −30.2; s3g with hard contact: −37.0 / −49.9 / −47.3 / −50.3). The phrase runs firmer (TA 0.27–0.33) than the steady test; firmness adds high-band energy.

**Tract contribution:** the S1 transfer function of the sung /a/ has piriform-made peaks at 4.13 kHz (+10 dB re F1) and 9.1–12.8 kHz (+16…+22 dB) between their zeros (3.58, 4.50, 10.8 kHz). A diagnostic phrase without the piriform sinuses: 9–13 kHz −6…−9 dB, but 3–9 kHz +8…+14 dB. Above ~5 kHz the 1D tube is outside its validity (S5).

**Reading:** the broad 4–13 kHz excess is the closure: with soft, measured-pressure contact the sections still shut at full speed. With the hard contact the same tract gave VocalSet-like bands, so a smooth enough closure can pass through this tract. Next: measure the closing (collision) speed against published values and find what sets it.

### S2m (2026-11-01): closure speed checked; not the cause

**User on s2l:** nothing worse, nothing really better ("same or slightly less"), as measured.

**Reference:** DeJonckere & Lebacq 2020 (J Voice, one trained male, F0 95–125 Hz, PGG + EGG): peak closing velocity 0.5–2.5 m/s; collision speed 0.01–1.08 m/s; collision / peak ratio ~0.1–0.3 up to ~78 dB, up to ~0.7 louder; the braking happens in the last 0.2–2 ms; contact starts at the lower margins and spreads upward. Horáček et al. (high-speed video, physical model) agree that the area declination rate just before collision is well below its maximum.

**Ours** (`prototype/s2_collision_speed.py`, the paper's method: closing rate of the glottal area at the fastest contact growth over the peak closing rate; CT 0.3, TA 0.27, 7 cmH₂O, ~88 dB at 30 cm): sectioned fold 0.48 (hard contact) / 0.45 (soft). One-shape fold −0.02 (the area is already shut when contact grows fastest). A per-point measure (a mid-fold mass's velocity at its midline crossing) gives 1.0, but that is not what the paper measured. Peak closing speeds 0.76–1.09 m/s, in range.

**Reading:** at this loudness, ~0.45 lies inside the measured spread, so closure speed is not shown to be the defect. The soft-contact renders are already ~8 dB too bright at 2–3 kHz, i.e. the excess is a broad tilt above ~2 kHz relative to the strongest harmonic, not a narrow closure artefact.

### S2n (2026-11-01): the kazoo is mostly the source

**Method:** separate source from tract. (1) Our glottal flow derivative vs an LF pulse (Fant 1995, Rd regressions; `tube_engine.lf_params`) with the same Rd (Rd = U_ac·F0 / (0.11·MFDR), mask-filtered; human example from S2h: 1.13). (2) The flow the glottal opening alone would pass, A_g·√(2P/ρ), with no tract feedback. (3) An LF source through our sung /a/ tract (S1 transfer function), vs VocalSet. Scripts: `prototype/s2_source_check.py`, `prototype/s2_lf_through_tract.py`.

**Results** (CT 0.3, 7 cmH₂O; bands dB re strongest harmonic below 1 kHz):

| band | 2–3k | 4–5.2k | 5.2–6.6k | 9–11k | 11–13k |
|---|---|---|---|---|---|
| LF, same Rd (0.78), flow derivative | −30 | −42 | −46 | −55 | −58 |
| ours, opening alone | −24 | −30 | −32 | −43 | −49 |
| ours, actual glottal flow | −15 | −19 | −20 | −29 | −33 |
| LF through our tract (radiated) | −20…−25 | −34…−43 | −58…−60 | −46…−51 | −48…−51 |
| VocalSet male /a/ | −17 | −44 | −50 | −54 | −58 |
| our render s2l_aa_plain | −12 | −27 | −40 | −33 | −36 |

- With an LF source our tract lands near VocalSet: too dull at 3–4 and 5–9 kHz, 6–9 dB too bright at 9–13 kHz (piriform peaks, 1D limit: S5).
- Our own source is 12–20 dB brighter than that across 4–13 kHz. Of the excess, roughly 9–13 dB is already in the glottal opening (closure sharper than LF's return phase), and 10–15 dB more comes from the tract's acoustic feedback on the glottal flow (interaction ripple at all tract resonances, with the narrow MRI epilarynx).
- Finer fold sections (24, 48) change nothing: it is not the section count.
- Caveat: LF's spectrum above ~4–5 kHz is an extrapolation of inverse-filtered data, and LF-through-tract is too dull at 5–9 kHz, so the real source lies between LF and ours there.

**Next decision (source physics):** (a) is our interaction (glottal flow ripple) stronger than measured? Compare with published glottal-flow ripple / interaction measurements, and check the glottis–epilarynx junction (pressure recovery, inertance). (b) the closing phase lacks LF's return phase: what in real folds makes it (vertical contact spread from the lower margin, rounded medial surface, mucosal wave), and add it from published geometry.

### S2o (2026-11-01): listening test and the feedback check

**Listening test** (`prototype/s2_lf_render.py` → `renders/s2n_lf_through_tract.mp3`): an LF source (Rd 1.0) following the pitch and level contour of `s2l_aa_plain`, through the same sung /a/ tract (S1 network, closed glottis, no fold physics). Bands: 2–3k −18.8, 3–4k −26.3, 4–5.2k −33.6, **5.2–6.6k −49.4** (VocalSet −49.7), 6.6–9k −45.4, 9–11k −45.7, **11–13k −45.9** (VocalSet −57.9). With a textbook source the user's first kazoo band is at the singers' level; the ~12 kHz part stays ~12 dB high: that part is the tract (piriform peaks, 1D limit; S5).

**Feedback check** (`prototype/s2_feedback_check.py`; sectioned fold, soft contact, CT 0.3, TA 0.27, 7 cmH₂O): how much the tract's acoustic feedback adds to the glottal flow derivative over the opening-alone flow:
- MRI /a/, epilarynx 0.2–0.5 cm²: +10…+16 dB at 1–13 kHz;
- epilarynx widened to 1.0 cm² (first 3 cm): ~+6…+7 dB (+13 at 4–5.2k);
- uniform 3 cm² tube: ≤ +2 dB, and −11…−25 dB above 6.6 kHz.

**Reading:** the feedback strength is set by the epilarynx width, as source–tract interaction theory says (a narrow epilarynx raises the inertive load and the harmonic energy; Titze 2004/2008; the "twang"/"ring" adjustment). Not a junction bug. Open: whether one speaker's supine-MRI epilarynx (0.21 cm² at its narrowest) is narrower than a classical singer's. Epilarynx width (aryepiglottic narrowing) belongs with the singer-type settings.

**Remaining source item:** the closing phase lacks a return phase (the opening alone is 9–13 dB brighter than LF of the same Rd).

### S2p (2026-11-01): one acoustic model for singing and diagnostics; suites rerun

Following the evening routine-1 audit (`research/routine1-2026-11-01b.md`).

**One model:** the steady-flow friction (`DC_FC`, `_rdc`) and the sqrt(f) wall-loss bands (`HF_FC`, `HF_MULT`) now live once in `phys_tract` and are used by both the S1 simulator (`phys_tract.simulate`, new switches `dcfix`, `hffix`, default on) and the voice simulators (`phys_glottis` imports them). Diagnostics that use the S1 simulator (`s2_lf_through_tract.py`, `s2_lf_render.py`) now see the same tract losses as the singer.

**S1 on the MRI vowels** (`prototype/s1_suite_mri.py` → `renders/s1_suite_mri.json`, `_nolossfix.json`; the old `s1_tests.py` needs the old engine's shape cache): loss fixes off → on:
- F1 bandwidth median 59 → 62 Hz (target 35–90); F2 bandwidth median 38 → 46 Hz (target 50–90: the S1 "F2 too narrow" item, improved, not closed); formant frequencies shift < 1 %.
- Closed lips, /a/: 213 Hz, BW 92 (target 150–200 Hz): **fails** on the MRI /a/ (the old fitted /a/ gave 194). Same with fixes off.
- Open glottis, /a/: F1 673 → 592 Hz (−12 %) at Ag ≥ 0.05 cm², where the target is a rise of up to ~13 % (Birkholz 2019; Barney). **Fails**; same with fixes off. Probably the lowest peak becomes the Sg1-coupled pole next to the narrow epilarynx: not yet examined.
- Piriform dips 3.57 / 4.48 kHz (target 4–5 kHz).

**S2 on the singer's configuration** (`prototype/s2_suite.py` now defaults to `singer.TRI`, `singer.COLK`, firmness `singer.ta_of(P)`; → `renders/s2_suite_current.json`):
- Pass: threshold onset 3.6 / offset 1.06 cmH₂O; F0 +4.3 Hz/cmH₂O; mean flow 141–198 mL/s from 3 to 8 cmH₂O (257 at 10, 376 at 13); contact quotient 0.36–0.45; H1–H2 6.7 → 2.5 dB from soft to loud; peak area now grows sublinearly with pressure (exponent 0.25; was ~0.9: the old "amplitude grows linearly" fail is gone).
- Near: SPL +10.4 dB per doubling of Psub (8–9 dB of excess pressure).
- Fail: **TA ≥ 0.4 does not phonate at 7 cmH₂O at any LCA** (14/28 settings phonate): no firm / chest-belt postures with the soft contact. Flow skewing still reversed (1.85 MRI vs 2.04 wide epilarynx).

**Loudness-matched check** (`prototype/vocalset_brightness_vs_level.py`): within the VocalSet male /a/ files, the loudest vs quietest quarter of frames differ by +2…+5 dB at 2–5 kHz and −3…0 dB above 5 kHz (within-file level spread 1–7 dB; S2e measured ~0.26 dB per dB at 4.5–8 kHz). Our 10–20 dB excess in the kazoo bands cannot be a loudness mismatch.

**Effect on S2n/S2o:** those used the S1 simulator before it had the loss bands; with the bands its high-frequency peaks fall a further ~2–4 dB, so "the tract with an LF source is near VocalSet" holds or slightly improves.

### S2q (2026-11-01): contact physics, first tests (no change adopted)

**Contact-pressure target corrected.** In-vivo human contact pressure from high-speed video with a fitted Hertz (parallel-cylinder) contact model: 1.03 / 1.77 / 3.76 kPa at 72.9 / 81.8 / 93.3 dB (Díaz-Cádiz et al. 2019, Appl. Sci. 9:2384; E* = 16.5 kPa, α = 1.679, p = 4αE*δ/L_c); direct probes 0.5–3 kPa normal (Hess/Verdolini). At normal loudness that is ~2.6 × Psub, so the 0.51–0.88 × Psub target (excised larynges) used since S2j does not describe living voices. Current engine: 0.5–2.4 kPa (CT 0–0.3, 7 cmH₂O), mostly inside the in-vivo range.

**Tests** (sectioned fold, 7 cmH₂O, CT 0.3, harmonic bands re strongest harmonic):
- Contact damping switched off (`CDAMP` 0; the IF72 convention adds 1× critical damping the instant a section touches): 5.2–6.6 kHz −45.1 vs −46.3 dB, 11–13 kHz −47.5 vs −50.8. Not the cause. `CDAMP` kept at 1.0.
- In-vivo linear contact law (new option, `colk < 0`, `HZ_ALPHA`, `HZ_ESTAR`), TA 0.27: overlap ~0.6 mm per fold, contact pressure ~8 kPa (in vivo ~1.8 at this loudness), F0 rose out of the analysis window. Not adopted. Our folds reach contact with more momentum than the in-vivo law tolerates.
- Firmness alone moves the band: TA 0.20 → 0.27 with the soft contact gives 5.2–6.6 kHz −46.3 → −42.2 dB.

**Reading:** the 5.2–6.6 kHz excess is not set by the contact law's stiffness or damping. It is in the shape of the last part of the closure. DeJonckere & Lebacq describe contact starting at the lower margin and spreading upward with tissue compression; our cover has only two vertical masses, so the flow is cut when the lower or upper mass crosses, with no vertical spread of contact. Candidate next step: a cover with finer vertical resolution (several masses through the cover thickness per section), so the closure spreads vertically as observed. Not built.

### S2r (2026-11-01): layered cover

**Model** (`phys_glottis` `tri = 5`: `_lc_step`, `_lc_deriv`, `_lc_pressures`, `_lc_area`; `NV` = 5 layers; singer `TRI = 5.0`): each of the 12 sections has 5 cover layers through the cover thickness plus its body mass. Layers share the section's cover mass, shear spring, tension (acting on layer-minus-body displacement) and damping; adjacent layers are coupled by the cover shear stiffness μ_c·dz·Dc/(T/NV) (μ_c = 5000 dyn/cm², Titze & Story). Rest shape linear from x01 (inferior) to x02 (superior). Pressures along each section's channel: Bernoulli to the detachment area a_d = min(a_exit, 1.2 a_min), Titze 2002 recovery (pkd); in contact Psub below, Pe above, (Psub+Pe)/2 in contact. Collision per layer with the calibrated colk law. Lowest natural frequency 118.8 Hz (lumped 118.6), plus vertical modes.

**Steady tone** (7 cmH₂O, CT 0.3, TA 0.27, soft contact), sectioned → layered: 5.2–6.6 kHz −42.2 → −47.2 (VocalSet −49.7, IQR −50.2…−42.2); 6.6–9 kHz −36.5 → −47.6; 9–11 kHz −31.9 → −42.4; 11–13 kHz −33.5 → −50.2 (−57.9); 4–5.2 kHz −27.5 → −30.2 (−44.3). Mean flow 168 → 129 mL/s, AC 463 → 335. Firm postures oscillate again: TA 0.4 (F0 174, contact quotient 0.94, AC 148 mL/s); TA 0.5 drops to a 67 Hz fry-like mode.

**Phrase** (`renders/s2r_aa_plain.mp3`, `s2r_aa_vibthroat.mp3`): bands 5.2–6.6 −46.5, 6.6–9 −46.4, 9–11 −41.2, 11–13 −44.9 (s2l: −40.4 / −39.2 / −33.3 / −35.6). Notes −6 / 0 / −9 cents. **New instabilities at the swell peaks** (highest pressure and TA): closure spikes on notes 1–2 (snap p99 8.0, max 10.3; VocalSet 2.3–5.2, ≤ 6) and period doubling on C3 (65 Hz from 4.65 to 5.2 s). Probable cause: under-damped vertical (layer) modes. Open: the damping of the cover's vertical modes (tissue viscosity), and whether the TA schedule's top end (0.33 at 10 cmH₂O) is too firm for this model.

### S2s (2026-11-01): brightening with loudness; glitches traced to firm folds at low CT

**User on s2r:** glitches sparse and tiny but audible; kazoo better, but louder → brighter → kazoo returns.

**Brightening per dB** (`prototype/s2_brightness_per_db.py`; steady tones 4–13 cmH₂O, CT 0.3, band re 80–1000 Hz vs radiated level): layered cover 1.09 / 1.13 / 1.19 dB per dB at 4.5–8 / 5.2–6.6 / 11–13 kHz (fixed TA 0.2: 1.24 / 1.26 / 1.07). VocalSet messa (S2e): 0.26 dB/dB at 4.5–8 kHz (IQR 0.13–0.52). About 4× too steep; not caused by the firmness schedule.

**Cover viscosity tested, removed:** viscous coupling between adjacent layers at the measured cover damping ratio (ζ ≈ 0.15, range 0.05–0.45, from Chan & Titze 1999 dynamic viscosity ~1.0 f^−0.85 Pa·s and shear modulus 10–100 Pa) changed the bands by < 0.2 dB at both 0.15 and 0.45: the layers' relative motion is already damped by the cover damping. Removed (no measured improvement).

**Glitches:** cycle-to-cycle alternation of peak glottal area (period doubling): TA 0.2 → 0 % at all CT and P; TA 0.33 at CT 0 → 32 / 20 / 6 % at 4 / 7 / 10 cmH₂O (regular at CT 0.3). Firm folds with a slack CT give a fry-like mode. The firmness schedule is capped at TA 0.27 (`singer.TA_SCHED` 0.12 / 0.27 / 0.27).

**Renders** (`renders/s2s_soft.mp3`, `s2s_normal.mp3`, `s2s_loud.mp3`: the /a/ phrase at P0 = 5 / 7 / 10 cmH₂O):

| | soft | normal | loud | VocalSet |
|---|---|---|---|---|
| level (re loud) | −10.5 dB | −5.9 | 0 | |
| mean flow, mL/s | 106 | 171 | 258 | 60–340 |
| notes, cents | +2 / −7 / −2 | −12 / +1 / 0 | −1 / −1 / −1 | |
| snap p99 (max) | 4.94 (5.9) | 8.22 (9.7) | 4.43 (5.3) | 2.3–5.2 (≤ 6) |
| 5.2–6.6 kHz | −52.3 | −44.9 | −42.3 | −49.7 |
| 11–13 kHz | −54.6 | −44.1 | −37.9 | −57.9 |

Soft is inside the VocalSet range in both kazoo bands; the normal phrase still has closure spikes. Open: the 4× too steep brightening with loudness (the main remaining kazoo cause), the normal-level spikes.

### S2t (2026-11-01): where the loud kazoo comes from

**User on s2s_mid (5.7 cmH₂O, now the default `P0`):** best balance, but a few clicks and a thump audible.

**Split of the brightening per dB of level** (`prototype/s2_brightening_split.py`; layered cover, CT 0.3, 4 / 5.7 / 7 / 10 cmH₂O, bands re 80–1000 Hz): opening alone 0.48 / 0.48 / 0.30 dB per dB (4.5–8, 5.2–6.6, 11–13 kHz), close to VocalSet's 0.26 (IQR 0.13–0.52); actual glottal flow 1.28 / 1.35 / 1.00; radiated 0.79 / 0.94 / 0.68. The fold opening brightens like a singer's; the glottal flow brightens 2–4× faster.

**Not the epilarynx width:** widening the epilarynx to 0.6 or 1.0 cm² lowers the band levels but leaves the flow's brightening at 1.3–1.6 dB per dB.

**Reading:** the flow lags the area (air inertance), so the flow still moving when the area reaches zero is cut off; that cut grows with flow, i.e. with loudness. Real folds avoid a hard cut because the last part of the closure is gradual. Next: compare our closing-phase flow shape vs loudness (closing quotient, NAQ) with published inverse-filtering data, and find what makes our final approach to closure too steep.

### S2u (2026-11-01): closing-phase flow shape vs loudness, compared with singers

**Measured** (`prototype/s2_closing_shape.py` → `renders/s2u_closing_shape.json`; layered cover, CT 0.3, singer TA schedule, /a/, per-cycle medians on the zero-phase low-passed flow; 4 kHz low-pass shown, 1.1 kHz "mask" values in the JSON):

| Ps (cmH₂O) | Psen* | F0 (Hz) | AC (mL/s) | MFDR (L/s²) | NAQ | ClQ | MFDR 4k/1.1k |
|---|---|---|---|---|---|---|---|
| 4.0 | 0.11 | 112 | 312 | 315 | 0.111 | 0.32 | 1.13 |
| 5.7 | 0.58 | 126 | 315 | 514 | 0.077 | 0.27 | 1.40 |
| 7.0 | 0.94 | 135 | 338 | 662 | 0.069 | 0.32 | 1.46 |
| 10.0 | 1.78 | 134 | 647 | 1461 | 0.059 | 0.34 | 1.53 |

*Psen = (Ps − 3.6)/3.6 with our onset threshold 3.6 cmH₂O (S2 status above); whether Björkner et al. define Psen exactly this way is unverified.

**Singer reference** (Björkner, Sundberg & Alku, Interspeech 2005, open text, read via the ISCA archive; the LPV 2006 paper is the journal version, not read): 5 operatic baritones, diminuendo on [pæ:] at ~139 and ~278 Hz, microphone inverse filtering (DeCap), Ps from the [p] occlusion.
- NAQ starts near the sine value 1/π ≈ 0.32 at the lowest pressures, falls fast, and levels off at ~0.07 (low F0) only towards high excess pressure (axis to Psen 12). Values at Psen 0.1–2 are only in Fig. 4a (not read: figure not extractable as text).
- MFDR vs Ps, power fits: 20.5·Ps^1.53 and 18.4·Ps^1.35 (the paper's figure does not label which fit is which F0; the steeper one taken as low F0 because the text says low F0 rises more steeply). At low F0 that gives 170 / 293 / 398 / 689 L/s² at 4 / 5.7 / 7 / 10 cmH₂O.

**Comparison:**
- NAQ: ours is already 0.06–0.08 from 5.7 cmH₂O (Psen ≤ 2), i.e. at or below the singers' *loudest* asymptote. Our pulses close like a pressed or very loud voice at soft-to-normal effort.
- MFDR: ours is 1.9 / 1.8 / 1.7 / 2.1 × the singers' fit (4 kHz low-pass). The pressure exponent is similar overall (ours ~1.7 vs 1.53), so the excess is mostly a constant factor of ~2.
- ClQ does not fall with effort (0.27–0.34): the closing phase is not getting shorter. Instead the steepest part of the drop gets narrower: the MFDR ratio between 4 kHz and 1.1 kHz low-pass rises 1.13 → 1.53, and AC flow barely changes from 4 to 7 cmH₂O (312 → 338) while MFDR doubles.
- Flow vs the area-only flow (A·√(2Ps/ρ)): the flow's derivative peak is 2.1–2.6 × steeper (AC-normalised), its half-width 0.05–0.09 T vs 0.15–0.24 T, and the ratio grows with effort. The steepest drop comes ~0.1 T *before* the area minimum (4 and 5.7 cmH₂O; at 7 and 10 the area sits on the chink floor and the timing measure is not valid), and at the area minimum the flow is already within 2–8 % of AC of its minimum.

**Reading (revises S2t):** the flow is not chopped at the instant of closure. The skew happens during the descent: inertance makes the flow's fall much shorter and steeper than the area's fall, and more so with effort. Some skew is normal (Rothenberg), but ours gives ~2× the singers' MFDR and singer-loudest NAQ at normal effort.

**Caveats:** our F0 rises with Ps (fixed CT), the singers held pitch; the singer study's filtering bandwidth is not stated in the text; the fit-to-F0 assignment is inferred; VocalSet levels are not calibrated, so "same SPL" comparisons are not possible.

**Still needed:** Björkner et al. Fig. 4a values (NAQ at Psen 0.1–2) and Sundberg, Andersson & Hultqvist 1999 JASA equations (MFDR, ClQ, AC vs Ps): full texts from the user.

### S2v (2026-11-01): why the flow falls so fast — split of the pulse skew

**Tool:** `prototype/s2_closure_anatomy.py` runs an instrumented copy of `simulate_bcm` (patched at import; engine file untouched) that also records supraglottal pressure, membranous/chink flow, each section's narrowest half-width and each layer's contact. NAQ is computed three ways per cycle (4 kHz low-pass): *area* = A·√(2·Plung/ρ) (no interaction), *qs* = quasi-steady flow through the same area with the actual transglottal pressure (adds the tract's pressure swing), *flow* = the model's flow (adds the glottis' own air mass). → `renders/s2v_closure_anatomy.json`.

| Ps | F0 | NAQ area | NAQ qs | NAQ flow | MFDR | Psup min | Psub max | ΔP at MFDR / cycle mean | sections closed | closure spread along fold |
|---|---|---|---|---|---|---|---|---|---|---|
| 4.0 | 112 | 0.234 | 0.135 | 0.103 | 339 | −7.8 | 6.1 | 3.2 | 10/12 | 0.11 ms |
| 5.7 | 126 | 0.177 | 0.091 | 0.071 | 547 | −12.2 | 8.5 | 3.3 | 11/12 | 0.37 ms |
| 7.0 | 134 | 0.150 | 0.078 | 0.065 | 691 | −13.6 | 10.3 | 3.0 | 12/12 | 0.04 ms |
| 10.0 | 134 | 0.155 | 0.072 | 0.056 | 1521 | −29.4 | 16.8 | 3.7 | 12/12 | 0.15 ms |

(pressures cmH₂O, MFDR L/s²; Psub max at the MFDR instant, as Sundberg et al. 2013 J Voice 27:411 report in vivo: the main positive subglottal peak is synchronous with MFDR — abstract only.)

- **Most of the skew is acoustic loading:** at the steepest drop the transglottal pressure is ~3× its cycle mean (above the folds −12 cmH₂O at 5.7 lung pressure, −29 at 10; below +8.5 / +17). That alone halves NAQ (0.18 → 0.09 at 5.7). The glottis' own air mass takes it to 0.07.
- **The closure is simultaneous along the fold:** all closing sections reach their minimum within 0.04–0.37 ms (≤ 5 % of the period), despite the tapered rest shape. Published closing-zipper durations: not found as numbers (Herbst et al. 2014 JEB, excised canine, quantify only an opening zipper ~2.8 ms; unverified for human closing). Contact starts at the inferior layer in every cycle, as designed.
- **Epilarynx sweep** (`prototype/s2_epilarynx_naq.py` → `renders/s2v_epilarynx_sweep.json`; first 3 cm widened, MRI narrowest 0.21 cm²): at 5.7 cmH₂O NAQ 0.071 / 0.092 / 0.100 / 0.104 and MFDR 547 / 413 / 364 / 346 for MRI / 0.6 / 1.0 / 1.5 cm²; the supraglottal dip shrinks −12.2 → −5.6 cmH₂O. Widening moves NAQ and MFDR toward the singers (S2u), but **is not a fix**: the singer's formant needs the epilarynx outlet ≤ ~1/6 of the lower pharynx (Sundberg 1974; Titze & Story 1997), i.e. real singers keep it narrow and still show NAQ above ~0.07 except at their loudest.

**Reading:** with a singer-narrow epilarynx our tract loads the glottis harder than the singers' data allow, or the area pulse is itself too abrupt (area-only NAQ 0.15–0.23 with the closure happening at once along the whole fold), or both. Deciding which needs measured pressure swings next to the folds (sub- and supraglottal, in vivo or excised with a tract) for a known Plung, and closing-phase area shapes / zipper durations from high-speed imaging.
**References still to read (full text):** Sundberg et al. 2013 J Voice 27:411 (subglottal waveform amplitude), plus S2u's list.

### S2w (2026-11-01): singers' NAQ measured ourselves (VocalSet + IAIF), same pipeline on the engine

**Pipeline** (`prototype/iaif.py`): IAIF (Alku 1992; COVAREP-style steps), 16 kHz, 40 ms frames with overlap-add of the flow derivative, leaky integrator 0.99, per-cycle NAQ = AC / (MFDR·T) and ClQ (peak → within 2 % AC of the minimum).
**Validation** (`prototype/s2_iaif_validate.py` → `renders/s2w_iaif_validate.json`):
- LF pulses (Fant 1995 Rd 0.4–2.0, F0 110/140 Hz) through an all-pole male /a/ + lip radiation + noise: IAIF NAQ / true NAQ 0.94–1.17 (overestimates only the most pressed pulses, Rd 0.4–0.6 at 140 Hz, +10…+17 %).
- The engine's radiated sound vs its own glottal flow: 0.90 / 0.95 / 1.04 / 1.00 at 4 / 5.7 / 7 / 10 cmH₂O. ClQ less reliable (±0.08).
- (Bug fixed during validation: the Rd → Rgp formula was inverted at first; true LF NAQ now ≈ 0.11·Rd as it should be.)

**VocalSet** (`prototype/s2_vocalset_naq.py` → `renders/s2w_vocalset_naq.json`): male /a/ long_tones straight + messa di voce, 11 singers; Praat pitch; 100 ms frames on held notes (±1 semitone); **only frames at F0 100–180 Hz** (median 125–134 Hz, same as the engine's 112–134 Hz), because NAQ rises with F0 and the files span 124–370 Hz. Levels are within-file only (VocalSet is not calibrated). 17 files from 10 singers keep low-note frames.
- NAQ, quietest vs loudest quarter of each file's low-note frames: **soft 0.154 (IQR 0.137–0.165), loud 0.103 (0.094–0.122)**.
- Slope over files with > 10 dB range: median **−0.0053 per dB** (−0.0016 … −0.0076).
- Pooled by level re each file's loudest low-note frame: 0.194 (−30…−20 dB), 0.176 (−20…−15), 0.156 (−15…−10), 0.138 (−10…−5), 0.109 (−5…0).
- Consistent with Björkner et al. 2005 (S2u): NAQ near 0.07 only at the very loudest.

**Engine, same pipeline:** NAQ 0.099 / 0.074 / 0.071 / 0.057 at 4 / 5.7 / 7 / 10 cmH₂O (levels −15.3 / −8.9 / −7.0 / 0 dB re 10 cmH₂O), slope −0.0027 per dB; ClQ 0.26–0.32 (singers' median ~0.45, wide spread, tentative).

**Verdict (does not depend on how the levels are aligned):** the engine's *softest* note (4 cmH₂O, just above threshold) already has the NAQ of the singers' *loudest* quarter (0.099 vs 0.103), and the default 5.7 cmH₂O (0.074) is below the singers' loud IQR. Across its range the engine is ~1.5–2× too low in NAQ (too pressed / too abrupt a closing), and its NAQ changes with level at about half the singers' rate. Target for the fix: NAQ ~0.15–0.19 at soft, ~0.13 at the default, ~0.10 at loud (−0.005 per dB), measured with this same pipeline.

### S2x (2026-11-01): lever test — phonation adduction is the lever

**One-at-a-time test** (`prototype/s2_lever_test.py` → `renders/s2x_lever_test.json`; 4 / 5.7 / 10 cmH₂O; NAQ on the model flow, = IAIF ±10 %; brightening = radiated 4.5–8 kHz re 80–1000 Hz per dB of level):

| variant | NAQ 4 / 5.7 / 10 | mean flow 5.7 (mL/s) | brightening (5.7→10) |
|---|---|---|---|
| base (LCA = IA 0.5) | 0.111 / 0.077 / 0.059 | 137 | 0.84 |
| adduction 0.4 | 0.244 / 0.179 / 0.109 | 351 | 0.09 |
| adduction 0.3 | no oscillation below 10 | — | — |
| TA × 0.5 | 0.118 / 0.083 / 0.056 | 278 | 0.73 |
| collision × 0.5 | 0.113 / 0.077 / 0.061 | 136 | 1.21 |
| convergence × 2 | 0.134 / 0.094 / 0.063 | 135 | 1.57 |
| no exit pressure recovery (ke = 0) | 0.119 / 0.083 / 0.061 | 122 | 1.15 |

Only adduction moves NAQ to the singers (S2w) and removes the kazoo; firmness, collision, surface shape and the jet's pressure recovery each move NAQ by < 0.02.

**Adduction sweep, brightening fitted over 4 / 5 / 5.7 / 7 / 8.5 / 10 cmH₂O** (`renders/s2x_adduction_sweep.json`, `s2x_brightening_fit.json`):

| LCA = IA | NAQ 4 / 5.7 / 10 | NAQ slope per dB | mean flow 4–10 (mL/s) | brightening 4.5–8k / 5.2–6.6k | vocal-process gap x02 (mm) / chink (mm²) |
|---|---|---|---|---|---|
| 0.50 | 0.111 / 0.077 / 0.059 | −0.0033 | 130–251 | 0.96 / 1.10 | 0.10 / 0.68 |
| 0.45 | 0.183 / 0.114 / 0.070 | ≈ −0.005 | 224–344 | **0.24 / 0.21** | ≈ 0.30 / 1.5 |
| 0.44 | 0.201 / 0.127 / 0.077 | −0.0055 | 244–366 | −0.06 / −0.04 | 0.34 / 1.65 |
| 0.43 | 0.209 / 0.140 / 0.086 | — | 266–389 | −0.02 / 0.10 | — |

Targets: singers' NAQ soft 0.154 / loud 0.103, −0.0053 per dB (S2w); VocalSet brightening 0.26 (S2k). **0.45 meets the brightening target almost exactly and the NAQ slope; NAQ at the default 0.114** (singers 0.10–0.15 over their range). Mean flow rises to 224–344 mL/s: inside the normal range 60–340 (Zhang 2015 summary of Holmberg 1988 et al.), above the speech averages 120–200 that the TA schedule was calibrated to (S3-era calibration); singers' flows not checked.

**Reading:** the kazoo was a posture problem, not missing physics. At LCA/IA 0.5 the vocal processes sit 0.1 mm apart, so the folds close fully and at once, like a pressed voice; ~0.3 mm (0.45) leaves the gap a breathy-free classical "flow phonation" keeps, and the closure is no longer a slam.

**Phrase check** (`prototype/s2x_render.py` → `renders/s2x_<add>_<mid|loud>.mp3`, `s2x_render.json`; vowel phrase /a e i o u/):

| | cents per note | snap p99 / max | onset rise | note pressures (cmH₂O) |
|---|---|---|---|---|
| 0.5, 5.7 | 10, 1, −8, 8, 1 | 6.99 / 10.2 | 40 ms | 5.7 … 9.12 (cap on /i/, /u/) |
| 0.5, 10 | 0, −19, −14, −13, −7 | 9.12 / 10.8 | 120 ms | 10 … 16.0 (cap) |
| 0.45, 5.7 | 9, −2, 0, 12, 6 | 5.92 / 23.4 | 50 ms | 5.7 … 7.8 |
| 0.45, 10 | −4, 0, −3, 8, −1 | 5.32 / 6.2 | 70 ms | 10 … 16.0 |
| 0.44, 5.7 | 8, 0, 6, 1, 2 | 6.04 / 17.5 | 50 ms | 5.7 … 7.3 |
| 0.44, 10 | −5, 3, 3, −5, 2 | 5.25 / 6.3 | 70 ms | 10 … 15.3 |

Tuning better (all notes within ±12 cents), close vowels off the pressure cap at the default effort. Snap p99 improves (7.0 → 5.9 at 5.7, 9.1 → 5.3 at 10) but still above ≤ 5.2, and one isolated click at the default effort (max 23 at 0.45, 17 at 0.44; not yet located). Not adopted yet: waiting for the listening check.

### S2y (2026-11-02): the "throat crackle" with adduction 0.45, and where the remaining odd timbre is

**User (listening A/B, s2x):** 0.45 sounds better than 0.5, but a throat crackle appeared and the sound is still a bit weird.

**Crackle = sporadic single-cycle pops at note changes**, not a steady roughness: per held note jitter 0.20–0.37 %, shimmer 0.6–3.2 %, HNR 27–37 dB (Praat, middle 60 %), the same as 0.5. In `s2x_0.45_mid` the largest event is one cycle at 2.5× its neighbours' amplitude 44 ms after /e/ → /i/ (>6 kHz level 23× median), with no period change; a 60 ms burst around /i/ → /o/ (2.9 s) is in both 0.5 and 0.45.
- Not contact onset: slow 4 → 9 cmH₂O ramps on /a/ and /i/ at 0.5 and 0.45 give no pops and regular contact from 4.3 cmH₂O (`prototype/s2y_contact_onset.py` → `renders/s2y_contact_onset.json`).
- Not the pitch-reflex reset at note starts (correction only −0.002 … −0.003).
- Context-dependent: a shorter /a e i/ phrase (`prototype/s2y_pop_probe.py`) has no pop at /e/ → /i/ but a 60 ms burst at the phrase release.
- Seen at note starts: the CT command steps by ~0.01 within one 10 ms chunk (per-note pitch-pressure compensation coefficients switch at the boundary), while pressure, vowel and adduction also move. Suspect, not yet proven.

**Remaining odd timbre (/a/, middle of note 1, vs 9 VocalSet singers' low-note /a/, bands re 80–1000 Hz):** 1–2 kHz **+11 dB** (engine +0.8 vs singers −10.4, IQR −13.9…−6.3), 2–3.5 kHz −4 dB (less singer's-formant ring), 6.6–8 kHz −5, 8–13 kHz **+4** (the known 1D-tract fizz, S5), 13–16 kHz −5. The largest difference is in the F2 region of /a/: a tract (vowel shape / formant bandwidth, S1) matter, not the folds.

### S2z (2026-11-02): adduction 0.45 adopted; the pop found and fixed; the /a/ 1–2 kHz excess located

**Adopted:** `singer.POSTURE` LCA = IA 0.45 (user: 0.45 sounds better than 0.5), `ENGINE_TAG` `_lca.45`; `s2_suite.POST` now follows `singer.POSTURE` (it had 0.5 hard-coded).

**The pop (s2x_0.45_mid, 2.044 s, one cycle 2.5× its neighbours, >6 kHz 23× median).** Traced with `prototype/s2z_pop_trace.py` (wraps `simulate_bcm_chunk`, logs inputs/outputs per 10 ms chunk): the firmness `ta_of(P)` was one value per chunk, so the posture's rest gaps (x01, x02, from the TA_GRID tables) jumped by up to 0.03 mm (12 % of the gap) at each chunk edge when the breath moved fast (here the /e/ → /i/ pressure rise, TA 0.17 → 0.23 in 60 ms, crossing TA_GRID's first entry). **Fix:** `sing` ramps TA (and so the rest gaps) linearly across each chunk from the previous chunk's value (`ta_rows`, passed as `ta_post` per row). Also made glide: the per-note pitch-pressure compensation gain (smoothed over VOWEL_TRANS like the CT trajectory; it stepped the CT command ~0.01 at note starts) and the pitch-reflex reset (old correction fades over 50 ms). Those two alone did not remove the pop (`renders/s2z_glide.json`: still 22.9×).

| vowel phrase | cents | snap p99 / max | >6 kHz events > 8× |
|---|---|---|---|
| 0.5, 5.7 (s2x) | 10, 1, −8, 8, 1 | 6.99 / 10.2 | 11 |
| 0.45, 5.7 (s2x) | 9, −2, 0, 12, 6 | 5.92 / 23.4 | 8 (pop 23 at 2.04 s) |
| 0.45 + glides + TA ramp, 5.7 (`s2z_ramp_mid.mp3`) | 10, −1, 0, 12, 7 | 6.29 / 11.4 | 4 (0.92 s; 2.91–2.93 s) |
| 0.45 + glides + TA ramp, 10 (`s2z_ramp_loud.mp3`) | −4, 1, −4, 8, −1 | 5.33 / 6.2 | 0 |

Remaining: a ~10–11× burst at 2.91 s (also in 0.5), coinciding with the release of the /i/ palatal constriction (narrowest tract area 0.35 → 0.54 cm² in 30 ms, start of the /i/ → /o/ move); one at 0.92 s (/a/ → /e/ move start). Not located further. Snap p99 still above ≤ 5.2 (6.3 / 5.3).

**/a/ 1–2 kHz (S2y +11 dB):**
- Source vs tract by the S2w IAIF pipeline (`prototype/s2z_split_1k2k.py` → `renders/s2z_split_1k2k.json`; 9 VocalSet singers vs the engine's first note): source +1.7 dB, **tract +10.2 dB**. Formant frequencies match (F1 640 / F2 1038 Hz vs singers 641 / 1021); Praat bandwidths 91 / 24 Hz vs singers 185 / 296 (Praat on sung tones; indicative only).
- Half of it is a single-note coincidence: the first note is D3 (147 Hz), its 7th harmonic (1028 Hz) sits on F2. Averaged over pitch (`prototype/s2z_f2_pitch_avg.py`, 9 steady /a/ at F0 111–154 Hz, 5.7 cmH₂O → `renders/s2z_f2_pitch_avg_full.json`): 1000–1150 Hz **+5.7 dB** (just above the singers' IQR), 1450–2200 Hz **−6 … −11 dB** (valley between F2 and F3 too deep).
- Tract transfer (closed glottis, singer /a/): F1 624 / 73 Hz, F2 1058 / 51 Hz, F3 2447 / 75 Hz; with the glottis open (0.02–0.05 cm²) a subglottal-coupled pole appears at 1.27–1.9 kHz.
- **Reading:** peaks too tall and valleys too deep = formants too narrow, the S1 open item (F2 bandwidth median 46 Hz vs 50–90). The fix belongs to the tract's loss physics (S1 missing parts: valleculae, ventricle, interdental/sublingual cavities, two nasal passages, wall radiation); no loss factor is tuned here.

**S2 suite with the adopted posture** (`renders/s2_suite_s2z.json` vs `s2_suite_current.json`, LCA/IA 0.5): threshold onset 3.94 / offset 1.76 cmH₂O (was 3.6 / 1.06; pass 3–5); F0 +3.2 Hz/cmH₂O (was 4.3); SPL +16.1 dB per doubling of Psub, +7.0 per doubling of excess pressure (was 10.4; singers 8–9 per doubling of excess, Sundberg, Titze & Scherer 1993 abstract); SPL at 30 cm 55 / 61 / 72 / 83 dB at 3 / 4 / 6 / 10 cmH₂O (was 67 / 74 / 80 / 86: softer at low pressure, wider range); mean flow 223–262 mL/s at 3–8, 345 at 10, 467 at 13 (was 141–198, 257, 376; normal range 60–340); contact quotient 0.32–0.41 above 3 cmH₂O (0.17 at 3); H1–H2 6–10 dB soft → 4 loud (was 7 → 2.5); adduction sweep 23/28 phonate (TA ≥ 0.4 locks as before).

### S2z-b (2026-11-02): the vowel-change "underlayer" = the moving-wall flow stepping every 10 ms

**User:** at every vowel change a rough "underlayer" appears, on the change itself.
- Measured in `s2z_ramp_mid` (0.1 s windows): at each change HNR 30 → 12–21 dB, half-F0 energy −50 → −24…−35 dB, shimmer 3–5 %.
- One factor at a time (`prototype/s2z_change_split.py` → `renders/s2z_change_split.json`, /a/ D3 → /e/ E3): same vowel (pitch change only) HNR 23.4 vs 25.2 in the note; **same pitch (vowel change only) 15.6 vs 30.3**; no breath dip 15.6. The moving tract does it.
- **Cause:** `simulate_bcm_chunk` injects the moving-wall flow (Maeda 1982 continuity term) as one constant per 10 ms chunk, so it stepped at every chunk edge while the tract moved: a 100 Hz component at the change of −46 dB re 80–1000 Hz (−71 in the note). Switching the term off: −64 dB, HNR 20.7 (`prototype/s2z_wallflow_test.py`).
- **Fix (physics kept, made continuous):** `simulate_bcm_chunk(..., dV0, dV1, S_end)` ramps the wall flow per section from its value at the chunk's start edge to its end edge, and the perimeter (wall losses) from S to S_end; `sing` computes the edge wall velocities as central differences of the per-chunk area trajectory (`a_all`, `v_edge`). Glottal entry/exit areas now follow the moving tract per sample (no measurable effect).
- **Check:** same-pitch change HNR 20.7, 100 Hz −63 dB (= wall flow off); the source stays regular through the change (cycle-to-cycle AC 1.2 %, MFDR 1.3 % vs 0.3 / 0.9 % in the note; `prototype/s2z_change_source.py`). A perfectly periodic LF source through the same kind of formant move gives Praat HNR 23.2 in the change window (steady 124), so the remaining HNR dip is the measure itself during any formant transition.
- **Phrase** (`renders/s2z_wall_mid.mp3`, `s2z_wall_loud.mp3`, `s2z_wall.json`): 100 Hz at the four changes −62 / −65 / −67 / −65 dB (was −46 / −42 / −51 / −63; in-note −66…−76); **no >6 kHz click events at 5.7 or 10** (the 0.92 s and 2.91 s bursts were the same steps); snap max 7.5 / 6.3 (was 11.4 / 6.2), p99 6.6 / 5.3 (≤ 5.2 still not met); cents 10, −1, 0, 12, 7 / −4, 0, −4, 8, −1 (unchanged).

## S2 closed (2026-11-02, user decision after listening to s2z_wall)

**Passing:** onset threshold 3.9 cmH₂O (offset 1.8); F0 +3.2 Hz/cmH₂O; contact quotient 0.32–0.41; NAQ on the singers' curve (S2w/S2x, IAIF-validated); high-band brightening 0.24 dB/dB (VocalSet 0.26; kazoo gone); tuning ±12 cents in the vowel phrase; held notes jitter 0.2–0.4 %, shimmer ~1 %; no click events, no note-change pops, no vowel-change buzz at 5.7 and 10 cmH₂O.

**Left open (carried, not blocking):**
- Snap p99 6.6 / 5.3 at 5.7 / 10 cmH₂O vs ≤ 5.2 (no isolated events; sustained >6 kHz closure energy).
- Mean flow 223–345 mL/s from 3 to 10 cmH₂O, 467 at 13 (normal range 60–340; singers' flows unchecked); SPL +7 dB per doubling of excess pressure (singers 8–9).
- Pitch jump CT 0.7 → 0.85 (189 → 340 Hz), no breathy regime with the MRI epilarynx, firm folds TA ≥ 0.4 lock up.
- Onset rise 50–70 ms (VocalSet p10 51 ms).
- The /a/ 1–2 kHz colour is a tract item (S1 bandwidths), next.

## S1b (2026-11-02): tract resonances vs measured bandwidths; piriform fossae from MRI data

**Measured targets** (Hanna, Smith & Wolfe 2016 JASA 139:2924, open reprint, Table II, 10 subjects, neutral vowel, impedance through the lips): men, glottis closed: R1 585 ± 70 Hz / B 45 ± 5, R2 1415 ± 250 / B 60 ± 15, R3 2465 ± 190 / B 65 ± 20; during phonation B 85 ± 30 / 90 ± 25 / 85 ± 20. Tract losses ~5× those of a smooth, dry, rigid cylinder.
**Ours (closed glottis, S1 suite, MRI vowels):** median B1 62 Hz (too wide vs 45 ± 5), median B2 43 Hz (range 30–67; ~30 % narrow vs 60 ± 15). Sung /a/: 622 / 70, 1058 / 51, 2455 / 75 Hz.

**Correction (mistake in S2z):** the S2z pitch-averaged comparison used steady simulations without the aspiration source, while VocalSet (and the singer) include breath noise; at 1.6–4 kHz, where harmonics are weak, that made the engine read 7–29 dB low. The "F2–F3 valley −6…−11 dB" and an apparent missing singer's-formant band were artefacts. **Fair comparison** (`prototype/s1b_sung_ltas.py`: the full singer sings held /a/ at MIDI 45–51, 110–156 Hz, 5.7 cmH₂O; 300 Hz bands re 80–1000 Hz vs 9 VocalSet singers' low-note /a/ → `renders/s1b_sung_ltas_{old,new}.json`):

| band (Hz) | singers [IQR] | old piriform | new piriform |
|---|---|---|---|
| 700–1000 | −7.1 [−11.4, −5.1] | +3.1 | +3.1 |
| 1000–1300 | −10.5 [−14.3, −6.4] | **+7.1** | **+7.0** |
| 1600–1900 | −32.7 | −2.2 | −2.1 |
| 1900–2200 | −30.9 | −4.8 | −4.7 |
| 2200–2500 | −25.8 | +1.4 | +1.4 |
| 2500–2800 | −20.5 | −2.5 | −1.5 |
| 2800–3100 | −23.2 | −3.1 | −1.8 |
| 3100–3400 | −25.4 | −18.0 | −15.0 |
| 3400–3700 | −34.4 | −19.3 | −11.2 |
| 3700–4000 | −43.1 | −4.0 | −11.9 |
| 4000–4300 | −42.6 [−52.1, −35.6] | +5.0 | −14.9 |
| 4600–4900 | −46.8 | −10.8 | −7.3 |

The singer's-formant region (2.2–3.1 kHz) is within ±3 dB; the real differences are **F2 +7 dB** and a 3.1–4.3 kHz deficit.

**Piriform fossae (changed):** the model's closed side tube is acoustically right (zeros 3569 / 4490 Hz vs quarter-wave with a 0.85 r end correction 3632 / 4461), but the sizes were off. Dang & Honda (ATR TR-H-0189, 1996, open; JASA 1997) MRI, three men, /a/: depth 1.6–1.9 cm (mean 1.75), volume 1.11–1.48 cm³ (mean 1.30), no significant left–right asymmetry; zeros 4.10–4.36 kHz in replica models (/a/), ~4.3 kHz in natural speech. Now `phys_tract.PIRIFORM` = 1.75 cm × 0.74 cm² each (was 1.98 × 0.8 and 1.59 × 0.6): /a/ zero 3.99 kHz (target 4–5; ~9 % below the replica's 4.36), F5 3.49 kHz no longer swallowed (B 1225 → 108 Hz). Against the singers mixed: 3.1–3.7 kHz +3…+8 dB better, 3.7–4.3 kHz worse (the zero moved there). Kept because the geometry is now the measured one. `ENGINE_TAG` `_pir175`.

**Phrase** (`renders/s2z_pir_mid.mp3`, `s2z_pir_loud.mp3`, `s2z_pir.json`): cents 9, −1, −1, 13, 6 / −2, 0, 0, −3, 1; snap p99 6.9 / **5.05 (loud passes ≤ 5.2)**; one >6 kHz event 8.1× at 2.77 s (mid).

**Not done, and why:** the other S1 "missing parts" (valleculae, ventricle, interdental / sublingual spaces, nasal passages, wall radiation) were not added: the measured differences are F2 (bandwidth) and 3–4 kHz, and none of these has a sourced size here yet.
**Next lever, data-backed:** F2 is ~30 % too narrow vs Hanna's closed-glottis value and F1 too wide: re-check the tract's loss split (boundary-layer loss on the wet, non-circular surface vs yielding-wall loss) against Hanna's B1–B3 on a neutral-vowel shape, then re-run the sung /a/ comparison.

**User (listening, s2z_pir vs s2z_wall):** sounds better; the ~3 kHz region is now audible (matches the measured gain at 2.5–3.7 kHz). Piriform change confirmed.

## Stage A (2026-11-02, merged to main 2026-11-02): tract losses calibrated on in-vivo data

**Changes:** boundary-layer friction follows sqrt(f) from below F1 (4 bands at 0.8 / 2 / 4 / 8 kHz on a 500 Hz base; was a fixed 1 kHz value below 1.5 kHz, over-stating friction at F1 by ~1.3× and at 300 Hz by ~1.8×); a wet-surface loss factor `BL_LOSS`; walls and `BL_LOSS` calibrated together (`prototype/sa_loss_calib.py` → `renders/sa_loss_calib.json`) on the closed-lips resonance (Fant 1972: 150–200 Hz, BW 75–100) and closed-glottis B1–B3 (Hanna et al. 2016 men 45 ± 5 / 60 ± 15 / 65 ± 20 Hz): wall mass ×1.5 (3.0 g/cm²), wall resistance ×1.25 (1375), `BL_LOSS` 1.25.
**Result:** closed lips 175 Hz / BW 78 (was 211: fail → pass); B1 median 51 (was 62: fail → pass), B2 46 (was 43: at the edge; friction alone cannot widen B2 to 60 without overshooting B3, so B2 is not set by the uniform loss terms), B3 73. Sung /a/ F2 band +7.0 → +5.4 dB vs VocalSet.
- A 3-band layout (> 5 kHz lumped at 10 kHz) over-damped 5–8 kHz: /u/ above 6 kHz −46 dB vs singers −37. VocalSet /o/, /u/ long tones fetched: /a/ −37.0, /o/ −36.9, /u/ −36.8 dB re full band at low notes; the main-branch engine −28.5 / −25.2 / −21.0 (too bright: part of the fizz, stage C). Replaced by 4 bands that keep > 4 kHz as before (× BL_LOSS).
**Gate:** S1 3 of 4 pass (piriform zero 3973 Hz, 27 Hz under 4 kHz); S2 all pass but brightening 0.27 → 0.44 dB/dB (≤ 0.5); **phrase tuning regressed: loud −19 / −13 / +17 / +11 cents on /e i o u/; the pitch reflex hunts within notes (±18-cent swings, correction far from its limit)**; same-pitch vowel change 100 Hz 6.0 → 8.6 dB (limit 6). Not merged; main keeps the gated baseline.
**Gate change (to merge too):** clicks and snap judged per note (middle 80 %), as the VocalSet reference is single-vowel files; the whole-phrase median made normal /e/, /i/ cycles count as clicks when other vowels got duller.
**Next:** why the pitch loop hunts on the new tract (Hz per CT and Hz per cmH₂O after the loss change; loudness-loop coupling), then the vowel-change residual, then merge.

**Stage A tuning diagnosis (2026-11-02, branch):** within-note pitch swing (p90−p10, cents, loud phrase, `prototype/sa_tune_split.py`): main 90 / 40 / 25 / 68 / 22 with medians within ±3.4; Stage A 136 / 68 / 47 / 133 / 368 with medians −7, −18, −14, +15.5, −9. Pitch reflex off: swings 132 / 58 / 30 / 24 / 88; loudness loop off: 67 / 55 / 71 / 33 / 22, so neither loop alone. Ruled out (both branches measured): steady F0 at fixed controls (0 cents swing, all vowels, `sa_f0_stability.py`), F0 per CT (8.1–8.3 vs 7.9–9.0 Hz per 0.1 CT, `sa_f0_vs_ct.py`), F0 per cmH₂O (1.0 vs 0.94–1.26 Hz on /a e/; /i/ 1.77 vs 0.15, `sa_f0_vs_p.py`), planned note pressures (`sa_pn.py`: loud 10.0 / 9.8 / 13.6 / 10.7 / 12.7 vs main 10.0 / 10.0 / 15.1 / 11.4 / 16.0). Left: the dynamic F0 response while controls move (lag of F0 after a CT or pressure change, chunked simulator), i.e. the loop's phase margin; next: step responses of F0 to CT and pressure in `simulate_bcm_chunk` on both branches.

**Stage A tuning: cause found and fixed (2026-11-02).** Not the new physics: static F0, F0 per CT (`sa_f0_vs_ct.py`), dynamic step responses (`sa_step_response.py`: CT → F0 in ~8 ms, pressure → F0 in 30–50 ms, same on both branches), chunked = plain simulator (`sa_chunk_equiv.py`, exact) and the pitch maps were all unchanged. The loud phrase's breath pressure collapsed on /o/ → /u/ (firmness log 0.27 → 0.12, i.e. ≤ 3.5 cmH₂O): **the loudness loop's reference level was captured at 0.25 s, inside the 0.45 s breath onset, ~15 dB low**, so the loop sat gated off (error > L_GATE) until /o/, where the error dipped under 12 dB and it drove the pressure down by 22 dB; the voice nearly stopped and the pitch reflex hunted on an unreliable pitch (`sa_loud_trace.py`). The same bug is on main (its levels happened to keep the error gated). Fixes in `sing`: reference taken at min(ONSET + 0.1 s, 0.8 × first note); the compensation's CT-per-Hz now a symmetric ±0.03 CT difference around the note's own CT (was against the target pitch). `log` now carries the loudness loop's correction and target and the per-note compensation estimates.
**Gate after the fixes** (branch): 20 / 25 pass; tuning 14.3 / 13.9 cents (pass), same-pitch vowel change 0.2 dB (pass); fails: piriform zero 3973 Hz, closure snap per note (mid worst /u/ 10.0, /i/ 8.5; loud /e/ 7.9) and click events (mid 39, loud 4). Main with only the loudness fix and the per-note click measure, for comparison: mid 62 events, worst /i/ 14.7; loud 0 events, worst /e/ 7.2, 2.4 cents; brightening 0.27 (branch 0.44). The per-note measure shows the closure snap on close vowels is an old S2 problem the whole-phrase measure hid.

**Stage A renders** (`renders/s2z_stageA_mid.mp3`, `s2z_stageA_loud.mp3`, branch): loud clean (no >6 kHz events, cents −6 … +9, −14 on /i/). Mid: the second half of /i/ (2.4–2.9 s) brightens as the planned swell raises it ~6 dB: > 6 kHz re full −39 → −18 dB (≈ 3.5 dB per dB) with jitter 0.2 %, HNR 24–25: the kazoo on a close vowel at swell top, not clicks; main with the loudness fix is worse there (/i/ worst-note snap 14.7 vs 8.5). Carried with the S2 closure-snap item. Waiting for the user's listening check before merging.

**User (listening, s2z_stageA_mid/loud):** good; the /i/ brightening on the swell is natural for /i/ ("/i/ naturally has that sound"). Not a defect; the per-note snap criterion (≤ 5.2) is kept as a measurement but /i/ swell brightness is accepted by ear. **Stage A merged to main (2026-11-02).**

## Stage B plan (agreed with the user 2026-11-02): articulation

**Builds:** (1) articulation model → area function + length (+ side-cavity sizes); (2) side cavities from S1's list (sublingual, interdental) driven by the articulators; (3) consonant geometry: closures (b, d, g closures; bursts are stage C), nasals m / n / ng through the existing nasal tract, sonorants l / r / w / j; (4) coarticulation timing (CV ~25–48 ms, vowel glides ~100–150 ms); (5) lyrics → phonemes.
**Two models, built in turn and compared by ear (user):** (a) Story's parametric area-function model (Story 2005; PCA modes of the same speaker's MRI vowels we already use, plus consonant constriction functions) first; then (b) a geometric jaw / tongue body–tip–root / lips model (Birkholz-style, from the papers). Note: (a)'s vowel shapes come from statistical modes of measured tracts, not named articulators: a declared departure from the principle, kept unless (b) is chosen.
**TEMPORARY addition (user-approved, 2026-11-02): a basic turbulence source in Stage B**, flow-driven at constrictions (Stevens-type dipole), so the test lyric's th, z, h, g are intelligible; validated below ~5 kHz only. **It is to be replaced / re-validated in Stage C** (full noise sources with the 3D high-frequency layer).
**Pass criteria (offline, before listening):** vowel F1–F3 within ~5–10 % of the MRI shapes' (current S1 shapes); nasal murmur ~250–300 Hz and place-dependent antiresonances in the published ranges; l / r / w / j formant targets from published data (e.g. /r/ F3 ~1.6 kHz); transition durations in the published ranges; fricative spectra below 5 kHz vs published data; gate with no regressions (singer's-formant region within VocalSet). Each source read before building.
**Listening check (user's test):** "Ah, the moon's gazing over the horizon", C♯ minor, baritone, one note per syllable: Ah C♯3 · the E3 · moon's G♯3 · ga- G♯3 · zing F♯3 · o- E3 · ver D♯3 · the E3 · ho- F♯3 · ri- E3 · zon C♯3 (held). Sung with (a), later with (b).
**Alongside:** first UI mockup for the user.

### Stage B(a)1 (2026-11-02): vowel tier from the same speaker's MRI vowels (branch `stage-b`)
`prototype/sb_vowel_modes.py` → `out/sb_modes.npz`, `renders/sb_vowel_modes.json`. Equivalent diameter D = √(4A/π) of the 11 Story-2008 vowels (44 sections); D = Ω + q₁φ₁ + q₂φ₂ with Ω the mean and φ the principal components (diameter form keeps areas positive; believed to be Story 2005's form, **unverified until the paper is read**: the PDF needs an approval for its redirect host this session, PMC shows a browser check). Variance explained by modes 1–4: 73.2 / 15.5 / 5.6 / 3.9 %. Shape least squares with 2 modes misses (F2 errors up to 24 %, /ɔ/); **coefficients fitted to F1–F3** (Story & Titze 1998 formant-to-coefficient approach): all 11 vowels within **8.0 %** (worst /æ/ F3 +8.0, /ɔ/ F1 −7.3, /ɑ/ F3 −6.6); pass (criterion 5–10 %). Lengths per vowel for now (length tier with the articulators).

### Stage B(a)1b (2026-11-02): Story's (2005) published model implemented (`prototype/story_vt.py`)
Read from the paper (Arizona SAPL reprint; user approved the fetch): tier I V(i) = π/4 [Ω + q₁φ₁ + q₂φ₂]² (confirms the diameter form), 44 tubelets of 0.396825 cm, Ω / φ₁ / φ₂ from Appendix A Table III; tier II eqs. 5–9 (C = 1 − m_c d_c exp(−ln16 ((i − l_c)/r)²), r_cb = r_c/(1+s_c), r_cf = s_c r_c/(1+s_c), d_c = 1 − a_c/V(l_c), clipped ≥ 0, multiplied on V); tier III larynx / lip length terms (K = 2 ln 10⁴; **implemented with p in cm added over the region, L = D + p_g g_g + p_m g_m; positive p_g lengthens the pharynx (larynx lowered), positive p_m protrudes the lips**; the extracted equation's literal reading changed the length by only D·p); tier IV nasal port a_np; minimum-jerk transitions; Table I (stops, nasals, fricatives; rows assigned by place from their section index, the PDF's symbol font did not survive) and Table II (liquids, two constrictions). Vowel tier never closes the tract (area floor 0.05 cm²).
**Vowels** (`prototype/sb_story_check.py` → `renders/sb_story_check.json`, `out/sb_story_q.json`): q₁, q₂ and the length terms fitted to each of our 11 MRI vowels' F1–F3 with the tract length held near the MRI length (0.5 cm costs as much as 5 % formant error): **all within 2.7 %** (worst /u/ F2 +2.7, /ʊ/ F2 −2.0), lengths within 0.54 cm; lips: /u/ +1.21, /ʊ/ +0.92 cm (protruded), /i/ −0.94 (spread), /æ/ −2.0 (at the bound). Pass. Story's own Table IV vowel coefficients do not land on our MRI formants (his q were for his 1996 set): not used. Without the length tier the 2-mode fit missed /i/ F3 by 11.8 %.

### Stage B(a)2 (2026-11-02, in progress): consonant shapes through the acoustic network (`prototype/sb_consonant_check.py` → `renders/sb_consonant_check.json`)
Targets (sources read in this session): nasal murmur N1 ~250–300 Hz (Fujimura 1962 as cited by Pruthi & Espy-Wilson 2004 and Baltistica; Bengali male averages 295 / 279 / 304 Hz, Ganguli 1989); antiresonance m 750–1250, n 1450–2200, ng > 3000 Hz (Fujimura's values as cited in teaching material, primary not read: indicative); /r/ F3 1300–1800 Hz, prevocalic < 2000 (Espy-Wilson & Narayanan 1997 abstract; Boyce & Espy-Wilson 1997); /l/ F3 ~2500 Hz and F3 − F2 > 3.5 Bark (Espy-Wilson 1992 as cited).
- **Liquids:** Story's "best fit" /r/ F3 2416 Hz (fail); his formant-tuned /r/ F3 **1743** Hz, F3 − F2 2.2 Bark (pass); /l/ best F3 2480 / tuned 2546 Hz, F3 − F2 5.8 / 6.9 Bark (pass). → **use the tuned rows** (`story_vt.LIQ_TUNED`).
- **Stops b, d, g:** full closure (1 / 1 / 3 sections at zero). The 1D solver needs A > 0: closures are A_CLOSED = 0.01 cm² (1e-3 made the lip radiation unstable); closed lips do not radiate. A true zero-area closure in the solver is still to do.
- **Nasals** (Story a_np 1.04 / 1.09 / 1.26 cm²; the paper's demo used 0.1): N1 **326 / 342 / 359 Hz** (target 250–300: 9–20 % high); Z1 m **630 Hz** (750–1250: low), n **1577 Hz** (pass), ng none found below 5 kHz (> 3000 expected). **Partial**: candidates are the velopharyngeal attachment point (0.55 of the tract, 9.6 cm) and the nasal tract volume; to revisit after the first listening.

### Stage B engine: closures and a moving velum (2026-11-02)
- **Radiation update implicit (trapezoidal)** in all simulators: the explicit radiation-mass step is unstable for openings below ~0.05 cm² (dt·Rr/Lr > 2: Rr ∝ 1/A, Lr ∝ 1/√A), i.e. at a lip closure (NaN). Backward Euler was stable but added damping (S1 F2 bandwidth 46 → 54 Hz); trapezoidal gives 48.
- **Wall coupling scales with area below A_WALL = 0.2 cm²** (`phys_tract.A_WALL`; per sample in the moving tract): at a closure the wall element's resonance with the vanishing section volume went above Nyquist.
- **Explicit loss corrections capped at closures:** the sqrt(f) band terms and the steady-flow (DC) term are explicit; their scale is capped at 0.2 × the implicit inertive / capacitive term (band multipliers up to ~3.8). Open sections unchanged (R / (L/dt) < 10⁻³). With this, multi-section closures (/n/ 3, /ŋ/ 4, /g/ 3 sections) are stable down to 10⁻⁴ cm² and the results no longer depend on the closure area (10⁻³ vs 10⁻⁴: identical peaks / zeros).
- **Velopharyngeal port always present** (`VP_CLOSED` = 10⁻⁶ cm² when shut) and ramped across each chunk (`simulate_bcm_chunk(..., bA_end)`), for nasals in time.
- Nasals with true closures, port 0.1 cm²: N1 323 / 327 / 357 Hz (target 250–300: still high), Z1 /n/ 1576 Hz (pass), /ŋ/ 3868 Hz (pass, > 3000), /m/ zero not resolved below 4.7 kHz with the lips radiating.
- **Gate:** 21 / 25 pass (was 20); mid clicks 39 → 29 events, loud 4 → 0, worst-note snap 9.5 / 6.7, cents 13.8 / 10.2; same-pitch vowel change 1.2 dB (≤ 6).

### Stage B(a)3 (2026-11-02): the articulation controller and the first sung lyric (`prototype/articulate.py`, `prototype/sb_sing_lyric.py`)
**Controller.** Phrase as syllables (midi, s, onset, nucleus, coda; ARPAbet). Vowel substrate from `story_q.json` (now tracked; was in the ignored `out/`) with minimum-jerk vowel glides (VV 0.12 s); consonants as Story tier II constrictions whose magnitude rises / holds / falls with 35 ms minimum-jerk edges (CV 25–48 ms published); diphthongs as two targets; ER = /ʌ/ + the tuned /r/; /h/ = adduction dip to 0.35 (no oral constriction). **Sung timing:** onset consonants sit before the beat (the vowel lands on it; the previous note's coda moves earlier to make room); the phrase-final coda is held through a 0.25 s tail and the voice fades on it (no release). Nasal port: Story's Table I a_np (1.04 / 1.09 / 1.26 cm²) from 40 ms before the closure to 40 ms after the release. **The VCV demo's 0.1 cm² choked running voicing** (~250 cm³/s through 0.1 cm² needs ~5 cmH₂O: oral pressure rose to subglottal, /m/ went near-silent, the releases burst like stops).
**Singer hook:** `singer.sing(None, art=articulate.build(...))`: per-chunk areas (closures floored at A_CLOSED = 0.01 cm²), velum port ramped on the velopharyngeal branch, adduction × the /h/ dip, note vowel shapes for the pitch / loudness plans; the loudness ear integrates only on consonant-free chunks (`art['free']`, 62 % of the phrase).
**Fixes found by the first render (all general, not lyric-specific):**
- **Vowel refit with an airway floor** (`sb_story_check.py`): the formant-only fit had put an unphysical pinch in /ʌ/ (0.058 cm² at the pharynx vs the MRI's 0.17), which choked every "the / -ver / ho- / -zon" (output 12 dB down). The fit now may not go narrower than the MRI vowel's own narrowest point outside the larynx tube (25 % narrower costs as much as a 5 % formant error). All vowels within **6.8 %** (worst /i/ F1; was 2.7 % without the constraint; criterion 5–10 %). /ʊ/ still pinches (0.05 vs MRI 0.27; not in the lyric; to fix with (b) or a stronger floor).
- **Monotone area path** (`singer`: central-difference edge slopes limited Fritsch–Carlson style: zero at a local extremum, at most 3× the smaller neighbouring chunk slope): the Hermite path overshot below the closure area at every closure onset / release, and clipping it stepped the wall flow at chunk edges → one-sample clicks (up to 150× the median HF level at /ŋ/'s release). The path now never leaves the chunk-edge areas; smooth glides keep the plain central slope (the harmonic-mean variant raised the VC 100 Hz excess to 10.8 dB).
- **Borda–Carnot expansion loss** (`phys_tract.KIN_LOSS` = 1; plain branches and the velopharyngeal port): ΔP = ρ/2 U² (1/A_up − 1/A_down)² where the flow expands (the jet exit of a constriction; Maeda / Birkholz tube models), **only downstream of constrictions narrower than KIN_A = 0.1 cm²** (fading in linearly below it; a jet separates only after a narrow constriction). Without it the flow through a closing port stored energy and released it as a click when the port shut. Applied at every junction it modulated vowel changes (gate VC 100 Hz excess 0.2 → 7.8 dB): restricted.
- **Loudness anti-windup** (`singer.L_MAX` = 4 dB): in running text the quiet vowels / consonants had wound the loudness correction to +9 dB, so the next open vowel came out loud and sharp.
**Result** (`renders/sb_a_lyric_5.7.mp3`, P0 5.7): events ≥ 20× the median HF level 52 → 43, and they are no longer one-sample clicks: the nasal / port / closure clicks are gone (largest left: 32× when the port shuts after /ŋ/); most of what remains is pitch-synchronous HF inside the /nz/ cluster (the voiced constriction without its noise yet). Snap max 167 → 35. Per-note cents: 6, 2, **71**, −53, −24, 14, 12, −10, 9, **128**, 11.
**Gate** (after the changes): 21 / 25 pass (fails as before: piriform zero 3973, PH 5.7 clicks 29 (baseline 39), snap worst note 9.6 / 6.1). **Flagged regression, explained and accepted:** VC 100 Hz excess 0.24 → 1.13 dB (criterion ≤ 6): the monotone slope limit makes the first / last chunk of a glide slightly more curved. Baseline not updated.
**Open (found here):** (1) **pitch moves with vowel glides**: an isolated /ɑ/→/ɪ/ glide at E3 swings the pitch +80…+114 cents for ~200 ms and a held /ɪ/ wanders ±50 cents; the reflex (130 ms delay, 0.2 s integration) is too slow for 0.4 s notes. Candidate causes: strong source–tract interaction as F1 sweeps across 3f₀ (physics, but trained singers compensate), and the feed-forward knows only each note's first vowel. Next step for the singer: feed-forward over the articulated shape. (2) Voiced fricatives (DH, Z, V) and /h/ are constrictions / an abduction only: **the temporary turbulence source comes next**. (3) Nasal N1 still high (from B(a)2).

**User listening (2026-11-02):** vowels recognisable; words mostly unintelligible (expected: no frication / bursts yet, short consonants, pitch drift).
**Decision (user, 2026-11-02): Stage B(b), the geometric jaw / tongue / lips model, is deferred** (a note for later, not built now). Story's model (a) stays the articulator; (b) is revisited only if (a) limits us. Next in Stage B: temporary turbulence source and pitch feed-forward over the articulated shape.

### Stage B: Routine 1 fixes and the pitch feed-forward over the articulated vowels (2026-11-02)
Audit: `research/routine1-2026-11-02-stageB.md` (the played shapes were not the tested shapes). Fixed:
- **Each frame keeps its own tract length.** `articulate` gives areas on the simulation grid (`n_grid` sections) and each chunk's length (`lens`); `simulate_bcm_chunk(dx_end, dxv0, dxv1)` moves the section lengths along a cubic Hermite path (continuous rate) and adds the inflow A·d(dx)/dt to the continuity term; notes are planned on their own vowel's length. Vowels as played vs the MRI vowels with the singer's lower tract (`r1b_sung_vowels.py`): worst **7.4 %** (was 23 %: /u/ F3; criterion 10 %).
- **Closures and constrictions kept**: frames are built on the grid directly; the Story constriction factors are not interpolated, each cell keeps the smallest factor of the Story sections whose centres fall in it. /m/ in "moon's" closed (was 0.09 cm²), fricative constrictions 0.04–0.06 cm² (Story 0.05; were 0.09–0.20).
- **Consonants in context** (`r1b_cons_in_context.py`, frames as played): /r/ F3 **1246 / 1285 Hz**, F3−F2 2.8–3.1 Bark (was 2274–2301: the blurred constriction; target 1300–1800: 4 % under, accepted as an /r/, carried); /m/ N1 300 Hz (pass), Z1 598 (750–1250); /n/ N1 326–335, /ŋ/ 328 (250–300: the planned nasal step).
- **Gate** gains AR checks: played vowels, closures closed at mid-hold, /r/ F3 in the lyric, and the lyric sung at 5.7 (cents, click events, snap). Click-count regressions now need +35 % (min 3): the seeded count differs across machines (29 vs 39 at identical code).
- `sb_story_check.py` no longer refits on import.

**Pitch reflex gated by consonants** (`singer`): like the loudness ear, the reflex integrates only on consonant-free chunks. /ð/ lowers F0 ~130 cents by itself (intrinsic consonant perturbation); the reflex corrected it 130 ms late and overshot "the" by +60…70 cents (now +13).
**Pitch feed-forward over the articulated vowels** (`singer.FF_ART`): each vowel target inside a note gets its own planned CT for the note's pitch, blended with the articulator's minimum-jerk vowel weights (`art['vw']`). Lyric per-note cents (middle 60 %), same code with / without: without 5, 19, 35, −15, −30, 23, −31, 29, −21, **89**, 9 (8 notes > 15 c); with 2, 13, 38, −47, −6, 42, −10, 16, −11, 42, 10 (**5 notes > 15 c, worst 47**). Kept (measured improvement).
**Left, located:** with the reflex off the errors stay (27, −37, −22, +45, +52 on moon's / ga / zing / o / ri), so they are in the plan, not the reflex: the steady planning sims (fixed pressure, steady vowel) do not predict the phrase's pitch (swell pressure, consonant loading, moving tract). Next: compare the planned F0 with the phrase's F0 at the same controls, note by note.
Lyric render events 179 → 234 and snap 22 → 49 (whole phrase), mostly in the voiced constrictions /n z ð/ (now properly narrow, still without frication noise) and at the phrase onset; the length ramp itself added none (Hermite vs linear 252 vs 254; fixed length 230).

### Stage B, Job 1 (2026-11-02): the rest of Stage B to preliminary state
**Text → phonemes** (`prototype/lyrics.py`): CMU Pronouncing Dictionary (`cmudict` package, first variant), per-word override in brackets (`ho-ri-zon[HH AH1 R AY1 Z AH0 N]`; sung diction differs from the dictionary's reduced forms), unknown words raise an error asking for an override (no guessed letter-to-sound); syllables by the maximal-onset principle with English legal onsets (Kahn 1976; Selkirk 1982); one syllable per note (melisma not yet). The test phrase from text equals the hand-coded `LYRIC`.
**Glides /w j/ and affricates** (`articulate.GLIDE`, `AFFRIC`): Espy-Wilson 1992: /w/, /j/ are an extreme /u/, /i/ (F1 lower; /w/ F2 lower, /j/ F2 or F3 higher). The substrate moves to /u/ or /i/ and a constriction a_c 0.07 cm² (r_c 6) is added at its narrowest place (lips, palate section 32). In words (`sb_glide_check.py`): /w/ 272 / 663 / 2025 vs our /u/ 304 / 676; /j/ 264 / 1817 / 3093 vs /i/ 307 / 1821 / 2825: pass. CH = T+SH, JH = D+ZH.
**Voiceless obstruents**: a glottal opening gesture over the consonant like /h/ (H_ADD 0.35; one abduction peak per voiceless obstruent, Löfqvist & Yoshioka 1980 as cited: not read).
**TEMPORARY turbulence source** (replaced in Stage C): a series pressure source at the exit of each narrow tract section above the epilarynx, p_s = K · N(t) · U³ A^−2.5 (Stevens 1971, 1998), switched on above Re_c 1800 (commonly used; primary not read) with weight 1 − (Re_c/Re)²; N(t) unit-RMS noise, 2nd-order band-pass 200 Hz–10 kHz. Jets leaving more than 1.1 cm behind the lips meet the teeth (obstacle source; teeth at Story's dental place); free jets get TURB_FREE. Calibrated on Wilde (1995, ICPhS 13: normalised amplitude = strongest peak above 2 kHz in the fricative minus the vowel's F1 amplitude; voiceless strident −23 ± 5.6, non-strident −41 ± 4.7 dB), peak search 2–5 kHz (1D validity): **K 3.7e-9 on /ʃ/ → −22.9; TURB_FREE 0.2 on /θ/ → −40.2; /f/ (independent check) −25.0: FAIL, 16 dB loud** (its jet leaves at the lips with no front cavity; Stage C). /ʃ/ peak 2.06 kHz (indicative 2.5–4.5 kHz: low). `sb_fric_calib.py` → `renders/sb_fric_calib.*` (ah-sha ah-fa ah-tha).
- **Bug found and fixed on the way: the jet (Borda–Carnot) loss faded linearly from 0 to 0.1 cm²**, so /ʃ θ/ (0.05) got half of it and /f/ (0.101) none: 778 cm³/s through a gap whose Bernoulli limit is ~316, and its glottal aspiration came out at −20 dB (no frication at all). Now full below 0.1 cm² (`KIN_A0`), fading out to 0.3 (`KIN_A`): /f/ aspiration −56 dB. Gate: PH 5.7 click events 39 → 8, snap 10.0 → 8.2 (mid), 7.9 → 6.3 (loud); VC 1.13 → 0.83 dB.
**Nasal N1** (`sb_nasal_scan.py`): one setting at a time (nasal length 11 → 13 cm, velum position 0.55 → 0.45, cross-section ×0.8 / ×1.25, sinuses off): all small except the sinuses (off: +50 Hz). The model had one maxillary and one frontal sinus; both are paired in anatomy (left / right, each with its ostium). Pairs: **N1 /m/ 285, /n/ 308 / 303, /ŋ/ 303 Hz** (was 300 / 335 / 328; target 250–300: /n ŋ/ 1–3 % high, carried). Antiresonances /m/ 600, /n/ 942 Hz still below the indicative targets (750–1250, 1450–2200; primary not read).
**Side cavities: evaluated, not built.** Sublingual space: lowers /r/ F3 and changes the /ʃ/ peak (Espy-Wilson et al. 2000; Zhang et al. 2004; it can be modelled as front-cavity area, Southampton MRI thesis); our /r/ F3 (1246 Hz) and /ʃ/ peak (2.06 kHz) are already at / below their targets, so it would not improve a measured fit now. Interdental spaces act above ~4 kHz: Stage C (3D). Revisit with Stage C.
**Pitch over the articulated phrase** (`sb_pitch_plan.py`, plan-only mode `sing(plan_only=True)`): the steady plan at each note's own controls is within 7 cents, so the remaining errors were dynamic. Found: (1) the loudness ear's 40 ms window still held the end of the previous consonant, so it heard each onset too quiet: now the whole window + 20 ms must be consonant-free (also for the pitch reflex); (2) the loudness correction carried across notes and wound up to its +4 dB limit on the quiet /u/ of "moon's" ("o-" 5 dB louder than planned, +45 cents): now it starts afresh at each note (fading out over 50 ms, like the pitch reflex); (3) voiced sonorants (nasals, liquids, glides) are sung on pitch and are now planned too (their own CT at the held shape with the velum port, blended by their envelope). Lyric per-note cents: **2, 12, 5, −8, 6, −1, −50, 13, −5, 12, −3** (10 of 11 within 15 c; this morning 8 of 11 outside). "-ver" −50: steady at the same shape and controls −3 c, controls normal in the phrase, the note's pressure 4.6 cmH₂O is near the 3.9 threshold: a regime effect near threshold suspected (unverified); carried. Second phrase ("She sells sweet wine to you", `sb_listen_b.py`): 10, −19, −43, 0, −7, 10 ("sells", "sweet": /s/+/w/ clusters, carried).
**Gate** (33 checks): 23 pass. Fails: S1 piriform zero, AR /r/ F3 1246, AR N1 308, PH snap 8.2 / 6.3, PH 5.7 clicks 8, AR lyric (cents 50 on "-ver", events 208, snap 46), LT (VocalSet references not fetched in this sandbox). Baseline moved to this run (LT kept).
**UI mockup**: Design canvas "Speaker — device UI mockup" (two options: A one strip — lyrics, singing, voice, diction, output; B compact with tabs). Waiting for the user's choice.

## Plan revised (2026-11-03, user): model first, measured control
After the "row" comparison with VocalSet singers and Routine 1 (`research/routine1-2026-11-03.md`), the plan is replaced
by **`research/plan-2026-11-03-model-first.md`**: geometric articulators (B(b), un-deferred) as the core, anatomy that
scales across sex / age, control measured from singers, whole-line tests against real recordings and on held-out data.
Stage texts above are history; the stage order C → D → E stays, revisited at each milestone.

## Plan order revised (2026-11-04, user, after Routine 2)
(1) Stage "consonant releases" (M14 seal + the published hiss source, taken forward from Stage C / S4): plan
`research/plan-consonant-releases-2026-11-04.md`; (2) finish Stage B (jaw, vowel tongue rests, nasal N1, side cavities);
(3) rest of Stage C (S5). Reason: the clicks mask every other articulation change by ear, and the seal needs the hiss.

## Consonant-release stage, S0-S2 (2026-11-04)
Full record: `research/plan-consonant-releases-2026-11-04.md` (Results), `research/m14-contact-element-2026-11-04.md`,
`research/routine2-2026-11-04.md`, `research/routine1-2026-11-04b-plan-check.md`. Main findings: the seal works (0 flow,
pressure near lung); releases fail because the tube rings at 14-18 kHz after a release (20-35 dB excess at 10-20 kHz vs
singers and VocalTractLab, also without the seal; M15); the velum membrane has no static support under a seal; Massey's
rates and Birkholz's source law verified; VocalTractLab built as a yardstick (`tools/vtl/README.md`).

## Test 1 (2026-11-04 evening): sqrt(f) losses above 8 kHz
No effect on the release HF excess (< 2 dB of 20-35 dB); `SPEAKER_HFX`, off. The excess needs the S5 question (what damps
the real tract above 8 kHz). Record: `research/plan-consonant-releases-2026-11-04.md` "Test 1".
