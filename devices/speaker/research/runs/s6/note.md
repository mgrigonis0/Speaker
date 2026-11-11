# s6 — stop point S2 after `b2_ear2` (Fable, 2026-11-11 21:55-22:35): is the breath's brightening the men's own?

Decision record: `../../plan-2026-11-11.md`, revision 6 (tables, reading, errors, decisions, what Opus runs next).
This folder keeps the numbers so nothing has to be rendered again:

- `tokens.json` — the probe's whole output (`prototype/s6_probe.py run full A D E`, ~25 min on 2 cores): per phrase and
  row, every vowel and nasal token ≥ 60 ms with the man's note, the lung pressure, ours / man bands re 100-500 Hz
  (0.5-1, 1-2, 2-3, 3-5, 5-8, 8-12 kHz) + level re the phrase's vowel median, cents, voiced share.
- `read.txt` — `python3 s6_probe.py read`: every table of revision 6, printed from `tokens.json` (no render).
- `held.txt` — `python3 s6_probe.py held`: the model alone, held aa / eh / ii at 130-290 Hz, 5.7 against the rule.

**Question.** `b2_ear2` moved the vowel bands +0.4 to +5.8 dB (predicted ±1), away from the men at 1-2 and 5-8 kHz:
accept the breath's brightening and amend revision 3's close rule ("not worse in any band"), or change the breath?

**Prediction.** Formed before the probe ran: (1) tokens under 195 Hz do not move between constant 5.7 (row A) and
the breath (row D), ±0.5 dB; (2) at constant 5.7 the gap at 3-5 kHz falls with the note by ≥ 3 dB per octave and the
breath brings it within ±2; (3) with the breath 5-8 and 8-12 kHz stand over the men on the high notes. None for row E
(the published rule both ways, floor 4.5 cmH2O).

**Reading.** Rows A / D reproduce `b2_map1` / `b2_ear1` to the decimal (bands and pitch).
1. Met: under 195 Hz D − A is 0.0 dB in every band (180 tokens); above +0.3 / +1.0 / +2.3 / +3.6 / +3.0 / +5.5.
2. Met, far beyond: at constant 5.7 the gap's slope is −9 to −19 dB per octave above 1 kHz (3-5 kHz: −2.0 dB under
   175 Hz → −18.5 at ≥ 270 Hz); with the breath −0.5 / −0.1 / +0.8 at 2-3 / 3-5 / 5-8 kHz, and the gap's spread is
   narrower in every band. The men's own bands do not fall with the note; ours at constant pressure do (flow swing
   383 → 224 cm³/s on held aa, 130 → 290 Hz).
3. Half met: 5-8 kHz +6 dB on notes ≥ 230 Hz (`V2_ASP`'s noise grows with the flow); 8-12 kHz not over.
4. Row E is worse than D: the notes under 175 Hz 3-15 dB under the men from 2 to 12 kHz, slope +11 / +14 dB per
   octave at 5-8 / 8-12 kHz. The floor stays.
5. ng: the scoreboard's +5.8 is a median over 9 tokens (mean +2.1); two are silent in every row; ours is 4-19 dB
   too loud re its vowels in six of the seven that voice. Step 5.

**Decided** (revision 6): the breath stays as coded; the close rule is read against the note (slope and spread of the
gap; the median only against the men's own spread); 3b-3 goes ahead on these settings.

- Map: none here, because the discovery lines (the body darkens with the note at constant pressure; the floor checked
  on the men) go into nodes 03 / 04 when 3b closes, with s2b's (revision 6, row 4).
