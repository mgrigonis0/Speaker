# d46 — the unstable pitch: "the singer can't really keep a note" (2026-11-25 19:20-, Opus 5.5)

**User (19:07-19:19):** "there's a bit of an improvement, but not drastic, but I like it ... the pitches arent stable
now, they feel like the singer can't really keep a note. this has gone for quite a while now - these were your
organicity changes, correct?" -> go on both: d45's batch as the default, and the pitch.

**Question.** What makes our notes sound unheld, measured against the singers, and which model is it?

**Prediction.** The organic attacks (d41, default since d42): their fitted depths (184-424 c x a log-normal spread)
and relaxation (0.23 s) keep short notes off pitch.
(Right; and on average our pitch statistics sit inside the singers' — the fault is specific notes never arriving.)

## 0. d45's batch is the default
SPEAKER_SONVOICE 1, GL_READD 0.03, V2_PGAP 0.1, H_ADDV 0.8, VPMARGIN 0.2, VFRIC_ADD 0.83, H_ADD 0.75 (user's go
19:19); gate re-recorded, passing (5391788).

## 1. Measures (`d46_pitch.py`, `d46_tune.py`)
- Vowel-relative (cents re the vowel's own middle; sung vowels >= 0.3 s): start (first 50 ms), settle (to +-30 c for
  50 ms), hold (2nd half within +-30 c), wobble (sd after removing vibrato and trend), vibrato extent.
  NUS men: start -18 c (|start| 50; > 100 c 31 %, > 200 13 %), settle 70 ms (p90 0.23 s), hold 0.81, wobble 8.4,
  vibrato 12. GTSinger tenor: -8 / 37 / 25 % / 12 %, 50 ms (p90 0.26), 0.91, 5.0, 5.4. Ours (D45C): -15 / 41 / 17 % /
  11 %, 62 ms (p90 0.16), 0.89, 6.5, 10.1 — inside the singers' range on every average.
- Re the written note (ours: the plan's notes; GTSinger: its scores, single-note vowels): GTSinger tenor's vowel
  middles > 100 c off 4.3 %, > 200 c 2.3 % (scores / alignment included); ours 2 of 22 vowels 91-235 c off on 10
  lines: m5 "home home **on**" -235 c through its middle (start -562), n1 "**how** I wonder" -91 c (start -182).

## 2. Which model (10 lines, each switch off alone)
| | vowel middles > 50 c off the note | median |start| | worst excursion > 300 c | middle spread (p90-p10) |
|---|---|---|---|---|
| D45C today | 9 % | 29 c | 14 % | 38 c |
| organic attacks off | **0 %** | 21 | 5 % | 35 |
| vibrato off | 9 % | 30 | 14 % | 18 |
| contour shaping (F0SHAPE) off | 9 % | 21 | 18 % | 31 |
The attacks: per note a scoop of DU x g (g log-normal, sd 0.7: a 424 c repeat-class depth can reach 8 st) decaying with
one TAU 0.23 s from the vowel's start; on a 0.35 s note half of it is still there at the middle.

## 3. The model: the attack arrives (`SPEAKER_ORG_ARRIVE` = k)
A singer aims to be on the note by a share of it: the attack decays to e^-3 (5 %) by k x the note's length
(tau = min(TAU, k d / 3)); depth and probability per step class as fitted in d41 (the deep starts are real: the singers
start > 200 c off in 12-13 % of vowels). k 0.5 / 0.35: middles > 50 c off 0 / 0 %; "on" -235 -> -11 / +1 c, "how"
-91 -> -17 / -10 c; starts kept (-302 / -239 c on "on"); settle 35 / 32 ms (singers 50-70), far starts 9 / 5 %.
Taken 0.5 (keeps more of the singers' deep starts).

## 4. The 22 lines (men)
| | D45C today | D46 attacks arrive (k 0.5) |
|---|---|---|
| vowel middles > 50 c off the note | 17 % | **0 %** |
| median tuning error / start / worst > 300 c | 12 / 59 c / 11 % | 7 / 34 c / 8 % |
| smooth clarity, nats (better / worse lines) | -2.683 | -2.660 (3 / 2) |
| Whisper word accuracy | 0.631 | 0.598 |
| click events | 5 | 6 |
Whisper's drop is word flukes on five lines ("fields of yellow grain" -> "fields are yellow-brained", "words" ->
"you"; m7 better: "holy night"), the smoother meter moves +0.024: within noise either way. "Home, home" is now heard as
"Home, home" in both (d45's h).

**Reading.** On average our pitch was already singer-like; the ear caught the few notes that never arrived (a scoop
decaying with one 0.23 s constant). Tying the attack's decay to the note's length keeps the singers' deep starts and
puts every middle on the note.

## 5. Listening and result
`renders/listen_d46/{home,mary,happy,twinkle,clementine}_men_A_B_C.mp3`: A today (d45's batch) | B the organic attacks
off | C the attacks arriving by half the note (SPEAKER_ORG_ARRIVE 0.5). Defaults unchanged (beyond §0) until the ear.
