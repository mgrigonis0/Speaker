# d43 — the click on "its", "home" -> "hung", "range" -> "ring" (2026-11-25 02:50-, Opus 5.5)

**User (02:47-02:49):** "there's a click at 'its (on S) fleece'. Generally C sounds best, best on shh, hh, etc. still
the lyrics on home, sound hung hung hung the ring where the deer and the antelope." -> go: C default, then the click,
then home / range; "make sure to model, not duct tape".

**Question.** What makes the click on the s of "its", and why do "home home on the range" read as "hung hung hung the
ring"?

**Prediction.** The click: the t's release burst landing on the s's onset. "hung": the o too short / not rounded and
the m's lips not closing; "ring": the ey not reaching its target.
(Mostly wrong: the click is two discretisation / blending faults of the s itself; "hung" is a silent h; "ring" is the
nose's coupling at the vowel's end.)

## 0. C is the default
body.json: V2_OPOLE 3, V2_GWALL 2, V2_RADDIR 1 (user's ear 02:47, go 02:49). Gate re-recorded, passing (commit 750838d).

## 1. The click on the s of "its" (`d43_edges.py`)
Measure: per fricative token, the largest 2 ms rise near its start and fall near its end (4 ms envelope), and the dip
to the next sound. NUS men: s rise 2.6 dB (90 % 5.3), fall 4.2 (7.2); s -> f / th dip -18.8, largest fall 3.5.
Ours "its" (m0 3.02): rise 10.8, fall 8.6. Two causes, both traced:
- **The hand-over left the vowel in charge.** d39's HOMORG blends t -> s by scaling both pulls (1 - r, r); at r = 0.5
  the vowel before them kept 1/4 of the tongue, so the channel opened 0.018 -> 0.276 cm^2 before narrowing to the s's
  0.071: the hiss started over from a slow jet and rose 11 dB in 2 ms. Task-dynamic blending keeps the articulator
  fully driven (Saltzman & Munhall 1989). Gestures are laid on in a fixed order with the stop last (KIN_MRI), so the
  fricative under it keeps its full pull and only the stop's fades: x = r T_s + (1 - r) T_t, never toward the vowel.
  **SPEAKER_HANDOVER=1**: planned channel 0.000 -> 0.008 -> 0.071; rise 10.8 -> 5.8 dB.
- **The incisors moved in 10 ms steps.** v2 held the obstacle's position (teeth) per plan frame while every area is
  interpolated; at the s -> f junction a step of the incisors behind the jet exit stepped the dipole share w (rel / 0.4)
  in one sample: -15 dB. **V2_TEETHI=1** interpolates it: fall 8.6 -> 5.3 dB.
- 22 lines (men), s fall median 5.2 -> 4.8, 90 % 9.5 -> 8.4 (singers 4.2 / 7.2). Rise medians unchanged at 4.6
  (several "rises" are from digital silence: a phrase-initial s; the meter has no floor).

## 2. "home" -> "hung" / "honk": the h between voiced sounds (`d43_hvoice.py`)
Whisper on today's "home" line: "Honk honk on the rain, wear the beer and the antelope". Trace of "home home" (men):
the m murmur at -9 dB, then at the h the folds stop (AC flow 250 -> 11 cm^3/s, mean flow 260) for 40 ms at -35..-40
dB: a stop-like gap after a nasal = "nk". d39's one opening for every h (SPEAKER_H_ADD 0.9) put ours after a voiced
sound at 0.78 voiced (the singers 1.00; d39 0.81); it fails after nasals and d ("home home", "road home"). An h
between voiced sounds opens the glottis much less than an initial one (Hirose & Gay 1972; Loefqvist & McGarr 1987):
**SPEAKER_H_ADDV** (the opening of an h with a vowel < 0.6 s before it and no voiceless obstruent at its onset).
0.95 and 0.97 both give voiced 1.00 after a voiced sound (after a pause unchanged, 0.00; singers 0.45: open); 0.95
taken (the smallest change that reaches it). "home home" h level -2.2 dB re the vowel (was a 25 dB gap).
Whisper on B: "Oh no, no, no, there ain't where the deer and the antelope": the "nk" is gone; the h now reads as too
little h (breathy voice without enough noise?): for the ear.

## 3. "range" -> "ring": the vowel before a nasal (`d43_nasv.py`, `d43_murmur.py`)
- F2 - F2(50 %) at 70 / 85 / 95 % of vowels >= 0.15 s, NUS men: front vowels before m / n -11 / -26 / -57 Hz
  (n 309), before oral consonants -5 / -22 / -69; back vowels before nasals rise +34 / +102 / +171. Ours (D43A):
  front before nasals +24 / -101 / -327 (n 8), oral -14 / -51 / -153; back before nasals +16 / +29 / -51.
  "range": F2 1703 at 60 % -> 1046 at 90 % (singers' ey before n hold ~1850 to 95 %).
- The plan's oral formants hold F2 1733-1776 to 1.90 s; with the port shut (PORT_K 0.01) the render holds 1722-1751 at
  70-80 %. It is the nose's coupling, during the velum's anticipatory opening (R35: 90 % open at the closure).
- SPEAKER_PORT_K 0.5 (half the port): -106 / -298: nearly no change. **SPEAKER_VPSHIFT 0.03** (the lowering 30 ms
  later): -30 / -276 — the 85 % point to the singers', not the end.
- Murmur shape (re its 0-5 kHz level): ours 0.5-1 kHz -16..-18 vs the singers' -21..-25, 1-1.5 kHz -33..-39 vs -28..-30;
  the singers' m / n / ng murmurs are alike (the place is in the transitions). The coupling's strength for a given port
  is the nose model's (D7 suspects: the single wide passage, the closed mouth's side branch): open, needs its own run.

## 4. The 22 lines (men)
| | D43A defaults | D43B HANDOVER + TEETHI + H_ADDV 0.95 | D43C B + VPSHIFT 0.03 |
|---|---|---|---|
| smooth clarity, nats (better / worse) | -2.787 | -2.813 (1 / 3) | -2.801 (1 / 4) |
| Whisper word accuracy | 0.573 | 0.580 | 0.580 |
| click events | 9 | 10 | 10 |
| h voiced after a voiced sound | 0.78 | 1.00 | 1.00 |
| front vowel before a nasal, F2 at 85 / 95 % | -101 / -327 | -101 / -329 | -13 / -276 |
| s fall median / 90 % | 5.2 / 9.5 | 4.8 / 8.4 | 4.8 / 8.4 |

**Reading.** The click is the s's own onset and offset stepping: the hand-over that let the vowel back in and the
incisors held per frame; both are model faults with the singers' edges as the check. "hung / honk" is the h after a
nasal going silent, fixed by the h's smaller opening between voiced sounds (literature, fitted to the singers' voicing).
"ring" is the nose's coupling at the vowel's end; timing the velum later helps at 85 % only; the rest is the nose model.
Clarity moves within noise.

## 5. Listening and result
`renders/listen_d43/{home,mary,coat}_{men,soprano}_A_B_C.mp3`: A defaults | B HANDOVER + TEETHI + H_ADDV 0.95 | C B +
VPSHIFT 0.03. Defaults unchanged since §0 until the user's ear. Open: the nose's coupling ("ring"), the initial h's
voicing (0.00 vs 0.45), the h's noise in breathy voice.
