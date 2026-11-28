# d50 — hiss map, "range" -> "rain", "Old" -> "ulg", the nasal hum (2026-11-28 07:11-, Opus 5.5)

**User (07:10):** "range sounds like rain, there's no phonetic J where g is ... still hear 'hun hun hung the ring' ...
I think the S letter has hiss where it naturally isnt supposed to, thats why the too high hiss, am I correct? old
mcdonald sounds a bit like ulg mcdonald ... how do the sh and S in seashells sound so smooth, but so bad in mary? ...
C is probably a very slight improvement." -> "go, yes" (C default; then hiss map, j, Old, nasal hum).

**Question.** Where does our hiss exceed the singers'? Why is the j of "range" lost? What makes "Old" -> "ulg"?

**Prediction.** The z hisses like an s; hiss leaks into neighbouring vowels; the j's frication is too weak; "Old"'s o
and d are coloured by the dark l.
(z: wrong — ours is too voiced and too quiet. Leak: wrong — our edges are cleaner than the singers'. The real excess is
above 16 kHz, in every sound. j: right, by its split. Old: an F3 dip from the posture path.)

## 0. C (d49) became the default
SPEAKER_FRONT_K 0.65, SPEAKER_FFHAND 1 (user 07:11); gate re-recorded (ba8e2a5).

## 1. The hiss map (`d50_hiss.py`, `d50_edges.py`, `d50_top.py`; 22 lines vs NUS + GTSinger men sung)
- Fricative middles at the singers' (4-11 kHz re the phrase's vowels): s 0.0, sh -1.3, f +1.4 dB. The z is the
  other way: 6 dB LESS hiss, voiced 0.8 vs the singers' 0.3; the j's zh 16 dB less.
- Edges: 30 ms into the neighbouring vowels our hiss is 19-20 dB under the s's middle, theirs 12-17: no leak.
- **Above 16 kHz** (re each sound's 2-6 kHz): vowels aa / iy ours -31.5 / -33.2 dB, singers -43..-45 / -46..-49
  (+12..+16 dB); f +0.8 (rising over its 11-16 kHz -8.7) vs -2.9 / -15.3; s / z within the singers' range. The user is
  right: a top layer of hiss through everything. In a held aa it is noise (period-to-period correlation 0.04-0.05 above
  11 kHz, 0.59 at 2-6 kHz); with every noise source off a floor stays (-37.8 dB at 16-20 kHz): ~7 dB is the glottal jet's
  noise (V2_GJET), the rest the voice pulse; the glottal flow derivative is nearly flat 8-40 kHz (-13..-21 dB re 2-6
  kHz). Steeper wall-source poles (V2_GWALL 1.5 / 1.0) move it 1-2 dB: the noise's envelope (v^3 sqrt A, switched within
  every cycle) spreads it to the top; a source-model run of its own. VTL is no reference there (its output is cut above
  16 kHz: -66..-82 dB). Open.
- "seashells" vs "mary": one model; the bad s's are in clusters ("its fleece": the s -> f hand-over, d49) and the z's of
  "was" / "as" (too voiced).

## 2. The j (`d50_jh.py`, `SPEAKER_AFFR`)
- Inside the singers' affricates (frication = from the 2-6 kHz rise to the end; NUS / GT): jh 43 / 24 ms closure + 51 /
  68 ms frication, ch 48 / 41 + 92 / 91. Ours: jh 32-223 ms closure + 6-34 ms frication (d's stop hold + a leftover zh).
- A more open glottis for the j (SPEAKER_JH_ADD 0.6 / 0.4): level +1-2 dB only: not the cause (switch kept, off).
- SPEAKER_AFFR: the pair's time (the note's room) kept, the closure takes the singers' share (jh 0.36, ch 0.33).
  j frication level -20.6 -> -14.6 dB re vowel (singers -14..-20); the shortest j's still build late (9-19 ms
  measured of 50 planned: the release speed). 22 lines: Whisper 0.567 -> **0.600**, clicks 5 -> 3, smooth +0.007 (1 /
  0); "home home on the range" 0.33 -> 0.75; "jumps" heard as an affricate ("chucks").

## 3. "Old" (`d49_home.py` PAIR 'ow l')
Singers' ow before l: F2 steady ~1020 Hz (NUS), F3 flat ~2650. Ours: F3 dips 2400 -> 2040 and F2 rises to 1200 50-70 ms
before the l. Static check: the posture path in parameters passes through F3 ~2020-2040 (ow0n -> ow1n and ow1n -> l, both
ends 2277-2401) and an F2 overshoot to 1270: an "er"-like middle; area-function interpolation (d33's W_AREA idea)
halves the F3 dip (2213-2234) but keeps the F2 overshoot. The singers barely glide before l: the glide's planning, open.

## 3b. The nasal hum: the port's position (`V2_VPFRAC`)
The engine joins the nose at a declared 0.55 of the tract; our anatomy (g_cons.port_s, 8.15 cm behind the incisor) puts
the port at 0.46-0.49 (8.6-9.3 cm above the glottis, ~1.4 cm lower). On sung V-N-V (d48_nasfit, bands re singers):
0.55 -> 0.48: 1-2 kHz +3-4 dB better, but 0.5-1 kHz +1-3 and 3-4 kHz -5..-7 worse; rms 8.34 -> 8.94; murmur Burg F2 843.
Not the cause (switch kept, off). The hum needs a sweep with a vowel-normalised objective: next.

**Reading.** The user's "too high hiss" is a broadband top layer above 16 kHz in every sound (12-16 dB over the
singers in vowels), from the glottal jet's noise and the voice pulse, not from the s's middles or edges. The j was a
closure with a sliver of noise; splitting it as the singers do brings it back and lifts clarity (default). "Old" and
the top layer each need their own model run.

## 4. Listening
`renders/listen_d50/{home,jingle,fox,row,swing}_men_A_B.mp3`: A today (d49's C) | B + SPEAKER_AFFR (now default).
