# d38 research: how the movement and timing between sung sounds is planned (2026-11-23)

The question: what makes the planning layer (how one sound turns into the next, and when) human, and what in our engine falls
short of it? Long read of free copies (PubMed Central / Europe PMC, Haskins status reports, author PDFs, ISCA archive, arXiv,
KTH QPSR), plus four measurements on our own singer library (NUS-48E sung labels, 12 754 consonants, ~300 note changes).
No engine change was made. Working notes with every source: `notes_sources.md`; our planner as it stands: `notes_planner.md`;
measurement outputs: `cdur.txt`, `f0trans.txt`, `f0trans2.txt`, `f0trans3.txt` (scripts `prototype/d38_*.py`).

## 0. A correction to what I told you

I said our words are planned "as a string of target positions with smooth blends". Reading the code again, the planner is
better than that: it is already an overlay model in the spirit of Ohman / Story / Birkholz. The vowel path is the base; each
consonant is a gesture laid on top with its own rise and fall, its movement times come from measured articulator data (EMA,
rtMRI), clusters on one articulator hand over, the w anticipates its vowel and rounds the lips early. So the gap is not
"no overlap". It is more specific, and the research points at five places.

## 1. The pitch moves on the consonant, not at the vowel (strongest lead)

**What singers do.** On our own library: when the note changes across a sonorant consonant (w y l r m n), half of the pitch
change is done 32 ms after the consonant starts (23 % into it), and it is complete by the consonant's middle (median share
0.99). For w alone: half-way at 21 % of the w. The change takes ~65 ms (10-90 %). Across an obstruent the change is mostly
done by the vowel onset (86 %). This matches published work: beats fall around the middle of sonorant onsets in sung English
and Mandarin (Zhang et al. 2021); trained singers complete the central 75 % of a pitch change in ~70 ms (Sundberg); every note
has ~120 ms transients at both ends (Dai & Dixon 2019).

**What ours does.** The pitch is a step at the vowel onset. Checked on the plan of "than words can": the w holds 0.792-0.840 s
and the note for "words" starts at 0.840, the vowel. The w is sung entirely on the pitch of "than", and the pitch jumps exactly
where the w's formants release into "er".

**Why it may matter for "words" -> "earth".** Continuity of F0 and of formant transitions is what binds speech sounds into one
stream; abrupt F0 changes make listeners regroup and mishear (Stachurski, Summers & Roberts 2015; Darwin & Bethell-Fox 1977,
via the ICPhS 1979 review). A w that carries the old note and then a pitch jump at its release plausibly gets heard as the
tail of "than", leaving "-ords" -> "earth". I have not proven this; it is the first thing to test.

## 2. A note change has a shape

Saitou, Unoki & Akagi (2005) found overshoot after a note change to be the single most important pitch feature for a voice
to sound like singing; they model it as a second-order system (5.5 Hz, damping 0.54), with a smaller "preparation" dip
against the change before it. Our library shows overshoot ~35-45 cents and preparation ~20 cents (upper bounds: vibrato is
mixed in). Notes also tend to end with a small downward transient (Dai & Dixon). Ours: step plus vibrato, no transition shape.
This is organicity that belongs to what is sung, not added noise.

## 3. Sonorant consonants grow with the note

The NUS-48E authors report sung liquids, glides and nasals stretched about 2x against speech, more on longer syllables. Our
own measure: onset w 116 ms on short notes to ~140-160 ms on long ones; l 79 -> 118; r 79 -> 133; nasals 75 -> 128; coda l
116 -> 203 and coda r 83 -> 192. Ours: one fixed hold per consonant class, whatever the note. Longer voiced consonants
measurably help recognition in singing: 41 % -> 76 % as /m n l v/ go from 0 to 200 ms, steepest up to ~50-100 ms (Vurma et
al. 2025). For w specifically, listeners need a longer transition to hear w (not b) when the syllable is longer (Miller &
Liberman 1979: boundary 32 -> 47 ms as the syllable grows from 80 to 296 ms), and sung syllables are long.

## 4. The vowel moves during the consonant

The tongue's movement from one vowel to the next starts before a consonant's closure and mostly happens during it (Lofqvist &
Gracco 1999); in Articulatory Phonology an onset consonant and its vowel start together (in-phase), and the vowel gesture is
slower (TADA: consonants 8 Hz, vowels 4 Hz; sung vowels slower still, Blaylock rtMRI). Ours: the vowel hand-over is 120 ms
centred on the vowel onset, a hand-picked value flagged as unmeasured, so half the vowel's movement happens after the
consonant has released, inside what should already be the steady sung vowel.

## 5. How gestures share the tongue and lips

- Blending rules from the two working models: TADA averages the tongue's place but lets the consonant win its degree of
  closure (Saltzman & Munhall 1989); VocalTractLab lets the more front place win and, since 2.4, gives each consonant its own
  release speed. Coronals need their own tongue-body target or the vowel takes over (n heard as ng, weak t; Pastatter &
  Pouplier 2014).
- Clusters: onset clusters are timed as a whole to the vowel (C-centre), codas one after another (Marin & Pouplier 2010).
  Obstruents overlap least, then nasals, liquids, glides; front-to-back clusters overlap more than back-to-front (Byrd;
  Bombien et al. 2010). Ours: each consonant in a cluster gets its own fixed hold, back to back, and reaches its full target.
  This bears on "its fleece", "was white", "as snow".
- Syllable-final: the wider constriction comes first (velum lowers 100-350 ms before a coda nasal's closure; tongue body before
  tip in coda l; Browman & Goldstein 1992). We already model parts of this (velum timing, coda l).

## 6. Smaller things

- Consonant pitch effects (F0 up ~10-45 Hz for ~40 ms after voiceless consonants, down in voiced ones; Xu & Xu 2021): barely
  audible but can add naturalness (Krug et al. 2021). Our geometric glottis prescribes F0, so these are now absent.
- Classical singers often keep the velum slightly open, more than in speech (Tanner et al. 2005); a narrow opening can lift
  the 2-4 kHz region (Sundberg). Not a planning question; noted.
- Data routes if hand rules stall: articulatory inversion from audio (SPARC, open model: speech -> EMA-like traces), copy
  synthesis by optimisation (Gao 2019; Nam 2012), differentiable tube models (VocalTrax). SPARC could give lip / tongue timing
  from our singers' recordings; it is trained on speech, so it would need checking on singing first.

## 7. Proposed change to the planning layer (our model, measured on our singers)

Ordered by expected effect on what you hear, each step small, switchable, and judged by your ear on before/after files of
"I love you more than words can say" and "its fleece was white as snow":

1. **Pitch belongs to the syllable.** The note change starts at the onset of the syllable's first voiced consonant (or inside
   an obstruent's closure), with a second-order transition whose speed, overshoot and preparation are fitted to our library
   (vibrato removed first). Nothing else changes. If the w of "words" comes back, the cause is confirmed.
2. **The vowel moves through the consonant.** The vowel hand-over starts with the onset consonant's gesture (in-phase), its
   speed measured from our singers' formant tracks instead of the hand-picked 120 ms.
3. **Sonorant length follows the note.** Holds for w y l r m n as a function of note length, fitted from `cdur.txt`.
4. **Clusters timed as a whole.** C-centre timing for onset clusters and the overlap order by manner, durations from the
   library.
5. Optional, later: consonant pitch effects; the note-end transient; an inversion check with SPARC.

Steps 1-3 change the plan only (`score.py`, `line_probe.py`), not the physics. Each would be a switch in `body.json`,
default off until you hear it.

## Sources (free copies used)

Birkholz 2013 PLoS ONE (PMC3628899); Birkholz 2007 Interspeech "Articulatory synthesis of singing"; VocalTractLab 2.4 manual
(2025); Saltzman & Munhall 1989 (Haskins SR-99/100); Browman & Goldstein 1992 Phonetica; Nam et al. 2012 JASA; Pastatter &
Pouplier ISSP 2014; Story 2013 (PMC3596841); Story & Bunton 2019 (PMC7064311); Marin & Pouplier 2010; Bombien et al. 2010;
Byrd 1996; Lofqvist & Gracco 1999; Blaylock ISSP 2020; Saitou, Unoki & Akagi 2005 Speech Comm; Dai & Dixon 2019 JASA;
Larrouy-Maestri & Pfordresher 2018; Zhang et al. 2021 (arXiv 2106.10045); Sinsy (arXiv 2108.02776); Duan et al. 2013
(NUS-48E); NHSS (arXiv 2012.00337); Vurma et al. 2025 JASA; Collister & Huron 2008; Miller & Liberman 1979; Espy-Wilson 1992
JASA; Xu & Xu 2021 (PMC8087449); Krug et al. 2021 JASA and SSW; Tanner et al. 2005; Stachurski, Summers & Roberts 2015;
Stern & Shaw 2024 (arXiv 2410.08351); van Niekerk et al. 2022; Cho et al. 2024 SPARC; Cook 1990 thesis (OCR).
