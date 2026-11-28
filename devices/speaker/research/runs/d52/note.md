# d52 — diagnosis: the moon's quick wobble, Mary's s's, "range"'s j, "Old" (2026-11-28 18:42-, Opus 5.5)

**User (18:42):** "home home on the range? are those the words? still no phonetic G in range ... ItS fleeCe was white as
Snow. these S's are hissy? why? she sells seashells didnt have this. old sounds like uld ... how does the moon still
have that very quick pitch wobble?" (no go: diagnosis only)

**Question.** What makes each of the four, measured on D51G (today's default) and the singers?

**Prediction.** The wobble: the folds' F0 reacting to voiced consonants. (Wrong: the folds' pitch barely moves; the voice
drops out.)

## 1. The moon's wobble (`d52_micro.py`, `d52_fast.py`, `d52_cn.py`)
- Fast pitch (> 12 Hz) at voiced consonants, median swing: singers 41-49 c; ours overall 30, but "Give me the moon" 89,
  "Old MacDonald" 179, "Hold me close" 132.
- In "give me": the command moves -23..+5 c, the folds' own cycles -22..+21 c; only the tracker reads -94..+166 c. The
  voice nearly vanishes for ~25 ms at the v -> m join: the lips seal at 0.605 s, the velum opens only at 0.625-0.635.
  The tract is shut with the nose shut, the flow collapses (glottal area unchanged), and what is heard is a low hum then
  an abrupt restart. The same at "cold night" (l -> d -> n: sealed 2.67 s, velum from 2.714, ~45 ms) and "and the"
  (velum shut at 1.995, d / dh sealed to ~2.05).
- Singers across voiced obstruent -> nasal joins (GTSinger, 140): 60-500 Hz dip -2.3 dB median (v-m -2.1, d-n -2.1, d-m
  -0.9); ours v-m -10.7. Not note-height dependent (MIDI 45-62: 122-192 c at "give me" with the ear off).
- The ear (EAR_N 1) hears the tracker's misreading and adds ~80 c of real command at "give me".
- Fault: the velum opens at the nasal's label, not by the oral closure that starts the nasal.

## 2. Mary's s's (`d52_s.py`)
Not louder: 4-8 dB weaker and duller than seashells' s's: Mary s / z level -16..-25 dB re vowels, centroid 5.8-6.7 kHz,
6-11 kHz re 2-6 kHz -2.8..+2.0 dB; seashells s -11.5..-12.3, 6.8 kHz, +2.8..+3.7. Singers in the same contexts (GT): s
before f 7.35 kHz / +7.0, before a glide 7.16 / +4.2. The Mary s's sit next to t / f / w / z / n ("its fleece", "fleece
was", "as snow"); the seashells s's between vowels. One model; the neighbours' lips muffle the s more than the singers'.

## 3. "range" (`d50_jh.py`, plan trace)
j: closure 41 ms, frication 43 ms planned, level unmeasurable. The zh channel flickers 0.057 -> 0 -> 0.026 -> 0.071 cm^2
(real frication ~25 ms) and the lips close toward the w of "where" during it (1.99 -> 0.49 cm^2).

## 4. "Old"
Ours: o 173 ms, l 70 ms (l 29 % of the rhyme). Singers' o before a coda l (GT, 41): l 19 %.

## 5. The builds (user 19:15: "do this, then run all four")
- **The replica** (`d52_sing.py`): "Sveikas, Lukai, kaip tau sekas?" (Lithuanian) typed in ARPAbet from the recording's
  formants (S V EY K AH S | L UW K EY | K EY P | T AW | S AA K AA S), its vowel onsets and pitch (80-95 Hz), spoken (no
  vibrato). Phone recognizer: theirs "s v eɪ k a s l u k oɪ k oɪ p t aʊ s a k a s", ours "s yː eɪ t ɜ s ə l uː k aɪ k eɪ b
  ə t aʊ s ɑː k ɑː s". Faults: weak v, k fronted after ey, English aspiration, a voiced "uh" tail after a phrase-final s.
- **`SPEAKER_VPOBS`** (+ `VPOBS_SET`): the velum's lowering centred on the release of a voiced obstruent before a nasal
  (fric); a same-place voiced stop (also across a word's edge: "cold night") has its port centred on its closure onset
  and VEL_SHUT no longer undoes it (homo); a heterorganic voiced stop centred on its release (stop); n (d) dh with the dh
  nasalized, Manuel 1995 (dh). Voiceless obstruents keep D3. Moon tracker swing: "give me" 260 -> 44 c, "cold night" 168
  -> 56, "and the" 101 -> 27 (dh). Singers' dips: n dh -1.8, n d dh -1.9 dB (GTSinger), ours -9.7.
- **`SPEAKER_AFFRJ`**: the affricate's stop closes at the fricative's place (g_cons 'dj' / 'tj', blade at the
  postalveolar wall), hands over to it (HOMORG), and a nasal before it takes the place ('nj'). The zh channel 0.004-0.026
  -> 0.074 cm^2 (the sh's); j level re vowel -12..-17 -> -6..-10 dB; "range" still only ~25 ms of frication after the n
  (open: pressure after the nasal).
- **`SPEAKER_CODAL`** (a coda l's movement from its label): F2 paths now the singers' shape (ow / eh + l), but "sells" /
  "shells" / "bells" / "Old" lost (Whisper 0.699 -> 0.586, smooth -0.156, 6 lines worse): rejected. The coda l's length is
  not the fault either (share at matched rhyme length: singers 0.33, ours 0.28; `d52_codal.py`). "Old": open.
- **Mary's s's** (`d52_sw.py`): before w the singers' s darkens as ours does (NUS hi -5.8..-7.5 vs before vowels +1.5..+3.6;
  ours -0.5..-3.2 vs +2.3..+3.4): no context fault found; GTSinger's s is much brighter overall (+10..+15). Nothing built.

| 22 lines (men) | Whisper | smooth re D51G (better / worse) | clicks |
|---|---|---|---|
| D51G today | 0.699 | | 3 |
| D52J AFFRJ | 0.704 | +0.003 (1 / 1) | |
| D52V VPOBS all | 0.639 | -0.044 (1 / 3) | |
| D52L CODAL | 0.586 | -0.156 (1 / 6) | |
| D52F J + VPOBS fric | 0.699 | +0.002 | |
| **D52H J + VPOBS fric, homo** | **0.699** | **-0.003 (0 / 1)** | **2** |
| D52D J + VPOBS fric, homo, dh | 0.686 | -0.025 (0 / 2) | |
The dh part costs "home home on the range" (0.5 -> 0.0); the heterorganic stop part costs "Old MacDonald" (1.0 -> 0.0).
Fast pitch at voiced consonants (median swing, singers 41-49 c): moon 89 -> 36, "Hold me close" 132 -> 26, Old
MacDonald 179 (unchanged: its d -> m is not in D52H).

**Reading.** The moon's wobble was the voice dropping out where mouth and nose were both shut; opening the velum by
the oral closure after voiced fricatives and same-place stops removes it without cost to the meters. The affricate made
at one place is a small gain. Neither the coda l's timing nor its length is what makes "Old" -> "uld".

## 6. Listening
`renders/listen_d52/{moon,home,oldmacdonald,hold,jingle,mary}_men_A_B.mp3`: A today (D51G) | B SPEAKER_AFFRJ 1 +
SPEAKER_VPOBS 1 with VPOBS_SET fric,homo (D52H). `sveikas_orig_then_ours.wav`: the Lithuanian replica.
