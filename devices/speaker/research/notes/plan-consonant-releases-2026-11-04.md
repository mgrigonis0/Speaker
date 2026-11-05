# Plan — Stage "consonant releases" (2026-11-04; amended after Routine 1, `routine1-2026-11-04b-plan-check.md`; approved: user "if its okay, then go")

**Why now (user, 2026-11-04 14:48, after Routine 2):** new order: (1) consonant releases as a short stage of their own
(the M14 seal + the hiss, taken forward from Stage C / S4), (2) then finish Stage B (jaw, vowel tongue rests, nasal N1,
side cavities), (3) then the rest of Stage C (high frequencies / 3D tract, S5). Reason: while every consonant clicks, the
rest of B cannot be judged by ear, and the seal only works together with the hiss (M14: seal alone = worse).

**Principle:** build on the published method, not new rules (Routine 2). Every number: published / measured / calibration
on the singers, declared. VocalTractLab is a yardstick only (GPL: read to understand, never copy; our code from papers).

## Sources
- Birkholz 2014, "Enhanced area functions for noise source modeling in the vocal tract", ISSP 2014, pp. 37-40
  ([PDF](https://tu-dresden.de/ing/elektrotechnik/ias/stks/ressourcen/dateien/forschung/publikationen/birkholz-2014-issp.pdf?lang=en)).
  Read via the fetch summary only so far: the constriction speed v_c is the flow **low-passed at 500 Hz** (first order);
  noise = Gaussian white through a first-order low-pass, lingual f_c = 0.15 v_c / d (d = 4 A_min / pi as summarised:
  to check, a diameter would be sqrt), labiodental and glottal f_c = 6 kHz; obstacle source at the incisors when the
  separation point is <= 2 cm behind them, wall source otherwise; gains set by analysis-by-synthesis on /afasaSaçaXa/
  (author-fitted). The source-law exponent in the summary (G |v| / cbrt(A)) disagrees with the VTL code (G |v|^3 sqrt(A),
  "Stevens") - **step S1 reads the PDF itself before anything is built**. Bursts are not covered by the paper.
- VocalTractLab backend `TdsModel.cpp` (read 2026-11-04, `research/routine2-2026-11-04.md`): same 500 Hz flow; noise only
  for outgoing flow; gain tapered to 0 below 0.15 cm^2 and above 0.5 cm^2; closures min 1e-4 cm^2.
- Singers: NUS-48E men sung (M4 / M5 / M12 references), VocalSet men's row line, Whisper word judge.

## Parts (what changes in the body)
1. **Seal ON** (`SPEAKER_CONTACT=1`, M14, built): closures are contact.
2. **Jet speed from the flow low-passed at 500 Hz** (published, Birkholz 2014), replacing our 5 Hz mean flow, and taken
   through the **true open area** G of the contact element (not the floored area), still capped at the lung-pressure
   Bernoulli speed. The source law stays option B (user-approved, M7 calibration) unless S1 shows the published law differs
   in a way that matters; then it is a decision for the user.
2b. **Release at its own time and rate (Routine 1 addition):** the true opening of a stop starts at the release time inside
   the chunk and grows at the published rate (Massey 1994 / Fujimura, ~100 cm²/s labial-alveolar, ~25 velar; to read in
   S1), per sample, instead of a linear ramp between 10 ms chunk edges (now ~12 cm²/s, starting on a chunk edge).
3. **Spectral shaping per place** (published): first-order low-pass of the noise, lingual f_c = 0.15 v_c / d, labiodental
   and glottal 6 kHz. Only if part 2 leaves the s / sh / z spectra outside the singers (known issue today).
Declared stand-ins: the noise generator (white noise scaled by the jet speed; a 1D tube cannot make turbulence) and the
glottal aspiration after /t/ (filtered noise). 500 Hz is a published model constant (kind: published, not fitted by us).
The jet speed has changed twice before (5 Hz; faster state rejected): this third change is allowed only because it goes
back to published data, and the stage stops if it fails.
4. Nothing else. No burst tuning, no hand gain. If the criteria fail after parts 1-3: stop and report (two-patch limit).

## Steps and fixed pass criteria
**S0 baselines (measure before building, no model change):**
- fix `m14_contact_check`: our release search window starts after the previous stop's release (the d of "gently" was given
  the t release of "boat");
- fetch all NUS sung files (`tools/fetch_nus_all_wavs.py`) and recompute the singers' release shape (now 6-17 tokens per
  stop); stops with < 15 tokens are reported, not judged;
- word judge (`judge_words.py`) on the singers, `kin2` and `nocontact`;
- click counter on the VocalSet men's row line (what real singing scores on our own counter);
- VocalTractLab: build the library, render the same line (sung timing), same measures (release shape, level, clicks, word
  judge). Yardstick, not a pass criterion.

**S1 read** Birkholz 2014 (and the paper(s) it cites for the source law) and Massey 1994 / Fujimura for the release rate;
record the equations and numbers exactly (unreadable = flagged).

**S2 build parts 1-2, then measure** (row line, P0 5.7):
| # | Criterion | Pass |
|---|---|---|
| C1 | flow at contact boundaries during holds | 0 |
| C2 | pressure behind t / d / k at release (mean and max of the snapshots over the hold) | within 20 % of lung pressure |
| C2b | voicing in voiced closures (b, d): voice bar level re vowel (M4 / M5 measure) | inside the singers' range |
| C3 | release shape: share of > 2 kHz energy in the first 4 ms of 12 ms (`m14_contact_check.py`) | inside the singers' IQR per stop (t 0.11-0.53, d 0.20-0.42, b 0.18-0.54) |
| C4 | release level re vowel (M5) | inside the singers' IQR (t -13.3..-5.9, k -11.3..-3.5, p -12.7..-1.4 dB) |
| C5 | clicks (`click_count.py`) | <= 7 (kin2) and <= the singers' max from S0 |

**S3 (only if needed) part 3, then:**
| C6 | consonant measures inside the men's IQR (`spectro_compare.py`) | no fewer than kin2; s / sh centroids inside |
| C6b | s / f levels vs the M7 targets (calibration c1 was fitted with the 5 Hz speed) | inside; one declared re-fit of JET_AD / JET_AQ allowed, validated on held-out sh / z / dh |

**S4 whole:**
| C7 | regression gate | no new regressions vs `gate_last.json` |
| C8 | word judge | first number reported; not lower than kin2 |
| C9 | spectrograms side by side (ours / singers / VTL) | no hard full-band edges at the releases |
| C9b | hiss modulation at the voicing rate in z / dh, ours vs singers | inside the singers' range (the "static" risk) |
| C10 | **user listens** against `judge_harness_kin2.mp3` | user's call |

Approval per stage (CONVENTIONS): once agreed, S0-S4 run without a "go" each; stop for C10, for a design choice (e.g. the
source law in S1), or for a failed criterion after part 3.

## Time
S0 ~1-1.5 h (VTL build, renders); S1 ~30 min; S2 ~1 h; S3 ~1 h; S4 ~30 min (gate 10 min). Renders ~5 min each.

## Results S0-S2 (2026-11-04 ~15:00-16:30) — STOPPED at S2 (failed criterion that changes the plan)
**S0 baselines.** Release window fixed in `m14_contact_check.releases` (also `--wav` mode). All 96 NUS files fetched.
Click counter on real singing (VocalSet men's row line, 10 singers): 0, 0, 0, 0, 0, 0, 1, 1, 2, 6 (max 6); VocalTractLab 0;
ours kin2 5 (mp3), nocontact 7. VocalTractLab built from source (`/home/claude/ref/vtl`, direct g++ build; googletest
fetch blocked) and the full line rendered (`tools/vtl/row_full.seg`, German speaker JD3, spoken pitch): releases b .50 /
d .24 / t .00 share, levels -22 / -18 / -10 dB re vowel (inside or near the singers). Word judge: model fetched, not run
yet. **S1 read.** Birkholz 2014 (text via fetch): p_s = G |v_c|^3 sqrt(A_min) (Stevens 1998 p. 103), v_c = flow low-passed
first order at 500 Hz, lingual f_c = 0.15 v_c / d (d printed "4 A/pi", a diameter needs the sqrt). **Our option B law has the
same v^3 but no sqrt(A)** (the published law quietens the hiss at tiny openings): noted for the user, not changed.
Massey 1994 (MIT MS thesis, core.ac.uk 4400366) §2.3 / §2.6, from Fujimura: 100 cm^2/s labial and alveolar, 25 velar
(**verified**); intraoral pressure "close to the subglottal pressure"; transients "typically around 15-20 dB weaker than
the following vowel".
**S2 built** (switches, all default OFF / inactive): jet speed through the true opening; release per sample at its own
time and the published rate (`SPEAKER_RELTIME`, acts with `SPEAKER_CONTACT=1`); 500 Hz speed = `SPEAKER_JETFC=500`;
implicit Borda-Carnot everywhere (`SPEAKER_IMPBC`, no effect, off).
| Criterion | rs1 (seal + 500 Hz + release timing) | rs3 (same, velum membrane off) |
|---|---|---|
| C1 flow at contact | 0 | 0 |
| C2 pressure behind t / d | 4.6-7.7 (b 1.9) | 6.2-7.5 (b 1.9, peak 5.0) |
| C3 release share (first 4 ms) | .73-1.0 **fail** | .56-1.0 **fail** |
| C4 release level re vowel | t +11 / +19 / +44 dB **fail** | t +16 / +32 / +43 **fail** |
| C5 clicks | 1 (counter fooled: one +44 dB spike sets the file's normalisation) | 1 (same) |
| release times | on the score's release (was up to 10 ms late) | same |
**Two interactions found (measured, per-sample record):**
1. **Velum membrane under a sealed closure:** the Dang 2016 drum-head (published for the small pressures of vowels) has no
   static support; behind a seal it bulges 2-14 cm^3 (up to ~1.6 cm of velum travel; flows up to 480 cm^3/s), venting the
   oral pressure into the nose. A raised velum pressed on the pharyngeal wall cannot do that. Not the spike's cause (rs3).
   Belongs to "finish Stage B" (velum).
2. **The spike = high-frequency ringing of the tube in front of the release:** after the opening, the front cavity rings at
   ~14-18 kHz with a swing at the lips (±20-35 cm^3/s) larger than the flow through the opening (5-9 cm^3/s): a grid-level
   mode of the 1D tube, whose losses stop growing above 8 kHz (sqrt(f) bands end at `HF_FC` 8 kHz).
   **Measured on every release, same code: energy 10-20 kHz re 2-10 kHz in the 12 ms after release: singers (NUS men, n 6-73
   per stop) median -13.5 to -18.6 dB; VocalTractLab -10 to -34; ours with the seal OFF 0 to +15 dB, ON -17 to +20 dB.**
   Our releases carry 20-35 dB too much above 10 kHz, seal or not: this is the long-known "~12 kHz harshness from the
   tract (S5)", and the most likely physical content of the user's "clicks". The seal makes it louder.
**Consequence:** the click is mainly a Stage C / S5 problem (high frequencies of the tube), not only the jet. Plan change
needed → user decision (Routine 2 trigger: failed criterion).

## Test 1 (2026-11-04 evening, user: "run test"): sqrt(f) wall losses continued above 8 kHz — NO EFFECT, off
Built (`SPEAKER_HFX=1`, default off): the Stage A law HF_MULT = sqrt(f_c / 500 Hz) continued with bands 8-16 / 16-32 /
> 32 kHz (multipliers 4.757 / 6.723 / 9.514; friction on the branch flows and thermal loss on the section pressures). No new
number. Renders hx0 (seal off + HFX), hx1 (seal + 500 Hz jet + release timing + HFX). M15, release HF (10-20 kHz re 2-10 kHz):
| Release | singers' median | nocontact | hx0 | rs1 | hx1 |
|---|---|---|---|---|---|
| t (boat) | -16.5 | +4.7 | +5.9 | +0.1 | -0.1 |
| d (gently) | -18.6 | +9.6 | +9.4 | -0.7 | -2.0 |
| t (gently) | -16.5 | - | - | +20.2 | +18.3 |
| d (down) | -18.6 | +2.7 | +2.3 | -18.4 | -18.4 |
| t (stream) | -16.5 | +6.0 | +5.7 | +6.8 | +6.2 |
Clicks 7 → 8 (hx0), 20 (hx1); release levels unchanged (hx1 t +18 / +41 / +10 dB); pitch unchanged. **Reading:** the excess
is not missing boundary-layer friction (that law grows only sqrt(2) per octave; 20-35 dB is missing). What damps a real
tract above ~8 kHz is outside the 1D tube (3D cross-modes, the finite mouth's radiation, tissue absorption): the S5
question. Next (user decision): research what damps the real tract above 8 kHz and how working models handle it
(VocalTractLab runs ~40 sections at 44.1 kHz: its grid cannot ring at 14-18 kHz), then a plan for approval.
