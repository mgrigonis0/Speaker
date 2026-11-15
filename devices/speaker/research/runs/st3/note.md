# st3 — fast-mode step 3: fricatives, levels (Opus 5.5, 2026-11-15 03:10-03:50)

**Question.** Why are the fricatives the bench's worst class, and does re-fitting their noise make them heard?

**Prediction.** (Fast mode: the user's ear decides.) The atlas levels of s / sh / f / th within a few dB of the men's after
the jet gains are fitted; nothing else on the bench worse by ~1 dB.

**Reading.** Atlas as built (dB re vowels / distance, men p90): s −50/−40/−47 vs −34 (11.6 / 8.8), f −59 (floor) vs −41
(15.2 / 9.1), th −50 vs −41, sh −34/−29/−32 vs −28 (11.3 / 7.3), z 13.0. Faults found: (1) both noise gains were the old
engine's, never re-fitted in v2; (2) **f had no working source**: the lip tube is four equal 0.1 cm² cells and the source
went to the first, 1 cm inside the tube; even at 40× gain it did not radiate. Changes (all `v2.py`, defaults as built):
`V2_JET` 0.19 → 0.6, `V2_JAQ` 0.10 → 0.8, `V2_JLAB` (new; the lip-edge free-jet gain, blended in by the lip opening's
narrowness, `sql` at the lip radiation edge — a first switch-form added ~10 clicks in the song: 32 vs 22 without it;
blended: 31, as built 35), `V2_NOISE_HI` (new switch, the noise band's upper edge; default 10 kHz unchanged: lowering it
does not give s its peak). After: s 7.9, f 7.2, sh 8.9 (≈ 6 dB loud), z 10.7, t 9.7, k 8.8 (p90 11.3); th, v, dh, p, h
unchanged. Bench `runs/st3_m` against `s4c_m` (step 2 included): fricative −2.43 dB (gap +6.4 → +4.0), f −8.25, s −2.92,
t −1.26, d −0.98; k +0.78; 0 non-finite.

**The spectrum is wrong (the debt this step leaves).** Band levels re the vowel (dB; 1-4 / 4-8 / 8-12 / 12-20 kHz):
men's s −36.7 / −22.8 / −26.8 / −37.6, ours −38.2 / −31.6 / −20.4 / −14.3; men's sh −17.9 / −20.9 / −29.4 / −43.4,
ours −21.6 / −15.0 / −3.8 / −5.3; men's f −37.5 / −39.6 / −39.7 / −44.5, ours −45.5 / −30.5 / −26.1 / −27.9. Our s and sh
have no front-cavity peak: the noise is injected at the teeth edge and radiated, rising with frequency; a lower noise band
flattens s but gives no peak. The fitted levels (0.1-8 kHz) therefore put far too much above 8 kHz: the song's loudest
peaks are now s / sh (the whole song 8 dB lower at one gain). **The user (03:33): "a bit better", "a bit clicky", "the S's
quiet down the vowel hum".** Kept (into `body.json`); the front cavity's shaping of the noise is the next fricative job
(design: where the source sits relative to the constriction exit, the obstacle and the front cavity; Shadle 1985, Stevens
1998).

- Map: 11 (the jet gains re-fitted; f's source at the lip edge; the spectrum's debt), a discovery line.
