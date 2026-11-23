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
