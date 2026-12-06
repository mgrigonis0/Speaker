# d103: timbre in detail (partials, noise between them, joins in time)

**Question.** The user 20:57: "5 bands ... is very averaged, not precise ... see very in depth how the timbres are
constructed." How do ours differ from the real singers partial by partial and millisecond by millisecond?

**Prediction.** The man's missing air (d102) is in the partials above ~3.5 kHz; the joins differ in timing.

**Mechanism.** `d103_fine.py` (2048-point FFT, 10 ms hop, the same frame classes as d102b): held vowels' spectrum at
1/12 octave; each partial's level (peak within +-3 % of k x f0) and the noise floor between partials, by frequency at
1/6 octave; 1/6-octave spectra every 10 ms from 100 ms before to 200 ms after each voicing onset (consonant -> vowel) and
200 ms before to 100 ms after each offset, relative to the held vowel next to it. Real: LM-SSD 4F, 1M, 2M, AlbumDB (10
takes each; 1,293-1,928 onsets per singer); ours: the 16 suite lines at the real singers' pitch (75-81 onsets).
`d103_fig.py` -> `fig_timbre.png`.

**Tunnel check.** 1. Both voices' timbre and joins. 2. Partials, noise, onsets, offsets. 3. Real singers singing words.
4. Every held vowel and join. 5. "very averaged, not precise".

**Evidence** (`fine_real.npz`, `fine_ours.npz`):
- His partials (dB re the voiced total), ours vs the median real man: 4 kHz -54 vs -45, 5.1 kHz -62 vs -57, 6.5 kHz -65
  vs -58; below 3.2 kHz inside the real men's spread. Her partials 1-2.5 kHz 4-9 dB above 4F's (2 kHz -29 vs -38).
- Harmonics-to-noise (partial minus the floor between partials): ours higher by 4-10 dB at 0.8-2.5 kHz in both voices
  (him 1 kHz 42.5 vs 31.9 dB; her 1 kHz 37.4 vs 31.0): our voices are cleaner than real singing.
- Consonant -> vowel, 1-4 kHz re the held vowel: at +20 ms ours -15.6 (him) / -13.0 (her) vs real -2.7 / -2.1; at +50
  ms -7.5 / -6.0 vs ~0; ours reach the vowel ~60-80 ms after voicing starts, real ~30-40 ms. 40 ms before voicing (the
  consonant itself) ours -30 / -40 vs real -21 / -19.
- Vowel -> consonant: 10 ms after voicing stops, 1-4 kHz ours -32 / -36 vs -19 / -21: our consonants are 10-15 dB too
  quiet in the band that carries their identity.

**Reading.** Four specific differences, not one average: (1) our vowels swell in late after every consonant, (2) the
consonants around them are 10-15 dB too quiet at 1-4 kHz, (3) his partials above 3.5 kHz are 5-9 dB weak (the "muffle"),
hers are 4-9 dB strong at 1-2.5 kHz, (4) both are too clean between partials at 0.8-2.5 kHz. One real woman only.

**Heard.** Not a listening item (a measure). Figure: `fig_timbre.png`.

**Trace.** `d103_fine.py real / ours`; `d103_fig.py`.

**Superseded (user, 2026-12-07):** pooled averages over whole recordings and different material smear what changes. Replaced by the over-time, same-material procedure in the Sshaper RULEBOOK; findings here are not used until that comparison confirms them.
