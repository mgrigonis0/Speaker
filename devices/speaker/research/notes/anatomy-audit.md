# Anatomy audit: what the human voice does vs what the Speaker engine reproduces

_2026-11-01. Strict audit, requested by the user after "still plastic, no body". Part 2 (items the first pass compressed or left out) added the same night after the user asked whether anything was left out (it was)._

**Scope.** The engine audited is the current lead: the tube engine v3 render path:
- `prototype/tube_engine.py`: LF source, Kelly-Lochbaum tube, shape model, constants;
- `prototype/tube_engine2.py`: piriform side branches, `_step`;
- `prototype/tube_engine3.py`: 1/f source fluctuation;
- `prototype/tube_ab2.py` `build`: area-function timeline, larynx bob, envelopes.

**Method.** Every subsystem gets the same treatment:
- **Physiology and acoustics:** what the body part does acoustically, with published numbers.
- **Engine:** what the code does.
- **Measured:** our own tests (`prototype/audit_tests.py` → `renders/audit_tests.json`, plus earlier `perf_*`/`harm_*`/`ref_*` results).
- **Verdict:**
  - **R** reproduced;
  - **P** partly (a stand-in, or right only in some respects);
  - **F** fake (a fixed constant or ad-hoc term standing in for a physical process);
  - **M** missing;
  - **W** wrong (contradicts the measurements).
- **Audible consequence** and **priority**.

No credit is given for "close enough by tuning": a fitted constant that stands in for a physical process is marked F, even when it sounds acceptable.

---

## 0. Summary scorecard

| # | Subsystem | Verdict | Most important consequence |
|---|---|---|---|
| 1 | Lungs, subglottal pressure | **M** | No pressure → loudness, pitch, effort and brightness aren't one physical control |
| 2 | Trachea, subglottal resonances | **M** | No subglottal pole-zero pairs during the open phase; F1 region too clean |
| 3 | Vocal folds: oscillation | **F** | LF pulse shape played back, not a vibrating fold; no registers, no breaks, no collision dynamics |
| 4 | Glottis as a boundary (open/closed every cycle) | **F → W** | Fixed reflection 0.75; real is ≈1 closed and ≈0 or negative open. Formants 2–3× too wide; no ring-and-damp |
| 5 | Source-tract interaction (Level 1 flow, Level 2 folds) | **M** | No flow skewing by tract inertance, no ripple, no F0–F1 crossing behaviour |
| 6 | Incomplete closure / glottal chink, DC flow | **M** | Breathy female quality made only by pulse shape + added noise |
| 7 | Aspiration noise | **P** | Gated on/off by phase; not driven by flow; level set by calibration |
| 8 | Epilarynx (aryepiglottic tube) | **P** | Fixed 2 cm / 1.2 cm² tube; cannot form the singer's formant |
| 9 | Ventricular (false) folds | **M** | No distortion/growl/rattle, no vocal–ventricular period doubling |
| 10 | Larynx height (tract length) | **P/M** | Only a ±10 % pharynx area bob; tract length fixed |
| 11 | Pharynx, piriform sinuses | **R/P** | Sinuses present (4–6 kHz dips work); valleculae missing; pharynx shape bound by a 5-parameter cosine model |
| 12 | Velum, nasal cavity, paranasal sinuses | **M** | No m/n/ng at all; no velopharyngeal opening as used by classical singers on [a] |
| 13 | Tongue, jaw, lips (articulation) | **P** | Shapes fitted to F1–F3 only; no articulators; transitions are linear morphs; no R1:f0 tuning in the tube path |
| 14 | Vocal tract walls (yielding tissue) | **F / M** | Uniform per-sample fade instead of wall impedance; closed-lips resonance ~1 kHz instead of 150–200 Hz |
| 15 | Mouth opening, radiation | **F / W** | Fixed lip reflection −0.85 regardless of mouth size; real low-frequency reflection ≈0.99 |
| 16 | Losses (viscous, thermal) | **F** | Frequency-independent fade; real losses rise with frequency |
| 17 | Neck/skin radiation | **F** | `0.004 × lowpassed source` leak term |
| 18 | Onsets/offsets (vocal attack) | **P** | Amplitude envelopes and a softer first pulse; no breathy/hard/soft onset physics |

The "plastic, no body" verdict follows mainly from **4, 15, 14 and 16 together**: every loss in the engine is a fixed constant, set far higher than the real ones at low frequencies, so formants are too wide and never ring. Then **5**: the source never feels the tract.

---

## 1. Lungs and subglottal pressure — **M**

**Physiology.**
- Subglottal pressure is the main physiological control of loudness. In singing it is also tied to pitch: higher notes need higher pressure, so singers need virtuosic breath control to stay in tune ([Sundberg, ICPhS 1995](https://www.coli.uni-saarland.de/Phonetics/icphs/ICPhS1995/13_ICPhS_1995_Vol_3/p13.3_098.pdf); [Sundberg 1992](https://www.speech.kth.se/qpsr/1992/1992_33_1_049-064.pdf)).
- Pressure also changes pitch directly: theory predicts about 0.5–6 Hz per cmH₂O ([review in PMC4842124](https://pmc.ncbi.nlm.nih.gov/articles/PMC4842124)).
- Ranges: rock "dist" tones used about 20–43 cmH₂O at 90–96 dB SPL ([Zangger Borch et al., KTH](https://www.speech.kth.se/annualreport/2003/51-54qpsr.pdf)). SPL rises 8–9 dB per doubling of excess pressure ([Titze & Sundberg 1992](https://iro.uiowa.edu/esploro/outputs/journalArticle/Vocal-intensity-in-speakers-and-singers/9984719570502771)).

**Engine.**
- There is no pressure variable. Loudness is `AV`, a gain on the flow-derivative pulse; it is a flat step per syllable (`voice_engine2.build_segments2`).
- Pitch is a separate track with no coupling to pressure.

**Consequence.** Effort can't move loudness, brightness, pulse shape and pitch together as one body does. This is the root of the "notes never swell / brightness doesn't follow loudness" findings (performance-dynamics.md A).

**Priority:** high. Needed for the effort model of step 2, and needed by any interactive glottis (5).

## 2. Trachea and subglottal resonances — **M**

**Physiology.**
- The tracheo-bronchial tree resonates. Young adults ([Lulich et al. 2012](https://pmc.ncbi.nlm.nih.gov/articles/PMC3477192), values as summarised in [Lulich 2025](https://ojs.mtak.hu/index.php/besztud/article/download/17319/15357)):
  - Sg1: 554 ± 42 Hz (men), 660 ± 47 Hz (women);
  - Sg2: 1327 ± 77 / 1513 ± 69 Hz;
  - Sg3: 2179 ± 126 / 2426 ± 101 Hz.
- They appear in vowel spectra as pole-zero pairs that can interrupt formant trajectories, and they are perceptually salient ([Lulich et al. 2012](https://pmc.ncbi.nlm.nih.gov/articles/PMC3477192)).
- Coupling is strongest when the glottis is open. Speakers with a glottal chink show strong tracheal pole/zero pairs ([Hanson 1994 abstract](https://auditory.org/asamtgs/asa94mit/3pSP/3pSP7.html)). Estimated Sg1 bandwidths are 110–210 Hz ([Hanson, ASA 1996](https://auditory.org/asamtgs/asa96haw/2pSC/2pSC2.html)).

**Engine.** The tube starts at the glottis with a fixed reflection. Nothing exists below it.

**Consequence.** The F1–F2 region of every vowel lacks the open-phase dips and extra peaks real voices carry. It is one of the components of "too clean / synthetic", especially for women.

**Priority:** medium. It only works once the glottis is a real time-varying boundary (4): a subglottal tube is coupled through it.

## 3. Vocal folds: how they vibrate — **F**

**Physiology.**
- The folds self-oscillate (myoelastic-aerodynamic). There are two main laryngeal mechanisms ([Henrich et al. 2014](https://www.phys.unsw.edu.au/jw/reprints/m1m2.pdf)):
  - **M1 (chest/modal):** the contact quotient correlates with SPL and can reach about 70 %;
  - **M2 (head/falsetto):** contact quotient is generally below 50 % and correlates with F0;
  - at the same pitch, contact quotient is higher in M1 than in M2. M2's higher harmonics are usually weaker than M1's ([Smith et al. 2011](https://newt.phys.unsw.edu.au/jw/reprints/AAS2011singing.pdf)).
- Glottal flow skewing and the maximum flow declination rate (MFDR) set the high harmonics and correlate strongly with intensity ([Titze 2006 / ASHA](https://pubs.asha.org/doi/10.1044/1092-4388(2006/034)); [PMC4304895](https://pmc.ncbi.nlm.nih.gov/articles/PMC4304895)).

**Engine.**
- The LF flow-derivative pulse is computed from one shape number, Rd (`tube_engine.lf_params`). Since step 1 it has white plus 1/f drift of period, amplitude, Rd, Rk and Rg.
- Open quotient by preset (`audit_tests` F): Rd 1.0 (baritone) → Oq ≈ 0.73 (closed ≈ 27 %); Rd 1.4 (woman) → Oq ≈ 0.84 (closed ≈ 16 %).
- No register mechanism, no register transition, no collision, no mucosal-wave physics.

**Measured.**
- Woman H1–H2 is 19.9 dB vs VocalSet female 2.7–5.6 dB; her 630–1250 and 1250–2500 Hz bands are 8–10 dB too weak relative to her loudest band (performance-dynamics.md E).
- An Rd sweep moves her toward the references (Rd 0.6: 630–1250 Hz band −3.6 dB vs real −1.2 to −3.3). The baritone does not move, because his problem is the tube (sections 4, 14, 15).

**Verdict:** F. A good pulse shape, but played back, not produced. The presets sit at the open/breathy end of the real range.

**Priority:** the firmer preset is cheap and immediate. A self-oscillating fold model is a large step; it is only worth it after 4 and 5, since much of the realism comes from the boundary and the interaction rather than the fold itself.

## 4. The glottis as an acoustic boundary — **F, measured W**

**Physiology.**
- Seen from the tract, the glottis is closed (reflection ≈ +1) for part of every cycle and open for the rest, when it absorbs sound into the trachea.
- The open glottis raises F1 and widens its bandwidth ([Birkholz et al. 2019](https://www.vocaltractlab.de/publications/birkholz-2019-jasa.pdf)). F1 rose up to 13 % in a physical model with the widest glottis ([Barney et al., Southampton](https://eprints.soton.ac.uk/50429)).
- Opening the glottis increases the bandwidths seen during phonation over the closed-glottis values ([Hanna et al. 2016](https://newt.phys.unsw.edu.au/jw/reprints/HannaBandwidth.pdf)).

**Engine.** `GLOT_REFL = 0.75`, fixed for all time (`tube_engine.py`, `_step`).

**Measured (`audit_tests` C).** Glottal reflection from aerodynamics (male modal, Ps = 8 cmH₂O, particle velocity 3709 cm/s, epilarynx 1.2 cm²), by glottal area:

| glottal area, cm² | 0 (closed) | 0.02 | 0.05 | 0.10 | 0.15 | 0.20 |
|---|---|---|---|---|---|---|
| reflection | **1.00** | 0.73 | 0.44 | 0.12 | −0.08 | −0.22 |

The real boundary swings every cycle from total reflection to near-total absorption. Ours is a constant middle value: it **damps all the time** (no ringing in the closed phase) and **never damps fully** (no open-phase F1 damping or shift).

**Consequence.** This is the single largest cause of wide formants (section 14) and of "no body": no resonance ring between pulses, and no within-cycle formant movement.

**Priority: highest.** The fix is to let the glottal end follow the glottal area every sample. Done properly, that becomes the interactive source of section 5.

## 5. Source-tract interaction — **M**

**Physiology.**
- **Level 1:** reflected waves modify the glottal airflow without much change in fold vibration. **Level 2:** acoustic pressures change the fold vibration itself ([Story et al. 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12494142), summarising [Titze 2008](https://pmc.ncbi.nlm.nih.gov/articles/PMC2811547)).
- Coupling is strong when the glottal impedance is comparable to the epilarynx input impedance, and the narrow epilarynx makes that so ([Titze & Story 1997](https://experts.arizona.edu/en/publications/acoustic-interactions-of-the-voice-source-with-the-lower-vocal-tr/)).
- Interaction skews the flow pulse (skewing quotients 1.0–10.0), governed largely by epilarynx diameter, and lets a singer keep MFDR with less flow ([Titze 2004](https://iro.uiowa.edu/esploro/outputs/journalArticle/Theory-of-Glottal-Airflow-and-Source-Filter/9984719747102771)). Tract inertance is the most effective way to skew the pulse and guarantee odd-harmonic energy ([Titze, "Balancing odd and even harmonics"](https://www.vocology.utah.edu/_resources/documents/balancing_odd_and_even_harmonics_titze.pdf)).
- Bifurcations (pitch jumps, subharmonics) occur more often when F0 crosses F1 ([Titze, Riede & Popolo 2008](https://iro.uiowa.edu/esploro/outputs/journalArticle/Nonlinear-source-filter-coupling-in-phonation-vocal/9984719575902771)).

**Engine.** `jR[0] = L[0]*GLOT_REFL + src`. The source is added regardless of the pressure in the tract, so neither level exists.

**Consequence.** No skewing tied to the vowel or the epilarynx, no ripple in the flow, and no vowel-dependent source colour. Vowel changes and pitch glides never "catch" in the voice.

**Priority: highest, together with 4.** The standard solution in tube synthesizers:
- glottal area waveform A_g(t) (from a parametric or self-oscillating fold model);
- lung pressure P_s;
- flow from the Bernoulli/kinetic relation with the tract pressure just above the glottis, solved every sample.

## 6. Incomplete closure, glottal chink, DC flow — **M**

**Physiology.**
- Leakage widens the first spectral peak, steepens the high-frequency tilt and adds turbulence noise near the glottis ([Kirmse & Brücker 2013](https://openaccess.city.ac.uk/id/eprint/16748/1/elsevier_kirmse_bruecker_2013_preprint.pdf)).
- In women, F1 bandwidth and tilt vary greatly between speakers and are correlated ([Hanson 1994](https://auditory.org/asamtgs/asa94mit/3pSP/3pSP7.html)).
- Men close more completely; H1 relative to the F3 peak is 11 dB lower in men than in women ([Hanson & Chuang 1996](https://auditory.org/asamtgs/asa96haw/2pSC/2pSC8.html)).

**Engine.** Not modelled. Breathiness is the Rd shape plus aspiration noise added at the glottis. There is no DC flow, so no extra damping or tracheal coupling from it.

**Priority:** medium. It falls out of 4 and 5 for free as a minimum glottal area > 0, and it is a key female/breathy/pop-style control.

## 7. Aspiration noise — **P**

**Physiology.** Aspiration noise is modulated within the cycle, with peaks synchronous with the open phase and with glottal closure; these modulations matter for natural-sounding synthesis ([Mehta 2008, MIT](https://dspace.mit.edu/bitstream/1721.1/47819/2/429466806-MIT.pdf)). Its level depends on flow and glottal configuration ([Stevens 1990](https://sonicfield.org/library/noise-at-the-glottis-during-speech-production)).

**Engine.** White noise with a level × `mod` that steps between 0.15 and 1.0 (open phase); the overall level is calibrated to a Praat HNR target; 1/f level drift since step 1. No closure-instant burst, no link to flow.

**Priority:** low-medium. Tie it to the computed glottal flow once 5 exists.

## 8. Epilarynx — **P**

**Physiology.**
- The false folds and the aryepiglottic sphincter form the epilarynx tube ([Yoshinaga & Zhang 2025](https://www.surgery.medsch.ucla.edu/spl/papers/2025JASA04_EpilaryngealConstriction.pdf)).
- The singer's formant (F3–F5 clustered near 3 kHz) needs the lower-pharynx area to be at least about 6× the epilarynx outlet area ([Sundberg 1974, via Radolf et al. 2012](https://engmechx.it.cas.cz/improc/2012/184_Radolf_V-FT.pdf)).
- The epilarynx also shapes the flow like a trumpet mouthpiece and lowers the phonation threshold ([Titze & Story 1997](https://iro.uiowa.edu/esploro/outputs/journalArticle/Acoustic-interactions-of-the-voice-source/9984719565302771)).

**Engine.** Fixed `EPI_CM = 2.0` cm. Area 1.2 cm² (baritone) or 0.9 cm² (woman). The two sections above it are capped at 1.8 and 2.5 cm².

**Measured (`audit_tests` E).**
- Lower-pharynx/epilarynx area ratio in the fitted vowels: 0.87–5.6 (baritone; /AH/ 1.19), 1.95–7.9 (woman). Mostly far below 6.
- Forcing ratios of 6 and 8.6, with epilarynx lengths of 2 and 3 cm, glottis leaky or closed: **no F3–F5 cluster forms in any case.** The 2.3–3.5 kHz level relative to L1 stays at −0.8 to −12 dB with the peaks still spread (e.g. 2454 / 3538 / 4590 Hz).
- So the singer's formant is out of reach of the current tube **and** shape model, not just mis-set. The capped pharynx sections, the 5-cosine shape model, the missing ventricle and the fixed lengths are all suspects; the exact cause is not yet pinned down.
- This matches the measured 2.5–5 kHz deficit (−16 dB vs −8.6 dB in VocalSet male vibrato).

**Priority:** high for classical styles, low for pop. It needs a richer lower-tract shape (ventricle, pharynx widening, larynx lowering) before tuning.

## 9. Ventricular (false) folds — **M**

**Physiology.**
- Ventricular-fold motion is found in crescendos and decrescendos, shout, throat singing, yodel, growl, and register glides. Ventricular oscillation can be started and sustained by aerodynamic coupling with the vocal folds ([Bailly et al. 2014](https://pubs.asha.org/doi/pdf/10.1044/2014_JSLHR-S-12-0418)).
- In rock "dist" tones, the folds keep vibrating while the false folds add aperiodicity ([Zangger Borch et al.](https://www.speech.kth.se/annualreport/2003/51-54qpsr.pdf); [McGlashan et al.](https://cvtresearch.com/?p=3939)).

**Engine.** Absent from the tube path; the phrase-end "creak" exists only in the old formant engine.

**Priority:** low now; needed for rock/metal/soul style presets.

## 10. Larynx height and tract length — **P/M**

**Physiology.**
- Lowering the larynx or protruding the lips lengthens the tract and lowers all formants ([Sundberg 1988](https://www.nats.org/_Library/Kennedy_JOS_Files_2013/JOS-044-4-1988-011.pdf)). One professional singer's tract was 2.4 cm longer with a low larynx, with a higher closed quotient and more intensity ([Yonsei study](https://ir.ymlib.yonsei.ac.kr/handle/22282913/112426)).
- In professional singers the larynx rises with pitch and is lower for greater loudness ([PMC4838265](https://pmc.ncbi.nlm.nih.gov/articles/PMC4838265)).
- F1 can co-modulate with F0 in vibrato, via larynx height ([ICPhS 1995](https://www.coli.uni-saarland.de/Phonetics/icphs/ICPhS1995/13_ICPhS_1995_Vol_1/p13.1_230.pdf)).

**Engine.**
- Tract length is fixed per voice (43 or 36 sections of 0.397 cm).
- The vibrato "larynx bob" (`tube_ab2.BOB = 0.10`) swings the pharynx log-area ±10 % in phase, but not the length. There is no pitch- or loudness-driven larynx height.

**Priority:** medium. This needs variable length: fractional end-sections or resampling the area function. Step 3 depends on it.

## 11. Pharynx, piriform sinuses, valleculae — **R / P**

**Physiology.** The piriform sinuses add spectral zeros at 4–5 kHz. The valleculae are further side cavities ([Titze & Story 1997](https://experts.arizona.edu/en/publications/acoustic-interactions-of-the-voice-source-with-the-lower-vocal-tr/); details in voice-research.md).

**Engine.** Two closed side branches (1.98 / 1.59 cm, 0.8 / 0.6 cm², reflection 0.95). Measured 4–6 kHz dips are in the real range (tube_tests.json). No valleculae. The pharynx can only take the shapes the 5-cosine model allows.

**Verdict:** sinuses R; valleculae M; pharynx-shape freedom P.

## 12. Velum, nasal cavity, paranasal sinuses — **M**

**Physiology.**
- Many professional opera singers sing [a] with a velopharyngeal opening, less often [u] and [i]. The opening attenuates F1, so the relative singer's-formant level rises ([Sundberg et al. 2007](https://archive.ncvs.org/pas/2004/pres/sundberg/SundbergNotes.pdf)).
- At least some trained singers open the velopharyngeal port regularly during classical singing ([J Speech Lang Hear Res 2005](https://pubs.asha.org/doi/10.1044/1092-4388%282005/091%29)).
- Paranasal sinuses add pole-zero pairs to the nasal tract ([Havel et al.](https://tud.qucosa.de/en/api/qucosa%3A71619/attachment/ATT-0/)). One physical nasal-cavity model resonated near 482 Hz ([Arai lab 2015](https://splab.net/papers/2015/2015_4522.pdf)).

**Engine.** No nasal tract. The phoneme set has no m, n or ng.

**Consequence.** Most lyrics can't be sung (any m/n/ng), and the classical [a] colouring is unavailable.

**Priority: high for lyrics** (nasal consonants are everywhere); medium for timbre.

## 13. Tongue, jaw and lips — **P**

**Physiology.**
- Tongue, jaw and lips shape the formants. Jaw and lip opening, and tongue position, tune R1 and R2 ([Sundberg 1988](https://www.nats.org/_Library/Kennedy_JOS_Files_2013/JOS-044-4-1988-011.pdf)).
- Above the speech R1, sopranos tune R1 to f0. Many also tune R2 to 2f0; altos may tune R1 to 2f0 ([Joliveau et al. 2004](https://www.phys.unsw.edu.au/jw/reprints/Joliveauetal.pdf); [Henrich, Smith & Wolfe 2011](https://hal.archives-ouvertes.fr/hal-00569451)).
- CV F2 transitions take about 25–48 ms ([Jachova et al. 2021](https://journals.ukim.mk/index.php/godzbo/article/download/2360/1974)). Transitions are about 34 ms after voiced stops and 45 ms after voiceless ones ([Pickering, IBM TTS](https://www.ioa.org.uk/system/files/publications/JB%20PICKERING%20COSEGMENTATION%20IN%20THE%20IBM%20TEXT-TO-SPEECH%20SYSTEM.pdf)).
- Transitions have a fast local release followed by slower tongue-body and jaw movement ([Manuel & Stevens 1995](https://www.coli.uni-saarland.de/Phonetics/icphs/ICPhS1995/13_ICPhS_1995_Vol_4/p13.4_436.pdf)).

**Engine.**
- Area function = 5 cosine parameters fitted only to F1–F3 targets. The fits are accurate (cost ≤ 0.011; e.g. target 640/1190/2390 → 638/1192/2401). F4 and F5 are left free, and there is no articulator geometry.
- Transitions are linear morphs in log-area between keyframes (30 ms ramps each side; stop closures ramp 18 ms; releases 4 ms), then smoothed. That is within the literature's timing scale, but with no two-stage release and no coarticulation.
- The R1:f0 tuning in `voice_engine2.tracks2` only affects the old formant path. The tube shapes come from the segment targets, so **the tube has no resonance tuning**.

**Priority:** medium. Missing tuning matters for high female notes; an articulatory model is a long-term item.

## 14. Vocal tract walls — **F / M**

**Physiology.**
- The walls yield. The closed-tract resonance of men is about 150–200 Hz, with about 75–100 Hz bandwidth ([Fant 1972](https://www.ece.uvic.ca/~bctill/papers/numacoust/Fant_1972.pdf)). Stops give F1 slightly below 200 Hz, and the high first-formant damping is explained by the yielding walls ([Fujimura & Lindqvist 1971](https://www.ece.uvic.ca/~bctill/papers/numacoust/Fujimura_Lindquist_1971.pdf)).
- **Closed-glottis bandwidths:** F1 is typically about 35 Hz for semi-open vowels and about 70 Hz for close vowels (men) ([Fujimura & Lindqvist 1971](https://www.ece.uvic.ca/~bctill/papers/numacoust/Fujimura_Lindquist_1971.pdf)). The first three resonances have bandwidths of about 50–90 Hz (men) and 70–90 Hz (women), with a wall antiresonance near 200 Hz ([Hanna et al. 2016](https://www.phys.unsw.edu.au/jw/reprints/HannaBandwidth.pdf)).

**Engine.** `FADE = 0.999` on every travelling wave, every sub-sample (88.2 kHz). That is a frequency-independent damping worth about 28 Hz of bandwidth on every resonance. There is no wall mass or compliance.

**Measured (`audit_tests` A, D):**

| bandwidth, Hz | F1 median (range) | F2 median (range) |
|---|---|---|
| engine as is | **172** (81–533) | **172** (121–829) |
| glottis closed | 128 (55–632) | 115 (83–178) |
| glottis closed + no fade | 100 (27–291) | 86 (51–143) |
| real, closed glottis | 35–90 | 50–90 |

- Even with the glottis closed, the fixed lip reflection keeps F1/F2 bandwidths 1.5–3× too wide (section 15).
- **Closed lips:** our lowest resonance is 974 Hz (male) / 1119 Hz (female), which is the half-wave mode of a rigid tube. The real value is 150–200 Hz. Every lip closure (b, p, m), and the voiced closure of g/d, has the wrong low resonance.

**Priority: highest, together with 4 and 15.** Replace FADE with a wall-impedance branch (mass, compliance, resistance per section, from Fant / Hanna values) and frequency-dependent losses.

## 15. Mouth opening and radiation — **F / W**

**Physiology.**
- The mouth radiates like a piston in a sphere (head). Directivity increases with frequency and mouth area ([Acta Acustica 2023](https://acta-acustica.edpsciences.org/10.1051/aacus/2023035); [Flanagan 1960](https://labs.sonicfield.org/library/analog-measurements-of-sound-radiation-from-the-mouth)).
- The radiation impedance is a load that rises with frequency: almost total reflection at low frequencies, more escape at high frequencies, and more escape for a larger mouth.

**Engine.** `LIP_REFL = −0.85` with a one-pole lowpass at 5 kHz, the same for every mouth opening.

**Measured (`audit_tests` B).** |reflection| at the lips, ours vs a piston of the same area:

| mouth area | 250 Hz | 1 kHz | 2 kHz | 4 kHz |
|---|---|---|---|---|
| 0.5 cm² (rounded, /u/) | 1.00 vs **0.85** | 0.995 vs 0.83 | 0.98 vs 0.79 | 0.93 vs 0.66 |
| 2 cm² | 1.00 vs 0.85 | 0.98 vs 0.83 | 0.93 vs 0.79 | 0.77 vs 0.66 |
| 5 cm² (open, /a/) | 1.00 vs 0.85 | 0.95 vs 0.83 | 0.84 vs 0.79 | 0.60 vs 0.66 |

- At F1 and F2 the engine loses about 15 % of the wave amplitude per bounce where the real mouth loses 0–5 %. Together with the glottis this explains the measured F1/F2 bandwidths (a round trip with |r_g · r_l| = 0.64 gives about 150 Hz for a 17 cm tract, close to the measured 172 Hz median).
- At high frequencies, ours ignores mouth size: open vowels are too dull, rounded ones too bright.

**Priority: highest, together with 4 and 14.** Replace with a frequency-dependent radiation load set by the current lip area.

## 16. Viscous and thermal losses — **F**

**Physiology.** Wall losses dominate at low frequencies (they fall with frequency); viscous/thermal and radiation losses grow with frequency ([Fant 1972](https://www.ece.uvic.ca/~bctill/papers/numacoust/Fant_1972.pdf); [vocal-tract wall FEM study, PMC4490178](https://pmc.ncbi.nlm.nih.gov/articles/PMC4490178)).

**Engine.** One constant (FADE) for all frequencies and all areas. Narrow sections should lose more; ours don't.

**Priority:** comes with 14.

## 17. Neck and skin radiation — **F**

**Engine.** `out += 0.004 * leak`, where leak is a one-pole lowpassed source. It is an ad-hoc low-frequency term with no tissue model.

**Priority:** low. Revisit after 14: wall vibration is the physical source of this sound.

## 18. Onsets and offsets — **P**

**Physiology.** Soft, hard and breathy onsets differ in how oscillation starts. In a soft onset the folds oscillate around a paramedian axis with growing amplitude before the first contact ([Bioengineering 2025](https://www.mdpi.com/2306-5354/12/2/155)).

**Engine.** S-shaped AV envelopes; a first pulse that starts soft (Rd raised for about 35 ms); an aspiration envelope. No onset types.

**Priority:** low-medium. They come naturally from 1 + 3 + 5: pressure rising against an adducting glottis.

---

## Part 2: items the first pass left out or compressed

The user asked whether the first pass compressed anything. It did. These items were missing or folded into one line. Two items are excluded by the user's decision: microphone/recording effects (not critical) and breath intakes (not wanted).

### 19. Higher-order (3D) acoustic modes — **M**

**Physiology and acoustics.**
- Plane-wave (1D) models are accurate to about 4–5 kHz. Above that, transverse modes create resonances and anti-resonances that 1D cannot predict, and they strongly change the high spectrum ([Freixes et al. 2019](https://recercat.cat/bitstream/handle/2072/374722/applsci-09-04535-v3.pdf?sequence=9)).
- These modes depend on the tract's curvature and cross-sectional shape; below 4–5 kHz those details matter little ([Arnela et al. 2016](https://dau.url.edu/handle/20.500.14342/5729?show=full)).
- Higher-order modes can add resonances and anti-resonances and strongly affect the radiated sound ([Blandin et al. 2015](https://hal.archives-ouvertes.fr/hal-01146708)).
- **Perceptually:** listeners preferred 3D high frequencies, but only for /o/ and /u/, where transverse resonances in the front of the tract matter ([Blandin et al., 1D vs 3D study](https://fis.tu-dresden.de/portal/en/publications/a-comparative-study-of-3d-and-1d-acoustic-simulations-of-the-higher-frequencies-of-speech(751967bc-4def-4b7e-8f03-3ce5bc46d9c0).html)). The modes matter more for tense phonation and high F0 ([Freixes et al. 2019](https://www.salleurl.edu/en/node/18948)).

**Ways to imitate it without full 3D:**
- **Multimodal method** (a few transverse modes per section, modes from 2D finite elements): about 1 % resonance accuracy vs 3D FEM at about 1/10 of the cost ([Blandin et al. 2022](https://merit.url.edu/en/publications/efficient-3d-acoustic-simulation-of-the-vocal-tract-by-combining--4/)).
- **2D waveguide mesh** with impedance mapping: real-time and dynamic ([Mullen, Howard & Murphy 2007](https://eprints.whiterose.ac.uk/3710/)).
- **Precomputed 3D transfer corrections** interpolated by articulation.

**Engine:** 1D only. Priority: medium (see the architecture document for the choice).

### 20. Small side cavities: laryngeal ventricle, interdental spaces, sublingual cavity, teeth — **M**

**Physiology.**
- MRI shows that the laryngeal cavity acts as a Helmholtz resonator, adding an extra formant near 3 kHz. The bilateral interdental spaces form side branches in non-low vowels, with an anti-resonance below 2 kHz in /i/ that rises toward /a/ and crosses F2 ([Honda, Takemoto & Kitamura](https://halshs.archives-ouvertes.fr/halshs-00687203)). This bears directly on the failed singer's-formant test (section 8).
- Including teeth in 3D tract models introduced pole-zero pairs in configurations with side cavities, and the authors conclude teeth should be modelled ([Traser et al. 2017](https://figshare.com/articles/Teeth_in_3D_vocal_tract_models_Traser_et_al_2017_/5386771)).
- The sublingual cavity lowers F3 in /r/ ([Zhang & Espy-Wilson 2005](https://www.surgery.medsch.ucla.edu/spl/papers/2005ICASSP.pdf)).

**Engine:** none of these. Priority: ventricle high (singer's formant); interdental/sublingual medium.

### 21. Turbulence: the physics of noise — **M** (section 7 compressed it)

**Physiology.**
- Turbulence noise is set by aerodynamics and geometry near the constriction: volume velocity, pressure drop and constriction area ([Birkholz, DFG project](https://gepris.dfg.de/gepris/projekt/572918001)).
- Dipole sources arise where the jet hits an obstacle or wall downstream, and they are much louder with an obstacle ([Shadle](https://www.ioa.org.uk/system/files/publications/CH%20SHADLE%20MODELS%20OF%20TURBULENT%20NOISE%20SOURCES%20IN%20THE%20VOCAL%20TRACT.pdf)).
- Noise sound pressure has been reported to rise with the square of the Reynolds number above a critical value (Meyer-Eppler, discussed in [Zhang et al. 2004](https://www.surgery.medsch.ucla.edu/spl/papers/2004JASA09.pdf)).

**Engine:** noise amplitudes are free controls (AH, AF) at a chosen position. They are not derived from flow, area, Reynolds number or obstacle location. Priority: high for consonants, medium for breathy voice.

### 22. Vocal fold control and tissue: muscles, layers, wave, asymmetry — **M** (section 3 compressed it)

**Physiology.**
- A low-dimensional self-oscillating body-cover model controlled by normalised activations of CT, TA, LCA and PCA plus lung pressure, with empirical rules converting these into strain, adduction, convergence, mass, thickness, depth and stiffness ([Titze & Story 2002](https://experts.arizona.edu/en/publications/rules-for-controlling-low-dimensional-vocal-fold-models-with-musc/)).
- CT/TA activation shapes F0 and the aerodynamics in a three-mass model ([Lowell & Story 2006](https://sites.arizona.edu/sapl/files/2023/10/Lowell_Story-1.pdf)). A later scheme adds independent co-contraction of all five intrinsic muscles ([Alzamendi et al., triangular body-cover](https://ar5iv.labs.arxiv.org/html/2108.01115)).
- The cover's vertical phase difference (the mucosal wave), left/right asymmetry, and collision are part of these models.

**Engine:** no tissue, no muscles. Pitch is a target track; voice quality is one Rd number. Priority: highest after the acoustic core: this is the "real folds" the user asked for.

### 23. Breath over a phrase: lung volume and pressure regulation — **M**

**Physiology.** Subglottal pressure comes from muscular, elastic and gravity forces that change with lung volume. Singers must compensate for elastic recoil as the lungs empty, and some co-contract the diaphragm through the phrase ([Sundberg 1992](https://www.speech.kth.se/qpsr/1992/1992_33_1_049-064.pdf)).

**Engine:** none (no pressure at all, section 1). Priority: medium. It comes with the lungs model (sections 1 and 23). Breath intakes themselves stay out (user's decision).

### 24. Subglottal geometry (detail for section 2)

- The trachea is about 12 cm long ([Häsner et al. 2021](https://www.vocaltractlab.de/publications/haesner-2021-jasa.pdf)), 10–12 cm with about 2.5 cm² cross-section in adults ([lecture summary of Stevens](https://www.cp.eng.chula.ac.th/~atiwong/2110432/docs/ASR-2008-1-L04-SpeechProduction.pdf)).
- Fitting simple models gives effective acoustic lengths of 19.5 cm (men) and 16.0 cm (women) ([Hanna et al. 2018](https://www.phys.unsw.edu.au/jw/reprints/Hanna-Subglottal.pdf)).
- For the first subglottal resonance, a single tube of about 17–20 cm (trachea plus main bronchi) ending in the lossy lung compliance is adequate ([Zhang et al. 2006](https://www.surgery.medsch.ucla.edu/spl/papers/2006JASA09.pdf)).

### 25. Nasal geometry (detail for section 12)

- Nasal cavity: about 11 cm long, about 23 cm³, narrowest at the nostrils (1–2 cm²); velopharyngeal opening up to about 1 cm² ([lecture summary of Stevens](https://www.cp.eng.chula.ac.th/~atiwong/2110432/docs/ASR-2008-1-L04-SpeechProduction.pdf)).
- MRI area functions differ from older cadaver data, especially mid-nose ([Dang, Honda & Suzuki 1993](https://results.atr.jp/35th/techreport/TR-H-0030/index.html)). Each of the sphenoidal, maxillary and frontal sinuses adds its own zeros and can be modelled as Helmholtz resonators ([Dang & Honda 1995](https://results.atr.jp/35th/techreport/TR-H-0179/index.html)).
- Each sinus can add one pole-zero pair, and left/right asymmetry matters ([Pruthi et al. 2007](https://sites.arizona.edu/sapl/files/2023/10/Pruthi_2007-1.pdf)).

### 26. What the first-pass rebuild plan compressed

- It kept the LF pulse as the source until "step 6", which contradicts sections 5 and 22: in a real voice the fold vibration and the tract shape each other.
- The step-1 "1/f micro-fluctuation" (tube engine v3) is itself an **F**: a statistical stand-in for flicker that a physical model produces from turbulence, tissue and flow. It stays only as a reference until the physical model replaces it.

## First-pass plan (superseded by `research/engine-architecture.md`)

1. **The lossy-boundary rebuild (sections 4, 14, 15, 16).**
   - Glottal end driven by the glottal area every sample;
   - wall-impedance branches in place of FADE;
   - frequency-dependent radiation from the lip area.
   - Pass: closed-glottis bandwidths 35–90 Hz (F1) and 50–90 Hz (F2); closed-lips resonance 150–200 Hz; per-band long-term spectrum within ±3 dB of VocalSet at matched pitch.
2. **Interactive glottal flow (sections 1, 5, 6, 7).**
   - Lung pressure → flow through A_g(t) against the tract pressure;
   - minimum A_g > 0 for a chink;
   - aspiration driven by flow.
   - Pass: flow skewing, vowel-dependent source spectra, Level-1 ripple visible in the computed flow; effort (P_s) moves level and brightness together within the VocalSet slope range (0.75–0.99 dB/dB).
3. **Subglottal tract (2)** coupled through the same glottis. Pass: pole-zero pairs near Sg1–Sg3 (≈550/1330/2180 Hz male, 660/1510/2430 female).
4. **Nasal tract and velum (12)**, so m/n/ng and the classical [a] velopharyngeal opening are possible.
5. **Lower-tract shape freedom (8, 10, 11):** epilarynx/ventricle/pharynx geometry and variable tract length, until a singer's formant cluster can be produced; then larynx height driven by pitch and loudness.
6. **Fold model and registers (3, 9, 18):** firmer presets now; a self-oscillating fold model (M1/M2, collisions, onsets) later; ventricular folds for rock/metal styles.
7. **R1:f0 tuning in the tube path (13).**

Steps 1 and 2 address "plastic, no body" directly. Steps 2–3 of the earlier performance plan (swells, body moving with pitch) sit on top of this and should wait for it.
