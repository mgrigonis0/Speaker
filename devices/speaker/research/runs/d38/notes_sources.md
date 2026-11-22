# d38 working notes: sources read (free copies)

## Coarticulation / gestural control
- Birkholz 2013 PLoS ONE (PMC3628899): consonant target in vowel context = weighted average of 3 measured+acoustically optimised
  references (C in /a/,/i/,/u/ context); tongue and lips weighted separately (vowel mapped into corner-vowel triangle, clipped).
  Primary articulator to a VIRTUAL target (/d/ tip ~10 mm above palate). CV = step response of critically damped 6th-order system,
  ONE time constant per consonant class: l 7 ms, b d g r 15 ms, m n 25 ms. Release ~halfway between virtual target and vowel.
  Listener ID: consonants 82 % (l, n 100 %, m 67 % -> n), vowels 95 %. Humans ~98-99 %.
- Birkholz 2007 Interspeech "Articulatory synthesis of singing" (Dona nobis pacem): rule-based score->gestural score.
  One vowel gesture per note (diphthong 2nd vowel late, after Berndtsson KTH rules); onset consonants aligned to the NOTE
  START, coda to the note END; consonant gesture duration = a fraction of inherent duration, smaller in clusters; glottal/velic
  gestures by phasing rules (Kroger). Execution: critically damped 3rd-order target approximation. Pitch-dependent vowel
  targets (low/high pitch shapes interpolated). F0: vibrato + OVERSHOOT and PREPARATION at note changes (after Saitou).
- Saltzman & Munhall 1989 (Haskins SR-99/100, core.ac.uk 357529432): tract variables (constriction location + degree per
  organ), 2nd-order critically damped point attractor per gesture; blending of co-active gestures: averaging (equal alpha),
  suppression (unequal: e.g. 10 vs 0.1), addition. Ohman-style: tongue-dorsum LOCATION averaged, DEGREE suppressed (consonant
  wins) during velar-vowel overlap. Neutral attractor (schwa) for uncontrolled articulators. Timing from the gestural score
  (no intrinsic serial dynamics yet).
- Coupled-oscillator planning (Nam, Goldstein, Saltzman; Goldstein et al.): onset C in-phase with V (start together); coda
  anti-phase (sequential); onset clusters: C's anti-phase with each other, both in-phase with V -> C-center effect (cluster
  centre keeps a fixed lag to V); codas sequential.
- Story 2013 (PMC3596841) TubeTalker: vowel substrate from 2 modes (q1,q2 ~ F1,F2) + consonant constriction functions
  MULTIPLIED onto the area function: location, extent (1.6-3.2 cm; velar 7), area (0 stop, 0.02 dh, 0.4 r pharyngeal),
  magnitude m(t) 0..1 min-jerk. r = two constrictions (oral 0.40, pharyngeal 0.20 cm2) or lips + pharynx. Clusters = strong
  overlap of m(t). Timing hand-tuned. Intelligibility 85-100 %, naturalness median 3-4/10.
- Stern & Shaw 2024 (arXiv 2410.08351): labial trajectories nonlinear 2nd-order, 2 params (target, rapidity); EMA fits.
## Singing timing
- Sinsy (arXiv 2108.02776), Japanese patents (Yamaha), seq2seq SVS (arXiv 2301.02262): humans start consonants BEFORE the
  note; the VOWEL onset is closest to the score note time (all SVS put the vowel on the note, consonant before, max ~100 ms).
- Zhang et al. 2021 (arXiv 2106.10045): English pro singers, where a beat falls inside an onset consonant it is at 53 %
  (approximants) .. 66 % (voiceless fricatives) of the consonant; Mandarin glides/liquids ~ midpoint. Beats on vowels in the
  first ~25-43 %. -> sonorant onsets straddle the note change rather than finishing before it.
- Blaylock (ISSP 2020, USC rtMRI soprano): tongue body time-to-vowel-target LONGER in singing than speech.
  Ramanarayanan 2011: sung articulation shows no phrase-boundary strengthening/lengthening.
- Vurma et al. 2025 JASA (sung /m n l v/, 2 singers): recognition 41 % (0 ms) -> 76 % (200 ms); steepest 20-50 ms, slows
  after 100 ms; CV easier than VC; worse at high pitch (F5 ~ chance). 20-35 ms suffices in ideal conditions.
- Collister & Huron 2008: sung words ~ 76 % less intelligible than spoken (via Vurma 2024).
- Cook 1990 thesis (OCR): singing ~95 % voiced (speech 60/25/15 voiced/unvoiced/silent); priorities differ.
## F0
- Saitou, Unoki, Akagi 2005 (Speech Comm 46): 4 F0 fluctuations; OVERSHOOT most important for "singing-ness". Model: 2nd-order
  system on the note step: overshoot Omega 0.0348 rad/ms (5.5 Hz), zeta 0.542; preparation Omega 0.0292, zeta 0.668;
  vibrato 5.5 Hz extent ~5.2 %; fine fluctuation = LPF 10 Hz noise, amplitude 5 Hz. Sundberg (synthesis of singing):
  central 75 % of a pitch change in ~70 ms in trained singers.
  OUR ENGINE: note F0 is a step (line_probe.render_ours) + vibrato; no overshoot/preparation (check before claiming).
## Glides
- Miller & Liberman 1979: b vs w cued by formant-transition DURATION (short = b, long = w), boundary shifts with syllable
  duration (longer syllable -> need longer transition for w). Nittrouer & Studdert-Kennedy 1986: amplitude envelope rise
  (gradual = w). Boye-Lynn thesis: rise time + transition duration both cue manner.
- Espy-Wilson 1992 JASA: semivowels have a mid-frequency energy DIP and lower amplitude than the vowel; /w/: F3+ weak, F1,F2
  low and close (B2-B1 < ~3.6 bark); gradual (non-abrupt) amplitude change.

## More (batch 2)
- VTL 2.4 manual (Dec 2025, via WebFetch): 8 tiers (vowel, lip, tongue tip, tongue body, velic, glottal shape, F0, lung
  pressure); each gesture = target + duration + TIME CONSTANT (default 10 ms ~ 100 ms movement); 5th-order critically damped
  target approximation; consonant targets interpolated from /aCa iCi uCu/ prototypes by the underlying vowel; when two gestures
  compete for an articulator the MORE ANTERIOR place wins; since 2.4 "return gestures" set the release speed per consonant.
  F0 by target approximation (Prom-on, Xu) with slopes.
- TADA (Nam et al. 2012 JASA, free copy scl.umd.edu): consonant stiffness = 8 Hz natural frequency (release 50-100 ms),
  vowel 4 Hz. Consonant acoustic onset ~60-70 ms after gesture onset.
- Pastatter & Pouplier ISSP 2014 (TADA, German coronals): coronals /t d n l/ NEED a tongue-body target weighted over the
  co-active vowel, else the vowel dominates (weak burst, n -> ng percept, l unclear); lower C:V stiffness ratio avoids
  diphthongisation.
- Browman & Goldstein 1992 Phonetica overview: consonant gestures narrower + shorter time constant than vowel gestures;
  initial C coordinated with vowel ONSET, final C with vowel OFFSET; syllable-final: wider constriction precedes narrower
  (velum lowering 100-350 ms before lip closure in coda nasals; TB before TT in coda l); gestures shrink in space and time with
  prosody (no deletion, just overlap/reduction: "perfect memory").
- Byrd & Saltzman 1998: boundary lengthening = lower stiffness + slower activation rise time.
- Marin & Pouplier 2010 (EMA, 7 AmE speakers): complex onsets organised globally to the vowel (C-center), codas sequentially.
- NUS-48E paper (Duan et al. 2013): sung consonant stretching vs speech: liquids 2.24x, semivowels 1.99x, nasals 1.70x,
  stops/affricates least; semivowel stretch grows with syllable length up to ~1 s. Semivowels take the largest share of the
  syllable among consonants. NHSS (forced aligned, less reliable): sonorants ~4.7-5.7x, obstruents 1.4-2.1x.
- OUR MEASURE d38_cdur.py (NUS-48E sung labels, 12754 C): onset w 116 ms (V<0.2 s) .. 162 (V>1.2 s); l 79 .. 118;
  r 79 .. 133; nasal 75 .. 128; fric 81 .. 164; stop 72 .. 117. Coda l 116 .. 203, coda r 83 .. 192, coda nasal 93 .. 129.
  Linear fits: onset ~ 80-130 ms + ~0.04 x V; coda liquids ~ +0.10-0.12 x V. (Read labels look unreliable: same counts.)
  -> OUR HOLDS ARE FIXED; the singers' sonorants grow with the note (and the coda l/r grow most).
- Krug et al. 2021 JASA (VTL): obstruent microprosody (f0 +11 Hz decaying ~10 ms after voiceless C; ~-11 Hz dip in voiced
  C, 1-2 st) barely audible but can raise naturalness. Our geo glottis prescribes F0: no such dips exist now.
- Krug et al. 2021 SSW: VTL TTS intelligibility ~ non-commercial TTS level, below commercial.
- van Niekerk et al. 2022: VTL syllables with complex onsets discovered by auditory optimisation (perceptual encoder trained
  on LibriSpeech), onset ID ~90 %.
- Data-driven options seen: articulatory inversion from audio (SPARC, Cho et al. 2024: speech -> EMA-like traces, open
  model), differentiable articulatory synthesis (VocalTrax 2024; Convolutional VocalTrax arXiv 2611.17181), copy synthesis by
  GA (Gao 2019), gestural-score estimation (Nam 2012).

## Batch 3
- Miller & Liberman 1979 (P&P 25, springer free pdf): [b]-[w] boundary at transition durations 31.9 / 41.3 / 44.7 / 46.6 ms for
  syllables of 80 / 152 / 224 / 296 ms -> longer syllables need longer transitions to be heard as w (saturating ~47 ms).
- Espy-Wilson 1992: of all consonants, semivowels have the SMALLEST energy change against the adjacent vowel (dip > 2 dB in
  90 % of intervocalic semivowels); stressed following vowel -> larger change.
- Xu & Xu 2021 (PMC8087449, 8 AmE speakers): F0 jump at voice onset vs nasal baseline: voiceless 32 Hz (fricatives 46, stops
  13-18), voiced obstruents 9-12 Hz, lasting ~41 ms; sustained +8 Hz after voiceless; voiced stops lower F0 ~5-13 Hz.
- Tanner et al. 2005 JSLHR: 10 classical sopranos: nasal airflow and VP area GREATER in singing than speech; nasal flow even
  on non-nasal sounds; anticipatory nasal flow larger in /hampa/ (low vowel). Sundberg (NCVS 2004) & J Voice 2020: a narrow
  VP opening lowers F1 level and can raise the 2-4 kHz peak.
- Bombien et al. 2010 JPhon (via search excerpt): overlap hierarchy in clusters: obstruents least, then nasals, liquids,
  glides, vowels increasingly more; place order effect: front-to-back clusters overlap more than back-to-front (Byrd 1996;
  Kuehnert et al. French).
- Recasens DAC model: dorsal/palatal/fricative consonants are coarticulation-RESISTANT and AGGRESSIVE (resistance and
  aggressiveness correlate); labials least constrained for the tongue.
- Story & Bunton 2019 JASA (Europe PMC full text via REST): utterances as overlapping Gaussian "event functions"
  E(n)=exp(-ln16((n-Np)/Nw)^2) carrying resonance-deflection patterns; acoustic sensitivity functions turn them into area
  changes; overlap of events = coarticulation, automatically.
- Mixdorff/Eckardt etc. via Munich paper: sung V:C duration ~5:1 (speech ~1:1); in song the consonant takes up rhythmic
  variability in short-vowel contexts.
- TOOL NOTE: PMC full text is reachable from the shell via https://www.ebi.ac.uk/europepmc/webservices/rest/PMCxxxx/fullTextXML

## OUR MEASURE d38_f0trans.py / d38_f0trans2.py (NUS-48E sung, note changes >= 1.5 st across V C V)
- Sonorant C (w y l r m n ng), n ~100: share of the pitch change done at C start 0.16, at C MIDDLE 0.99, at V2 onset 1.00.
  Timing (n 95): 50 % of the change 32 ms after the C starts (23 % into the C, IQR 5-57 %); 10-90 % takes 65 ms (IQR 45-163);
  C median 121 ms. -> singers move to the NEW note at the START of a sonorant consonant; the consonant is sung on the new pitch.
- Obstruent C (n ~180): share done at C start 0.09, at V2 onset 0.86, +100 ms 0.97.
- Overshoot past the new note within 300 ms of V2 onset: median 45 c (sonorant) / 36 c (obstruent); preparation (against the
  change, V1's last 150 ms): median 19-22 c. (Both include vibrato excursions: upper bounds.)
- OUR ENGINE (checked on the plan of "than words can", notes 64-67-65): note 2 (67) starts at 0.840 s = the vowel "er"; the w
  holds 0.792-0.840 and its approach starts ~0.75: the w is sung entirely on "than"'s pitch and the pitch STEPS at the vowel.
  F0 = step + vibrato (line_probe.render_ours); no transition shape, no overshoot / preparation.

## Batch 4
- d38_f0trans3.py (NUS-48E sung): 50 % of the note change at share of the consonant: w 0.21 (n 16), r 0.10 (16), l 0.30 (19),
  n/m 0.33 (42), y 0.16 (5). Two-sonorant clusters across a change (n 17): too mixed to conclude.
- Loefqvist & Gracco 1999 JASA (abstract via Europe PMC): in VCV with /p b/ the tongue's V1->V2 movement starts BEFORE the
  oral closure and MOST of it happens DURING the closure.
- Dai & Dixon 2019 JASA (SATB quartet): transient parts ~120 ms at both start and end of each note; all singers tend to have a
  descending transient at a note's end; transient shapes depend on the adjacent pitch.
- Larrouy-Maestri & Pfordresher 2018 JEP:HPP: scoops at note start/end change perceived accuracy; listeners more sensitive to
  ending scoops; they do not simply average pitch over the tone.
- Stachurski, Summers & Roberts 2015 Hear Res (CC BY): F0 discontinuities between tokens cause more verbal transformations
  (stream segregation) than continuous contours; continuity of F0 and formant transitions holds speech together. ICPhS 1979
  review (Nooteboom; Darwin & Bethell-Fox 1977): continuity of F0 and formant structure underlies perceptual integrity.
- VOCALOID (manual via fan wiki/bilibili quote): vowel onset strictly on the note-on, consonants extend EARLIER; VEL shortens /
  lengthens consonants. Synthesizer V: onset/coda duration sliders. Sinsy: time-lag model with vowel as reference.

## Batch 5: our measures, continued
- d38_f0shape.py (NUS-48E sung, n 93 note changes across voiced consonants, mean shape aligned on the 50 % point; vibrato
  averages out): 10-90 % in 45 ms; mean overshoot +22 % of the interval at +55 ms, back to target by ~110 ms; preparation
  -9 % at -70 ms. Down-steps overshoot more (+35 %, n 70); up-steps (n 23) rise fast to ~80 % then creep up over ~200 ms
  (a scoop), with a -21 % preparation dip. A 2nd-order step response with 22 % overshoot has damping ~0.43.
- d38_vvshare.py (NUS-48E sung, F2): share of the V1->V2 F2 change done at the consonant's START / at V2 ONSET:
  stops 0.15 / 0.70 (n 135, C 89 ms), fricatives 0.45 / 0.89 (n 95), nasals 0.17 / 0.61 (n 54). Most of the vowel change
  happens during the consonant.
- d38_vvours.py (same measure, our render of the man's phrase vs his own cut, token-matched; small first pass): stops at V2
  onset his 0.66 vs OURS 0.27 (n 8), ours overshoots to 1.10 at +50 ms; nasals 0.73 vs 0.72 (n 9). Bigger pass running.
- d38_words.py (GTSinger sung "word(s)", n 52): w label 145 ms (IQR 110-175); w level re its vowel (300-3000 Hz, middle
  40 % of each) -2.5 dB (IQR -7.0..+2.8); with a note change into the word (n 38) the pitch at the w's middle is already
  0.55 of the way to the new note (IQR 0.17..1.22).
- d38_words_ours.py (our default render of "I love you more than words can say"): w hold 48 ms (+2 x 40 ms transitions),
  w level re vowel -8.7 dB -> ~6 dB deeper than the singers' w (matches the d37 bench); pitch steps at the vowel.
- d38_clusters.py (NUS-48E sung; C1 C2 V after a vowel or silence, includes cross-word pairs): true onset clusters are
  shorter than the two singletons (sl 225/281 ms, fl 212/262, st 198/239, sk 221/299, fr 172/290, pl 135/243, bl 164/197,
  sn 224/244) mostly because the liquid after an obstruent shrinks (fl's l 78 vs 114 alone; pl's l 54; fr's r 59 vs 142;
  br's r 76); s in clusters 129-134 vs 167 alone. Exception: sw 282/290 (w keeps ~120 ms after s).
- Hunt 2009 MIT thesis "Acoustic characterization of the glides /j/ and /w/ in American English" (dspace, via WebFetch):
  glides are narrower than /i u/; in speech the RMS drops 14.6 dB on average vs the adjacent vowel (90 % >= 7 dB; /w/ more
  than /j/); the glide's SOURCE changes: open quotient up (H1*-H2* > 0), HNR down, F0 dips in 50-90 % of tokens (more when
  F1 is near F0). Perception (synthetic): the voicing-amplitude dip is the dominant glide cue, F1 dip much weaker.
  -> a w is as much a source event (back-pressure on the folds) as a filter shape. Our geometric glottis loses amplitude with
  back-pressure (physical) but its F0 is prescribed, so the w's F0 dip cannot happen.
- d38_sondip.py (NUS-48E sung, sonorant between two vowels on the SAME note): F0 at the consonant's middle re the vowels:
  nasals -46 c (IQR -73..-16, n 16), l -17 c (n 21), w -10 c (n 7, wide), y -6, r +12; 300-3000 Hz level re the next vowel:
  l -1.1 dB, r -1.7, y -1.6, w +2.5 (n 7), nasals -4.7. Sung sonorants are nearly vowel-loud in the mid band and the voice
  dips in pitch on nasals and l (source-tract interaction; our prescribed F0 cannot dip).
- d38_vvours.py, full pass (14 men's songs, up to 10 phrases each, token-matched on his timing): share of the V1->V2 F2
  change at C start / V2 onset: stops his 0.23 / 0.71 vs ours 0.07 / 0.62 (n 34 / 22); nasals his 0.23 / 0.67 vs ours
  0.20 / 0.41 (n 32 / 25); fricatives unreliable in ours (noise in the F2 track: 1.56). -> the vowel lag is real but
  moderate, clearest at nasals.
