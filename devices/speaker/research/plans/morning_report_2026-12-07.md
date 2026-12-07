# Morning report, overnight run 2026-12-07

**Done:** Aims 1-4 of `overnight_2026-12-07.md`. No default changed overnight. The gate is green and everything is
pushed.

## What the Row bench found (d108)

Ours sang VocalSet's "Row, row, row your boat" in each of the 20 real singers' keys and tempos, and was measured exactly
like them.

- **The biggest gaps are in the joins and consonant timing, not the vowel colour.**
  - Our b / d / g are long, silent closures: no low voicing, so they sound voiceless.
  - The vowel after them takes 50-100 ms to arrive; real singers take 10-25 ms.
  - The vowel before them starts fading 50-95 ms early.
  - Our l, m and r last about twice as long as real.
- **Clarity (Whisper, words right).** Real singers 1.00. Ours 0.56 (man) and 0.33 (woman).
  Typical slips: "but a dream" → "pep-pe-brim" / "better Breen"; "row" → "roll"; "down" → "bound".

## Waiting for the user's ear (one pair each: man then woman, same notes)

1. **Flap across words** (`listen_flap_B.wav` against `listen_A_today.wav`). The t of "but a" is sung as a quick voiced
   tap, as real singers do.
   - Whisper: man 0.56 → 0.61, woman 0.33 → 0.44.
   - New option `SPEAKER_FLAPX`, off until approved.
2. **Voicing held through b / d / g** (`listen_voicing_B.wav` against `listen_A_today.wav`). The cheeks and throat give
   a little more during the closure, so the voice keeps sounding.
   - The share of d that is voiced moves into the real range: man 0.35 → 0.53 (real 0.60), woman 0.07 → 0.33 (real 0.38).
   - Measures outside the real middle half: 135 → 129. Whisper man 0.56 → 0.61.
   - Change: `V2_EXP` 3 → 4.5 (him; it was chosen by ear on the row line before) and `V2_EXP_F` 10 (her).

## Traced, not ready to hear yet (d109)

- **Her weak, low ring.** Her "ee" is narrowed to 0.10 cm² at the palate (his: 0.42). The air's friction in that slit
  widens her upper resonances to about 550-600 Hz, so the ring smears. Next: refit her front vowels with a minimum
  opening, aiming at the published female F2 / F3 (about 2700 / 3420 Hz).
- **His dull "oo".** His tube has an extra resonance at about 1.6 kHz where men's /u/ has its third at about 2240 Hz.
  A refit with F3 only moved it to 1.65-1.9 kHz (−23 → −20 dB). Next: put the engine itself in the fit loop for F3, or
  find which cavity makes the 1.6 kHz resonance.
- **Rejected:** a faster vowel movement (`SPEAKER_VVIN` 0.16) made 157 measures worse and her clarity collapsed.
  The late vowel after b / d / g is not the tongue's speed. Next suspect: the release itself.

## Suggested next after the ear

Bring in whichever of the two pairs is approved. Then:
- the release after b / d / g (the late vowel);
- the l / m / r lengths;
- her front-vowel refit;
- his oo.
