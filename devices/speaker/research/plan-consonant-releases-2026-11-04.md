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
