# d77: a lighter, quicker sung r and a quicker y (training stages 3 and 4)

**Question.** d73 measured our r too deep (F3 1573 Hz against a sung 1990) and our y glide slow (~190 ms vs 143) onto a
back vowel. Do commercially safe sung recordings show the same, and what in the brain makes it?

**Data.** VocalSet's men singing "Row row row your boat" (CC BY 4.0; straight + vibrato; men 1-8 fit, 10-11 held
out, 9 countertenor left out): r word-initially (row x3), between vowels (merrily's ri x4), in clusters (stream,
dream); y in "your". LibriSpeech (CC BY 4.0) was downloaded first and set aside: read speech holds r, l, w, y about
half as long as singers do (NUS authors; d38/d39), and speakers' American r is darker than sung r, so it would have
pulled the model away from singing. The women's takes (not downloaded yet) are for the female voice later.

**Prediction.** The men's sung r dips F3 less and for less time than ours; their y reaches its vowel faster, and the
vowel after y is fronter.

**Mechanism under test** (all OFF by default; gate plans and sound print unchanged):
- `SPEAKER_R_LIGHT`: the r's posture moved toward ah by this share (a weaker constriction, the singers' undershoot).
- `SPEAKER_SKIN` 'r' / 'y' factors (the d41 mechanism, unused until now): the r's entry / exit and the y's transitions.
- `SPEAKER_YHOLD_K`: the y's hold x this.
- `SPEAKER_Y_CARRY`: the vowel after y keeps this share of the y's tongue (carry-over coarticulation; added for round 2
  after round 1 could not move the y: our "your" vowel stays back, F2 ~990 Hz on a held note, 1280 at 0.4, 1550 at 0.8).

**Measurement** (`d77_row.py`, the same for the men's takes and our renders): d75's DTW note alignment; Burg formants
(5 below 5000 Hz). r: F3's 10th percentile from 80 ms before the note to 35 % into it, over the vowel's F3 (60-95 %)
= depth; the time F3 stays under half-way = width. y: from F2's peak in the note's first 40 % to 80 % of the way to
the vowel's F2 = arrival.

**Tunnel check** (RULEBOOK tunnel-vision check): 1. the brain's r and y, everywhere they occur, not one word's
settings. 2. d73 put both in the brain (the body's r is the library's sung r, its timing the planner's). Not looked at:
l, w, coda r, the r-coloured vowel (er). 3. A quality version sings r and y the way trained singers do; this measures
both on safe sung data and fits the timing and depth. 4. Every r and y. 5. The user heard "pur-teh" and "meaowsic".

**Evidence.**
- The men (`d77_singers.json`, fit men's medians): r depth 0.78-0.87 (row 0.78-0.82, ri 0.82-0.83, stream / dream
  0.86 / 0.87), r_min ~1900-2100 Hz, width 93-126 ms; y arrival 74 ms.
- Ours today (`d77_model_today.json`): depth 0.58-0.72 (ri 0.58-0.61), r_min ~1530-1580, width 125-155 ms; y arrival
  140 ms, the vowel's F2 915 (back).
- Round 1 (`d77_search_r1.json`, 3 chains x 9, five numbers): 1.49 -> 0.73; the y did not move.
- Round 2 (`d77_search.json`, Y_CARRY added; one chain from round 1's best, two random starts): best 0.425 (R_LIGHT
  0.166, r in x0.40 / out x0.94, y x0.91, y hold x0.84, carry 0.03), second 0.610 (R_LIGHT 0.174, r in x0.46 / out
  x0.59, y x0.42, y hold x0.99, carry 0.284).
- Re-check on the held-out men (`d77_check.json`, the fit men's spread): today 4.04, best 2.01, second **1.57**: the
  second holds better and is the candidate (fit + held-out 2.18 vs 2.44).
- Whisper (22 lines, each line clipped at 0), today's default 0.472 -> candidate **0.524**: "Mary had a little lamb"
  0 -> 0.64, "happy birthday to you" 0.5 -> 1.0, "Old MacDonald" 0 -> 0.2; "the quick brown fox" 0.67 -> 0.56, one
  line 0.08 -> 0.

**Reading.** The sung r is lighter and quicker than ours, as d73 said on GTSinger, and VocalSet agrees: a shorter
entry and exit and a slightly weaker constriction; the y's transitions faster, with some of its front tongue carried
into the vowel. Our r stays somewhat deeper than the men's medians (0.68-0.79 vs 0.78-0.87) but inside their spread.
The speech recogniser reads the candidate better. Off until the user hears it.

**Heard.** User 2026-12-04 20:50 on `listen/userline_new.wav`, `row_new.wav`, `stream_new.wav` (today | candidate):
"honestly, our version Is better ... the B version Is too unpronouned". Rejected: stays OFF, today's r and y kept. The
men's lighter r measures closer but sounds under-articulated in our voice; ears over numbers.

**Trace.** `d77_row.py singers` -> `d77_singers.json`; `d77_row.py model` -> `d77_model_today.json`;
`d77_search.py fit` (-> `d77_search_r1.json`), `fit2`, `check`; `d77_listen.py`; Whisper: `d46_rend.py d77_new` with the
candidate's environment + `asr_suite.py d77_new --norender`.
