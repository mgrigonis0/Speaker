# d51 — all the open steps: nasality, the nose, the top layer, Old, z, the s -> f join (2026-11-28 07:46-, Opus 5.5)

**User (07:46):** "home men - no improvement (for like what, an 8th, 10th time?). can you do all the steps please?
take as much run time as you need, do it properly."

**Question.** What do all of "home home on the range"'s vowels share that ten rounds did not touch? And the open
steps from d50: the top hiss layer, "Old", the nasal hum, the z, the s -> f join.

**Prediction.** Every vowel there is next to a nasal: ours are too nasal (an open velum through the vowels).
(Wrong way round: ours are not nasal at all; the singers' are. The other steps: as below.)

## 1. Vowel nasality (`d51_nasality.py`; A1-P0, Chen 1997)
A1-P0 at 20 / 50 / 80 % of non-high vowels, re the same vowels between oral consonants (lower = more nasal):
| | before a nasal | after a nasal |
|---|---|---|
| NUS men | -1.6 / -2.5 / -3.1 dB | -1.8 / -1.5 / -1.4 |
| GTSinger tenor | -2.3 / -2.7 / -3.3 | -2.4 / -1.6 / -1.0 |
| ours (D50A) | 0.0 / +0.2 / -0.5 | -4.7 / +0.4 / +0.5 |
The plan's port is 0 through every vowel and 1.04 cm^2 in each nasal: oral vowels, then a block of hum (English
vowels before nasals are nasal through much of their length: Cohn 1990; the velum lowers from the vowel's onset:
Bell-Berti & Krakow 1991). `SPEAKER_VNAS` (cm^2): a slow partial port, rising through the vowel before a nasal (40 % in
its first 30 ms, all at the nasal) and falling through the vowel after it (to 40 %, shut at its end), the vowel's span
only (an obstruent next to the nasal keeps its seal). 0.04: before a nasal -2.4 / -3.4 / -3.2 (the singers'); after
-4.9 / -2.6 / +0.2. 22 lines (on D51C): Whisper 0.670 -> 0.678, smooth -0.022 (0 / 3), "home home on the range" 0.50 ->
0.08 ("Humbul monger"): the singers' nasality does not help the meters here — for the ear (listen_d51 C). 0.06-0.15 with a
plain ramp: more nasal, worse.

## 2. The top layer above 16 kHz (`V2_GPOLE3`)
- The glottal jet's noise is too bright: our h was +3.8..+6.0 dB over the singers at 4-11 kHz (sung a-h-a) and the
  vowels' 16-20 kHz +12..+16. Gating it as laminar near closure (`V2_GJGATE`, Re_c) or band-limiting its envelope
  (`V2_GJENV`) trade HNR for top one-for-one (the noise itself is bright); a steeper roll-off does not.
- `V2_GPOLE3` = 3 (a third pole at 3 x the jet's corner; fitted on the h's bands): h 4-16 kHz +3.8..+6.0 -> -1.2..-2.7
  (11-16 -6.8), centroid 2456 -> 1723 (singers 2031); held aa 16-20 kHz -30.6 -> -35.4 dB, HNR 25.3 -> 25.7; 22 lines aa
  / iy 16-20 kHz -31.5 / -33.2 -> -36.0 / -38.7 (singers -43..-49). The rest is the voice pulse's own top (-37.8 dB with
  every noise off): open. (V2_GJRE already existed (d34, default 1200): the new gate is V2_GJGATE.)
- The f still rises at 16-20 kHz (+1.1 dB): a second lip-jet pole (`V2_LABPOLE2` 12 kHz) darkens its 8-16 kHz (fricative
  rms 3.21 -> 3.36): not the source; the small opening radiates fully: open.
- The reference is sound: NUS / GTSinger s spectra roll off smoothly above 12 kHz (no lossy-coding cut).

## 3. "Old" (`SPEAKER_OWL`)
Before a coda (dark) l the o's off-glide is the l's own back tongue ([oɫ]); the singers keep F2 flat (~1020 Hz). The o
now goes from its start posture straight into the l (static path F2 964 -> 1152, F3 2342-2401: no "er" middle).
Whisper "Old MacDonald had a farm": 0.0 (D50A) -> 0.4 (D51C) -> 1.0 (with VNAS).

## 4. The z (`SPEAKER_VFHOLD`)
The plan gave every voiced fricative one 62 ms hold (the pooled median, dominated by the dh of "the"); the sung men's z
is 85 / 101 ms (NUS / GT), v 80 / 70, dh 59 / 50, zh 92 / 90. Ours ran 30-60 ms and never built their hiss (-23..-25 dB
re vowels vs -17..-20). Each now has its own hold (z 0.093, v 0.075, dh 0.055, zh 0.091 s).

## 5. The s -> f join (`SPEAKER_XART=2`, `SPEAKER_XART2_K` 0.35)
Recoverability (Chitoran, Goldstein & Byrd 2002): a second consonant made in front of the first (tongue -> lips)
overlaps it less, so the first's release stays audible. The second's gesture starts 0.35 of its movement time before the
first's release and reaches its target before it releases; front-to-back clusters overlap freely; same-articulator
clusters wait as before (M11). The join's 2-6 kHz profile (-30..+60 ms re the s) vs the GTSinger men: rms 21 dB (today's
snap) -> 7.0-7.9 (k 0, 0.2, 0.35, 0.5); k 0.35 keeps the f's lips at their target by +30 ms.

## 6. The nasal hum (`d51_nasfit.py`, vowel-normalised; `V2_SINUS=ms`)
Murmur minus its own vowel vs the singers' murmur minus the same vowel (NUS + GT): today (dang + 4 sinuses) rms 9.12,
the 1-1.5 kHz band -15..-20 dB, 3-4 kHz +8..+12; no sinuses 7.72; nose losses x2 8.53; map-10 nose 6.02. VTL's two
small, wide-necked sinuses ring at ~1300 / 1680 Hz; cadaver measurements find dips only from the maxillary (~530) and
sphenoidal (~720), the frontal / ethmoidal negligible. `V2_SINUS=ms` (those two only): rms 7.31, 1-1.5 kHz -3..-10.
Left: 1.5-2 kHz -8..-12, 3-4 kHz +10 (open).

## 7. The 22 lines (men)
| | D50A today | D51C OWL + VFHOLD + XART 2 | D51G + GPOLE3 | D51B + SINUS ms | D51V + VNAS 0.04 |
|---|---|---|---|---|---|
| Whisper word accuracy | 0.600 | 0.670 | **0.699** | (a looping transcript) | 0.686 |
| smooth clarity re D50A (better / worse) | | +0.058 (vs D50A) | **+0.068 (6 / 6)** | +0.030 (7 / 5) | +0.041 (7 / 3) |
| click events | 3 | 2 | 3 | 4 | 4 |
"Old MacDonald had a farm" 0.0 -> 1.0 (D51G / D51V); "Mary had a little lamb" 0.36 -> 0.73 (D51B); "Give me the moon"
lost with the two-sinus nose (D51B / D51V); "home home on the range" 0.75 (D50A) -> 0.17-0.67.

**Reading.** The vowels of "home home on the range" were not nasal at all where the singers' are; matching them (VNAS)
and the anatomical sinuses do not raise the meters, so the ear decides them. The meters' clear gains are "Old" (no
off-glide before a dark l), the voiced fricatives' own lengths, the recoverability timing of the s -> f join and a steeper
glottal noise (h and the top layer): those four became the default (D51G).

## 8. Listening
`renders/listen_d51/{home,mary,oldmacdonald,clementine,moon}_men_A_B_C_D.mp3`: A d50's default | B the new default
(OWL, VFHOLD, XART 2, GPOLE3) | C B + V2_SINUS ms (the two real sinuses) | D C + SPEAKER_VNAS 0.04 (vowels nasal as the
singers'). Open: the voice pulse's top, the f's 16-20 kHz, the murmur's 1.5-2 / 3-4 kHz, the nasal release.
