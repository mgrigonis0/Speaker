# d39 — the click on the h, the z of "words", sonorants that follow the note, the vowel through the consonant (2026-11-23 12:38-, Opus 5.5)

**Question.** The user heard clicks in d38's C files, one on the h ("Mary had"), and "words" sung as "wirth". What makes
them, measured against the singers, and which modelled changes remove them? Then the d38 proposal steps 3-4 (sonorant
holds that follow the note; the vowel moving through the consonant), each a switch, default off.

**Prediction.** The click comes from d38's new switches (F0SHAPE's fast pitch moves, VPSON's velum) near the h.

**Reading.** The prediction was wrong: the click is the h itself and is in A (defaults) as much as in B / C.

## 1. The click on the h (`d39_hsing.py`, `d39_hours.py`, `d39_hvoice.py`)
- A click meter: the strongest single excitation (LPC residual peak, 3 ms) within 20 ms of the h -> vowel boundary over
  the 75th percentile of the vowel's own pulse peaks. Over our renders the one outlier beyond the boundary was 1.063 s in
  "Mary had" (x5.3-5.7 in A, B and C alike). The d38 switches add nothing measurable.
- Singers (NUS-48E sung, h before a vowel, n 539): h noise above 1.5 kHz -10.7 dB re the vowel's (IQR -14.4..-6.6),
  flat across the h (quarters -12.8 / -11.2 / -10.8 / -10.1), broadband -14.0 dB; click meter median 1.38 (p90 4.9);
  an h after a voiced sound is voiced throughout (n 8: share 1.00), after a pause about half (n 527: 0.45).
- Ours (men, 10 lines with h, n 11): voiced share 0.00, broadband -6.4 dB, high band +9.4 rising to +12.7 at the end,
  click 6.25. Three causes, traced (glottal area, flow, Ps / Pt):
  1. **The turbulent excess V2_GJT 8 (d34) is stale.** It was fitted on the old folds to a 3-context mean of the aspiration
     after p t k; with the geometric glottis (d36) the same law puts a-C-a aspiration at -3.4 / -3.2 dB (t / k; men -22.4 /
     -16.9) while i-C-i / u-C-u stay near the men: the fit's mean hid a 20 dB context spread. V2_GJT 0: p / t / k after a
     -15.4 / -15.7 / -17.2, after i -22.1 / -21.7 / -23.9, after u -22.9 / -22.8 / -23.0 (men -18.0 / -22.4 / -16.9):
     spread ~7 dB, mean error -1.4 dB. h broadband -16.4 (men -14).
  2. **The h opened the glottis like an s or a t** (adduction 0.35 = rest area 0.40 cm^2): the geometric glottis's
     threshold (PTH0 + PTHX x gap) stops the folds and the h is a silent open glottis followed by a re-attack. Singers sing
     h between voiced sounds as breathy voice (Frokjaer-Jensen: h's aperture is smaller, the voice ripple kept). One
     number fitted, SPEAKER_H_ADD 0.9, to the voicing share: ours after a sound 0.81 (singers 1.00), overall 0.43 (0.45).
  3. **The tongue held the previous vowel through the h** ("Mary had": /i/'s 0.147 cm^2 palatal constriction until the
     h's last 20 ms): 4.5 cmH2O built behind it, flow 400 -> 700 cm^3/s when the tongue dropped, a stop-like release.
     SPEAKER_VINPHASE=h: the vowel's hand-over starts with the h's glottal gesture (h has no oral gesture; in-phase onsets).
- All three (V2_GJT 0, SPEAKER_H_ADD 0.9, SPEAKER_VINPHASE h), men: voiced 0.43 (after a sound 0.81), broadband -11.4,
  high band quarters -4.3 / -3.6 / -3.2 / -2.1 (flat; the level offset is the vowel's own dark high band, -24 vs the
  singers' -15 re broadband: the "muffled" item), click 1.08. Soprano: high band -13.0 / -10.6 / -10.1 / -9.0 (singers
  -12.8 / -11.2 / -10.8 / -10.1), click 1.02, voiced 1.00.
- Word accuracy (22 lines, men, clipped Whisper): defaults D39A 0.506, h set D39H 0.527 (noise ~+-0.04). Smooth meter: below.
- Tried and set aside: V2_GEO_PTHX 4 / 2 alone (the threshold slope; Titze 1988 with real fold thickness gives ~1.9
  cmH2O per 0.1 mm, our 1.6 is in line): no voicing, because the onset hysteresis and the h's large opening dominate.

## 2. "words" heard as "wirth" (`d39_coda.py`)
- The vowel is right: mid-vowel F1 / F2 / F3 445 / 1370 / 2000 Hz (the singers' er 439 / 1371 / 2013). The ending is not.
- Singers' word-final z (NUS, n 107): 82 ms, -11.2 dB re vowel, hiss (3-8 kHz) -20.4 dB, voiced share 0.55. Ours (5 z):
  hiss -35 dB (in "words" -41), voiced 1.00, -8.9 dB: a vowel-like z without hiss.
- SPEAKER_VFRIC_ADD (d34's switch: a slight glottal opening for frication, Stevens 1998) failed in d34 because the old
  folds stopped; the geometric folds go breathy. Scan 0.95 / 0.92 / 0.9 / 0.8: 0.92 -> hiss -23 dB, voiced 0.36 (within
  the singers' IQRs). Their v is fully voiced (n 233: 1.00, hiss -36.7, ours already -35), so v keeps its adduction:
  new SPEAKER_VFRIC_SET (default all four as before; candidate Z,ZH).
- In "words" itself the z stays weak (hiss -27): the k of "can" raises the tongue body during the z and the overlays
  blend into a 0.002 cm^2 alveolar channel (the z target is 0.07, as s). Gesture blending (d38 research §5): open.
- SPEAKER_HOMORG (d / t released straight into a z / s, as the affricate rule): no gain here (the d's closure then
  covers the short z); left off.

## 3. Clicks after the h fix, and the homorganic rule (`SPEAKER_HOMORG`)
- The click meter on the listening lines (men + soprano, "words", "Mary had", "Happy birthday", "Home home on the range"):
  A 32 flags. Two more sources, both in A: "antelope play" released the first p into a 40 ms gap (x16-26, both voices),
  and "words" had a near-closure inside the z (the d's slow falling tail laid on last, the closures-last order of M11).
- HOMORG now: (a) two stops on one articulator in a row are ONE closure, released once (the second's phone); (b) d / t
  hold to a following z / s and hand the tongue tip over to it (R26's minimum-jerk hand-over, only for stop -> own
  fricative). The general R26 hand-over (`SPEAKER_CLUSTER`) also took n -> t ("antelope") and clicked there: not used.
- "words" z with HOMORG: hiss -23 dB (singers -20.4; before -41), d closure kept and released into the z's 0.077 cm^2.
- Listening lines (8 lines, click flags x > 4): A 32, C 36, D 3 (all at the men's "Happy" p release, 0.72 s, flagged in A
  too: possibly just a strong p burst), E 0.

## 4. Sonorants that follow the note (`SPEAKER_SONHOLD`) and l in clusters (`SPEAKER_LCLUS`)
- SONHOLD: hold + b (V - V_ref) per class, (b, V_ref) from d38 cdur.txt (V = the syllable's vowel length from the base
  holds). At the suite's notes (~0.35 s) +-5-16 ms; at doubled notes l 104 -> 120, y 82 -> 110, coda n 109 -> 150,
  coda r 0 -> 55 ms.
- LCLUS 0.70 (sl / bl / fl / pl l 54-86 ms vs 114 alone, n 104): built, off, not in the candidate. In the suite's one case
  ("its fleece") our l is already 34 ms (singers 78): MAX_CONS (0.5 of a note, hand-picked) squeezes "ts fl" far harder
  than singers do; that compression, not the l, is the error there. Next item.

## 5. The vowel through the consonant (`SPEAKER_VINPHASE=all`, `SPEAKER_VVIN` 0.28)
- One minimum-jerk vowel move starting with the onset's approach (EMA time) and lasting 0.28 s, fitted to d38 vvshare's
  stop row (singers 0.15-0.23 / 0.70 / 0.95 at C start / release / +50 ms). human_bench.timeline_from now marks onsets
  (the consonants since the previous vowel; the last one) so the token-matched check sees the switch.
- Token-matched (d39_vvours, 4 phrases x 14 men): stops his 0.30 / 0.92 / 0.95, ours 0.03 / 0.49 / 1.09 -> 0.26 / 0.58 /
  1.03; nasals his 0.22 / 0.66 / 0.95, ours 0.00 / 0.37 / 0.90 -> 0.19 / 0.69 / 0.88.

## 6. Whole-set checks (22 lines, men; `asr_suite.py`, `asr_lp.py`)
| set | what | smooth meter (nats / token, vs A) | Whisper clipped |
|---|---|---|---|
| D39A | defaults | -2.902 | 0.506 |
| D39H | V2_GJT 0, H_ADD 0.9, VINPHASE h | +0.042 | 0.527 |
| D39G | H + VFRIC 0.92 (Z,ZH) + SONHOLD + HOMORG | **+0.065** | 0.516 |
| D39F | G + VINPHASE all | +0.014 | 0.540 |
| D39N | F without HOMORG | -0.010 | 0.541 |
- G per line: "Mary had a little lamb" +1.14, "words" (n5) +0.41, "Home home" +0.38, "quick brown fox" +0.33; worse "sweet
  swans" -0.32, "moon" -0.29, "Silent night holy night" -0.28, "Happy birthday" -0.17 (moon / m7 already in H).
- VINPHASE all matches the singers token for token (section 5) but costs ~0.05 on the smooth meter ("She sells sweet
  wine" -0.46 only with it); Whisper goes the other way (noise). For the ear: listening D vs E.
- Gate passes (all new switches default off). Defaults unchanged: the user's ear decides (sets/D39.env = the E set; D = the
  same with SPEAKER_VINPHASE=h).

## 7. Listening and reading
`renders/listen_d39/{words,mary,happy,home}_{men,soprano}_A_C_D_E.mp3`: A defaults | C d38's switches | D C + d39 (h fix,
z opening, sonorant holds, homorganic) | E D + the vowel in-phase with every onset.
**Reading:** the click on the h was the h itself, not d38's switches: a stale turbulence fit (d34, before the geometric
glottis), an h that opened like an s, and a tongue that held the previous vowel through it. "Wirth" was the z without hiss
(and a d tail squeezing it). Each fix is a named physical cause with a measured singer target; everything is a switch.
Open: vowel brightness (section 8: men ~3.6 dB dark above 1.5 kHz, ah / aw ~6; the -24 vs -15 in section 1 was the
vowel right after an h, not vowels in general); MAX_CONS cluster compression ("its fleece" l 34 ms vs 78); gesture blending across articulators (k's body during
z); w after stops (tw 55 vs sw 119 ms: conflicting); the singers' h before a pause voiced only half the time (ours: the
soprano voices all of them).

## 8. Lead measured, not built: vowel brightness (`d39_vtilt.py`)
Level 1.5-8 kHz re broadband, the vowel's middle 40 %, vowels > 0.15 s. NUS men (n 3823): -15.5 dB (ah -16.4, iy -12.9,
eh -11.1, ow -23.4, uw -24.8, aa -17.7, er -17.6, aw -17.5). Ours, men (12 lines, n 104): -19.1 (ah -22.1, ii -16.9,
ih -14.7, ae -15.2, aa -20.5, ow -25..-30, aw -23.9, eh -13.7, uu -27.8, er -19.2): ~3.6 dB darker, most on ah / aw
(~6 dB), least on er / ih / eh (1.6-2.6). NUS women -13.6; our soprano (+15 st) -8.5 (brighter; pitch-confounded: she
sings far higher than the NUS women). d36 found the man's held /a/ at the singers' A1-A3 (21.6 vs 24-25): reconcile the
two measures (held vowel vs sung line, A3 vs the whole 1.5-8 kHz band) before building anything on "muffled".

## 9. The consonant cap (`SPEAKER_MAXCONS`), and clicks over all 22 lines (`d39_click.py`)
- Singers (d39 cshare.txt, NUS sung, consonants between two vowels, n 1840): on 0.2-0.4 s vowel-to-vowel intervals the
  consonants take a median 0.41-0.45 and p90 0.74-0.75 of it; clusters there are not compressed (time / sum of singles
  0.95-1.20), only below 0.2 s (0.74). Ours: a hand-picked cap 0.5 of the note, all consonants scaled in proportion
  ("its fleece" t s f l -> l 34 ms; singers' fl l 78).
- SPEAKER_MAXCONS 0.74 (the p90): "its fleece" s 58 -> 86, f 43 -> 64, l 34 -> 50 ms. Suite D39GM (G + 0.74): smooth
  -2.938 (G -2.837), Whisper 0.539 (G 0.516); per line vs G: sweet swans +0.59, row +0.39, but Bright summer fields
  -1.13, She sells -0.90. Mixed: a single cap moves whole clusters and takes the time from the vowels; singers time each
  consonant differently (clusters.txt: s keeps its length, the l / r after an obstruent shrinks). Off, not in the
  candidate. Next form: per-consonant cluster timing from clusters.txt, not a cap.
- Click events over the 22 suite lines (d39_click.py; flags within 15 ms = one event): A 24, G 6, F 6, GM 6. G's six sit
  on stop / affricate releases (k "chariot", k "twinkle", t "let", p "Happy", dZ "jingle" x2): plausibly real bursts.
- Reconciled (d39_vtilt.py bands / formants, men, NUS vs ours): not a source tilt. Octave bands re the loudest, ours - men:
  ah 1 / 2 / 4 kHz -9.9 / -8.2 / -5.2, eh -5.9 / -4.4 / -5.5, iy 2 / 4 kHz -5.0 / -3.7; aa (d36's held /a/) within 2 dB;
  above ~5.7 kHz ours is louder (+1.3..+6.6). Formants F1 / F2 / F3, men vs ours: ah 602 / 1337 / 2566 vs 481 / 1282 /
  2394; eh 608 / 1647 / 2539 vs 529 / 1556 / 2263; iy 367 / 2158 / 2627 vs 297 / 1903 / 2516; aa 680 / 1225 / 2557 vs
  604 / 1134 / 2449. Every formant lower (F3 -4..-11 %: a tract ~7 % longer than these singers'), and ah / eh more closed
  (F1 -20 / -13 %): the missing 1-4 kHz energy. A voice-colour choice as much as clarity (the NUS men are one group of
  singers): for the user before any change. The ah posture (F1) is the clearer error.
