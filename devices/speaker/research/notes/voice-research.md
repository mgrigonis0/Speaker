> Exported 2026-10-31 from the live Claude Doc: https://claude.ai/artifact/PGdcF4AbX9myYBN6CDSL1e
> Its 4 charts/diagrams (singing ranges, signal chain, anatomy correlation map, real-vs-synth spectrum) exist only in the live doc; here they are placeholders.
> Measured numbers behind the real-vs-synth section: `../renders/compare.json`.

# The Human Voice: Acoustics & Anatomy for Synthesis

Oct 31, 2026 · @Martynas

## Summary

Anatomy and acoustics overlap almost one-to-one: every audible property of a singing voice traces to a body part you can model as a parameter, so one source-filter engine can cover child, adult, male, female, elderly and different singing styles. The five findings that matter most for your engine:

1. **Two independent size dials.** Vocal fold length and mass set pitch (F0); vocal tract length sets formant spacing. Within one sex, formants reveal body size far better than pitch does.
2. **Pulse shape matters as much as pitch.** Open quotient, closure sharpness and aspiration noise create pressed, modal, breathy and falsetto qualities. Aspiration noise is the strongest breathiness cue, and a convincing female voice needs several of these to change together.
3. **Movement is what makes it sing.** Overshoot into each note has the largest perceptual effect. Add preparation, 5.5–7 Hz vibrato of about ±50–60 cents and small irregularities (jitter around 0.5%).
4. **Styles are resonance strategies.** Classical men cluster F3–F5 near 2.4–3.6 kHz (the singer's formant), sopranos tune F1 to the fundamental, and belters tune F1 to the second harmonic with a closed quotient above 50%.
5. **Age, sex, hormones and ancestry are parameter settings, not separate engines.** Puberty, aging and testosterone move fold size and tract length in known directions. Ancestry effects on tract dimensions exist but are small and entangled with language.

The realism ceiling of a formant synth lies in dynamics and micro-irregularity rather than in static spectra, which is good news for a gen\~ build.

## Anatomy of the voice

The voice is three systems in series: lungs supply pressure, the larynx turns airflow into a buzz, and the vocal tract filters that buzz into vowels and consonants. Each maps cleanly onto a synth block (power, oscillator, filter), which is why the source-filter model works.

**1. Power: lungs and subglottal pressure.** Respiratory muscles set the air pressure below the glottis. Typical speech runs around 800 Pa (about 8 cm H2O); loud singing goes several times higher. Subglottal pressure is the main loudness control, and raising it also nudges pitch up slightly ([Zhang 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC5412481)).

**2. Oscillator: the larynx and vocal folds.**

- **Size.** Each fold is roughly 11–15 mm long in adult women and 17–21 mm in men ([Zhang 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC5412481)); Titze's often-quoted wider ranges are 12.5–17.5 mm and 17–25 mm. Membranous length scales with body height in cadaver data ([Annals ORL 2005](https://bvbvf1.bib-bvb.de/vufind/PrimoRecord/cdi_proquest_miscellaneous_67950731)).
- **Layers (Hirano's body-cover model).** Epithelium plus the gel-like superficial lamina propria (Reinke's space) form a loose **cover** that ripples as the mucosal wave; the vocal ligament (intermediate and deep lamina propria) is the **transition**; the thyroarytenoid (TA/vocalis) muscle is the **body**. The lamina propria is only about 1 mm thick ([Zhang 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC5412481); [Vahabzadeh-Hagh et al. 2017](https://www.surgery.medsch.ucla.edu/spl/papers/2018Laryngoscope.pdf)).
- **Muscles and what they do to sound:**

| Muscle | Mechanical action | Audible result |
| --- | --- | --- |
| Cricothyroid (CT) | Tilts thyroid on cricoid, stretches and thins the folds | Raises pitch; thinner folds, lighter "head/falsetto" quality |
| Thyroarytenoid (TA) | Shortens and thickens folds, presses them together mid-length | Longer closed phase, stronger high harmonics, "chest" quality; can lower or raise pitch |
| Lateral cricoarytenoid + interarytenoid (LCA/IA) | Rotate and slide arytenoids to close the back of the glottis | Less breathiness; little pitch effect |
| Posterior cricoarytenoid (PCA) | Opens the glottis | Breathing, voiceless sounds, breathy onset |

The key point from [Zhang 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC5412481): full mid-fold closure needs TA activity, not just arytenoid adduction. Weak TA (as in aging) means a leakier, weaker, breathier source.

**3. Filter: the vocal tract and articulators.** Above the folds sit the epilarynx (a short tube up to the aryepiglottic folds), pharynx, oral cavity and, when the velum lowers, the nasal cavity. Roughly: **tongue shape sets F1 and F2**, the small cavity behind the lower incisors affects **F3**, and **overall tract length and larynx height set the higher formants** ([Sundberg, CIRMMT lecture](https://www.cirmmt.org/en/events/distinguished-lectures/sundberg/SundbergPresentation.pdf)). Jaw opening raises F1, lip rounding lowers all formants, and lowering the larynx lengthens the tract and darkens the sound.

**Development.** The infant lamina propria is a single layer with no vocal ligament; a ligament appears around age 4, and the mature three-layer structure is complete only by the end of adolescence ([Wikipedia: histology of the vocal folds](https://en.wikipedia.org/wiki/Histology_of_the_vocal_cords)).

## The source: what the vocal folds produce

The glottal source is a pulse train whose *shape* matters as much as its pitch. Three controls cover most of what you hear: open quotient (how long the glottis is open per cycle), how abruptly it snaps shut, and how much turbulent aspiration noise leaks through.

### Pitch (F0)

Average speaking F0 is about 129 Hz for men and 201 Hz for women ([Acta ORL Esp 1999, 154 adults](https://katalog.lib.cas.cz/KNAV/EdsRecord/cmedm,10217688)); children typically exceed 300 Hz. F0 scales mainly with membranous fold length, a male/female factor of about 1.6 ([Titze 1989](https://iro.uiowa.edu/esploro/outputs/journalArticle/Physiologic-and-acoustic-differences-between-male/9984719750902771)).

&#91;embedded content: Classical ranges: DPA Microphones voice reference; speaking F0: 154 healthy non-smoking adults, Acta Otorrinolaringol Esp 1999\]

These are conventional classical ranges; sources disagree by several semitones (Titze gives soprano G3–D6), and trained or pop singers routinely go beyond them ([Herbst et al., IJRCS](https://acda-publications.s3.us-east-2.amazonaws.com/IJRCS/volumefour/ijrcs4_1_herbstetal.pdf)).

### Pulse shape (the LF model)

The Liljencrants-Fant (LF) model describes one cycle of the glottal flow *derivative* with four parameters (Ee, Rk, Rg, Ra); open quotient follows from Rk and Rg, and Ra (the return phase Ta) sets high-frequency tilt ([Fant & Liljencrants](https://journals.lub.lu.se/LWPL/article/download/2544/2119/5198)). How each shape choice sounds ([Zhang 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC5412481)):

- **Main excitation** is the sharp negative peak at closure (maximum flow declination rate). Its size sets loudness, and it is driven by subglottal pressure.
- **Open quotient** shapes the first few harmonics. A long open phase gives a strong H1 (soft, breathy); a short one boosts H2–H4 and reads as pressed.
- **Closure abruptness.** An instant cutoff gives a −6 dB/octave roll-off in the derivative spectrum. A gradual return of length Ta acts as a low-pass near 1/Ta and dulls the voice.
- Spectrally, the LF pulse approximates three straight-line slopes of +6, −6 and −12 dB/octave, with Ta adding extra tilt ([Cabral et al. 2007](https://www.cstr.ed.ac.uk/downloads/publications/2007/cabral07.pdf)).

### Phonation types

| Type | Glottis | Open quotient | Spectrum | Noise |
| --- | --- | --- | --- | --- |
| Breathy | Incomplete closure, weak TA | High | Strong H1, steep tilt | High aspiration above \~2 kHz |
| Modal | Full closure each cycle | Medium | Rich harmonics | Low |
| Pressed | Tight closure, strong TA | Low | H2 > H1, flat tilt | Low |
| Falsetto / head (M2) | Thin folds, often incomplete closure | High | Near-sinusoidal, few harmonics | Moderate |
| Fry / creak (M0) | Short, thick, slack folds | Very low | Separate pulses, irregular | Low; period doubling common |

Sources: [Zhang 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC5412481), [Klatt & Klatt 1990](https://www.fon.hum.uva.nl/david/ma_ssp/doc/Klatt-1990-JAS000820.pdf), [Davidson 2021](https://sites.socsci.uci.edu/~lpearl/courses/readings/Davidson2021_CreakyPhonation.pdf).

### Registers (laryngeal mechanisms M0–M3)

Henrich and colleagues describe four vibratory mechanisms; switching between them causes a pitch jump and a sudden change in fold contact ([Roubeau, Henrich & Castellengo 2009](https://pubmed.ncbi.nlm.nih.gov/18538982)).

- **M0, fry:** pulses heard individually below about 70 Hz; reported range roughly 20–70 Hz, mean near 50 Hz ([MDPI 2023](https://mdpi.com/2076-3417/13/7/4186); [NCVS](https://ncvs.org/why-vocal-fry-is-not-recommended-for-speech/)).
- **M1, chest:** normal speech for most people, men's chest and mixed voice.
- **M2, head/falsetto:** women's head voice and men's falsetto. Classical sopranos carry M2 down to about C4 (260 Hz) to hide the break ([Garnier et al. 2012](https://halshs.archives-ouvertes.fr/hal-00660394v1/file/Garnier-JASA-2012.pdf)).
- **M3, whistle:** the top of the soprano range, a distinct mechanism from M2 ([Garnier et al. 2012](https://halshs.archives-ouvertes.fr/hal-00660394v1/file/Garnier-JASA-2012.pdf)).

"Mixed voice" is not a fifth mechanism; it is M1 or M2 with resonance adjustments that blur the seam ([Castellengo et al. 2004](https://www.lam.jussieu.fr/Membres/Castellengo/publications/2004d-Voix%20mixte-ISMA.pdf)).

### Micro-irregularity

A perfectly periodic source sounds synthetic. Healthy voices carry small cycle-to-cycle variation. MDVP's pathology thresholds are 1.04% for local jitter and 3.81% for local shimmer ([Praat voice manual](https://www.fon.hum.uva.nl/praat/old/src/sources_4336/fon/manual_voice.c)); healthy speakers sit around 0.5% jitter ([Acta ORL Esp 1999](https://katalog.lib.cas.cz/KNAV/EdsRecord/cmedm,10217688)) and harmonics-to-noise ratios of about 21–25 dB ([Banh et al.](https://jcaa.caa-aca.ca/index.php/jcaa/article/download/2198/1945)).

Klatt & Klatt found aspiration noise was the cue listeners used most for breathiness, more than H1 strength. They also flagged diplophonia (alternating pulse pairs), common at phrase ends, as part of what makes synthesis sound natural ([Klatt & Klatt 1990](https://www.fon.hum.uva.nl/david/ma_ssp/doc/Klatt-1990-JAS000820.pdf)).

## The filter: formants, resonance and consonants

Vowel identity lives in F1 and F2; voice size and "who is singing" live in the spacing of all formants, set by vocal tract length; projection and ring live in the 2.5–3.5 kHz region.

### Tract length sets the formant grid

A neutral tract behaves like a tube closed at the glottis and open at the lips, resonating at odd quarter-wavelengths:

```latex
F_n = \frac{(2n-1)\,c}{4L}, \qquad c \approx 35{,}400\ \text{cm/s}
```

The average adult tract is about 16.9 cm in men and 14.1 cm in women (Goldstein 1980, cited by Stevens; [Wikipedia: vocal tract](https://en.wikipedia.org/wiki/Vocal_tract)). A 17.5 cm tube gives the textbook schwa of 500, 1500, 2500 Hz. Adult lengths span roughly 13–20 cm, growing from about 8 cm at birth ([Thai J. Physics](https://ph01.tci-thaijo.org/index.php/ThaiJPhys/article/download/253937/174399/1011764)). Tract length explains most of the formant differences between men, women and children in Peterson & Barney's data ([Cambridge CNBH](https://www.pdn.cam.ac.uk/system/files/documents/TWPBSA04.pdf)).

### Vowel formants by speaker group

Peterson & Barney (1952), 76 American English speakers (33 men, 28 women, 15 children), /hVd/ words ([Praat dataset notes](https://www.fon.hum.uva.nl/praat/manual/Create_formant_table__Peterson___Barney_1952_.html); values via [Princeton](https://www.cs.princeton.edu/courses/archive/spr99/cs325/formants.html), [CCRMA](https://ccrma.stanford.edu/~kglee/m220c/formant.html), [SFU](https://www.sfu.ca/sonic-studio-webdav/handbook/Formant.html)):

| Vowel (word) | Men F1 / F2 / F3 (Hz) | Women F1 / F2 / F3 (Hz) | Children F1 / F2 / F3 (Hz) |
| --- | --- | --- | --- |
| /i/ (heed) | 270 / 2290 / 3010 | 310 / 2790 / 3310 | 370 / 3200 / 3730 |
| /ɛ/ (head) | 530 / 1840 / 2480 | 610 / 2330 / 2990 | 690 / 2610 / 3570 |
| /ɑ/ (hod) | 730 / 1090 / 2440 | 850 / 1220 / 2810 | 1030 / 1370 / 3170 |
| /u/ (who'd) | 300 / 870 / 2240 | 370 / 950 / 2670 | 430 / 1170 / 3260 |

The scaling is **not uniform**: women's formants are 3–30% above men's depending on vowel and formant ([Ananthapadmanabha, arXiv](https://arxiv.org/pdf/1609.05104)), because the female pharynx is proportionally shorter (see Variation). A single "formant shift" knob is a good first approximation but will not fully turn a male voice female.

Vowels are not static targets. Hillenbrand's resynthesis tests found vowels identified better when formants followed their natural contours than when held flat ([ASA 1995](https://auditory.org/asamtgs/asa95wsh/1aSC/1aSC33.html)), so a synth should glide formants slightly even within a sustained vowel.

### Bandwidths

Bandwidths control how "ringy" or damped each resonance sounds. Klatt & Klatt's defaults of B1 = 60, B2 = 90, B3 = 120, B4 = 150 Hz produce natural vowels ([Yang, citing Klatt & Klatt](https://koreascience.kr/article/JAKO201403359905314.pdf)); Praat uses 80/80/100 Hz and 5% of frequency above F3 ([Praat KlattGrid](https://www.fon.hum.uva.nl/praat/manual/Create_KlattGrid_from_vowel___.html)). Measured Spanish averages are higher, 84/117/183 Hz ([PMC table](https://pmc.ncbi.nlm.nih.gov/articles/PMC6002811/table/T5)). Breathy phonation widens B1 because the open glottis adds losses ([Hanson](https://scite.ai/authors/helen-m-hanson-3nlpjA)).

### Singer's formant (classical male ring)

Trained classical singers, mostly men, cluster F3, F4 and F5 into one strong peak around 2.4–3.6 kHz, which carries over an orchestra. It needs a pharynx at least about six times wider than the epilaryngeal tube opening ([Millhouse et al.](https://assta.org/proceedings/sst/sst2002/Papers/Millhouse070.pdf); Sundberg 1974). The centre varies by voice type, roughly 2620 Hz in a bass and 2800 Hz in a baritone ([ICPhS 1995](https://www.coli.uni-saarland.de/Phonetics/icphs/ICPhS1995/13_ICPhS_1995_Vol_1/p13.1_262.pdf)). F4 is tied mainly to the larynx tube ([KTH STL-QPSR](https://www.speech.kth.se/qpsr/1995/1995_36_2-3_083-096.pdf)). It stays put across vowels, so in a synth it is a fixed resonant peak layered on top of the vowel formants.

### Formant tuning (sopranos)

Once a soprano's F0 rises past the vowel's normal R1, she opens the jaw so that R1 tracks F0, staying slightly above it. In Joliveau et al.'s nine sopranos this held from roughly 600 to 1000 Hz; rounded vowels (/u/, /ɔ/) fell short near 1 kHz. R2 rose a little as a side effect, and vowels converged so much that intelligibility dropped ([Joliveau, Smith & Wolfe 2004](https://www.phys.unsw.edu.au/jw/reprints/Joliveauetal.pdf)). At extreme heights some switch to R2:F0 tuning up to about 2500 Hz ([Smith et al., SMAC](https://www.phys.unsw.edu.au/jw/reprints/SMACsingers.pdf)). Tenors show no strong R1:F0 tuning ([Henrich, Smith & Wolfe 2011](https://hal.archives-ouvertes.fr/hal-00569451/file/Henrich_JASA_2011.pdf)). **Synth rule:** if F0 > F1 of the target vowel, raise F1 to about 1.05 × F0 and let vowel clarity fade.

### Nasals and nasalization

Lowering the velum couples in the nasal cavity, which adds poles and anti-resonances (zeros):

- **Nasal murmur (/m n ŋ/):** low, weak energy with a first nasal formant near 250–300 Hz and a second at 750–1000 Hz ([Taperte, Baltistica](https://baltistica.lt/index.php/baltistica/article/download/2142/2079)).
- **Place is in the zero:** about 1000–1200 Hz for /m/, 1600–1900 Hz for /n/, and higher still for /ŋ/ (Stevens, via [Taperte](https://baltistica.lt/index.php/baltistica/article/download/2142/2079)).
- **Nasalized vowels** gain a pole around 250–450 Hz, a weaker, wider F1 and more spectral tilt ([Styler, eScholarship](https://escholarship.org/content/qt5j61c2w4/qt5j61c2w4_noSplash_52188bd80e8c2a8ad35e33e24a2a68f7.pdf)).

### Fricatives

Fricatives are filtered noise from a constriction, so their spectra depend on the small cavity in front of it:

| Fricative | Main energy | Notes |
| --- | --- | --- |
| /s z/ | Peak roughly 4–8 kHz (studies differ: 3.5–5 or 6–8 kHz) | Most intense; short front cavity |
| /ʃ ʒ/ | Peak about 2.5–4 kHz, often near the vowel's F3 | Lip rounding lowers it |
| /f v θ ð/ | Flat, weak spectrum with no dominant peak | Identified mainly by transitions into the vowel |

Sources: [Jongman, Wayland & Wong 2000](https://core.ac.uk/download/213404718.pdf); [Maniwa & Jongman 2009](https://core.ac.uk/download/213404724.pdf). Voiced fricatives add the glottal source on top of the noise.

## Singing-specific dynamics

What separates sung from robotic is mostly movement: how pitch arrives at a note, how vibrato breathes, how loudness reshapes the spectrum, and how consonants are tucked before the beat.

### Pitch gestures between notes

Saitou, Unoki & Akagi model a sung F0 contour as the score's step function plus four fluctuations; in listening tests all four mattered and **overshoot mattered most** ([Saitou et al. 2005](https://dspace02.jaist.ac.jp/dspace/bitstream/10119/18075/1/specom-final_Saitou2005.pdf)):

| Fluctuation | What it is | How they generate it |
| --- | --- | --- |
| Overshoot | F0 passes the new note, then settles | 2nd-order damped system; ω = 0.0348 rad/ms, ζ = 0.5422 |
| Preparation | A small dip opposite to the coming change, just before it | 2nd-order damped system; ω = 0.0292 rad/ms, ζ = 0.6681 |
| Vibrato | Quasi-periodic FM, 4–7 Hz in their model | Undamped 2nd-order oscillator |
| Fine fluctuation | Irregular wobble above 10 Hz | High-passed white noise |

Parameter values: [Saitou et al., Interspeech 2004](https://www.isca-archive.org/interspeech_2004/saitou04_interspeech.pdf); definitions: [Saitou et al., WASPAA 2007](https://staff.aist.go.jp/m.goto/PAPER/WASPAA2007saitou.pdf). This maps directly to Max: feed note steps into a resonant low-pass (biquad) on log-F0, and add an LFO and filtered noise.

### Vibrato

- **Rate:** Prame's ten opera singers on commercial recordings fell between 5.5 Hz (Pavarotti) and 6.7 Hz (Marian Anderson) ([Liljencrants, MMD 1999](https://mmdigest.com/Archives/Digests/199910/1999.10.13.09.html)). Older studies report averages around 6.5–7 Hz with a span of 5.5–8.5 Hz ([Devaney et al.](https://www.ee.columbia.edu/~dpwe/pubs/DevMEF11-perfextract.pdf)).
- **Extent:** typically ±50–60 cents, range about 10–100 cents; violinists use about the same rate with far less depth (±25 cents) ([Liljencrants](https://mmdigest.com/Archives/Digests/199910/1999.10.13.09.html); [Devaney et al.](https://www.ee.columbia.edu/~dpwe/pubs/DevMEF11-perfextract.pdf)).
- **Within a note:** onset and offset are irregular, and rate tends to rise near the end of a note, by about 15% in Prame's data ([Voice Foundation newsletter 2023](https://voicefoundation.org/wp-content/uploads/2023/02/Newsletter-Feb-2023.pdf); [UvA, Rhythmic aspects of vibrato](https://www.mcg.uva.nl/mcg-2023/papers/dhat-2/dhat-2.html)).
- **Over a career:** training widens extent and steadies rate ([Mitchell & Kenny 2010](https://read.qxmd.com/read/19850446/change-in-vibrato-rate-and-extent-during-tertiary-training-in-classical-singing-students)); rate tends to slow with age ([Liljencrants](https://mmdigest.com/Archives/Digests/199910/1999.10.13.09.html)).
- **It is not only FM:** as F0 sweeps past formants, partial amplitudes rise and fall too. Saitou's system modulates formant amplitudes in sync with vibrato ([Saitou et al., Interspeech 2007](https://www.isca-archive.org/interspeech_2007/saitou07_interspeech.html)). A source-filter synth gets this for free if the filter stays fixed while F0 wobbles.

### Loudness reshapes the spectrum

Subglottal pressure is the main loudness lever: doubling it adds roughly 6–9 dB ([Titze 2013](https://www.vocology.utah.edu/_resources/documents/a_short_tutorial_on_sl_titze.pdf)), 8–9 dB in trained male singers ([Sundberg, Titze & Scherer 1993](https://read.qxmd.com/read/8353616/phonatory-control-in-male-singing-a-study-of-the-effects-of-subglottal-pressure-fundamental-frequency-and-mode-of-phonation-on-the-voice-source)), and about 9 dB (men) and 11 dB (women) in untrained voices ([Björklund & Sundberg 2016](https://wicri-demo.istex.fr/Wicri/Sante/explor/SanteMusiqueV1/Site/fr/Main/Exploration/bibRecord.php?hk=000B74)). Singers roughly double pressure per octave rise, so high notes are naturally louder.

Louder singing does not just turn up the gain. The closing flank sharpens, so upper partials grow faster than the fundamental. Titze brackets mouth-output slope between about −3 dB/octave (pressed) and −12 dB/octave (breathy), and found slope changes raise perceived loudness more than tuning one harmonic ([Titze, Iowa abstract](https://iro.uiowa.edu/esploro/outputs/abstract/Control-of-vocal-loudness-in-singing/9984719736602771)). **Synth rule:** map velocity or dynamics to spectral tilt and closure sharpness, not only output gain.

### Belt versus classical

| Feature | Belt (musical theatre, pop) | Classical (opera) |
| --- | --- | --- |
| Mechanism | M1, closed quotient above 50% | M1 or M2, lower closed quotient |
| Larynx | High; narrower pharynx, wide mouth | Low; wide pharynx |
| Resonance strategy | R1 tuned to the 2nd harmonic | Singer's formant (men), R1:F0 (sopranos) |
| Spectrum | Strong H2, higher F1 and F2 | Stronger fundamental, 3 kHz cluster |
| Practical ceiling (women) | Around C5 (523 Hz), then flips to head voice | Continues in M2 |

Sources: [Voice Foundation scoping review 2026](https://voicefoundation.org/view/2026-abstracts/entry/7084/); [Bourne & Garnier 2012](https://hal.archives-ouvertes.fr/hal-00670311/file/JASA-BourneAndGarnier-2012.pdf); [Titze, Belting and a high larynx](https://www.nats.org/_Library/Science_Informed_Voice_Pedagogy_Resource/Article_Titze_Belting_and_a_High_Larynx_JOS-063-5-2007-557_1_.pdf); [Björkner 2008](https://www.scribd.com/document/719522543/BjrknerJVoice08). Titze also shows a dominant H2 can come from resonance alone, with F1 just above 2F0, even with a soft source ([Titze, Can a belt…](https://www.vocology.utah.edu/_resources/documents/can_a_belt_or_call_titze.pdf)).

### Timing of lyrics against the beat

Singing stretches vowels and squeezes consonants: vowel-to-consonant duration runs about 3:1 in song versus about 1:1 in speech, and voice onset time and stop closures shorten ([Falk et al. 2016](https://www.phonetik.uni-muenchen.de/~hoole/pdf/FalkMaslowThumHoole_jcd_62_2016.pdf)). The beat lands at the end of the onset consonant and the start of the vowel, in both English and Mandarin ([Zhang & Slocombe 2020](https://labs.sonicfield.org/library/where-does-the-beat-fall-speech-beat-alignment-in-mandarin-and-english-singing)). **Synth rule:** schedule each syllable's onset consonant to *end* on the note-on, so it starts slightly early, and give the vowel the rest of the note.

## Variation across people

Two largely independent anatomical dials explain most voice-to-voice difference: **fold size and condition** (pitch, breathiness, roughness) and **tract size and shape** (formant spacing, perceived body size). Age, sex and hormones move both; ancestry moves the tract a little; individual anatomy and habit move everything else.

### Life stages

| Stage | Typical speaking F0 | Vocal tract and formants | Source character |
| --- | --- | --- | --- |
| Infant | About 500 Hz | Tract about 8 cm; larynx high in the neck | Single-layer lamina propria, no vocal ligament |
| Child (7–8 yrs) | About 265–275 Hz, boys and girls alike | Short tract, highest formants; projection "ring" peak near 4 kHz in child soloists | Ligament forming; layers mature through adolescence |
| Girls through puberty | Falls about 2.5–4 semitones (sources differ) to roughly 220–225 Hz | Gradual formant fall to about age 15–18 | Folds lengthen about 3–4 mm |
| Boys through puberty | Falls about one octave, mostly between ages 12–15, to roughly 110–130 Hz | Larynx descends, pharynx lengthens disproportionately | Abrupt, unstable "break"; mid-to-late puberty |
| Adult | Men about 129 Hz; women about 201 Hz | Tract about 16.9 cm (men), 14.1 cm (women) | Stable within each person from age 28 |
| Older adult | Men tend to rise; women tend to fall | Formants, especially F1, fall; tract volume grows, length doesn't | Bowing, leakier closure, breathiness, tremor, more jitter and shimmer |

Sources: infants and children ([Sataloff et al., Journal of Singing 2020](https://www.nats.org/_Library/JOS_On_Point/JOS-077-01-2020-63.pdf); [Meister & Meister, citing Lee et al. 1999](https://www.folklore.ee/Folklore/vol90/meister_meister.pdf)); child ring ([NLK abstract](https://dev.nlk.cz/mdv/search/?q=Singing)); puberty ([Fuchs et al. 2007](https://www.imise.uni-leipzig.de/Static/Archiv/2007/fuchs-m-2007-169-a.pdf); [Estonian adolescent speech](https://www.keeljakirjandus.ee/en?p=25657); [Harries et al. 1997](https://adc.bmj.com/content/77/5/445); [Fitch & Giedd 1999](https://scilit.com/publications/ccc8cd73e3ff301985ababeec113cb80)); adults ([Acta ORL Esp 1999](https://katalog.lib.cas.cz/KNAV/EdsRecord/cmedm,10217688); [Wikipedia: vocal tract](https://en.wikipedia.org/wiki/Vocal_tract); [Pisanski et al. 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC5098980)); aging ([Fernández et al., PEVOC](https://pevoc.org/pevoc07/Fernandez1.htm); [ENT Today](https://enttoday.org/?p=13431); [Xue et al., via scite](https://scite.ai/authors/steve-an-xue-zRe6kY); [Korean J. Laryngology](https://www.koreascience.kr/article/JAKO199711922425481.page)).

An adult man's F0 rank is largely set before puberty: in the British *Up* documentary series, F0 at age 7 explained up to 64% of the variance in the same men's adult F0 ([Pisanski et al. 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC5098980)).

### Sex differences beyond pitch

- **Fold length:** 17–21 mm in men vs 11–15 mm in women ([Zhang 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC5412481)); F0 scales with membranous length by a factor of about 1.6 ([Titze 1989](https://iro.uiowa.edu/esploro/outputs/journalArticle/Physiologic-and-acoustic-differences-between-male/9984719750902771)).
- **Tract proportions:** male puberty lengthens the pharynx more than the mouth ([Fitch & Giedd 1999](https://scilit.com/publications/ccc8cd73e3ff301985ababeec113cb80)), so female-to-male formant ratios vary from about 1.03 to 1.30 by vowel and formant ([Ananthapadmanabha](https://arxiv.org/pdf/1609.05104)).
- **Source:** men tend toward fuller glottal closure and less spectral tilt; H1 relative to the F3 peak is 9.6 dB lower in men ([Hanson & Chuang 1999](https://bvbvf1.bib-bvb.de/vufind/PrimoRecord/cdi_proquest_miscellaneous_85566270); [Hanson](https://scite.ai/authors/helen-m-hanson-3nlpjA)). Women are measurably breathier on CPP and H1–H2 ([Czech/Danish study](https://starfos.tacr.cz/vysledky-vyzkumu/RIV%2F00216208%3A11210%2F21%3A10422445)), and aspiration noise is more persistent in female voices ([Zhang 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC5412481)).
- **Implication:** a convincing female voice needs higher F0, *non-uniformly* raised formants, more aspiration noise and a steeper tilt together. Klatt & Klatt noted female voices were much harder to synthesize convincingly than male ones ([Klatt & Klatt 1990](https://www.fon.hum.uva.nl/david/ma_ssp/doc/Klatt-1990-JAS000820.pdf)).

### Body size

Within one sex, formants track body size better than pitch does. Across 39 samples, formant-based tract-length estimates explained up to 10% of height and weight variance, while F0 explained under 2% ([Pisanski et al. 2014](https://fis.uni-bamberg.de/handle/uniba/40516)). Fold length correlates with height (r = 0.76 in one cadaver series) ([Biblat](https://biblat.unam.mx/ca/revista/revista-brasileira-de-otorrinolaringologia/articulo/correlacao-entre-a-altura-e-as-dimensoes-das-pregas-vocais)). For a synth, a "size" knob should drive tract length (formant spacing), with F0 as a separate control.

### Hormones

- **Testosterone** thickens the folds permanently. Trans men's mean F0 dropped 6.4 semitones (49 Hz) after 12 months in one prospective study ([PubMed 27643399](https://pubmed.ncbi.nlm.nih.gov/27643399/)), though about 21% of 520 trans men in a meta-analysis were still above 131 Hz after a year ([Gender Analysis, citing Ziegler et al. 2018](https://genderanalysis.net/2021/02/trans-men-and-transmasculine-people-can-get-effective-vocal-pitch-surgery-too/)).
- **Estrogen** does not shrink an adult larynx, so it does not raise pitch after puberty ([ASHA Perspectives](https://pubs.asha.org/doi/10.1044/vvd25.2.C1)).
- **Menopause and andropause:** a relative androgen rise thickens women's folds and lowers pitch; a relative estrogen rise thins men's folds and raises pitch ([Acta Biomedica review](https://pmc.ncbi.nlm.nih.gov/articles/PMC6166195)).

### Ancestry and genetic anatomy

The evidence is thin and should be handled carefully. Xue & Hao measured 120 adults (White American, African American and Chinese, matched for age, height, weight and dialect) with acoustic pharyngometry and found significant race and sex effects on *some* tract dimensions and *some* vowel formants ([Xue & Hao 2006](https://opact.sdu.edu.tr/vufind/SummonRecord/FETCH-LOGICAL-c559t-2c0e043e59723bc36c26e6c556e342066b49a408c81368ec31c514a8050ca4793); [Hao 2002](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsndl,edsndl.OhioLink.oai.etd.ohiolink.edu.ohiou1020776535)). Other work reports group differences in nasal cavity and oral volume ([Vorperian et al., PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC2846695)), and airway dimensions are partly heritable ([Eur Respir J 2008](https://publications.ersnet.org/content/erj/32/5/1304)).

These effects are small next to sex, age, body size and individual variation, and are entangled with language and dialect. For synthesis, treat them as continuous parameters (oral vs pharyngeal length, nasal coupling, tract volume) rather than preset categories.

## Mapping to synthesis parameters

Everything above collapses into about fifteen parameters on a classic Klatt-style cascade/parallel formant synth: a glottal source, a chain of resonators, a parallel noise branch for fricatives, and a radiation stage ([Klatt 1980 software notes](https://discmaster.textfiles.com/view/12033/SGI%20Developer%20Toolbox%206.1%20-%20Disc%204.iso/public/rsynth/src/README_klatt); [Praat KlattGrid](https://www.fon.hum.uva.nl/praat/manual/KlattGrid.html)).

&#91;embedded content: Source-filter signal chain with its control layer · 5 audio blocks, 4 control blocks\]

In Max, the audio chain belongs in one gen\~ patcher running per sample; the score, phoneme and contour logic belongs in node.script or JS feeding smoothed parameter streams.

### Parameter reference

| Synth parameter | Anatomy behind it | Typical values (sourced above) | How to drive it |
| --- | --- | --- | --- |
| F0 | Fold length and tension (CT/TA) | Speech ≈129 Hz (M), ≈201 Hz (F); singing ≈73–1047 Hz | Note steps through a damped 2nd-order filter in log-F0 (overshoot, preparation) |
| Vibrato | Pitch control loop | 5.5–7 Hz, ±50–60 cents; faster at note end | Sine LFO with delayed onset, slight rate and depth jitter |
| Fine fluctuation | Irregular fold motion | Components above 10 Hz; jitter ≈0.5% | Filtered noise on period length; keep jitter under 1.04% |
| Open quotient | Adduction, TA, fold thickness | Low = pressed, high = breathy or falsetto; Praat default 0.7 | Tie to register and dynamics |
| Return phase / tilt | Closure abruptness | Klatt TL 0–24 dB down at 3 kHz | Louder = sharper closure, flatter tilt |
| Aspiration noise | Glottal gap | Klatt AH 0–70 dB; more for breathy and female voices | Noise gated by glottal flow, band-limited above about 2 kHz |
| Shimmer | Amplitude irregularity | Below 3.81% | Per-period random gain |
| Double pulsing / fry | M0, slack folds | 20–70 Hz pulses; period doubling | Alternate period length and amplitude near phrase ends |
| F1–F5 and B1–B5 | Tongue, jaw, lips, pharynx | Peterson & Barney tables; B1–B4 ≈60/90/120/150 Hz | Interpolate between phoneme targets; glide within vowels |
| Tract length | Vocal tract length | 14.1 cm (F) to 16.9 cm (M) adult; about 8 cm at birth | Scale formants by reference length divided by target length; vowel-specific ratio for male-to-female |
| Singer's formant | Narrow epilarynx, wide pharynx | Peak 2.4–3.6 kHz; ≈2.6 kHz bass, ≈2.8 kHz baritone | Fixed extra resonance with its own gain |
| Formant tuning | Jaw and mouth opening | Classical soprano: R1 ≈ F0 once F0 > F1; belt: R1 ≈ 2F0 up to about C5 | Rule applied after vowel targets |
| Nasal pole and zero | Velum lowering | Pole 250–300 Hz; zero ≈1.0–1.2 kHz /m/, 1.6–1.9 kHz /n/ | Pole-zero pair in the cascade, crossfaded in |
| Frication noise | Oral constriction | /s/ peak 4–8 kHz; /ʃ/ 2.5–4 kHz; /f θ/ flat | Parallel noise branch through one or two resonators |
| Loudness | Subglottal pressure | +6–9 dB per doubling of pressure | Map to source gain and tilt together |
| Radiation | Mouth opening | +6 dB/octave | First difference at the output |

### Build notes for Max for Live

1. **Prototype the sound before coding.** Praat's KlattGrid already implements every parameter in the table above; tune a voice there, then port the numbers ([Praat KlattGrid](https://www.fon.hum.uva.nl/praat/manual/KlattGrid.html)).
2. **Source in gen\~.** Generate the LF (or simpler Rosenberg) pulse per period from a phase accumulator, add flow-gated noise, and apply per-period jitter and shimmer. Use the derivative form so lip radiation is built in.
3. **Filter in gen\~.** Use a cascade of 2-pole resonators (one per formant) with per-sample smoothing of frequency and bandwidth, plus a parallel branch for frication. Coefficient updates must be smoothed or vowel transitions will click.
4. **Text and timing outside the audio thread.** Look up phonemes (CMUdict for English), then schedule each onset consonant to finish on the note-on and stretch vowels to about three times consonant length.
5. **Voice presets as anatomy, not timbre.** Expose tract length, pharynx/mouth ratio, fold size (F0 range), closure (open quotient and tilt), breathiness and singer's formant gain. Child, female, male and elderly voices then become settings of the same model.

## Building the voice from anatomy: what's possible

The throat and vocal fold research connects to sound tightly enough that you can skip the acoustic middleman: simulate the folds as masses and springs and the throat as a tube of measured cross-sections, and the formants, register breaks and timbre *emerge* from anatomy settings. This is proven, real-time, and has already been run inside Max/MSP.

### The correlation map

&#91;embedded content: Anatomy-to-acoustics correlations from the sections above · 8 controls\]

Three correlations matter most for building:

- **Muscles are not independent knobs.** Titze & Story's empirical rules convert CT, TA, LCA and PCA activation plus lung pressure into fold strain, adduction, convergence, mass, thickness, depth and stiffness of a three-mass model. The regions where that model oscillates in muscle space resemble those measured in people ([Titze & Story 2002, via Palaparthi et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC8903205); [Arizona abstract](https://experts.arizona.edu/en/publications/rules-for-controlling-low-dimensional-vocal-fold-models-with-musc/)). One "chest/head" control can drive CT and TA together the way a singer does.
- **The throat talks back to the folds.** The narrow tube just above the folds (epilarynx) sets how strongly the tract loads the source. A narrow epilarynx raises inertive reactance, which boosts source energy, while instabilities such as pitch jumps and subharmonics appear when harmonics cross formants ([Titze 2008, theory](https://pmc.ncbi.nlm.nih.gov/articles/PMC2811547)). In 18 adults, voice breaks clustered at F0–F1 crossings, more often in men ([Titze, Riede & Popolo 2008](https://researchwith.montclair.edu/en/publications/nonlinear-source-filter-coupling-in-phonation-vocal-exercises/)). A formant synth cannot do this; a coupled physical model does it for free.
- **A voice's identity lives in its neutral tract shape.** Vowels are well described by two shaping "modes" laid over a neutral area function; the modes are fairly similar across talkers, while the neutral shape is unique to each talker ([Story 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC3596841)). A synth "voice" can therefore be one stored neutral shape, with each vowel just two numbers.

Measured shapes exist to start from: 18 area functions (12 vowels, 3 nasals, 3 plosives) from one adult man ([Story, Titze & Hoffman 1996](https://iro.uiowa.edu/esploro/outputs/journalArticle/Vocal-Tract-Area-Functions-from-Magnetic/9984318712502771)) and 12 from one adult woman, where the piriform sinuses noticeably lowered formants ([Story et al. 1998](https://catalogue.yorvoice.york.ac.uk/catalogue/NWW4IRY6)). The main male–female difference was a pharynx about 37% shorter in the woman ([Story et al. 1997](https://nanolithography.spiedigitallibrary.org/conference-proceedings-of-spie/3033/0000/Volumetric-image-based-comparison-of-male-and-female-vocal-tract/10.1117/12.274050.full)). Style is shape too: "yawny" singing widened the mouth cavity and lengthened the tract (F1 and F2 close together); "twangy" shortened the tract, widened the lips and narrowed the mouth (F1 and F2 far apart) ([Story, Titze & Hoffman 2001](https://iro.uiowa.edu/esploro/outputs/journalArticle/The-relationship-of-vocal-tract-shape/9984318725202771)).

### Four levels of anatomical realism

| Level | You control | What emerges on its own | Real-time in Max? | Working references |
| --- | --- | --- | --- | --- |
| 1. Formant synth (source + filters) | Acoustic targets: F0, open quotient, formants | Nothing; every interaction must be programmed | Yes, easily in gen\~ | [Praat KlattGrid](https://www.fon.hum.uva.nl/praat/manual/KlattGrid.html) |
| 2. Parametric glottis + tube waveguide | Throat cross-sections (e.g. 44 segments), velum, glottal tension | Formants and bandwidths, smooth vowel transitions, nasal zeros, length scaling, singer's-formant cluster from a narrowed epilarynx | Yes; Pink Trombone runs in a browser, and SPASM ran in real time around 1990 | [Pink Trombone (Batchelor's C port)](https://paulbatchelor.github.io/sndkit/tract); [SPASM, Cook](https://www.dsprelated.com/freebooks/pasp/Singing_Kelly_Lochbaum_Vocal_Tract.html) |
| 3. Self-oscillating folds + tube | Muscle activations and lung pressure | F0 from muscle tone, register breaks, pulse skewing, fry, subharmonics, source–tract coupling | Demonstrated: a C++ body-cover + Webster-equation solver runs about 100× faster than real time, with a Max/MSP demo | [Risse, Hélie & Silva 2025](https://www.frontiersin.org/articles/10.3389/frsip.2025.1525198); [Risse talk, 2026](https://federation-peiresc.univ-amu.fr/index.php/fr/node/396); [LeTalker (MATLAB)](https://catalogue.yorvoice.york.ac.uk/catalogue/NDUG5ISV) |
| 4. Full articulatory (3D MRI-based) | Tongue, jaw, lip geometry via gestural scores | Coarticulation and consonants from geometry | Offline; needs heavy manual tuning | [VocalTractLab](https://www.vocaltractlab.de/publications/krug-2021-ssw.pdf) |

VocalTractLab's fully articulatory TTS reached intelligibility and naturalness on par with non-commercial synthesizers but below commercial ones ([Krug, Stone & Birkholz 2021](https://www.vocaltractlab.de/publications/krug-2021-ssw.pdf)), a realistic ceiling for this whole family.

### Practical limits to plan for

- **Tract length versus sample rate.** In a Kelly-Lochbaum tube, each segment is one sample of delay, so length is fixed by segment count and sample rate. Pink Trombone and its ports use a fixed 44-segment tract ([sndkit tract](https://paulbatchelor.github.io/sndkit/tract)). Smoothly changing tract length (child to adult) needs fractional delays, oversampling, or a finite-difference Webster solver like Risse's.
- **Stability.** Self-oscillating fold models are nonlinear and can blow up while being played; Risse's work exists precisely to make them stable in real time ([talk abstract](https://federation-peiresc.univ-amu.fr/index.php/fr/node/396)).
- **Control is the hard part.** Articulatory synthesis needs much manual tuning and expert knowledge ([Krug et al. 2021](https://www.vocaltractlab.de/publications/krug-2021-ssw.pdf)). Lyrics need a phoneme-to-shape table; Story's mode model plus consonant constriction functions provides one ([Story & Bunton 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5234468)).

### Verdict for your device

A level-2 engine is fully realistic in gen\~: an LF glottal source with tension and noise, a 44-segment tube shaped by a neutral shape plus two vowel modes, a nasal side branch, and epilarynx and pharynx widths as "throat" controls. Anatomy presets (child, woman, man, older voice) become stored neutral shapes, pharynx/mouth ratios and source settings. A level-3 fold oscillator is a realistic later upgrade, and has been demonstrated in Max. Consonant intelligibility, not vowel tone, will be the weakest link.

## Why it still sounds robotic: real vs synthetic

Measured against real singers, the engine's biggest gaps are not pitch or timing. They are **missing high-frequency "air"**, **brightness that doesn't rise with loudness**, **a pulse shape listeners rate least natural**, and, in v2, **roughness pushed past the range of healthy voices**.

### What was compared

Three real recordings from the MTG sms-tools teaching set, all short a cappella clips: a Carnatic male singer (3.1 s, heavily ornamented), a female singer's phrase (6.2 s, soft and breathy) and a sustained soprano E4 with vibrato (1.2 s). They were set against our v1 baritone, the v2 baritone and the v2 woman. Voice measures used Praat itself (via parselmouth), the tool behind the clinical norms cited earlier; spectra and pitch micro-structure used standard signal analysis.

| Measure | Real singers (range) | Synth v1 baritone | Synth v2 baritone | Synth v2 woman | Reading |
| --- | --- | --- | --- | --- | --- |
| Jitter, local (%) | 0.25–0.99 | 0.44 | 0.72 | 1.42 | v2 woman is past the 1.04% pathology threshold |
| Shimmer, local (%) | 1.7–6.1 | 3.5 | 6.4 | 10.6 | v2 is far past the 3.81% threshold |
| HNR, Praat (dB) | 18.8–27.3 | 26.9 | 17.5 | 15.5 | v2 is noisier than every real clip |
| Slow pitch wander, 0.3–3.5 Hz (cents RMS) | 4.9–12.7 | 4.4 | 3.6 | 7.1 | real voices drift more slowly and more widely |
| Fast pitch flutter, 9–40 Hz (cents RMS) | 2.7–5.7 | 4.5 | 6.6 | 11.7 | ours shake too fast |
| Loudness micro-fluctuation (dB SD) | 0.7–2.2 | 1.7 | 3.3 | 1.9 | v2 baritone is unsteady |
| Timbre change over time, 2–5 kHz vs 0–1 kHz (dB SD) | 2.6–5.3 | 11.9 | 8.7 | 9.7 | our colour jumps two to four times more |
| Loudness vs brightness correlation | +0.29 to +0.81 (soft female −0.06) | −0.31 | −0.44 | −0.21 | ours is inverted |
| Pitch transition, \~1 semitone (ms) | 35–90 (female) | 35–80 | — | 35–95 | comparable |

&#91;embedded content: Measured with Welch spectra on 3 real clips (MTG sms-tools teaching sounds) and our renders · Oct 31, 2026\]

Two results correct my earlier work. First, the v2 breathiness calibration used my own HNR estimator; Praat's measure, which the published norms use, reads v2 about 6 dB noisier than intended. Second, v2 lost high-frequency energy relative to v1 because it raised tilt and bandwidths without adding any upper resonances or high-band noise.

### What the literature says

- **Missing period-to-period change.** Klatt attributed part of the "dull, lifeless quality" of synthetic voices to the absence of small cycle-to-cycle changes in the source spectrum, not only in pitch. He also noted that simple scaling never produced a convincing female voice ([Klatt 1987](https://sail.usc.edu/~lgoldste/Ling582/Week%2013/Klatt1987.pdf)).
- **Noise replaces harmonics high up.** As the glottis spreads, aspiration noise replaces the higher harmonics; female voices carry more noise in the F3 region. Double pulsing occurs mainly when pressure is falling and pitch is low, at utterance ends, not at every phrase ([Klatt & Klatt 1990](https://www.fon.hum.uva.nl/david/ma_ssp/doc/Klatt-1990-JAS000820.pdf)).
- **Tracheal resonances matter for women.** Breathy female vowels show subglottal pole-zero pairs, with poles near 1650 and 2350 Hz and zeros near 900, 1800, 2200 and 3100 Hz ([Klatt & Klatt 1990](https://www.fon.hum.uva.nl/david/ma_ssp/doc/Klatt-1990-JAS000820.pdf); [Klatt 1987](https://sail.usc.edu/~lgoldste/Ling582/Week%2013/Klatt1987.pdf)).
- **Our pulse model ranks last.** In an ATR preference test of five glottal pulse models, the Klatt (KLGLOTT) pulse, the one our engine uses, was rated worst for both male and female voices; the LF model scored best among synthetic sources for the female voice. Its fixed steep slope was blamed for a pulse-like sound ([ATR TR-A-0096](https://results.atr.jp/35th/techreport/TR-A-0096/TR-A-0096.pdf)).
- **Buzz is periodic high-frequency energy plus a stationary pitch.** Ternström and Howard set out to test whether buzziness rises with 5–8 kHz energy and with pitch stationarity ([NCVS 2004](https://archive.ncvs.org/pas/2004/abstracts/ternstrom1.htm)). Read together with Klatt, the upper band should be filled mostly with noise and irregularity, not hard harmonics.
- **High frequencies are not optional.** Voices carry energy far beyond 5 kHz, and that band is perceptually significant ([Monson et al. 2014](https://www.frontiersin.org/articles/10.3389/fpsyg.2014.00587/text)).
- **Louder means brighter.** Stress and effort raise high bands more than low ones, and that spectral pattern is a stronger cue than plain level ([Sluijter et al. 1995](https://www.isca-archive.org/eurospeech_1995/sluijter95_eurospeech.html)); singers' mouth-output slope runs from about −12 dB/octave (soft) to −3 dB/octave (loud) ([Titze](https://iro.uiowa.edu/esploro/outputs/abstract/Control-of-vocal-loudness-in-singing/9984719736602771)).
- **Vibrato is not always on.** It appears mainly on long notes, so modern systems predict where it occurs rather than applying it everywhere ([ExpressiveSing 2022](https://arxiv.org/pdf/2211.00996)).
- **No two takes are the same.** Deterministic synthesis gives an identical waveform for every repeat; human singers vary between takes ([NNSVS/Sinsy random modulation](https://arxiv.org/pdf/1902.03389)).
- **Transitions.** A pitch slide needs at least about 20 ms to be heard; swoops are usually under 300 ms ([Wolfe et al., portamento](https://newt.phys.unsw.edu.au/jw/reprints/portamento.pdf)). Real note changes also land late relative to the score, especially at slow tempi ([ICPhS 1995](https://www.coli.uni-saarland.de/Phonetics/icphs/ICPhS1995/13_ICPhS_1995_Vol_1/p13.1_206.pdf)).

### Design changes, ranked by expected effect

1. **Add air, as noise.** Add upper resonances (F6–F8) and let aperiodicity rise with frequency: harmonics below about 4 kHz, mostly shaped noise above. Target 8–16 kHz at roughly −28 to −33 dB below the loudest band, matching the real clips.
2. **One "effort" control.** Drive spectral tilt, open quotient, closure sharpness and aspiration together from loudness, so louder is brighter and softer is breathier, including within a note.
3. **Replace the pulse.** Use the LF model (a single "Rd" shape parameter covers pressed to breathy) and let its shape vary slightly every cycle.
4. **Recalibrate roughness with Praat.** Young voices: jitter 0.3–0.6%, shimmer 2–4%, HNR 20–27 dB. Older voices approach the thresholds instead of passing them.
5. **Reshape pitch randomness.** More slow wander (5–13 cents at 0.3–3.5 Hz), less fast flutter (3–5 cents). Vibrato only on long notes, with depth evolving slowly and rate steady.
6. **Steady the timbre.** Remove the abrupt per-cycle F1 jump and hard formant-tuning switch; aim for timbre variation of 3–5 dB SD.
7. **Creak only where physics puts it.** Falling pressure at a low pitch near a phrase end, chosen at random, not every phrase.
8. **Take-to-take variation.** A new random seed for every phrase and repeat.
9. **Organic shortcut: real excitation.** Drive the synthetic filters with glottal pulse cycles and breath noise captured from real singers (inverse filtering), which Ternström's test did with an EGG-derived source. It keeps full control while borrowing life.
10. **Women and children.** Add Klatt's tracheal pole-zero pairs and extra F3-region noise.

### Limits of this comparison

Three short clips are a thin baseline: one is ornamented Carnatic singing and one is unusually soft, so the real ranges are wide. Firm targets need a proper dataset such as VocalSet (professional singers, many techniques) or, better, a cappella recordings of the voice you want to approach. The Monson paper was read only at abstract level, because its full text was not reachable.

## Sources

Key primary sources (every figure above links to its source inline):

- [Zhang 2016, Mechanics of human voice production and control (JASA)](https://pmc.ncbi.nlm.nih.gov/articles/PMC5412481)
- [Klatt & Klatt 1990, Voice quality variations among female and male talkers (JASA)](https://www.fon.hum.uva.nl/david/ma_ssp/doc/Klatt-1990-JAS000820.pdf)
- [Peterson & Barney 1952 dataset (Praat)](https://www.fon.hum.uva.nl/praat/manual/Create_formant_table__Peterson___Barney_1952_.html)
- [Hillenbrand et al. 1995, Acoustic characteristics of American English vowels](https://search.r-project.org/CRAN/refmans/phonTools/html/h95.html)
- [Joliveau, Smith & Wolfe 2004, Vocal tract resonances in singing: the soprano voice](https://www.phys.unsw.edu.au/jw/reprints/Joliveauetal.pdf)
- [Henrich, Smith & Wolfe 2011, Resonance strategies of sopranos, altos, tenors and baritones](https://hal.archives-ouvertes.fr/hal-00569451/file/Henrich_JASA_2011.pdf)
- [Roubeau, Henrich & Castellengo 2009, Laryngeal vibratory mechanisms](https://pubmed.ncbi.nlm.nih.gov/18538982)
- [Saitou, Unoki & Akagi 2005, F0 control model for singing-voice synthesis](https://dspace02.jaist.ac.jp/dspace/bitstream/10119/18075/1/specom-final_Saitou2005.pdf)
- [Sundberg, Titze & Scherer 1993, Phonatory control in male singing](https://read.qxmd.com/read/8353616/phonatory-control-in-male-singing-a-study-of-the-effects-of-subglottal-pressure-fundamental-frequency-and-mode-of-phonation-on-the-voice-source)
- [Fitch & Giedd 1999, Morphology and development of the human vocal tract (MRI)](https://scilit.com/publications/ccc8cd73e3ff301985ababeec113cb80)
- [Pisanski et al. 2014, Vocal indicators of body size: a meta-analysis](https://fis.uni-bamberg.de/handle/uniba/40516)
- [Pisanski et al. 2016, Individual differences in male F0 from age 7](https://pmc.ncbi.nlm.nih.gov/articles/PMC5098980)
- [Xue & Hao 2006, Vocal tract dimensions by race (acoustic pharyngometry)](https://opact.sdu.edu.tr/vufind/SummonRecord/FETCH-LOGICAL-c559t-2c0e043e59723bc36c26e6c556e342066b49a408c81368ec31c514a8050ca4793)
- [Jongman, Wayland & Wong 2000, Acoustic characteristics of English fricatives](https://core.ac.uk/download/213404718.pdf)
- [Praat KlattGrid manual](https://www.fon.hum.uva.nl/praat/manual/KlattGrid.html)
