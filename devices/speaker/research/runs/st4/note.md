# st4 — step 4 (stops) on 3b's settings, first items (Opus, 2026-11-12 18:40-21:00) → STOP POINT S2

**Question.** Step 4's first items: (1) P1's table re-read by note on 3b's settings, both bodies (revision 7 decision
5, revision 8 decision 5: `V2_ASP`'s re-read); (2) the closing hiss, "probe first: time spent at near-closed areas vs
measured closing speeds; 10 ms frames suspected" (plan step 4).

Plan: `../../plan-2026-11-11.md` step 4, revision 7 decision 5 and revision 8 decision 5 first. Settings: `body.json` as
3b closed (`runs/b3c`); baseline `b3c_m`.

**Prediction.** For (1) and the plan probe of (2): none (measuring). For batch st4-a, below.

## Prediction for batch st4-a, written before it ran (SPEAKER_VTGT=1, contact at the path's peak speed)
- Plan (`st4_probe.py plan`, men): time at 0.01-0.10 cm² before contact, median 9.6 → ≤ 4 ms; the area's closing
  rate at contact / its peak 0.17 → ≥ 0.5. Release side unchanged within 1 ms (the fall is anchored as before).
- Sound, men's 64 (`bench.py run st4a_m --set SPEAKER_VTGT=1`): the closing edge of b d g moves toward the men (fit
  songs d +13, g +26, b +5 dB → each within ±6); p t stay at the floor (−60, the glottis is open: no voiced noise to
  shape); stop edges test 31.5 → ≤ 30; vowels paired within ±0.1 dB, failing ≤ 4 %, 0 non-finite.

**Reading.**

### 1. P1's table by note (`prototype/asp_bynote.py`; `runs/b3c_m/asp_bynote.json`, `runs/b3c_w/asp_bynote.json`)
Ours − the singer, dB re each file's vowels; breath = 10-40 ms after the singer's release; h = middle half; kHz = mean
frequency 1-10 kHz, ours / singer. Men's note bands for the men, hers for the women.

| row | breath after p t k, 0.3-3 / 3-8 kHz | its slope, dB / octave | colour after p t k | h, 0.3-3 / 1-10 kHz | h slope | h colour |
|---|---|---|---|---|---|---|
| men (60 / 21 tokens) | −16.1 / −13.6 | −4.7 / +0.5 | 4.7 / 2.5 kHz | **+7.7 / +16.4** | −13.1 / −8.4 | 5.2 / 2.4 |
| women (74 / 27) | −7.1 / −0.6 | **+9.9 / +13.3** | 4.8 / 2.5 | **+14.0 / +19.9** | +3.1 / +1.1 | 5.2 / 2.2 |
| P1, men, one pressure (× 9) | −14.8 / −10.3 | — | p 3.7, t 6.9, k 5.1 vs 2.2 / 4.8 / 2.4 | +8.0 / +18.1 | — | 5.4 / 2.4 |

- **The men: P1's numbers stand on 3b's settings,** and do not move with the note at 3-8 kHz (+0.5 dB / octave): their
  breath rises only above 195 Hz and few stops sit there. One constant still serves two things ~25 dB apart (h too loud
  by 8-16, the breath after p t k short by 14-16).
- **The women: the noise grows with her note.** Her breath after p t k is near the singer overall but rises +13 dB per
  octave at 3-8 kHz (330-400 Hz notes: +7.9 dB over her); her h is 14-20 dB over the singer at every note band. Revision
  8's +6.1 dB / octave in her 5-8 kHz vowels is the same noise. Its cause is her pressure (9-15 cmH2O from folds with a
  man's threshold, revision 7's debt): written down for step 8 (`runs/b3c/note.md`).
- Both bodies: the noise after a release is too bright (4.7-4.8 against 2.5 kHz): the jet source at the opening edge
  (P1 reading 4; step 6).
- `V2_ASP` is not changed (its value moves only with pairs). What the table says for a pair set: a lower `V2_ASP`
  helps h in both bodies and her stops, and costs the men's p t k breath; one constant cannot fix both.

### 2. The closing probe (`prototype/st4_probe.py plan`; `runs/st4/plan.json`, `plan_women.json`; nothing rendered)
The narrowest cell per 0.1 ms as v2 moves it, around every stop of the 64 phrases, at the plan's 10 ms frames and at
2.5 ms frames (the same gestures):

| body, frames | before contact at 0.01-0.10 cm² | after release at 0.01-0.10 cm² | release − label end | closing rate at contact / its peak |
|---|---|---|---|---|
| men, 10 ms | **9.6 ms** (d 14.0, g 15.5, t 11.9) | 5.7 ms | −3.1 ms | **0.17** |
| men, 2.5 ms | 8.4 | 2.7 | −0.6 | 0.20 |
| women, 10 ms | 9.1 | 5.7 | −3.0 | 0.16 |
| women, 2.5 ms | 8.1 | 3.8 | −0.3 | 0.21 |

- **The 10 ms frames are not the closing hiss's cause** (9.6 → 8.4 ms at four times the rate); **they are the release's**:
  the gap opens twice as slowly and 2.5-3 ms early at 10 ms frames.
- **Our closure eases into the wall; people's do not.** At contact our gap closes at 0.17 of its peak rate; lips and
  tongue are near their peak speed at closure and keep moving into the contact (Löfqvist & Gracco 1997, lips; 2002,
  tongue tip and body: the virtual target lies beyond the wall). Two causes stack (held postures aa / ii, `score`'s own
  geometry): p t d reach contact at gesture share 0.95-0.985 (their target sits just past the wall, so contact comes late
  on the min-jerk path, at 0.80-0.88 of its time), and the area itself eases into contact (dA / d share at contact
  0.18-0.34 of its peak). k from aa contacts at share 0.65 at full rate — and k is the stop whose closing edge already
  sits with the men (−6 / +6 dB).

### 3. Batch st4-a: contact at the path's peak speed (`SPEAKER_VTGT=1`, `score.py`; default 0)
A stop's target is moved out along its own direction so that contact falls at share 0.5 (the min-jerk path's peak speed);
contact stays anchored on the singer's closure; no new number. Rows: plan `runs/st4/plan_vtgt.json`; sound `runs/st4a_m`
(the men's 64, `--set SPEAKER_VTGT=1`), against `b3c_m`.

| | b3c_m | st4a_m | prediction | |
|---|---|---|---|---|
| plan: before contact at 0.01-0.10 cm² | 9.6 ms | 6.1 (4.4 at 2.5 ms frames) | ≤ 4 | missed |
| plan: closing rate at contact / peak | 0.17 | 0.37 (0.40) | ≥ 0.5 | missed |
| plan: after release at 0.01-0.10 cm² | 5.7 ms | 3.7 | unchanged ± 1 | missed (better) |
| stop edges fit / test / all | 40.2 / 31.5 / 34.2 | 35.3 / **26.5** / 29.9 | test ≤ 30 | **met** |
| closing, ours − man, fit (test): d | +13 (+2) | **+24 (+16)** | within ±6 | **missed, the other way** |
| b | +5 (+11) | +11 (+23) | within ±6 | missed |
| g | +26 (+1) | +24 (+2) | within ±6 | missed |
| t, test songs: closing / release / \|err\| | −12 / −5 / 30.3 | −4 / 0 / **15.3** | p t at the floor | not predicted |
| distance, paired per token: stops | | −0.58 ± 0.17 dB (38 of 51 moved better) | | |
| vowels | | **−0.13 ± 0.05 dB**, 9 tokens > 1 dB (20 of 25 moved better) | within ±0.1 | missed (toward the singer) |
| failing, p90, non-finite | 2.7 %, 16.3, 0 | 2.7 %, 15.6, 0 | ≤ 4 %, 0 | met |

- **The stop edges improve by 5 dB on the judge songs, but not where predicted.** The gain is t, p, k (t's closing and
  release both move to the men: test |err| 30.3 → 15.3); the voiced stops' closing edge gets **louder** at 3-8 kHz
  (d +11 / +14 dB). Not explained; two readings to check, neither run: (a) contact now falls 1.7-3 ms after the label
  onset at 10 ms frames (plan probe: +3.1 ms for d), so the 15 ms closing window holds more open gap; (b) a fast closure
  of a voiced tract is an impact: the displacement flow of the closing wall (`V2_DISP` is 0) or the area's step at
  contact at 10 ms frames.
- **The vowels move**, toward the singer (ih −0.60, the vowels next to d t), outside revision 8's ±0.1 "unchanged".
- Women at `SPEAKER_VTGT=1`: not run.

→ **STOP POINT S2** (a batch missed its prediction in a way the plan does not cover: the voiced closing edge moved the
other way while the stop edges improved, and the vowels moved). Nothing made default; `SPEAKER_VTGT` stays 0; gate green.
For Fable: whether "contact at peak speed" is the design (people's kinematics; the t / p / k gain) with the voiced
closing as its own question, whether step 4 moves to finer control frames first (they are the release's 3 ms and half
the remaining near-closed time), and what pairs the ear gets.

- Map: none here, because nothing in the body changed by default (a probe and a switch at 0); the discovery lines go in
  when step 4 decides.
