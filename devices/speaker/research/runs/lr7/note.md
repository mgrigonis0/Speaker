# lr7: her clarity, the "squeak", her vowels again (2026-12-10 night)

**Question.** User 2026-12-10 00:08: "now the clarity on man Is htere, but woman doesnt match clarity", and in the lr6
vowel files "the vowels pitch bend weirdly a bit". What does she lack against the real women, and what bends?

**Prediction.** As for the man (lr4), her 2.5-4.5 kHz is short, from where her piriform fossae open.

**Tunnel check.** 1. The woman. 2. Long-term spectrum, per-vowel 2.5-4.5 kHz re 0-1 kHz, noise share, the folds' own
cycle rate. 3. VocalSet Row, 9 women (CC BY 4.0). 4. Today's defaults (2026-12-10a) on the Row bench (d108, tag lr7).
5. "clarity", "pitch bend weirdly".

**Mechanism.**
- `ltas_her.py` (lr2's measure), `paired.py` (singer by singer), `noise.py` (WORLD aperiodicity by band), `spec.py`
  (`fig_spec.png`), `tilt.py` (per vowel, paired).
- `V2_PIRI_X` (her piriform fossae's opening height; his is `V2_PIRI_X_M`, so this moves only her).
- New, off: `SPEAKER_ZH_ADD_F` (her zh's adduction along the voice axis).

**Evidence.**
- Long-term spectrum and resonance contrast do not show it (contrast ours 3.04, real 2.52 [1.67 2.73]); paired by
  singer the bands alternate +-6 dB, the comb of the sung harmonics (ours hold their pitch more steadily). Breath noise
  matches by band (aperiodicity 0-1 / 1-2 / 2-4 / 4-6 kHz: real -49.9 / -39.4 / -21.5 / -12.7, ours -49.5 / -38.6 /
  -20.4 / -13.0).
- The spectrograms do (`fig_spec.png`): the real women's back vowels carry harmonics to 4-4.5 kHz; hers fade above
  1.5 kHz.
- Per vowel, 2.5-4.5 kHz re 0-1 kHz, ours minus real (median of 9 paired):

| pockets | row | row | row | your | boat | gen | ly | down | the | stream |
|---|---|---|---|---|---|---|---|---|---|---|
| 1.5 cm | -3.8 | -4.6 | -3.7 | -7.5 | -6.8 | +3.4 | -5.6 | -7.1 | -8.5 | +2.3 |
| 2.0 (today) | -2.0 | -2.9 | -1.8 | -6.9 | -4.3 | +1.4 | -5.2 | -8.3 | -9.8 | +2.3 |
| 2.5 | +0.9 | +0.3 | +1.8 | -2.4 | +0.5 | +2.1 | -4.3 | -6.4 | -1.7 | +2.6 |
| 3.0 | +6.6 | +5.8 | +6.8 | +3.8 | +8.1 | +3.8 | -3.4 | -5.2 | +2.2 | +3.3 |

- The "squeak" in "gently"'s j (WORLD harvest: +6 to +14 st after the d's release) is not in her folds: their own
  cycles (glottal area, `ag`) run 244-250 Hz through the whole zh, with one irregular cycle at the release, at zh
  adduction 0.86 (harvest +8.8 st) and 0.90 (harvest +0.2 st) alike. The tracker misreads the release noise; the
  real women's 2.6 st median (up to 14.4) is the same artefact. `SPEAKER_ZH_ADD_F` stays off; the squeak ladder was
  built and withdrawn before sending.
- The bend the user heard in lr6's vowel files: the full stops fix's +2.3 st scoop into "down" (lr6), absent at the
  chosen 1/3 step.

**Reading.** Her lack of clarity is the man's lr4 fault: her piriform fossae open too low and empty 2.5-4.5 kHz in the
back and open vowels. At 2.5 cm (his chosen value too) all but "down" and "ly" come within 2.5 dB of the women.

**Heard.** User 2026-12-10 08:47, blind:
- Clarity: "woman clrity C I think" (C = today, 2.0 cm). No change; her fossae stay at 2.0 (the man's moved to 2.5).
- Vowels (fossae 2.5 in all four): "I can only pick B because Its the only one that doesnt have those little level
  cuts" (B = today, no learned vowels). LEARNV stays off. Measured afterwards: the one closure that grows with the
  learned step is the j of "gently", quiet 90 ms today -> 100 / 120 / 120 ms at K 0.33 / 0.67 / 1.0 (real women 75);
  the learned eh after it opens late. Nothing else differs by more than 3 dB.

**Trace.** d108 bench tags lr7, lr7p15, lr7p25, lr7p30; `/tmp/ag_probe.py` (copied below as `ag_probe.py`);
`ladder.py clarity|vowels`.
