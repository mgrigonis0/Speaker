# Stage 1 — noise sources (opened 2026-11-10 15:10, user "go")

**Question.** Why are v2's noise sounds too quiet alone (R42: f th z sh hh 12-17 dB below the men, t k silent through
the stop), and do a few declared source gains, calibrated once, bring them into the men's range?

**Prediction (before; batch A = diagnosis, batch B = calibration).**
- A. Switching the sources off one at a time on sounds alone (a-C-a): with the jet noise off, s z sh fall by more than
  15 dB, but **f, v and th change by less than 1 dB** — reading v2's code, a jet that leaves at the lips or at the teeth
  edge gets neither the teeth term (it is not behind the teeth) nor the free-jet term (there is no edge after the last
  cell): these sounds have no source at all, so no gain can fix them. With aspiration off, hh falls by more than 10 dB
  and nothing else moves by 1 dB.
- B. After adding the missing exit source (if A confirms) and fitting at most four gains (teeth dipole, free jet, lip /
  teeth-edge exit, aspiration) to the templates of three men who are not in the bench lines (KENN, SAMF, ZHIY): against
  the other three men (JLEE, JTAN, VKOW) s z sh hh f th v pass alone (distance ≤ their p90); t and k come closer by at
  least 2 dB but need not pass (burst shape is stage 2 / 3); fast bench: fricatives' gap to man-vs-man +7.1 → ≤ +5.0 dB,
  stops +6.0 → ≤ +5.5, no class worse by more than 0.3 dB; gate's vowel, tube and losses checks unchanged.
- Course change if: a fitted gain ends at its bound, or the level is right and the distance still fails (then the colour
  of the noise — where the source sits, the cavity in front of it — is the gap, and that is a physics change, not a gain).

**Reading (2026-11-10, batches A and B; stage not closed).**

*A. Diagnosis (`noise_cal.py diag`, `diag.json`).*
- f and v: no change with any source off (f −58.2 dB, the floor) — **confirmed: no source at all.** The jet's speed for a
  lip constriction was also being read from a trachea edge. th: the free jet changes it by 1 dB (prediction < 1: just
  missed; it has a source, 13 dB weak).
- hh: aspiration off changed it by 0.2 dB (prediction > 10 dB: **missed**) — the aspiration source did nothing. Cause:
  v2 added Story's LeTalker noise **flow** (cm³/s) as a **pressure** (dyn/cm²). The old engine had it as a flow
  (`archive/phys_glottis.py`); the unit was lost in the R36 rewrite and no check looked at hh.
- s z sh: the teeth dipole is the whole sound (s −50 → −57, sh −34 → −56 with it off), 6-16 dB weak.
- t k p: no source moves them inside the labelled stop; the men have −38...−40 dB there.

*Fixes kept as default (physics corrected, no new number; `runs/s1_fix`: fricatives −0.31 dB, nothing worse, gate re-recorded):*
aspiration is a flow source beside the glottal flow at the published level (`V2_ASP` = 1); the free-jet term acts on the
first edge downstream of the constriction, which for a lip constriction is the lip radiation edge; the constriction's
flow is read from its own edge.

*B. Calibration (`noise_cal.py fit`, 26 evaluations, `fit_log.txt`; fit men KENN SAMF ZHIY).* Best JET 1.4 (was 0.19),
JAQ 0.35 (0.10), ASP 11.2 (1.0); none at a bound. Judged on what was not fitted:
- the other three men, sounds alone (`judge_*.json`): **s, z, hh, dh, p pass** (before: dh, p); th 10.4 vs 8.9, jh at the
  line; **sh, ch, f, v, t, k fail**. Prediction "s z sh hh f th v pass": **met for s z hh, missed for sh f th v.**
- fast bench (`runs/s1_gains`): fricatives' gap to man-vs-man **+7.1 → +3.8 dB** (prediction ≤ +5.0: met), s +6.1 → +1.3,
  hh +10.8 → +7.6, test songs −1.0 dB (fit songs −0.35), all 11.8 → 11.1; stops +6.0 → +6.0 (prediction ≤ +5.5: missed);
  no class worse.
- **Not made default:** at JET 1.4 our sh alone is 13 dB **louder** than the men's (−15 vs −28) and ch 9 dB louder, while s
  is right. One teeth gain cannot serve both: in the plan the s constriction ends 0.14 cm behind the teeth edge (a third
  of a cell), where the old engine's hand-picked ramp gives the teeth source 35 % weight, and sh sits 0.9 cm behind with
  100 %. The men's s is 5 dB below their sh; ours is 15 dB below. That is the plan's place for s (and the ramp), not a gain.
- The cost surface is almost flat in the gains (1.16 → 1.10): with the level right the distance still fails. Per the
  course-change rule above: **the colour and the shapes are the gap.** sh: the men peak at 3 kHz and fall above, ours
  rises to 7 kHz with nothing below 2 kHz (lips wide open at 5 cm², no front cavity). f: a 1.5 cm long lip tube of
  0.1 cm² in the plan; even ten times the gain leaves it at −50 dB. z: fully adducted folds, so too little flow for hiss.
  t k: the release noise falls outside where the men's labels put it.

*A check on the yardstick (measurement; `room.py`, `runs/m_r41_dry`, `runs/m_r41_room`).* The men's voiceless consonants hold
−26...−34 dB of 100-600 Hz energy that ours lack. Measured on their p t k holds: a tail in 100-300 Hz only, −24 dB at
40 ms and −35 dB at 130 ms, the same for all six men → the room / recording chain. First reading (reverberation in every
band) was wrong: deep silences are at the −60 dB floor and 300-600 Hz is at −43 dB by 40 ms. Adding the measured tail to
our side of the comparison (`HB_ROOM=1`) moves the stored R41 renders by fricatives −1.0, stops −0.5, all −0.07 dB: real
but small, about an eighth of the fricative gap. (`runs/m_r43_room`: the R43 renders 10.85 → 10.72.) Left **off** by default; the mp3-decoded re-measure of R41 matches the
stored table within 0.06 dB.

*Proposed next batch (needs the user's go: it merges stage 2's fricative shapes into stage 1).* Fit the sibilants and
fricatives as one subsystem: per sound a few shape numbers within anatomical bounds (place behind the teeth, channel
area, lip opening / rounding; for z v dh the glottal opening) together with the three shared gains, on the fit men;
judged on the other three men and the test songs; then an audition (the gains raise aspiration 11 times: the ear must
say whether that is breath or hiss).


---

## Batch C — the stop as one subsystem (opened 2026-11-10 19:56, user "go" after listening session 1)

**Question.** Session 1's notes name three stop faults — hiss at closures, dead holds ("cuts"), missing p / t — and
`stop_edges.py` measures all three on R43 (mean |error| per stop 76 dB fit songs / 81 test songs, sum of four numbers).
Where do they come from, and does putting each part where the men put it fix them?

**Found before predicting (measurements, not changes).**
- The bench maps a man's stop label straight onto the closure: closed from the label start to its end, released at the
  end (`human_bench.timeline_from`; plan checked frame by frame). The men's labels hold closure **and** release: a burst
  detector (2-8 kHz rise of 15 dB after the closure minimum), checked on our own renders where the release is known to
  be at the label end (reads 0.97, 0.90-1.00 by stop), finds the men's release at **b 0.82, d 0.74, g 0.65, p 0.75,
  t 0.51, k 0.57** of the label (fit men KENN SAMF ZHIY, 73-249 tokens per stop). So our closures last 1.2-2 times too
  long and the release lands where the men are already in the next vowel; for t and k half of the label that is burst
  and aspiration in the men is silence in ours.
- The glottal opening of p t k is timed to the release (widest 10 ms before it, re-adducting over 50 ms after, M9), so
  it moves with it: aspiration should appear once the release is in the right place.

**Prediction (batch C1: release where the men release; skill timing, measured, + 0.03 for the detector's bias).**
Closure = label start → start + f × duration, f = b 0.85, d 0.77, g 0.68, p 0.78, t 0.54, k 0.60.
- `stop_edges.py`, test songs: hold (3-8 kHz) error of t and k from −40 / −36 dB to within ±15 dB; mean |error| per stop
  81 → below 55 dB. p: its release stays weak (it was −60 dB, absent, in R43; a separate fault).
- Closing hiss (b d g k +7...+19 dB) unchanged: not addressed by this batch.
- Fast bench: stops' distance down by at least 1 dB; no class worse by more than 0.3 dB. Gate: plan and sound unchanged
  (the bench mapping is not the body).

**Reading C1 (full 64 lines, current body; `runs/s1_c0` old mapping, `runs/s1_c1f` new; `edges.json` in each).**
- Stop edges, mean |error| per stop: fit songs 76.0 → 41.6 dB, **test songs 80.0 → 34.0** (prediction < 55: met).
  t hold error (test) −40 → −8 dB, k −36 → +3 (prediction within ±15: met). p release (test) −24 → −7 dB: better than
  predicted (it was the timing, not only a missing source).
- Bench distance (gross check): stops 14.2 → 12.5 dB, all 11.0 → 10.6, test songs −0.48; 11 sounds better, none worse.
  Vowels next to stops improve too (aa −1.9, uh −1.7, ih −1.0): the vowel now starts where the man's starts.
- Gate unchanged (the mapping is not the body). Kept: `HB_RELFRAC=1` (default).
- Left: closing hiss (d +15 fit / +3 test, k +9 test, b +6 / +10; g +27 on 2 tokens); aspiration after p t k weak
  (holds: p −17, t −8 dB test); a-k-a traced sample by sample: the closing hiss of k is the jet source (−18 dB with it,
  −42 without), the gap after the burst is the aspiration source 25 dB below the men's.

**Prediction C2 (aspiration level; written while the scan renders, before any result is read).** V2_ASP 3 and 9 (the
gain fit of batch B said 11.2) with the new mapping. At 9: p t k hold (3-8 kHz, test songs) within ±6 dB of the men;
hh distance down by more than 1 dB; vowels' distance within ±0.3 dB (aspiration also flows during voicing: a worse
vowel would mean breathiness). The level is chosen on the fit songs, read on the test songs; the ear decides.

**Reading C2 (`runs/s1_c2_asp3`, `runs/s1_c2_asp9`, against `s1_c1f`).** Chosen on the fit songs: stop edges 41.6 (ASP 1)
→ 40.7 (3) → **37.7 (9)**. Read on the test songs at 9: 34.0 → **28.8**; holds p −17 → +2, t −8 → −6, k +3 → +3 dB
(prediction ±6: met, t at the line); hh distance −0.63 dB (prediction > 1: missed; at 3 it was −1.5); vowels −0.01
(prediction ±0.3: met, no sign of breathiness on the bench); all +0.07. **Not made default yet: the ear decides**
(session 2). Batch B's level (11.2) and this one (9, from different sounds) agree within 2 dB.

**Listening session 2** (page "Speaker listening session 2 — stops", spec `../../listening/s2.json`, key `s2.key.json`):
6 blind pairs R41 vs C1 (today's source fixes + release timing) and 6 pairs C1 vs C1 + aspiration 9×, stop-rich lines, half
from the test songs. Pairs, not ratings: session 1 showed ratings are too compressed to rank, while pairs decide a change.

**Reading of listening session 2** (answered 2026-11-11 00:20; `../../listening/s2.answers.json`).
- Aspiration 9× vs without: **5 of 6 for 9×, 1 same, 0 against** ("less muffled", "end 'day' more natural"). Made default
  (`body.json` V2_ASP 9, kind calibration, with its open question); gate re-recorded; baseline → `s1_c2_asp9`.
- R41 vs C1 (source fixes + release timing): **C1 2, R41 3, same 1**: no preference by ear. Kept: the source fixes repair
  real errors and the release points are measured, but neither is confirmed by ear.
- Notes name, again or newly: d heard as t ("d should have its own frequency"), p in "please" missing, w silent / too low
  ("away", "when"), r weak, l with a hiss, ch as plain hiss, s dull, h weak, m n t in "moment" muffled, wrong pitch on
  some notes, muffled overall.
- **Transfer check of the one skill number measured today:** release points on the six NUS women (ADIZ MCUR MPOL MPUR NJAT
  PMAR, not used anywhere before): b .82 (men .82), d .74 (.74), g .67 (.65), p .70 (.75), t .41 (.51), k .55 (.57).
  The timing carries to women except t (10 points earlier) and p (5).
