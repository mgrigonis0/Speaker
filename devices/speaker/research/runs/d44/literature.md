# d44 literature notes (what the sources say about our open mechanisms)

## Nose and velum
- **How small a port is audible.** Story & Bunton's wave-reflection model (sustained /i u ɑ/): listeners first hear
  nasality at a port of 0.01 cm² for /i/ and /u/ (a second step at 0.02), 0.0175 cm² for /ɑ/; nasalance ~5 % there,
  r = .93-.98 with the ratings (Effects of nasal port area on perception of nasality..., PMC3638741). Ours opens to
  1.04 cm² (Story's a_np) for a nasal and passes ~0.37 cm² 40 ms before an n's closure.
- **VocalTractLab's velum.** JD3 speaker: VO parameter range -0.1..1.0 cm², max_nasal_port_area 2.0; its
  phoneme-to-gesture rules give a nasal consonant VO = 0.5 cm² with a 12 ms time constant, the gesture starting ~65 ms
  before the closure ("home" seg: velic gesture 0.5125-0.6225 s for an m at 0.58-0.70 s). Half our port, and fast.
- **Velum in singing.** rtMRI of trained sopranos (Blaylock, Lammert, Goldstein & Narayanan, JASA 135, 2014): the
  hypothesis tested was that coda velum gestures stretch with the syllable; "gestural coordination of the velum in
  singing can be different from coordination in speech" (abstract only reachable). A pressure-flow study of classical
  sopranos (OSU 2020) hypothesised shorter velopharyngeal opening in singing than speech (results not published there).
- **The nose's acoustics.** Pruthi, Espy-Wilson & Story (2007): MRI-based simulations of nasalized vowels; the
  paranasal sinuses and the asymmetry of the two nasal passages add pole-zero pairs and flatten the spectrum (full text
  not reachable from here). D7/D8 already replaced our nose with Dang & Honda's measured one + sinuses.

## Fricative and aspiration sources
- **VocalTractLab's noise model** (Birkholz 2014, "Enhanced area functions for noise source modeling in the vocal
  tract", ISSP): one noise source per constriction (tongue and lower-lip regions; Amin < 1 cm²; sections within
  Amin + 0.2 cm² form one constriction); dipoles; obstacle source at the incisor tip when the jet exit is <= 2 cm from
  it, else a wall source 0.25 cm downstream; labiodental 0.15 cm downstream; glottal 1.5 cm above the glottis. White noise
  through a first-order low-pass: lingual fc = 0.15 v / d (Stevens 1998), labiodental and glottal fc = 6 kHz. Gains set
  by analysis-by-synthesis on natural /afasaSaçaXa/: aspiration 0.005-0.5, wall 5, obstacle 10, labiodental 3. The paper
  names its own gaps: no monopole sources, no voicing modulation of frication, the hard 2 cm wall / obstacle switch
  ("should be replaced by smooth blending").
- **Voicing modulates frication.** Jackson & Shadle (2000): in voiced fricatives the noise is amplitude-modulated at f0
  (anharmonic modulation ~0-2 dB, [z] ~2 dB); the HNR falls ~20 dB at the vowel-fricative boundary; a convective delay
  (the voiced jet structure carried to the teeth) is plausible. Scully's source ~ (pressure drop)^1.5.

## h
- Garellek et al. (JIPA, cross-linguistic): intervocalic [h] is voiced for > 50 % of its duration in the vast majority
  of tokens; utterance / word-initial [h] ~30 % voiced. English /h/: voiceless utterance-initially, voiced elsewhere.
  (Ours after d43: after a voiced sound 1.00; after a pause 0.00 — the initial case is too voiceless.)

## Sung vs spoken articulation
- Vurma et al. (ISAPh 2024): voiceless plosive closures are SHORTEST in singing (74.7 ms, SD 48) vs conversation (84.7)
  and oratorical reading (93.8); longer closures help plosive recognition in reverberant rooms (up to +43 points).
  Pedagogy disagrees on lengthening consonants.
- Speech vs song vowel spaces (Penn State): singing compresses the vowel space, formants generally lower (larynx
  lowering), not consistent across vowels / singers.
- Sung text is less intelligible than spoken (a cited 76 % drop for sung phrases).
