# d48 — "its fleece" artifact, "hong hong ong the ring" (2026-11-28 03:24-, Opus 5.5)

**User (01:54, 03:24):** "B is better, but only by a tiny bit. 'it(here's, not a click, but like a fast high pitched
artifact)s fleece was white as snow. still hearing hong hong ong the ring in home men A B" -> "go, be proper about it,
dont be stingy on needed research".

**Question.** (1) What is the fast high-pitched artifact in "its fleece", and which model makes it? (2) Why do "home
home on the range" read as "hong hong ong the ring", measured against the singers?

**Prediction.** (1) A jet tone at the t -> s release (the gap narrowing through every size). (2) The nose model: the
closed mouth's side branch puts the m / n zero in the wrong place, so m and n sound velar.
(1) Wrong place: the artifact is the f, a lip tube ringing near 10 kHz. (2) Partly: the nasal place is heard right
by a phone recognizer; the measured faults are the "o" glide's end, the murmur's spectral balance (sinuses rigid),
the release.

## 1. "its fleece": the f's lip tube (`SPEAKER_LDGEOM`, refit `V2_JLAB`)
- Located (`d48_its.py`, engine traces): not the t, not the s. At the s -> f hand-over a narrow peak sweeps 12.9 ->
  8.8 kHz over ~30 ms; the f itself is bright: 6-11 / 11-16 kHz re its 2-6 kHz +17.5 / +11.7 dB (NUS men +0.1 / -4.0,
  GTSinger +5.7 / +2.3), centroid 10.4 kHz (singers 6.7; Jongman et al. 2000 f mean 5.1 kHz, "flat, no dominating
  peak"). It is identical in D43C ... D47B: an old fault (the user's "harsh short hiss" of d43 / d44).
- Cause: the plan made f by narrowing the whole 1.47 cm lip tube in front of the incisors to 0.1 cm^2 — a 1.2 cm
  narrow channel ringing near 10 kHz. The source is not it: VTL's f source (Birkholz 2014: 6 kHz low-passed noise,
  0.15 cm past the constriction) is ours (SRC_LAB), and VTL's f renders flat (6-11 / 11-16 kHz -1.9 / -12.6 dB,
  centroid 5.1 kHz). VTL's labiodental geometry (JD3 "ll-dental-fricative"): lip protrusion -0.36 / -0.17, jaw back,
  the lip opening 0.16-0.31 cm in front of the incisors, the 0.15 cm^2 constriction ~0.5 cm long at the opening.
- Model: the f / v target also retracts the lips (g_cons, x[8]) so that the lip tube in front of the incisors is
  SPEAKER_LDGEOM cm long (0.5: VTL's constriction length); the gesture's envelope carries it. The shorter channel
  resists less: the lip-edge jet's gain refitted on sung a-f-a (d42_fricfit) to the singers' level: V2_JLAB 3.2 -> 1.5.
- a-C-a (d42_fricfit): f level re singers +8.1 -> +0.7 dB, bands (1-2 ... 11-16 kHz) -4.7..+14.3 -> -3.0..+3.4,
  centroid 10.4 -> 5.6 kHz; fricative-band rms 5.69 -> 4.05. "its fleece": 11-16 kHz re 2-6 kHz +8.5 -> -1.2 dB,
  the 9-20 kHz ring gone. 22 lines (D48F): f -23.2 dB re vowel (singers -24..-25; was -16.6), 6-11 / 11-16 kHz -3.2 /
  -8.7; Whisper 0.645 (D47A 0.655), smooth -2.685 (-2.680), clicks 5 (5): level.
- v: its 2-6 kHz noise now at the singers' (-35.8 dB re vowel; singers -32..-35; was -46) but it was and stays too
  loud overall (-3.9 -> -2.5 dB; singers -7..-14): open.

## 2. "home home on the range": what is measured
- **Which nasal is heard** (`d48_phones.py`: wav2vec2 lv-60 espeak phone recognizer, nasal phones in each labelled
  nasal's span). Singers (NUS / GTSinger men sung): m heard m 0.90 / 0.87, n heard n 0.92 / 0.63, ng heard ng 0.73 /
  0.40 (before k / g 0.89-0.95 / 0.64-0.81). Ours (D48F): m 0.84, n 0.97, ng 0.36 — **ng before k / g heard as n 100 %**
  ("twinkle", "jingle"): ours only, open. In "home home on the range" the m's and n's are heard right ("o l m h o",
  "l m ɑ", "ɑ n", "eɪ n") but an **l is heard before the m of "home"** (3 of 5 ow-m; never in the singers').
- **The vowel's end** (d40_vours on D48F vs the NUS men x 0.911, d40's size rule): ow's end F2 +101 Hz (toward ʌ),
  ey's end -125, iy -113; the rest within ~50 Hz. The singers' own "home" (NUS, 15 tokens) also falls ~950 -> 850 Hz at
  the end: the glide is theirs, its level ours.
- **Into and out of the nasal** (`d48_vn.py`, 1-4 kHz envelope): into it ours is MORE abrupt than the singers' (10-90 %
  32-50 ms vs 52-62) — a faster lip / tongue contact (the M11 / VTGT virtual target for nasals, Loefqvist 2005) is not
  indicated; out of it ours is slower (20 ms into the vowel -6..-9 dB vs -0.2..-2.8): open.
- **The murmur** (`d48_mbw.py`, `d48_ltas.py`, 400-1250 tokens per place): our first resonance is wide enough (B1
  192-228 Hz, singers 106-179) and the hum louder (50-400 Hz re the vowel +4..+5 dB, singers +0.6..+2.4). The singers'
  average murmur is smooth and flat 0.5-2.7 kHz for m, n and ng alike; ours has +10 dB at 0.5-1 kHz and -20..-30 dB
  dips at 1.1-1.6 kHz, place-independent (normalised by the vowels' own differences: +4..+7 / -5..-15 dB). Port area is
  physiological (MRI nasal vowels 0.7-1.9 cm^2, Demolin et al. 1998; ours 1.04). The nose's parts on sung V-N-V
  (`d48_nasfit.py`, band rms re the singers): today 8.89, sinuses' mucosa walls 8.34, sinuses off 7.73, half the
  nose's loss 8.41, the old map-10 nose 6.79: no nose variant removes the 0.5-1 kHz excess.
- **Sinus walls** (`V2_SINWALL`): VocalTractLab's sinuses have soft walls (Tube.cpp / TdsModel.cpp: mass 0, resistance
  6500, stiffness 100000 cgs over the cavity's sphere surface); ours were rigid. Ported: the hum 50-400 Hz re vowel
  +4..+5 -> +1.6..+2.3 dB (singers +0.6..+2.4).
- The m's oral pocket: our labial closure shuts all 1.6 cm of the lip tube (pocket 6.8 cm, zero ~1.29 kHz, n's 5.7-6.2
  cm); a front-only contact as VTL's moves the zero only 50-70 Hz in the frequency-domain model: not pursued.

## 3. The 22 lines (men)
| | D47A today | D48F f geometry | D48V + ow end refit | D48S F + sinus walls |
|---|---|---|---|---|
| Whisper word accuracy | 0.655 | 0.645 | 0.597 | 0.584 |
| smooth clarity, nats (better / worse lines) | -2.680 | -2.685 (1 / 2) | -2.748 (1 / 5) | -2.757 (3 / 8) |
| click events | 5 | 5 | 5 | 4 |
| m / n / ng heard right (phone recognizer) | | 0.84 / 0.97 / 0.36 | 0.84 / 0.97 / 0.36 | 0.68 / 0.91 / 0.55 |
- The ow refit (`SPEAKER_VFIT48`, a second engine-corrected d40 pass, S 0.911 kept) moves ow's end F2 to its target but
  costs exactly the ow lines ("Old MacDonald" -> "We'll let the bong-welb", "Home home" -> "So no longer"): rejected.
- The sinus walls bring the hum to the singers' but the recognizer hears m less as m and Whisper is mixed (n0 better, n2
  / m3 worse): for the ear only.

**Reading.** (1) The "its fleece" artifact is the f: a long, narrow lip tube rang near 10 kHz; the labiodental geometry
(the lip drawn under the incisors, VTL's) makes it flat, at the singers' level and shape, with clarity level. (2) The
nasals' place is heard right; what is ours alone is an l-like end of "o" before m, the murmur's rigid-sinus dips and
too-strong 0.5-1 kHz (not the nose's geometry), a slow release, and ng -> n. The two changes aimed at them that the
meters could check (ow end, sinus walls) do not raise clarity.

## 4. Listening
`renders/listen_d48/{mary,home,fields,london,clementine}_men_A_B_C.mp3`: A today | B the f (SPEAKER_LDGEOM 0.5, V2_JLAB
1.5) | C B + the sinus walls (V2_SINWALL 1). Defaults unchanged until the user's ear. Open: v too loud, the nasal
release, ng -> n, the murmur's 0.5-1 kHz excess.
