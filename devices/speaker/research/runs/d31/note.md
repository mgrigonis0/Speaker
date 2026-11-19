# d31 — "home" heard as "hone" (Opus 5.5, 2026-11-19 evening, long run)

**Question.** The user hears "home" as "hone" (SESSION: "vowel ending + bright m murmur"). What separates the men's
vowel + m from vowel + n at a word's end, and where is ours?

**Prediction.** The vowel's formant transition into the nasal and the murmur's spectrum (the m's antiresonance lower than
the n's; Kurowski & Blumstein 1987; Repp 1986).

**Reading.**
- `d31_mn.py` (spoken ow + m / n n 112 / 150; sung all vowels n 222 / 320): m and n hardly separate on a broad cue set
  (cv 0.58 / 0.63). F2 at the vowel's end: spoken ow m 936 / n 1043; sung m 1316 / n 1527 (m falling -61, n +12).
- `d31_traj.py`: **the men's ow glides down in F2** in every context: sung ow + m 1138 -> 938, spoken 1085 -> 878-977;
  before p / b and l to 820-990; only before t d n and a pause does it turn up in the last 10-20 % (sung ow + n
  1081 -> 1241). F1 falls too (sung ow + m 567 -> 441).
- **Ours (P11) rose**: "home" F2 938 -> 1091-1115 (the men's "-own" shape). low2's targets: ow0 F2 950, ow1 1062; the men's
  (d27, uncorrected) 1050 -> 1010. d27's engine pass (a held 1.0 s diphthong) flipped them.
- `d31_bright.py`, the murmur re the vowel (same band; murmur 30-70 %, vowel 40-60 %): sung men ow + m: 1-2 kHz -15.8,
  2-4 kHz -10.0 dB; ow + n -11.4 / -3.9 (the n's murmur brighter). Ours P11 "home" -3.9 / -6.4: brighter than the men's n.
  During the m the tongue holds the vowel's end shape behind the lips; P11's ow end (front, F2 1062) is that cavity.
- `d31_close.py` (F2 / F3 in the last 40 ms before the acoustic closure) was too noisy in the men to use; our m never
  fell 15 dB at 2-4 kHz (the bright murmur again).

**Change (switch, off): `SPEAKER_OWN=1`** — ow = ow0n -> ow1n (`renders/g_ow_d31.json`, `d31_owfit.py`): fitted to the men's
sung ow before a non-coronal (m p b l k g f v, n 200; `ow_noncor.json`): 566 / 1113 / 2589 at 30 % -> 486 / 1025 / 2581 at
85 %, d27's cost and lip targets. Engine passes: the ratio correction on F2 at 85 % overshot twice (the point sits in the
m's transition: rendered 1559, then 632) and turned the glide up again; final = F1 corrected by one step from the bench's
rendered words (start 590 -> targets 543; end 600 -> 394), F2 the men's own (1069 -> 1025). Static fits 544 / 1034 ->
382 / 1023, lips 1.43 / 0.86.

**Result (OWN3 = P11 + SPEAKER_OWN=1).**
- "home": F2 1082 -> ~1110 -> 961, F1 606 -> 417 (men 1138 -> 938, 567 -> 441); murmur 1-2 kHz -14.9, 2-4 kHz -12.0
  (men's m -15.8 / -10.0). In "...the long road home": F2 1024 -> 1143 (bump) -> 1009, F1 592 -> 396, murmur -17.0 / -13.8.
- "row" (wr line): F2 1021 -> 1116 at its end (P11 flat ~950); D21: the user preferred the old ow in "row" — check.
- Bench 2.76 (P11 2.76): ow 2.07 -> 2.69 (start F1 ~600 vs the men's ~500 across words), hh 9.59 -> 7.68, sung "home"
  m 1.75 -> 1.64.
- Listening (sent ~19:30): `renders/d31/listen/{home,coat,wr}_P11_then_OWN.mp3`.
- Open: the start F1 (~90 Hz high); the mid-vowel F2 bump in the line; an engine pass measured on words, away from the
  coda's transition, for every diphthong (d27's held-vowel pass may have flipped others: ey / ay / aw / oy unchecked).
- The other diphthongs (bench_P11, F2 at 90 % minus 25 %, ours / men): **only ow is flipped** (all 9 rows: +90..+164 /
  -35..-286). ay (sky light time night mine wine) and oy (voice) glide the right way and size; **ey glides too little**
  (day stay rain way: +63..+101 / spoken +152..+241, F1 barely falls); **aw too little and starts low** ("down" -114 /
  -283..-454; F2 at 25 % 1289 vs 1511-1627).
- Map: none (defaults P11); HANDOFF 56.
