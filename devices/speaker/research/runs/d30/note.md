# d30 — P11 default; "sweet" in the lines; the w's shape (Opus 5.5, 2026-11-19 evening, long run)

**Question.** P11 is the only "sweet" the user heard moving away from "sleet" (word alone; "she sells sweet wine"), not the
"sweet"s of "sweet swans swim in sweet wine". What differs, and what is still l-like?

**Prediction.** The line tokens differ in timing (shorter notes, compressed w) or context.

**Reading.**
- P11 made the default (HANDOFF 54), gate re-recorded.
- `d30_tokens.py`: the word "sweet" and the line's first "sweet" are the same on every d29 cue (s 177 / w 48 ms both,
  s end 3705 / 3692 Hz, w F2 1059 / 1052, P(l) 0.29 / 0.28) and look the same in the spectrogram. No acoustic reason
  found for the different verdicts; treated as "P11 almost there" everywhere.
- Level through s -> w -> vowel (`d30_lvl.py`, re the vowel's middle, from the w's start): sung men s + w (n 19)
  -25.9 / -1.8 / +0.3 / 0.0 dB at 0 / 20 / 40 / 60 ms; spoken (n 82) -22.8 / -25.4 / -6.7 / -0.4 (devoiced w).
  P11 -17.8 / +2.6 / +1.3 / +1.4: the voiced w is as loud as the vowel at once.
- s centroid first / last 40 ms: sung men s + w 5472 / 4284, s + vowel 5417 / 5288; spoken s + w 4668 / 3688.
  P11 5362 / 3705 (starts like the singers, ends like the speakers).
- **The w's shape** (`scratch/w_shape.py`): every fitted w (w_lib .. w_prot11) reaches the men's w F1-F3 with the lower
  pharynx pinched to 0.14-0.19 cm^2 (~3 cm above the glottis), the mouth wider than /u/'s and a narrowing behind the
  teeth: a retracted root with a front narrowing, a dark-l-like tongue. Our uu has 0.56-0.70 there. Three formants do
  not fix one shape; the fit bought F1 by pinching the pharynx while narrowing the lips for F2.
- `d30_wu.py`: w refitted as the glide of /u/ (Ladefoged; Stevens 1998), the tongue's prior centred on our uu, lower
  pharynx no narrower than uu's (WU_OPEN). Results: `w_u6o` F 339 / 807 / 2245, lips 0.19 cm^2, protrusion 1.17 cm, a
  u-like tube; with lips >= 0.35 the tongue goes 3 sd from uu (`w_u6ol35`), with >= 0.5 F2 stays 1044 (`w_u6ol50`).
  With our uu (F2 1249) a w at F2 800 needs lips ~0.2 cm^2 (the textbook w range 0.1-0.2).
- With w_u6o the s lost its darkening (narrowing lips during the s raise it): `SPEAKER_LIPAHEAD=3` (new): protrusion
  leads from the cluster's first consonant, the opening narrows with the w's own gesture (Perkell 1986). s end 3628.
- `SPEAKER_W_KEY` (new, experiments): any fitted w by its g_cons.json key. `SPEAKER_WCOART` is off in U (its 0.2 was
  calibrated on the old w; on w_u6o it broke the w).

**Result: set U** (`sets/U.env` on top of the P11 defaults: `SPEAKER_W_KEY=w_u6o SPEAKER_LIPAHEAD=3 SPEAKER_WCOART=0`).
- "sweet": level -28.3 / -0.7 / -1.0 / +0.4 dB (sung men -25.9 / -1.8 / +0.3 / 0.0), s 5362 -> 3628 Hz. In the
  spectrogram the w is a quiet low stretch with faint upper formants and a slow F2 rise, like NUS SAMF's sung "sweet";
  P11's w already had strong upper formants at F2 1000-1200.
- Bench 2.81 (P11 2.76): the w's get worse, 2.95 -> 3.94 (n 6): word-initial w 8-16 dB too quiet (wine -19, walk -14,
  way -11 vs men -1 .. -8). The engine renders a sonorant through 0.19 cm^2 lips too quietly, or our uu is too front
  (F2 1249) so the lips must do too much: open, for the w's own run.
- d29_swsl's formant numbers are not valid for U (the tracker misses the weak F2 of the narrow-lipped w).
- Listening (sent 2026-11-19 ~18:55): `renders/d30/listen/{sweet,sells,sw,wr}_P11_then_U.mp3`.
- Map: none (defaults P11, HANDOFF 54); U waits for the ear (HANDOFF 55).
