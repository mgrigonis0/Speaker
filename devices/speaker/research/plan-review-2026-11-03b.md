# Plan re-evaluation (2026-11-03, afternoon): one organism, not a chain of stages

_Proposal, waiting for the user's yes. Asked by the user: "look over the current plan, where we're at and where we're
going ... maybe a few stages share the vowel production function, or all of the stages intertwine, since we're
modelling a whole organism ... find better comparison info, more versatile than a German man."_

## Where we are (checked in code and measurements, 2026-11-03)
- **The words are not understandable** ("row" heard as "rah"). Measured causes (row comparison, Routine 1 2026-11-03,
  Phase M): /r/ 0.07–0.12 s vs the singers' ~0.25 s; "row" without its /oʊ/ glide; no stop bursts; weak frication;
  consonant–pitch timing late ("b" +0.28 s); singer's ring 10–25 dB weak. All but the ring are consonant / timing
  problems. The vowels are recognisable (user) and the men's sung vowels pass at 5 % (G-a.1).
- **Engine:** layered-cover folds (`phys_glottis`), 1D acoustic network (`phys_tract`, a uniform tube within 1.5 % of
  theory), Story-model articulation with hand-picked timing in the shipping singer. The new geometric model (G-a) exists
  offline only. **The folds have no sex or age scaling** (only the tract / subglottal / nose builders take `sex`).
- **Phase G so far:** a day of static vowel checks, no listening. Dresden L3 (`g-a-progress`): a straight tube made
  from flat cuts puts the resonances +2–4 % high, up to +26 % in front vowels.
- **Gate** 24 / 34; its phrase checks still run the old singer.

## What the plan gets wrong: structure, not effort
1. **It splits one organism into parts that are calibrated separately and judged together only at the end.** Evidence:
   Routine 1 2026-11-03 ("the parts got calibrated; the whole was never calibrated against real singing"); the ring was
   lost in Stage B and nothing noticed; Stage B was called done while the words failed; today's Phase G spent its time
   on part checks with the first listening (G1) still four steps away.
2. **The same functions are built or calibrated in several stages.** The user's guess is right:

| Shared function | Where the plan touches it now |
|---|---|
| **Vowel shape** (articulators → areas) | G-a vowels; G-b (a consonant target blends with its vowel, Birkholz 2013); G-c diphthongs; G-a.4 / D technique; G-a.3 female scaling; D resonance tuning at high pitch; §9 ring |
| **Body size** | tract scaled in G-a.3; subglottis and nose by a fixed factor; **folds not at all** → "a female voice by anatomy alone" (G1) would be a man's larynx in a woman's tract |
| **The larynx** | pitch (S2), voicing and abduction for voiceless consonants (G-c, `H_ADD`), larynx height (technique), registers (D): one posture model driven from four places |
| **Timing** | consonant holds and glides (G-c), pitch moves inside consonants (Phase M), breath and loudness reflexes (singer), vibrato (D): no shared clock or score |
| **Noise** | aspiration (S2), frication and bursts (G-d temporary, C final): one physics (flow through a narrowing, placed by geometry) in three places |
| **Acoustic fidelity** | S1 (MRI vowels), Stage A (losses), Dresden L3, C (3D): validated per stage, never as one suite |

3. **No measure of the aim.** Every criterion is a part number (mostly frequencies); "clear words" is judged only by
   the user's ears, once, at the end.
4. **Narrow comparison data:** one MRI person per check (Ruthven S4, Story's man, the Dresden pair) and nine VocalSet
   men on one line.

## Proposal: one organism in three shared layers, grown in listening slices
**Layers** (each built once and used by every slice):
1. **Body.** One anatomy record that scales as a whole: tract walls, tongue / jaw / lip sizes, epilarynx, **folds
   (length, thickness, mass, stiffness)**, subglottal tree, nose. Sex and age from published growth data (tract: Story,
   Vorperian et al. 2018; folds: Titze 1989 and fold-growth data, to read). A voice = a body + a technique; no refit
   per voice.
2. **Control.** One gesture score on one clock for every articulator, the larynx (pitch, adduction / abduction,
   height) and the breath. Vowels are the base layer; consonants are targets that blend with it; diphthongs are vowel
   gestures. Timing measured from singers (Phase M); dynamics from Birkholz's target approximation. Technique = slow
   posture offsets (larynx height, epilarynx, pharynx); a style = technique + timing settings.
3. **Physics.** One network: folds + 1D tract + nose + subglottis + noise sources placed by the geometry, with a
   **physics test suite** run like the gate (uniform tubes, Dresden measured responses (L3), Story / Hanna, IAIF). The 3D
   high-frequency layer is added to the same network where the suite shows that 1D fails.

**Judge** (one command): render a test line and compare it with a **panel of real singers**: an intelligibility score
(automatic phoneme / lyric recognition on ours and on the singers: a relative yardstick, never a fitting target),
formant trajectories, consonant durations, pitch, bands and ring. **Every slice ends with the user listening.**

**Slices** (each one touches all three layers):
1. **Man, the "row" line, words.** Consonant targets (r, j, w, l; stops; nasals; fricatives) on the geometric model;
   measured timing, including pitch moving inside the consonant; glottal abduction gestures (VOT, aspiration); bursts
   and frication placed by geometry (temporary); the OW / EY diphthongs. Switch the shipping singer to the geometric
   model and the gate's phrase checks with it. Judge: VocalSet men + NHSS / NUS-48E men. **User listens.**
2. **The same line, a woman.** Body scaling including folds and subglottis; G-a.3 redone region by region. Judge:
   VocalSet / NHSS women; Hillenbrand men → women vowel ratios as a speech-level check. **User listens.**
3. **Real brightness.** Ring, high frequencies and kazoo: the Dresden L3 bias (curved cuts or the 3D layer), source vs
   tract. **User listens.**
4. **Styles and range.** Technique, registers and resonance tuning by voice type (Henrich, Smith & Wolfe 2011); child
   and older bodies. **User listens.**
5. **Port** (C++ / Max for Live) and UI.
Approval per slice (one "go" for its plan and criteria). A Routine-1 check against the aim before each listen.

**What happens to today's work:** kept. The men's vowel targets (G-a.1) go into slice 1. Dresden L3 stays as a physics
test with its measured 1D bias recorded (not passed, not loosened), fixed in slice 3. L1 / L2 run on many people in
slices 1–2 instead of one man.

## More versatile comparison data (checked 2026-11-03)
| Need | Source | Who | Access / licence | Use |
|---|---|---|---|---|
| Vowels across men, women, children | **Hillenbrand et al. 1995** (/hVd/, 12 American English vowels; formants every 10 % of the vowel + the wav files) | men, women, boys, girls (count to check on download) | GitHub `santiagobarreda/hillenbrand_et_al_1995`, MIT | body scaling check (men → women → children ratios), vowel glides |
| Anatomy **and** the same person's audio, many bodies | **USC 75-Speaker Speech MRI** (Lim et al. 2021, Sci Data) | 75: 40 F / 35 M, 18–59 y, 49 native American English | figshare (reachable now via the S3 host); CC BY 4.0; **966 GB total: subsets only** | 3D volumes of 13 vowels + 14 VCV consonants (1.56 mm); rt-MRI 83 fps with simultaneous denoised audio; T2 anatomy. No masks: we segment the airway. L1 / L2 on many people, English consonant shapes (r, l, s, sh) for slice 1 |
| 3D tracts already segmented | Open-source annotated vocal tract database (2025) | 10 French speakers, 53 volumes, 21 phonemes | figshare share link; **licence not stated** (check) | L2 calibration without our own segmentation |
| Physics ground truth | **Dresden** (Birkholz et al. 2020) | 1 man, 1 woman (trained singer) | downloaded, CC0 | physics test suite only (measured responses) |
| Sung resonances by voice type | **Henrich, Smith & Wolfe 2011**, JASA 129:1024 | 22 classical singers: 6 S, 4 A, 8 T, 4 B | UNSW reprint (read) | R1 / R2 per voice type and vowel; tuning (sopranos R1:f0; men R1:2f0 / 3f0) → slices 2 and 4 |
| Sung English, sung + spoken pairs | **NHSS** (NUS-HLT Speak-Sing) | 10 singers (5 M / 5 F), 20 songs, 7 h | hltnus.github.io/NHSSDatabase, public; licence file in the package (to read) | timing and intelligibility on more English singers; adds to VocalSet (20), NUS-48E (12), GTSinger (3 English) |
| Singing articulation | rt-MRI of 27 trained singers (ESRC Vocal Imitation Study, vocolab.net) | 27 | **on request only** | optional: sung articulator positions and timing |
| Intelligibility yardstick | automatic lyric / phoneme recognition (wav2vec 2.0 transfer for lyrics, ISMIR 2022; Whisper) | — | model weights on huggingface; its large-file host was blocked before (`cas-bridge.xethub.hf.co`) | relative score: ours vs the singers on the same line |
| Folds by sex / age | Titze 1989 (male vs female voice physiology); vocal-fold growth with age (Vorperian / Kent group) | — | to read | body layer: fold length, thickness |

## Decisions for the user
1. Move from stages to **body / control / physics layers grown in listening slices** (recommended: it is how the
   evidence says we lose time and quality).
2. **Next: slice 1**, the man's "row" line → you listen. Women (slice 2) come after.
3. Data: fetch Hillenbrand (small) and NHSS (licence first); a USC 75 subset (3D vowels + consonants of ~10 speakers to
   start); try the intelligibility yardstick (may need the huggingface storage host allowed).
