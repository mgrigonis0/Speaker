# Step 2 — the body's physics of the hiss and the burst (2026-11-03 evening)

_Written before any model code, as the organism principle asks (CONVENTIONS): name the organs and the physics, derive from
the body's own state, say what cannot be derived yet and leave it out. Nothing here is built. Diagnostics only
(`prototype/probe_consonants.py`, a read-only probe in `singer.py`, default off, no effect on audio)._

## 0. What I read, and how well (so nobody trusts more than was checked)
All texts below were read through a fetch tool that summarises, not line by line: **numbers and equations need checking against
the PDFs before anything is built on them**. Where the tool said an equation was garbled, I say so.

| Source | Status | What it gave |
|---|---|---|
| Zhang, Mongeau & Frankel 2002, JASA 112:677 (confined jets through an orifice in a rigid duct) | **read** (measured) | sound power ∝ U⁶ below the duct's first higher-mode cut-on and ∝ U⁸ above it; source function falls as St⁻³ then St⁻⁵; no Reynolds-number dependence for 2000 < Re < 20 000; power ∝ ρU³Ma³ (low f) / ρU³Ma⁵ (high f); a quadrupole-type source in a duct **with no obstacle** |
| Shadle, IOA proceedings text (jet / obstacle / wall sources in mechanical models) | **read, OCR-garbled**; its equations are illegible | an obstacle in the jet's path (teeth) gives a much stronger dipole source than the free jet; theory: sound power ∝ U⁴ (monopole), U⁶ (dipole), U⁸ (quadrupole); measured pressure exponent with an obstacle ≈ 2.5 (3.0 expected for a dipole); spectral peak near 5 kHz; wall-generated sound adds up to ~10 dB differences |
| Birkholz 2014 (ISSP), noise sources in an articulatory synthesizer | **read** | source pressure ∝ low-passed jet velocity / (3 √A_min) with a **per-source-type gain fitted by analysis-by-synthesis** (obstacle 10, wall 5, labiodental 3); source placed 0.15–0.25 cm behind the flow separation, or at the incisors when they are within 2 cm; a first-order low-pass at 0.15 v/d (lingual) — all after Stevens 1998 (p. 103–104) and Narayanan & Alwan 2000, **neither read** |
| Teixeira et al. 2003 (Eurospeech), aero-acoustic fricative model | **read** | the same random-factor × (Re² − Re_crit²) source we built and rejected, with Re_crit 2000 from Sondhi & Schroeter; its authors give no justification for the constant or the random factor |
| Jesus & Shadle 2002, J. Phonetics 30:437 (4 Portuguese speakers) | **read** | measured fricative spectra by effort and voicing; **voiced fricatives are mostly weaker, and more than half devoice** (/z/ 76 %, /ʒ/ 78 %, /v/ 48 % in words and sentences); no noise-to-vowel levels, no pressure / flow / area measured |
| Stromberg, Scully, Badin & Shadle (IOA), aerodynamic patterns | **read** | measured: static /s/ keeps constant frication over A = 0.04–0.07 cm² (one speaker); voiceless fricative minimum areas 0.02–0.2 cm²; geometric /s/ minima 0.05–0.12 cm²; oral pressure behind the teeth, flow by Rothenberg mask; orifice equation A ≈ 0.00076 · Q / √ΔP (cm², cm³/s, cmH₂O); voiced fricatives stay voiced when the folds stay adducted |
| Massey 1994, MIT MS thesis (Stevens), transients at stop releases | **read** (to the end of its amplitude chapter) | release transient: p_r = ρ/(4πr) · dU₀/dt; the kinetic loss dominates the first ms, so U ≈ A_c √(2P/ρ); the transient is ∝ A_c √P; area opening rate ~100 cm²/s labial / alveolar, ~25 cm²/s velar (from Fujimura); transient lasts 1–3 ms, then frication / aspiration follow almost at once; **measured on 10 speakers: stop transients ~15–20 dB below the vowel, affricates 20–25 dB**; place resonances (alveolar ~4.5 kHz; velar ~1.7 and ~5 kHz) |
| Chen 2011, MIT MS thesis, pressure–wall interaction at a stop release | **read** (95 %) | release pulse 1–2 ms (Fant), then frication from the jet at the released closure, then aspiration; frication 23–45 ms in TIMIT; contact pressures 3–6 kPa; cheek-tissue impedance (Ishizaka, cited): compliance 1–3 × 10⁻⁵ cm³/dyn per unit area, mass 1–2 g/cm², resistance 800–2000 dyn·s/cm³ |
| Krane 2005, JASA 118:411 (vortex-ring aeroacoustics of unvoiced speech) | **abstract only** (the PMC page is behind a bot check, not worked around) | source = vortex-ring train; a scaling law is derived but not stated in the abstract |
| Sinder (thesis; ASA 1997 abstracts) — Howe-type vortex sound from potential-flow velocity, shed vorticity and its wall images | **abstract only** | the structure of a deterministic-given-the-flow model; vortex shedding frequency is a random variable in it |
| Shadle & Oeters 1990; Shadle 1995; Shadle & Ramsay 2003 | **abstracts only** | 3-D tract shape is "crucial" to source parameters; two source types; distributed sources with spatial / temporal correlation; spectral zeros depend on source length and correlation length |
| Stevens 1998 *Acoustic Phonetics*; Narayanan & Alwan 2000; Fant 1960 | **not read** (book / not reachable) | everything attributed to them above is second-hand |

## 1. The organs and the chain (hiss)
Lungs → glottis (flow Q) → supraglottal tract → a **constriction** (tongue blade at the alveolar ridge for /s/, lip–teeth for
/f/) → a **jet** of speed v = Q / A_c → **an obstacle in its path** (the incisors, for /s sh/; none for /f th/) → front cavity
→ lips. One airflow carries voicing and the jet. Voiceless: the folds abduct, flow rises, the supraglottal pressure climbs
behind the constriction and the pressure drop across the glottis falls, so the folds stop vibrating **as an aerodynamic
consequence**, not by a rule (see §2: the body does exactly this).

## 2. What the body computes (read-only probe on our row line; 10 ms chunk snapshots; one render)
`renders/probe_consonants.json` has every consonant event. The ones that can be trusted are the **steady voiceless** ones:

| event | A_c cm² | flow Q mL/s | pressure behind cmH₂O | drop over constriction | jet speed | Re | Mach | drop over glottis | glottal flow |
|---|---|---|---|---|---|---|---|---|---|
| /s/ of "stream" | 0.05 | 182 | 6.5 | 6.4 | 36 m/s | 5 600 | 0.10 | **0.11** | 158 mL/s |
| /t/ closure of "stream" (hold 20 ms) | 0.02 | – | 7.2 (peak 8.1) | – | – | – | – | 0.00 | −2 mL/s |

One clean example of each, not a statistic. (The /t/ closure of "boat" is left out: it shows 8.5 cmH₂O behind it but 139 mL/s
of glottal flow at a 0.07 cmH₂O drop, which cannot both be right.)

- **Internal consistency of the /s/ row:** the orifice relation A ≈ 0.00076 · Q / √Δp (Stromberg et al., cmH₂O) gives
  0.055 cm² from the flow and drop, against the 0.05 cm² geometry; Bernoulli ½ρv² gives 7.7 cmH₂O against 6.4 measured.
  Measured real /s/ areas are 0.04–0.07 cm² (one speaker), minima 0.05–0.12 cm² (others): ours is inside.
- **Voicing stops by itself at /s/:** the drop over the glottis falls to 0.11 cmH₂O (our fold onset threshold is 3.88). So the
  body does what the singers do (voiced share 0.11) without a special rule; `H_ADD` mostly sets the flow, not the voicing.
- **Pressure behind a voiceless closure:** 7.2 cmH₂O (peak 8.1) behind the /t/ of "stream" (Massey's model value ~9), with the
  glottal flow dead (−2 mL/s) as the pressure equalises: the fuel for a release burst is there in that one case. The /t/ of
  "boat" shows 8.5 but its flow does not agree; the 20 ms /t/ of "gently" reaches only 0.6 (too short to build pressure).
- **Not trustworthy, do not use:** the flow through closed constrictions (110–170 mL/s through 0.01 cm²: the slow branch flow
  I read is stale at a closed boundary); the voiced rows' pressures (the voice aliases in 10 ms snapshots, ±3 cmH₂O); /ð/ shows
  28 mL/s through the constriction against 153 mL/s at the glottis (continuity mismatch, same cause). A proper probe needs the
  flow per sample, i.e. a change in the solver's output: not done here.
- **Release opening speed** (from the area function per chunk, 10 ms resolution): our stops open at 13–71 cm²/s, median 25
  (/b/ 26, /t/ 13 and 71 and 25, /d/ 21 and 35). Massey 1994 (from Fujimura) takes ~100 cm²/s for labial and alveolar and
  ~25 for velar releases; Chen 2011 quotes 100 / 50 / 25 for lip / tongue tip / tongue body (units garbled in the text).
  The sources do not agree, and the transient is ∝ (opening rate) × √(pressure): at 25 vs 100 cm²/s ours would be ~12 dB weak.
  Hypothesis, not measured.

## 3. The hiss: what physics gives, and what it does not
**Established by what was read:**
- At speech Mach numbers (the sources work at 0.06–0.2; our /s/ is 0.10) the **dipole** at an obstacle dominates over the free-jet quadrupole: power ∝ v⁶
  vs v⁸ (theory; measured pressure exponent with an obstacle ≈ 2.5, Shadle). An obstacle makes the source much stronger than
  the free jet, so /s sh/ (teeth) are strong and /f th/ (no obstacle) are weak. A duct-confined jet with no obstacle follows
  v⁶ below the duct's first higher mode and v⁸ above it (Zhang et al. 2002, measured), independent of Re over 2 000–20 000.
- **Where:** just behind the constriction's flow separation, or at the incisors when the jet reaches them within ~2 cm
  (Birkholz 2014, after Stevens): geometry the body already has (`art['teeth']`, section positions).
- **Frequency scale:** the jet's own scale is v / d (Strouhal): for /s/ here 3 640 cm/s over d = 0.25 cm = 14 kHz × a Strouhal
  number; the shape above that follows the front cavity (Shadle's measured peak near 5 kHz with the obstacle 3 cm back), which
  the network already supplies once a source sits at the right junction. The men's /s/ centroid is 6.6 kHz and the women's
  8.1 kHz (M4): a shorter front cavity, as the model would predict; not yet tested on our tract.
- **Voicing makes the hiss weaker and often disappears it:** a voiced fricative has lower pressure drop (Jesus & Shadle:
  weaker, and /z/ devoiced 76 % of the time).

**Cannot be derived from what I read (so, under the organism principle, not built from it):**
1. The **absolute level** of the turbulent source for a given v, A_c, obstacle: the papers that give it fit a gain per source
   type by analysis-by-synthesis (Birkholz: 10 / 5 / 3), or give the form with an unjustified constant and a random factor
   (Teixeira 2003: the Flanagan–Cherry-type law we built and rejected). A fitted gain per type is what CONVENTIONS calls a
   fudge factor unless it is **few, physical, fitted once and validated on data it was not fitted to** (rule c).
2. The **source spectrum** beyond the frequency scale and the −3 / −5 slopes (Zhang's confined jet has no teeth).
3. **Whether the turbulence can be called deterministic.** Vortex-sound models (Howe; Krane; Sinder) derive the source from the
   flow's vorticity and its wall images, but shed vortices at a random frequency: the fine structure is stochastic there too.
   I have only abstracts of Krane and Sinder, so I cannot say what they fix and what they leave random.
4. **Aspiration** (the glottal jet) is the same physics at the folds: a jet through a narrow orifice with the glottis's own
   geometry (Zhang's glottis-shaped orifices are the nearest data). The current LeTalker filtered-white-noise stand-in has no
   derivation either.

## 4. The burst: it is the same chain, and part of it is already in the body
Closure (voiceless: folds abducted, pressure rises to ~Psub behind it; voiced: smaller) → release: the area opens, **the
pressure drop drives a transient** U ≈ A_c(t) √(2P/ρ), radiated as p ∝ dU/dt (Massey, Eq. 2.1, 2.10–2.11), 1–3 ms long and
~15–20 dB below the vowel for stops (measured, 10 speakers) → **frication** from the jet at the opening (23–45 ms, Chen) →
**aspiration** from the glottal jet. So: (a) the **transient** needs no new source: it is the network's own response to a
closure that held pressure and opens at a finite speed; its inputs are P (body) and the opening speed (a gesture timing
that is hand-picked here, CV_TRANS 35 ms); (b) the frication after it is **the same jet source as the fricatives** (one
mechanism, not a separate "burst noise"); (c) aspiration is the glottal jet. The place cues (alveolar ~4.5 kHz, velar 1.7 and
5 kHz peaks) come from the front cavity, again the network's own acoustics.

**What I could not test:** whether our render has the transient. The real-vs-ours comparison by `probe_consonants.py`
(peak of the > 1 kHz signal within ±10 ms of the release, dB re the vowel) came out ≈ 0 dB for real men (t −1.2, d +1.8, b −2.2)
against Massey's −15…−20 dB: with hand labels good to ±10–20 ms the window also catches the vowel onset and the aspiration, so
that measure is contaminated and **says nothing**; ours (t −29 / −8.5 / +2, d −17, b −27) is not comparable to it either. A
clean measure needs a 1 ms envelope and releases located from the audio, not from labels (step 3, measurement).

## 5. The closure's voice bar (another organ, already in the code, switched off)
Real sung closures keep a low voice: closure depth re the vowel t −30, d −18 (IQR −29…−11), b −26 dB (M4); ours −54, −55, −41.
Physically: wall vibration radiates (cheeks, neck), and `phys_glottis` has `wrad` for exactly that. It is off because
radiating the inner-wall flow unattenuated made vowels 4 dB dark and raised the snap (CONVENTIONS / `singer.WALL_RAD`).
Inner-wall tissue impedance is published (Ishizaka via Chen: compliance 1–3 × 10⁻⁵ cm³/dyn per unit area, mass 1–2 g/cm²,
resistance 800–2000 dyn·s/cm³; our walls use m = 3 g/cm², r = 1375: the same family); **what is missing is the transmission
through the outer tissue to the air** (skin-vibration data: not found, not read). Gap, to research: the targets are M4's
closure depths.

## 6. Interactions the data and the probe show (for the next step to respect)
1. **Pressure behind a constriction ↔ voicing** (same airflow): derived, and already in the body (§2).
2. **Release speed ↔ burst level:** the articulator's speed sets the transient; changing CV_TRANS to fit it would be a patch
   unless the speed comes from measured releases.
3. **Closure leak ↔ closure depth ↔ burst fuel:** a leaky closure (voice bar) lowers the pressure that drives the burst.
4. **Jet speed ↔ the same flow as the voice:** during voicing the AC part of the flow modulates the jet; the literature
   (Birkholz) lists this as not modelled; we can look at it because our flow is computed per sample.
5. **Front-cavity length ↔ where the hiss peaks:** women's 8.1 vs men's 6.6 kHz is a test the model must pass without a refit.

## 7. What would have to be true to build the hiss, and what I recommend
Not decided: **the user's call** (it touches the rule "no random generators standing in for a mechanism" and the rejected list
"random-noise frication of any kind"). Two honest options:
- **A. Leave the hiss out until a mechanism can be derived.** Build only what is derivable and in the body: the release
  transient (with measured opening speeds), the closure voice bar (with tissue data), and check voicing stops. Words stay
  without /s/, /sh/, /f/ and the burst frication; the aim ("clear words") is held back by that gap, which we say plainly.
- **B. A statistical jet source whose level, spectrum, place and timing all follow the body's jet state** (v from Q / A_c,
  d, obstacle position from the anatomy, shut / open by the same flow that stops the voice), with the **fine randomness
  as in the real jet**, **one declared calibration constant per source class** (obstacle dipole, free jet, glottal jet),
  fitted once on the men's /s/ level and **validated on the women and on /sh f th z** (M4, held out), and judged by
  spectrogram first. This is the structure the vortex-sound literature itself uses; what is new against our rejected
  version is that nothing is tuned blind: the level scale is v⁶ (pressure v³), the frequency scale is v/d with the front
  cavity from the network, and acceptance is the M4 curves plus the user's ears.
**Recommendation:** B, but only after reading Krane 2005, Sinder (1999), Narayanan & Alwan 2000 and Stevens 1998 ch. 2–3 in
full: with only abstracts I cannot confirm that B is the best available structure or what a fully deterministic route
(vortex shedding from the flow) would need. **I need those texts from you** (attach the PDFs: the PMC and publisher pages
sit behind bot checks that I do not work around).
In parallel, A's derivable parts (release opening speed from measured articulatory data, the closure voice bar) are worth doing
whichever way you choose.

## 8. Corrections to what was reported earlier today
- **"/s/ keeps voicing (0.86 vs 0.11)" (M4 note, HANDOFF) was wrong.** The voiced flag detects periodicity at any level; our
  /s/ hold is ~42 dB below the neighbouring vowel (total −6 dB against +36), essentially a faint low-frequency residual, which
  the flag counted as voiced. The honest comparison is the level: the men's /s/ is −13 dB re the vowel, ours is ~−42 dB, and the
  probe shows the folds' pressure drop collapsing (0.11 cmH₂O) as it should. The residual's source is not identified.
- The release-transient comparison above is inconclusive for the reason given in §4.

## Numbers declared at birth
None set: this step sets no model number. Values quoted from sources are marked as read (summarising tool, to be checked
against the PDFs) or second-hand. Measurement conventions of the probe (10 ms snapshots, middle 50 % of the hold, narrow
region = sections with A ≤ 1.5 A_min + 0.01 cm², ±10 ms transient window) are hand-picked conventions.
