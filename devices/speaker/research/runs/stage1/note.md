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
