# d45 — the fix batch from d44's gaps (2026-11-25 18:20-, Opus 5.5)

**User (18:19):** "Go" on d44's proposed batch: (1) fit the vowel source, (2) the glottis around p / t / k, (3) the h
quieter but voiced, (4) the velum's contact margin + the end-of-vowel closing; then re-measure; one listening pack, men.

**Question.** Do the four fixes, each fitted to the singers' numbers, close their gaps without opening others, and does
the voice get clearer?

**Prediction.** (1) A faster closing (pulse skew) lowers A1-A3 toward the singers; (2) a shorter re-adduction voices
sw / tw / kw; (3) a chink-like h gets to -10 dB voiced; (4) a margin of ~0.2 holds F2 before nasals. Clarity up.
(1) wrong: the source was not the gap. (2)-(4) right, with side effects on the z and the initial h that needed refits.

## 1. The voice source: no change (d44's claim corrected)
`d45_srcfit.py`: aa / eh / iy / ow / uw held at G3 and A3, H1-H2 / A1-A2 / A1-A3 vs the NUS + GTSinger men per vowel and
pitch band, error = mean squared z with each singer range. 27 settings (skew 0 / 0.2 / 0.4 x phase lag 50 / 70 / 90 x
adduction 0 / 0.25 / 0.5 of the way to firm): today's 1.871, best 1.822 (skew 0.2, phase 50): within noise; firmer
adduction is worse (2.06-2.17). The outliers are per vowel, not the source: ow A1-A2 +5..+8 dB (its A2 weak), uw
A1-A2 -9 (A2 strong) -> the back vowels' postures / F1-F2 spacing. d44's "speech-tilted source" came from line vowels
(coarticulated, short) and size-confounded bands; its note is marked corrected.

## 2. The glottis around voiceless consonants (`SPEAKER_SONVOICE`, `SPEAKER_GL_READD`)
- Measured on sung items with the release known from the plan (`d45_glotfit.py`): VOT today k 70, t (tee) 60 ms.
  GL_READD (M9's re-adduction, fitted to 47 ms with the old folds): 0.03 -> k 40, t 40, p 40 (singers k 44, t 37,
  p 26); 0.015 -> 25-30. Taken 0.03.
- SONVOICE: (a) D19's cross-over (a stop keeps its opening into the next consonant) only for an obstruent after it;
  (b) a stop released into a sonorant re-adducts by the release (the cluster's one glottal gesture, as the s-stop's,
  d34); (c) a fricative's re-adduction ends FR_READD 15 ms past its end instead of CV_TRANS 35 ms (Loefqvist &
  Yoshioka 1980). Sonorants after a voiceless consonant (sweet, twin, queen, play, tree, sleep, fly): voiced 0.54 ->
  0.87, level -13.3 -> -8.2 dB re the vowel (singers 1.00, -1..-2); sweet / sleep 1.00.

## 3. The h between voiced sounds as breathy voice (`V2_PGAP` 0.1, `SPEAKER_H_ADDV` 0.8)
The posterior (cartilaginous) gap (d34's V2_PGAP, off for men): an abduction first opens the chink up to PGAP, so a
small opening leaks air while the membranous folds keep vibrating, with less amplitude. Scan (5 h items): PGAP 0 / 0.05
/ 0.1 at H_ADDV 0.95: -2.1 dB; PGAP 0.1 x H_ADDV 0.9 / 0.85 / 0.8: -4.9 / -7.1 / -9.6 dB, voiced 1.00 throughout;
PGAP 0.2 x 0.7: -13.6. Taken 0.1 / 0.8 (singers -9.7, voiced 1.00).
Side effects (the gap takes the first part of every abduction): the z went fully voiced (0.46 -> 1.00) and its hiss
dropped; "Happy" / "Hold" / "Home" initial h went voiced (0 -> 0.84). Refitted with the gap: SPEAKER_VFRIC_ADD 0.92 ->
0.83 (z voiced 0.67 / 0.33 at 0.85 / 0.80; singers 0.53), SPEAKER_H_ADD 0.9 -> 0.75 (initial h voiced 0.06; singers
0.10). On the 22 lines: initial h m5 0.06, n3 0.06, but n6 "Happy" 0.76 (was 0): open.

## 4. The velum's contact margin (`SPEAKER_VPMARGIN` 0.2)
V-C-V (`d44_nasvcv.py`), F2 at 90 / 95 % of the vowel before n / m: margin 0 / 0.2 / 0.25 / 0.3 -> iy_n +58/-476,
-27/-101, -23/-142, -23/-125 (singers -53/-63); uw_n +91/-17, +79/+73 (+102/+146). Taken 0.2 (VTL's VO -0.1..0.5 is
1/6 = 0.17). The last 5 % (the oral closing approach) stays too steep (iy_m -344 vs -122; aa_n +157 vs +37): open,
the d41 timing question.

## 5. The 22 lines (men)
| | D43C today | D45C batch |
|---|---|---|
| Whisper word accuracy | 0.580 | **0.631** |
| smooth clarity, nats (better / worse lines) | -2.801 | **-2.683 (9 / 2)** |
| click events | 10 | 5 |
| h after a voiced sound: voiced / level re vowel | 1.00 / -2..+1 | 1.00 / -5.5..-12 |
| front vowel before a nasal, F2 at 85 % | -101 (D43A) / -26 singers | -15 |
| atlas measures moved toward / away from the singers (|z| change > 0.5) | | 23 / 9 |
Away: the initial h (n6 "Happy" voiced), stop closures quieter (t / k closure -26 -> -30, already digital silence),
the glide's F2 at its start, z 2-6 kHz up (z hiss now at 2-6 kHz +2..+4 dB re singers), ng rise.

**Reading.** The batch works where d44 said and the voice is clearer on both meters (+0.05 word accuracy, +0.12
nats, 9 lines better). The source was not a gap; the gaps were the glottis' timing and the h. The posterior gap is a
real mechanism (the arytenoids part first) and it moves every small opening: the z and the initial h needed refits,
"Happy"'s h is still voiced.

## 6. Listening and result
`renders/listen_d45/{home,mary,coat,twinkle,swing}_men_A_B.mp3`: A today | B the batch (SPEAKER_SONVOICE 1,
SPEAKER_GL_READD 0.03, V2_PGAP 0.1, SPEAKER_H_ADDV 0.8, SPEAKER_VPMARGIN 0.2, SPEAKER_VFRIC_ADD 0.83, SPEAKER_H_ADD
0.75). Defaults unchanged until the user's ear. Next by the atlas: the oral closing approach (last 30 ms), the back
vowels' A2 (ow, uw postures), the s / sh spectrum, f / v, closures / bursts.
