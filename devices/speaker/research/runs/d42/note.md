# d42 — harsh s / sh / h, the anTelope t (2026-11-24 05:30-, Opus 5.5)

**User (05:20-05:29):** "home soprano has click on antelope on T. S and C have these harsh shhh/ssss sounds, check
that. the organic attacks are indeed nice. But what you did to organic pitch tracking, it now sounds like its a really
bad singer, I dont want that." -> go (05:29): the trough + the organic attacks without the wander as default; the s / sh
harshness as a model of the noise source, checked against the singers; "also check the h letter, it has some of that
harshness too"; the t.

**Question.** Where do our s / sh / h differ from the singers' in spectrum and level, and what in the noise model makes
it; what is the click on the soprano's anTelope t?

**Prediction.** The jet source is too flat above its Strouhal corner (the first-order fall cancelled by the radiation's
+6 dB/oct): too much 8-16 kHz in s / sh / h; the t click is the release from digital silence.
(Partly right: the top excess is real for sh / h / the t burst, but s is mostly too LOUD; the click is the burst's
spectrum — its energy above 11 kHz — not the silence.)

## 0. Defaults (05:29 go)
SPEAKER_NVN 2 (the velum trough) and SPEAKER_ORGANIC with 11 values and SW 0 (attacks by step, no wander): body.json,
gate re-recorded, commit 44057e5.

## 1. The measure (`d42_fric.py`)
Per s / sh / z / f / th / h token (middle 60 %, >= 40 ms): band levels 1-2 / 2-4 / 4-6 / 6-8 / 8-11 / 11-16 kHz, the
peak and centroid, re the neighbouring vowel's broadband level (its middle 40 %). NUS-48E men sung (s n 497, sh 112,
f 260, h 255, z 61) vs ours (the 22 suite lines, events from the plan). Singers' read speech is within 3 dB of their
singing (s -10 vs -13), so this is not a sung-vs-spoken matter. Ours minus singers, today's defaults (D42A):

| | level | 1-2 | 2-4 | 4-6 | 6-8 | 8-11 | 11-16 kHz | centroid (singers) |
|---|---|---|---|---|---|---|---|---|
| s | +9.3 | +4 | +11 | +12 | +8 | +5 | +12 | 6657 (7041) |
| sh | +8.5 | +8 | +9 | +8 | +5 | +10 | +21 | 4864 (4160) |
| h | +0.3 | -2 | -1 | +10 | +7 | +13 | +12 | 4139 (2031) |
| z | -5.9 | -7 | -4 | -1 | -4 | -6 | +2 | 6719 (6631) |
| f | +10.6 | -1 | -3 | -4 | +2 | +16 | +15 | 10580 (6669) |

Vowels (`d42_vhi.py`, band levels re broadband, middle 40 %): ours - singers 0-1 / 1-2 / 2-4 / 4-6 / 6-8 / 8-11 /
11-16 kHz (22 lines) +0.3 / -3.6 / -2.5 / +2.6 / -1.6 / **+7.6 / +7.3**.

## 2. Why the s is loud: a stale calibration
C3's atlas check (`c3_try.py s`) rerun today: s 4-8 kHz -6.4 dB re the vowels (C3 had -14.8; men -15.8). Toggling each
later default: only `V2_GLOTTIS=mass` moves it (-12.0). At the same pressure (a-s-a, Ps 5.4-5.7 cmH2O) the s is the same
absolute level under both glottises (104.4 / 104.3 dB) and the vowel is 6.6 dB quieter under the geometric glottis
(d36) (MFDR 398 vs 508 L/s^2, AC flow 86 vs 98 cm^3/s rms). The jet gain V2_JET (C3) was set re the old glottis'
vowel. The s itself is physiological: 0.072 cm^2, drop 5.0 cmH2O, 200 cm^3/s, v ~2.8 m/s x 10. The geometric glottis'
MFDR is in Holmberg et al.'s (1988) normal male range. Not refitted here: V2_JET also sets the t / k bursts (fitted
in d37 after d36) and, through V2_GJET, the h. The h is at the singers' level, the bursts too — so it is not one
constant: the sustained s / sh are too loud for the same gain that gives right bursts and h.

## 3. Model: the sources' spectra above the corner
- **V2_OPOLE = k (new, off):** the oral jet's turbulence falls more steeply well above the Strouhal corner (Shadle
  1985's obstacle spectra; Stevens 1998 ch. 3): a second pole at k x fc. Fitted on a-C-a renders (`d42_fricfit.py`;
  s / sh / f / h x 3-4 vowels) to the singers' bands: rms over the fricative bands 9.3 (off) / 8.5 (k 8) / 7.75 (4) /
  7.5 (3) / 7.3 (2); k 2 dulls the s's 8-11 kHz to -5.7. Taken k = 3. A burst's corner is high (tiny d), so the bursts
  barely change.
- **V2_GWALL (d35, the glottal wall source's second pole) refitted 8 -> 1.4:** d35 chose 8 on three words with the old
  glottis and before H_ADD. The h's bands and the vowels' 8-16 kHz both come from this source: with the glottal noise
  off, a held /a/ loses 10-15 dB at 10-16 kHz. k 4 / 2 / 1.4 / 1: h centroid 2966 / 2386 / 2203 / 2036 (singers 2031);
  vowel 8-11 / 11-16 +5.7 +4.8 / +3.1 +1.6 / +1.6 0 / +0.8 -1.2, but 6-8 kHz -1.5 / -3.7 / -4.1 / -5.3. 1.4 taken.
- **V2_RADDIR = k (new, off): the listener's radiation.** The output is d/dt of the outflow (an on-axis point source,
  +6 dB/oct at every frequency). A piston of radius a radiates power ~ U^2 Re Z_rad: +6 dB/oct while ka << 1, flat once
  ka >> 1 (Morse; Flanagan 1972: the mouth as a piston in a sphere). Sung voices are strongly directional above ~4 kHz
  (Marshall & Meyer 1985; Monson, Hunter & Story 2012), so a microphone or a room hears about the power response. Model:
  d/dt U through a first-order low-pass at f_d = k sqrt(2) c / (2 pi a), a from the lip opening, sample by sample. With
  it GWALL refits to 2 (`V2_RADDIR=1 V2_OPOLE=3 V2_GWALL=2`: fricative rms 5.40, the best).

## 4. The click on the soprano's anTelope t
- Not the silence: the closure falls to digital silence (-63 dB re the vowel) in both voices, and the burst peak is
  -3.0 dB re the vowel rms (singers +4.7, d40). The burst's spectrum is the fault. The t release, 14 ms from 4 ms
  before (`V2_VOICE=1`, +15 st), band shares 0-2 / 2-6 / 6-11 / 11-16 / 16-22 kHz: -24.6 / -8.1 / -11.4 / **-3.1 /
  -5.5** dB; the waveform alternates sign sample to sample at its peak. NUS t before a vowel: women 0 / -20.5 / -32.4 /
  -42.2 / -54.8, men 0 / -19.9 / -33.2 / -47.5 / -58.7. Re the 2-6 kHz band, ours puts +5 dB at 11-16 kHz, singers -22.
  Ours (men) -1.5, singers -27.6: the same fault, quieter.
- Source: with the oral jets off (the glottal source kept), the release's top vanishes (-52 / -54 dB). The constriction
  cell is stable (no source flicker). After release the gap is ~0.08 cm^2 at ~3.7 m/s x 10 for ~5 ms: a short s-like
  jet at full pressure, corner ~1.5 kHz, radiated through the soprano's small front tube — a resonance near 14 kHz
  (the absolute spectrum peaks at 14 kHz, -20 dB, above the 4 kHz band's -24).
- OPOLE 3 takes the top down ~10 dB, RADDIR 1 + OPOLE 3 ~15 dB (soprano 4 / 7 / 11 / 14 / 17 kHz -28 / -44 / -41 /
  -38 / -45 dB). Still brighter than the singers at 11-16 kHz (~-12 re the 4 kHz region vs ~-22): the tube's
  high resonance is the rest (open).

- In the listening file (soprano "home", the t at 4.178 s), 11-16 / 16-22 kHz re 2-6 kHz: A +5.0 / +6.3 dB, B -2.3 /
  -2.9, C -8.4 / -10.3 (singers' women -22 / -34).

## 5. The 22 lines (men)
| | D42A defaults | D42B OPOLE 3 + GWALL 1.4 | D42C B + RADDIR 1, GWALL 2 |
|---|---|---|---|
| s level / 4-6 / 11-16 / centroid | +9.3 / +12 / +12 / 6657 | +4.0 / +8 / +2 / 5812 | +3.2 / +7 / -1 / 5592 |
| sh level / 2-4 / 11-16 / centroid | +8.5 / +9 / +21 / 4864 | +5.1 / +7 / +11 / 3914 | +4.5 / +6 / +5 / 3749 |
| h level / 4-6 / 8-11 / centroid | +0.3 / +10 / +13 / 4139 | -3.7 / +3 / +3 / 2218 | -3.7 / +2 / +4 / 2181 |
| z level / 4-6 / 8-11 | -5.9 / -1 / -6 | **-12.2 / -7 / -17** | **-12.4 / -8 / -19** |
| vowel 6-8 / 8-11 / 11-16 | -1.6 / +7.6 / +7.3 | -6.2 / +1.8 / +0.9 | -7.7 / +0.4 / -2.2 |
| smooth clarity, nats (lines better / worse) | -2.754 | -2.761 (2 / 3) | -2.787 (2 / 5) |
| Whisper word accuracy | 0.585 | 0.609 | 0.573 |
| click events | 5 | 10 | 9 |

- s / sh / h: toward the singers in every band that was harsh; the s still +3-4 dB and its centroid low (5.6-5.8 kHz
  vs 7.0: its front cavity, not its source).
- **z lost its hiss** (-6 -> -12 dB): the voiced z's jet is slower (drop 2.4 vs 5.0 cmH2O), so its corner and k x fc
  are low and the second pole takes the z's 4-11 kHz. The singers' z sits only ~3 dB under their s in 4-6 kHz; ours
  15 dB under already in A. The open question is the z's jet speed (d39's VFRIC_ADD was fitted with the old source),
  not to be patched by a z-only gain.
- f unchanged (its lip-edge path has its own 6 kHz corner; its 8-16 kHz excess is a ~10.5 kHz resonance): open.
- Clicks 5 -> 9-10: the new events sit on stop releases (n6 p 0.70, sells t 1.41, n1 t 0.42, n5 d-z-k 2.25), at
  x4.1-5.9 (threshold 4). Each switch alone adds ~0 (GWALL alone: sells x4.1); together the duller aspiration after
  the release leaves the release transient more exposed to the meter. For the ear (the d39 events on releases were
  plausibly real bursts).
- Clarity: B within noise (-0.007 nats, Whisper +0.024); C slightly worse (-0.033, 2 better / 5 worse).

**Reading.**
The harshness is two things: a sustained-sibilant level left ~9 dB high by d36's quieter vowels, and source spectra
(oral jet, glottal wall source) that stay flat to 16 kHz. Steeper sources move s / sh / h / the vowels' top and the
soprano's t burst toward the singers at no clarity cost (B), at the price of a weaker z and a few more release events
on the click meter; the listener's radiation (C) goes further on the top and the t, slightly lower on clarity.

## 6. Listening and result
`renders/listen_d42/{home,mary,happy,shells}_{men,soprano}_A_B_C.mp3`: A defaults | B V2_OPOLE 3 + V2_GWALL 1.4 |
C B + V2_RADDIR 1 with V2_GWALL 2. Defaults unchanged since §0 until the user's ear. Open: the z's jet speed, the s's
front cavity / level, the soprano's front-tube resonance near 14 kHz, f's 10.5 kHz.
