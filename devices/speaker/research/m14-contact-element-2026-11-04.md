# M14 — contact element for tongue / lip closures (2026-11-04)

User: "go" on HANDOFF next step 1 (contact element). Branch `stage-b`. Switch `SPEAKER_CONTACT=1` (default OFF after this
step: see the decision below).

## What was built (body, no new number)
- `g_tract.area_function(floor=0)`: the true open area (0 where tissue touches; the network still uses floor 1e-3).
- `score.frame_open`: per network cell, the same series-inertance mean as `frame_areas`, but a cell any part of which is in
  contact is 0; grows continuously from 0 as the walls part. `REL_FAST` opens it at the same published rate. `art['aopen']`.
- `phys_glottis.simulate_bcm_chunk(gap0, gap1, ctst)`: a cell's VOLUME keeps the floored area (solver stability); the FLOW
  through it sees G = min(A, gap). Each boundary next to a constrained cell adds the extra series inertance
  rho dx/2 (1/G - 1/A) per half-cell (integrated in momentum form, d(Lx U)/dt, so U -> 0 continuously as G -> 0), Poiseuille
  friction 8 pi mu dx/2 (1/G^2 - 1/A^2) (circular duct, backward Euler) and the Bernoulli exit loss rho/2 (1/Gmin^2 - 1/Amin^2)|U|;
  at contact U = 0 exactly. The |U|U terms on these boundaries (with the existing Borda-Carnot term) are solved implicitly
  (`_orifice_c`). Cells whose opening stays >= A_CLOSED are left free: vowels bit-identical (open vs floored area
  differ by < 2e-12 there).
- `singer`: passes the open areas per chunk; `DBG` per-sample record (diagnostics only).
- Measures: `m14_contact_check.py TAG [--real]` (probe + exact contact-boundary flow + release shape, real and ours by one code).

## Results (row line, P0 5.7; `renders/m14_{nocontact,contact1,contact2}.json`)
Pass criteria (HANDOFF next step 1), contact OFF -> ON:
| Criterion | Target | OFF (old floor) | ON | |
|---|---|---|---|---|
| flow through a held closure (instantaneous, at the contact boundaries, middle of hold) | ~0 | 53-142 cm^3/s | **0.0 exactly** (all 6 stops) | pass |
| pressure behind the closure | near lung (5.7 cmH2O) | 1.4-7.0 | t / d **4.5-7.7**; b 2.0 (peak 3.6) | pass (t, d); b partial (voicing into the large cavity) |
| release shape: share of the > 2 kHz energy of 12 ms in its first 4 ms | real medians t .24, d .33, b .38 (NUS men sung CV, same code; M12 read .19-.34) | .11-.92 | **.96-1.0** | **fail (worse)** |
| click count (`click_count.py`) | <= 7 | 7 | 24 | **fail** |
| pitch per note | unchanged | | unchanged (+-0.5 c) | pass |
| snap p99 / max | | 15.5 / 29 | 16.5 / 70 | worse (the bursts) |
Note: the old probe's `Q_mls` (5 Hz mean flow) still reads 8-82 cm^3/s with contact ON: it lags ~30 ms and cannot show a seal
inside an 80 ms hold. The exact measure is the instantaneous flow at the contact boundaries (`m14_contact_check.contact_flow`).

### Why the release got worse (measured, per-sample record `singer.DBG`, phrase "your boat gent-ly")
| Release | HF peak re vowel HF rms, OFF -> ON | jet source rms in the 20 ms after it, OFF -> ON |
|---|---|---|
| b (0.60 s) | 10x -> 93x (+19 dB) | 2.2 -> 0.0 dyn/cm^2 |
| t (1.29 s) | 48x -> 641x (+22 dB) | 112 -> 18 dyn/cm^2 |
| t of "-nt-" (1.85 s) | 57x -> 76x | 26 -> 0 dyn/cm^2 |
- The burst is physical in shape: the t release has 53 % of its energy in 2-5 kHz, peak 3.75 kHz (front-cavity ring), now
  driven by the real built-up pressure (7-8 cmH2O across the closure just before release). Its level re vowel is +9..+18 dB
  (real men -13..-6 dB, M5).
- The hiss after it is missing: the jet source takes its speed from the < 5 Hz mean flow (slice 1, chosen because the
  instantaneous flow chopped the noise at the voicing rate: "static"). With the old leak that mean flow was already
  40-140 cm^3/s at the release; with a real seal it is ~0 and needs ~30 ms to rise, while the cavity vents in ~10 ms. So the
  body releases its pressure as one bare burst = the click, now louder.
- First render (contact1): alternating samples growing just before each spike looked like a solver ring, and the |U|U loss
  terms were made implicit on the contact boundaries (contact2; kept: correct for large flows through tiny gaps, audio
  changed slightly). The per-sample record then showed the alternation is the 176.4 -> 44.1 kHz resampler's pre-echo of the
  burst, not a solver fault: the spike IS the burst above.
- Reading: the contact element is right (it is what the body does), and it exposes the next weak link in the same chain:
  **how the jet speed follows the flow**. Two-patch limit: the faster jet-speed state (`SPEAKER_JETFC`) is already on the
  rejected list for the old leaking closures; anything here is a design choice for the user.

## Decision needed (stopped here, CONVENTIONS: a failed criterion that needs a design choice)
Recommended: **jet speed from the pressure drop across the constriction** (Bernoulli, v = sqrt(2 dP / rho)), smoothed only
enough to take out the voicing ripple (the cause of "static"), instead of from the 5 Hz mean flow. It is the body's own
physics (the jet speed is set by the pressure across the opening), it is available the instant the closure opens, and
it falls as the cavity vents: frication right behind the burst, as in the singers. Then re-measure the four criteria, run
the gate, and listen against `judge_harness_kin2.mp3`.
Not recommended: tuning the burst down (a patch), or keeping contact off (back to a leaking closure).
