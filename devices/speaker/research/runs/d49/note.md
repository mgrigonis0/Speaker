# d49 — "hung hung long the ring" and the "its fleece" join (2026-11-28 05:53-, Opus 5.5)

**User (05:50-05:53):** "C overall is best (improved overall intelligibility), but the hung hung long the ring still
sounds the same, and the hiss got smoother on 'its fleece', but it still sounds unnatural." -> "spend some time
researching again and constructing a good view of the situation, and then go ... just do both of these in sequence".

**Question.** (1) What in "home" makes "hung", measured on the singers' own "home"? (2) What still makes "its fleece"
unnatural once the f is right?

**Prediction.** (1) The o's end: F3 rising into the m (an l-like end). (2) The s -> f join and the s's own spectrum.
(1) Wrong mechanism, right place: F3 does not rise; the o sits too far forward (F2 +130 Hz) because a d37 override
replaced d40's size-corrected o end — a load-order fault. (2) Right: a 25-30 ms hole at the join (a squeezed lip closure)
and a dark s (front cavity too long).

## 0. C became the default
SPEAKER_LDGEOM 0.5, V2_JLAB 1.5, V2_SINWALL 1 (user 05:50 / 05:53); gate re-recorded (1b02a57).

## 1. "home": the o
- The singers' own sung "home" (NUS song 16, 13 h-ow-m tokens; `d49_home.py`, aligned on the m): F1 ~495, F2 970 ->
  880 Hz falling gently over the last 150 ms, F3 flat ~2560. Ours: F1 ~410, F2 flat 1025-1040 then a 200 Hz plunge in
  the last 20 ms, F3 flat 2330-2390. At our size (0.911, d40) the singers' F2 is ~880-910: ours an o pushed toward ʊ / ʌ.
- Cause: score.targets() loads SPEAKER_VOPEN's d37 postures (least-effort o's, pharynx >= 0.30 cm^2) AFTER d40's
  size-corrected postures (VFIT40), so d40's ow1n (F2 969), oo and oy0 never reached the plan: ow1n rendered at the d37
  posture's static F2 1077 (d40 had recorded "wanted 926, rendered 1034"). d48's VFIT48 refit was overwritten the same
  way (no change in "home").
- Re-applying d37's floor to d40's postures (`d37_vopen.py`, VOPEN_KEYS / VOPEN_OUT): ow1n cannot reach F2 969 with
  the pharynx >= 0.30 in our anatomy (-> 1077); lip rounding / protrusion barely move this F2 (1061-1082 over lip
  0.35-1.0 cm^2 x protrusion 0.3-1.2 cm): it is a back-cavity resonance in this posture.
- `SPEAKER_VOPEN_SKIP="ow1n oo oy0"` (d40's own postures for the keys it fitted): "home" F1 ~450 / F2 920-950 (the
  singers' at our size); 22 lines smooth clarity -2.757 -> **-2.663 (7 better / 0 worse)**, Whisper 0.584 -> 0.614;
  m5 "Home, home, hunger ..." (was "So no longer in"); phone recognizer: the l before the m gone ("o n h o"), ng heard ng
  0.36 -> 0.64. "on the range" -> "hunger": open.

## 2. "its fleece": the join and the s
- The join (`d49_sf.py`, s / z -> f / v; GTSinger men 16): the singers' 2-6 kHz holds within 2 dB across the boundary
  (+0.4 / +1.6 / +1.8 dB at -10 / 0 / +10 ms re the s), the f ~7 dB under the s by +40 ms. Ours: -24 / -31 / -31 dB:
  a 25-30 ms hole (there in D43C / D47A too, ~10 ms; d48's f geometry lengthened it).
- Engine traces: (a) M11's cluster wait applied across articulators: the f's lips could not move before the s's hold
  ended and closed in CV_TRANS (1.6 -> 0.31 cm^2 in one 10 ms frame) while the tongue still held the s: both narrow,
  the s muffled, the f's jet choked. (b) The s's front (C3) and its obstacle are pasted re the lip opening, so a lip
  retraction drags them forward (channel-to-obstacle 1.22 -> 0.15 cm).
- Tried (switches, off): `SPEAKER_XART` (the wait per articulator; free overlap): hole gone at the boundary but the f's
  79 ms approach then muffles the whole 58 ms s (-31..-41 dB re vowel mid-s, was -12); `SPEAKER_FRONTINC` (the s front
  anchored on the incisors): consistent but small; `V2_JET2` (a second jet at the lips): +8 dB at 6-11 kHz in the hole
  only; `SPEAKER_FFHAND` (the first fricative's release early by the time its channel takes to open to the second's area,
  bisection): the hole ~10 ms shorter. Literature: back-to-front sequences (C2 anterior, as tongue -> lips) overlap LESS
  to keep C1's release audible (Chitoran, Goldstein & Byrd 2002, recoverability): neither M11's snap nor free overlap.
- The s itself (tokens): singers' centroid 6.9-8.1 kHz, 8-11 kHz -3..-6 dB re the s; ours 5.2-5.7 kHz, -14..-15. The
  front cavity: `SPEAKER_FRONT_K` (the Dresden front scaled along the tract) fitted on sung a-s-a (d42_fricfit): 1 / 0.8
  / 0.65 -> bands re singers -5.4..+7.1 / -4.8..+3.3 / -5.2..+1.4, centroid 5700 / 6495 / 6775 (singers 7041), level
  +2.8 / -0.1 / -2.0, fricative rms 4.05 / 3.55 / 3.42: 0.65.

## 3. The 22 lines (men)
| | D48S today (d48's C) | D49O o fixed | D49F + s front 0.65 + FFHAND |
|---|---|---|---|
| smooth clarity, nats (better / worse lines) | -2.757 | -2.663 (7 / 0) | -2.650 (7 / 1) |
| Whisper word accuracy | 0.584 | 0.614 | 0.567 |
| click events | 4 | 4 | 5 |
| s -> f join 2-6 kHz at -10 / 0 / +10 ms re the s (singers +0.4 / +1.6 / +1.8) | -24 / -31 / -31 | same | -16 / -24 / -16 |
D49F's Whisper drop sits on s lines (n4 "She sells seashells by the seashore" scored 0.5 on "seashells" / "sea
shells", n7 "yellowed rain", n2, sw); the smoother meter rises.

**Reading.** "Hung" was a load-order fault: d40's size-corrected o end never reached the plan under d37's override;
restoring it puts "home" on the singers' path and raises both meters (now the default, SPEAKER_VOPEN_SKIP). "its
fleece" has two faults: a dark s (front cavity 1/0.65 too long for the sung s; fitted) and a 25-30 ms hole at the s -> f
join from M11's cluster wait across articulators; the early release halves it, the recoverability timing (Chitoran et
al. 2002) is the model still to build. "on the range" -> "hunger": open.

## 4. Listening
`renders/listen_d49/{home,mary,oldmacdonald,seashells,coat}_men_A_B_C.mp3`: A d48's C | B the o fixed (now default) |
C B + SPEAKER_FRONT_K 0.65 + SPEAKER_FFHAND 1 (for the ear).
