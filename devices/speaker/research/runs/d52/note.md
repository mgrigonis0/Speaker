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
