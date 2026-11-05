# Plan — Stage K: the consonant body (2026-11-04; approved: user "go" 22:46, K-a threshold re-set 22:53: ≥ 0.8 of the singers; VocalTractLab dropped as a yardstick, kept only as readable source for published methods)

**Why (user, 2026-11-04):** "think of the consonant reproduction and see where it's coming from" → the clicks and unclear
words are the sum of missing body parts (`consonants-whole-view-2026-11-04.md`): no jaw, rigid contact, no cavity
expansion, no voice bar, unsupported velum, hiss late and from a stand-in law, 1D ringing above 10 kHz. Every data gap is now
filled or has a measurement planned (`stage-k-data-2026-11-04.md`). This stage replaces "consonant releases" (stopped at S2)
and the Stage B remainder that concerns consonants.

**Aim it serves (BODY-MAP §7):** acceptance step 1 — the user hears the words; step 2 — consonants on spectrograms inside the
singers' ranges. Not in this stage: women (slice 2), styles, real-time port.

**Rules:** data first, then build; every number declared (measured / published / calibration) at birth; ≤ 3 hand-picked
numbers per group, else stop and report; two-patch limit per part; regression gate after every model change; ears before
numbers; every result into the map in the same commit; render time per second of audio recorded after every part
(real-time alarm, open-items F).

## Where it sits on the map
Nodes 01 (timing), 04 (glottis at consonants), 06 (acoustics > 5 kHz), 07 (walls, voice bar), 08 (jaw, tongue, /l/),
09 (contact, release), 10 (velum), 11 (turbulence), 12 (measures). Couplings touched: jaw → tongue + lips; closure →
pressure → voicing (expansion); closure pressure → velum → nose; closure → release → jet + front cavity; glottal abduction ↔
aspiration; constriction ↔ voicing; tract ↔ folds (pitch inside consonants: re-check).

## K0 — Measure first (no model change)
| # | Measure | Data | Gives |
|---|---|---|---|
| K0.1 | **Why VocalTractLab's 1D does not ring and has soft edges** (the step Routine 2 made "main next" and never run): the same b / d / t / s through both tubes; edges at 1 ms and spectra (closure, hold, release, noise after); grid, rate, radiation, losses near the lips, from their papers / source (GPL: read, never copy) | `tools/vtl`, our renders | what in the tube itself makes our edges hard, before any body part is added; Whisper word score of the VocalTractLab line (K-a reference) |
| K0.2 | **Jaw**: chin / lower-incisor and tongue trajectories per VCV; jaw share of the closing movement per place; speeds; jaw per vowel | USC rtMRI, 35 men (2D, 83 fps); USC 3D vowels + "clench" | jaw targets and gestures (measured) |
| K0.3 | **Cavity in voiced vs voiceless stops**: pharynx width at fixed levels, larynx height, tongue root during b d g vs p t k closures | rtMRI, 35 men; Rothenberg 1968 (6-10 ml, τ 70-90 ms) as the check | active expansion as articulator movement (measured) |
| K0.4 | **Velum under pressure**: velum position / shape in stop closures vs vowels | rtMRI, 35 men | the movement the velum is allowed (our membrane: ~1 cm) |
| K0.5 | **/l/ in 3D**: lateral channel areas and lengths, where they split and join | USC 3D /ala/, ≥ 10 men; Zhang & Espy-Wilson 2003 | /l/ side paths (measured) |
| K0.6 | **Consonant shapes in a / i / u** (midsagittal) | rtMRI VCV, 35 men | context-dependent targets (Birkholz 2013 method) |
| K0.7 | **Front cavity in 3D** for s ʃ f θ: cross-section shapes, teeth distance, A_min | USC 3D, 35 men | √A and obstacle distance for the jet law; the facts for the 1D / 3D decision (K4) |
| K0.8 | References completed: release shape on all 96 NUS files (n 6-17 today); formant transitions into / out of each consonant (never measured: NUS sung + Jongman F2 onsets) | NUS, Jongman 2000 | criteria below |
Every K0 result goes into its node with its measurement caveats (supine speech, 2.4 mm pixels).

## K1 — Shape (listening check at the end)
1. **Jaw** as an articulator carrying the tongue outline and lower lip; vowel jaw positions and gestures from K0.2; tongue
   targets refitted *relative to the jaw* (fixes the tip rests at the fit floor).
2. **Seal on** (`SPEAKER_CONTACT`, built) with **contact from the geometry**: closing / peeling along the overlap of the
   outline with the wall, release per sample at the measured rate (built, Massey) — no new numbers.
3. **Velum held** when raised: static tension / wall contact limiting its movement to K0.4; the Dang drum-head stays for
   vibration.
4. **/l/ side channels**: two lateral tubes from K0.5 (the network supports branches).
5. **Context-dependent consonant targets** (Birkholz 2013: weighted mix of measured shapes in a / i / u) from K0.6,
   replacing overlay order.
6. **Glottal opening** per Ridouane / Hoole & Bombien: /s/ + stop = one opening in the /s/; peak timing per place.

## K2 — Air (listening check at the end)
7. **Active cavity expansion** in voiced stops as articulator movement (larynx lowering, pharynx widening, tongue root),
   sizes and timing from K0.3 — not a volume sink. Passive walls stay (our ~1.0 ml/cmH₂O vs measured 0.4-0.7: checked here).

## K3 — Sources (listening check at the end)
8. **One published jet law** (Birkholz 2014 / Stevens 1998): speed from the flow at 500 Hz through the true opening,
   p = G |v|³ √A, first-order colour f_c = 0.15 v / d for lingual, 6 kHz labiodental and glottal; obstacle source at the
   incisors when the jet separates ≤ 2 cm behind them (K0.7), wall source otherwise; **the same law at the glottis**
   (aspiration), replacing option B, the 200 Hz-10 kHz base band and the LeTalker stand-in. Gains: **3 declared calibration
   constants** (obstacle, wall, glottis), fitted on NUS men's s / ʃ / h, validated held out on f, θ, z, ʒ (NUS + Jongman)
   and the women's /s/ centroid shift (anatomy only, later).
9. **Voice bar** by wall radiation as Birkholz & Zhang 2025 (unattenuated, through the mouth radiation); level checked
   against the singers' closure depths. If vowels darken again (11-03: −4 dB), stop and report — no attenuation factor.

## K4 — Above 5 kHz (decision with the user)
10. After K1-K3 and K0.1, re-measure the release 10-20 kHz excess (M15). If still outside the singers by more than the
    ear's limen (~6 dB, Monson 2014): options (0) what K0.1 shows VocalTractLab does in 1D, (1) precomputed 3D front-cavity
    response from the K0.7 volumes, (2) a 2D / 3D layer — chosen with the user on facts and real-time cost.

## Pass criteria (whole first; measured on the row line and "She sells sweet wine to you", full singer)
| # | Criterion | Reference |
|---|---|---|
| K-a | **Words:** Whisper word recognition on both lines ≥ 0.8 × the singers' (singers 1.00; ours 0.33 on 11-04); **the user hears the words** | judge_words.py; user |
| K-b | No audible clicks (user) and edge steepness 0.3-8 kHz inside the singers' p10-p90 for every consonant edge | routine2-11-04b measure; NUS men |
| K-c | Releases: level inside the singers' IQR (t −13.3..−5.9 dB re vowel, M5); shape share4 inside the real IQR (all-96 recompute); 10-20 kHz within 6 dB of the singers | M5, M14, M15 |
| K-d | Voiced stops: closure depth inside the singers' range (b −36.8..−18.2 dB, d around −17.7), voiced share ≥ singers' p25 (b 0.80, d 0.83 medians) | M4 |
| K-e | Fricatives: level within ±3 dB of NUS / Jongman per fricative; centroid inside the NUS IQR; held-out fricatives pass without refit | M4, Jongman |
| K-f | VOT p / t / k inside the NUS IQR (medians 23.9 / 46.9 / 39.4 ms); /st/ unaspirated | M8 |
| K-g | /l/: F1-F3 and the lateral zero against NUS /l/ and Zhang & Espy-Wilson | NUS, paper |
| K-h | Kinematics: jaw, tongue and lip speeds / amplitudes inside the rtMRI p10-p90 | K0.2, M11 |
| K-i | Formant transitions into / out of consonants inside the singers' range (first time measured) | K0.8 |
| K-j | Regression gate passes; vowels unchanged (formants ±2 %, snap, ring) | gate.py |
| K-k | Render time per second of audio reported after each part; stop and report if the stage more than doubles it | open-items F |

**Stop rules:** a criterion that fails after two attempts on the same part → stop, revert to the last approved version,
Routine 2. Listening at the end of K1, K2, K3 (the user), not after every part.

## Order and cost (rough)
K0 ≈ 2-3 sessions (measurement code for 2D / 3D MRI, 35 men) · K1 ≈ 2-3 · K2 ≈ 1 · K3 ≈ 2 · K4 decision. Each part: build,
gate, measure, map, commit.

## Routine 1 check of this plan (against the aim and the earlier plans)
- **Skipped:** sung (not spoken) kinematics — no open data; speech kinematics + singers' timing, declared. Women, styles:
  outside the stage by design. Valleculae, ventricle, interdental / sublingual spaces: not consonant-critical except
  sublingual for /ʃ/ (K0.7 will show; added to K3 only if the ʃ centroid fails).
- **Compromised / hand-picked:** none planned beyond the 3 jet calibrations (kind c, held-out validated). Supine-speech
  bias declared (Traser 2014).
- **Unverified:** Birkholz 2014 law read via fetch only (verified exponent v³√A); its gains are author-fitted → ours are
  our own calibrations. Velum closure force: no source; replaced by K0.4 measurement.
- **Earlier mistakes guarded:** chunk-edge steps (per-sample release built; new per-chunk quantities checked); patch chains
  (two-patch limit, whole criteria); unlike comparisons (full singer only); wall radiation's earlier failure (K3.9 stop rule).

## Routine 2 check of this plan
- **Aim and trajectory:** 13 steps on the clicks circled because each fixed one link; this plan builds the missing links
  together, judged as a whole — it addresses the cause found, not a symptom.
- **Biggest gap:** words (Whisper 0) and clicks; both are consonant-body problems → on the critical path.
- **Zoom out:** VocalTractLab (the working system) is clean in 1D — K0.1 finds out why before anything else; published
  methods used for jet, coarticulation, voice bar, timing.
- **Cost / risk:** the largest stage so far; render time already ~46× real time — tracked per part (K-k). Real-time port
  is a later stage but the cost must not grow unseen.
- **Verdict:** on track; one change from the earlier proposal — K0.1 (VocalTractLab edges) moved first, because it may
  explain part of the hard edges with no body part at all.

## Results so far
- K0.1 done (`m16-k01-vtl-edges-2026-11-04.md`): VocalTractLab is not softer (17 / 34 edges over the singers' p90 vs ours 9 / 26) and words 0.22 vs ours
  0.33; its HF cleanliness is a 12 kHz output filter → K4 option 0 dropped; K-a threshold re-set by the user (22:53): ≥ 0.8 × singers.
- K0.2-K0.4 first pass (`m17-rtmri-body-2026-11-04.md`): velum still under pressure (0.2 mm); jaw ~40 % of /t d/ after /a/; larynx / tongue root ≤ 1 mm;
  line measures invalid → edge-based pass next session.
- K0.2-K0.4 second pass (M18, `m18-rtmri-edges-2026-11-05.md`): M17 invalid; edge measures valid on sub004, fail across
  men; Routine 2 recommends EMA for the jaw, Rothenberg for expansion, rtMRI only for a velum bound — **awaiting user**.
- **Order changed (user "go", 2026-11-05 02:46):** release chain first with data in hand (K1.2 seal, K3.8 jet law,
  K1.3 velum held, K1.6 glottal timing, K2.7 expansion), then jaw K1.1, then K4; first sub-step a minimal-tube check of
  the sealed release level (11-04 blocker: +11..+44 dB re vowel; see HANDOFF).
- K0.2 jaw from EMA (M19, `m19-mocha-jaw-2026-11-05.md`, MOCHA msak0 uploaded by the user): done for one man.

## Decisions for the user
1. ~~Approve the stage and its criteria~~ — approved ("go", 2026-11-04 22:46).
2. ~~K-a threshold~~ — decided (user 22:53): ≥ 0.8 × the singers; VocalTractLab dropped as a yardstick.
3. Still open from 11-03: Dresden flat-cut 1D bias (curved cuts vs earlier 3D) — K4 will bring facts for it; no decision
   needed now.
