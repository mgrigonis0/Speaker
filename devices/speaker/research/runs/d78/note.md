# d78: the female voice, step 1: where today's woman stands against VocalSet's women

**Question.** The user (2026-12-05): the last female auditions sounded "not really like a woman, but like a womanly
man's voice". Measured the way this week measured the men, what separates today's female body from real women?

**Data.** VocalSet (CC BY 4.0): 9 women, 10 men (man 9, the countertenor, left out); long tones, scales, arpeggios,
straight + vibrato, vowels a e i o u. Ours: held vowels (0.9 s, d74's vowel map a=aa e=eh i=ii o=oo u=uu) on
V2_BODY=female (today: Vorperian/Story-style non-uniform tract scaling FEM y 0.767 x 0.956, folds x 1/1.6, airways
x 0.87, the d36 geometric fold between Birkholz's male and female settings) and on the man.

**Prediction.** Her close vowels over-open (the men's rule) and her voice source is too clean and too bright for a
woman: women are breathier with a steeper spectrum (Hanson & Chuang 1999).

**Mechanism under test.** None changed: a measuring run of today's female body and brain.

**Measurement** (`d78_measure.py`, both sides): d74's held-semitone formants (Burg; women 5500 Hz, men 5000) plus the
voice-quality measures that separate women's voices from men's (Hanson & Chuang 1999; Klatt & Klatt 1990): H1-H2 and
H1-A3 (harmonics, uncorrected), CPP (Praat CPPS). Bands: women 55-62 / 65-72, men 45-52 / 55-62.

**Evidence** (`d78_compare.json`; singers' median [IQR] / ours):
- Women's low notes: close vowels too open in ours: i F1 296 [287-303] / **448**, u 290 [286-298] / **490**, e 531
  [490-626] / **728**, o 541 / 642. u's F2 825 [791-892] / **1379** (fronted), o 986 / 1178.
- F3 too low in ours: a 3108 [2835-3202] / **2664**, o 3078 / 2834 (women's higher formants: a shorter or differently
  shaped tract than hers).
- Voice quality, women's low notes: H1-A3 (spectral tilt; higher = steeper, less treble) a 15 [13-17] / **9**, e 17 /
  **7**, i 18 / 13, o 21 / 13; CPP (higher = cleaner, less breath) a 17 [16-19] / **25**, e 18 / 25, i 17 / 24, o 17 /
  25; H1-H2 i 18 / **1**, u 17 / **-5** (a strong first harmonic, also the close F1 near it).
- Men (same measures): H1-A3 a 2 [0-6] / **16**, e -1 / 14, i 2 / 20 (VocalSet's trained men have strong treble near
  F3, the singer's formant region; ours is dull); CPP 21 / 24-25 (ours a little too clean); close-vowel formants inside
  the men's spread (d74's fit).
- Women vs men in VocalSet: H1-A3 ~16 vs ~1 dB, CPP ~17 vs ~21: women's voices are steeper and breathier, as published.
  **Ours is the other way round: our woman (H1-A3 ~11, CPP ~25) is brighter and cleaner than our man (H1-A3 ~18).**

**Tunnel check.** A measuring run (under an hour); no fit.

**Reading.** "A womanly man" has three measurable causes, largest first:
1. **The voice source.** Our woman's folds close too completely and too abruptly: too much treble (tilt 5-10 dB too
   shallow), almost no breath noise (CPP 7-8 dB too clean), weak first harmonic. Real women's folds leave a gap at the
   back (posterior chink) and close gradually (Hanson & Chuang 1999; Södersten & Lindestad 1990). Stored history: d36
   took Birkholz's published female fold (0.6 / 0.6 mm and its chink) and reduced it because it was "whisper-noisy in
   our tract (HNR ~1 dB)"; plan revision 7 named the fold scaling (her folds singing like the man's per tension) an open
   question (Titze 1989 unread).
2. **The high-note opening rule is the man's.** OPEN_K 1.43 (fitted on men, d74) opens her close vowels from about
   G3: women keep i / u at F1 ~290 Hz up to D4 and tune F1 to the note only above it (R1 ~ F0: Joliveau, Smith & Wolfe
   2004). The rule's number differs by voice, or its form does: to be fitted on the women.
3. **The tract.** Her F3 is 250-450 Hz low and her u / o too front: Story et al. 2018's segment-wise warping (stored:
   women's VTL 15.6 vs 17.6 cm, pharynx shrinking more than the mouth, landmarks [0 .24 .57 .91 1]) against today's two
   ratios.

Also found for the man (later): our male voice lacks the treble near F3 that VocalSet's trained men have (H1-A3 ~16
vs ~1 dB): a candidate for the "quality" round.

**Heard.** The user's earlier verdict on the female voice (2026-12-05): "like a womanly man's voice". No new pair.

**Next** (each with the user's go): 1. her voice source (fold closure / chink / breath), fitted to the women's tilt,
CPP and H1-H2, ear-checked; 2. the opening rule on the women; 3. her tract (F3, back vowels).

**Trace.** `d78_singers.py` -> `d78_singers.json`; `d78_model.py` (V2_BODY female / male) -> `d78_model_*_today.json`;
`d78_compare.py` -> `d78_compare.json`.
