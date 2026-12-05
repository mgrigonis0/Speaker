# d81: what we already hold on the female voice (a dive into the stored research), and the plan it gives

**Question.** Before fitting her tract (female step 3; user 2026-12-05: "did you do a dive again Into the research that
we have accumulated, all the papers, data, MRI"), what do the stored notes, papers and data say about a woman's body,
and what have we not used?

**Prediction.** Most of what she needs is already named in the November plan as debts.

**Mechanism under test.** None: a reading of `research/` (map nodes 03, 04, 06, 08; notes data-sources, stage-k-data,
sources-read-2026-11-04, voice-research; plan-2026-11-11 revisions 5-8 and step 8; runs w1, s1, b2, b3, s7, d36, d37)
plus one check in code (her breath reference).

**Evidence.**
1. **She sings with up to twice a woman's lung pressure.** The breath rule's reference note is the note the body's
   own folds sing at the reference tension (plan rev. 7, decision 2): 195 Hz for the man, **203 Hz for her** (checked:
   `v2.F0_Q1` 180.3 vs 173). On her notes that gives 7.7 (C4), 11.5 (G4), 15 cmH2O (C5, the cap). People: a woman
   needs ~3.5 cmH2O at 350 Hz, a man 6.6 (Titze 1992); the length rule (`SPEAKER_BREATH_REF=length`, already built) gives
   her reference 312 Hz: 5.7 at C4, ~8 at G4. Declared in November as a debt "until step 8 scales her folds". Pressure
   brightens and cleans the voice: this is a physical cause of d78's finding (her source brighter and cleaner than the
   man's), which d79's chink fit may partly be covering.
2. **The F0-F1 lock** (`runs/s1`): our folds stop voicing just under the vowel's own F1 (top / F1 0.87-0.98, /i/ 320
   for F1 366), in both bodies; at high pressure /i/ jumps from 371 to 660 Hz. A woman's notes sit at and above her F1:
   why the high-note behaviour matters so much more for her (d80).
3. **Her tract: the recipe and the data are in hand.**
   - Story, Vorperian et al. 2018 (read 11-04): women VTL 15.6 vs men 17.6 cm, four segments warped separately
     (female landmarks [0 .2412 .5666 .9090 1]); the pharynx shrinks more than the mouth. Ours today: two ratios (FEM
     y 0.767, x 0.956); November's uniform scaling failed G-a.3 (women 2 / 5 vowels).
   - **Dresden Vocal Tract Dataset (CC0)**: one woman, a trained choir singer, 3D tracts with **measured transfer
     functions** (`/home/claude/data/dvtd`; G-a.2 L3 failed 9 / 16 of her sounds in 1D flat cuts).
   - **USC 75 3D MRI (CC BY): 40 women**, held vowels and consonants, 1.25 mm; fetched for 35 men only, "not yet
     measured"; listed as the source for "40 women's vowels -> female body".
   - Story 1998 female area functions (10 vowels + er, l; in code).
4. **Her vowel postures** (`SPEAKER_FEMV`, d37, off) were fitted to GTSinger's altos (CC BY-NC): kept as notes, not to
   be refitted on that data; VocalSet's women and USC 75's women replace it.
5. **High notes: a mechanism the jaw rule lacks.** Echternach et al. 2008-2011 (rt-MRI, abstracts read): the larynx
   rises with pitch and the lip opening grows with pitch; Köberlein, Birkholz et al. 2021 (sopranos, dynamic 3D MRI,
   unread) on high-pitch resonance strategies; Joliveau 2004 R1 ~ F0. d80's misses (u's lips stay rounded, all formants
   rise together) fit a rising larynx and opening lips better than a jaw.
6. **Unread and needed**: Titze 1989 (fold scaling by sex), Henrich, Smith & Wolfe 2011 (R1 / R2 tuning by voice
   type), Köberlein 2021. Validation in hand: her subglottal resonances (Lulich 2012: 660 / 1513 / 2426 Hz); tracheal
   pole-zero pairs matter for breathy women (Klatt & Klatt 1990).
7. Data rule: Dresden (CC0), USC 75 (CC BY), VocalSet (CC BY) are commercially safe; GTSinger / NUS stay notes only.

**Reading.** The plan, in order: (a) her breath by her own size (the November debt; one built switch), then check
d79's folds again under it; (b) her tract by Story 2018's four segments, checked against Dresden's measured woman and
VocalSet's women's F3; (c) her vowel postures fitted to USC 75's 40 women and VocalSet's women; (d) high notes with the
larynx rising and the lips opening (after reading Echternach, Köberlein, Henrich), replacing d80's jaw-only attempt.

**Tunnel check.** A reading, no run.

**Heard.** Nothing new.

**Trace.** The files read are listed under Mechanism; the breath check: `V2_BODY=female python3 -c "import cfg, v2,
score; print(v2.F0_Q1, score.F_REF * v2.F0_Q1 / v2.F0_Q1_MAN)"`.
