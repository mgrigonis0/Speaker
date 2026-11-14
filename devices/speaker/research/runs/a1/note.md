# a1 — step 4, the breath noise: one constant, two jobs (Fable, 2026-11-13 22:00 –)

**Question.** `V2_ASP` 9 (the aspiration source's level re LeTalker's) leaves h 8-16 dB too loud and the breath after
p t k 14-16 dB short (`runs/p1`, `runs/st4` § 1): ~25 dB apart under one constant. What in the body separates them —
where is each noise made, at what flow and opening, and when — before any value or design is chosen?

**Stage.** Step 4 (stops), the last open item before its close (plan revision 7 decision 5, revision 8 decision 5).
Measuring only; probe `prototype/a1_probe.py`; rows on `runs/s10_base` (= `s9_base`) and one-phrase renders in memory.

**Prediction** (written before the first row). P1 and `asp_bynote.py` read ours in a window placed on the *singer's*
release (10-40 ms after it), while ours releases at the median fraction of the label (`human_bench.REL_FRAC`). Read each
voice 10-40 ms after its *own* release (the same detector), the deficit of the breath after p t k shrinks by ≥ 5 dB in
both bands (from −16.1 / −13.6 dB at 0.3-3 / 3-8 kHz): part of the 25 dB is where the window sits, not the source.

**Prediction 2** (written after the rows `align`, `detectors`, `inside` were read, before `glot` ran). Inside the body
the breath after a release is weak because the glottis is nearly shut by then (opening 0.12 cm² at 10-40 ms; people
about 0.3 through the aspiration) so the flow is 275 cm³/s against 707 in our h. With the re-adduction stretched from
50 to 110 ms (the peak left 10 ms before the release) the flow at 10-40 ms rises to ≥ 500 cm³/s and the breath in the
sound by ≥ 8 dB at 0.3-3 kHz — and the voice onset time grows from ~47 to ≥ 80 ms (the men 56): our folds only start
when nearly shut, so the breath and the voice onset cannot both be a person's by this timing alone.

**Prediction 3** (written after `glot` was read, before any row with `HB_RELTOK`). With each stop released where the
singer releases it (`HB_RELTOK=1`: his own burst, detector C + 3 ms), the men's 64 against `s9_base` (`runs/a1_rt`):
ours − the singer's release (the same detector on both) goes from +9 ms median, 20 ms median |error|, to within ±4 ms
and ≤ 8 ms; the stop-edge sum on the test songs falls by ≥ 3 dB (29.2 → ≤ 26.2); the breath after p t k read on the
singer's release comes within 2 dB of the breath read on our own; stops paired better (class mean < 0); vowels paired
within ±0.1 dB; failing vowels within ±1 point; 0 non-finite. The same on the step-4 candidates
(`V2_EXPSEAL=2 V2_EXP=12 SPEAKER_VTGT=1`, `runs/a1_rt_c` against `runs/st4d_m_vt`): stops paired better, the holds'
share and middle third within 0.05 / 2 dB of `st4d_m_vt`'s.

**Prediction 4** (written after `runs/a1_rt` was read, before the grid). The re-adduction time after a voiceless stop
(`SPEAKER_GL_READD`, 50 ms, fitted in M9 on the old body to the men's /t/ voice onset) refitted, one number, on the fit
songs with `HB_RELTOK=1` and the step-4 candidates: objective, declared — |median voice onset time of ours − of the
singers|, p t k, each from its own release (detector C); grid 50 / 65 / 80 ms; bounds 40-110 ms (Löfqvist; the VOT of
English aspirated stops). The fit lands at 65 ms; on the test songs the voice onset is then within 8 ms of the singers'
(now −11), the breath at 0.3-3 kHz on own releases rises from −9.5 dB to ≥ −6, at 3-8 kHz to ≤ +4 (it is already at the
men's there: the brightness, step 6); vowels paired within ±0.1 dB; failing vowels within ±1 point.

**Prediction 5** (written after the phrase-onset table was read, before any row with `SPEAKER_ONSET`). As built our
sound in the 100-20 ms before a phrase's first label is −5 … −12 dB re the vowels (the singers −33 … −46): the breath's
rise starts at 0 and the first label at 0.40 s, so the voice (or an open glottis' noise) starts ~100 ms early. With the
rise placed so that the pressure reaches the folds' onset threshold at the first sound that needs the voice
(`SPEAKER_ONSET=1`; the rule typed text already uses, `score.t_voice`; a phrase-initial h rides the rise), men's 64
(`runs/a1_on` against `runs/a1_k` = `HB_RELTOK=1` alone, p t k only): before the label ≤ −30 dB for phrases starting
with a vowel, nasal, glide or h; the phrase-initial h's 0.3-3 kHz level in its middle half from −4 to within 8 dB of the
singers' −26; each phrase's first phone not worse (paired mean ≤ +0.2 dB); vowels paired within ±0.1; failing vowels
within ±1 point; 0 non-finite.

**Reading.**

### 1. Where the 25 dB was (rows `runs/s10_base`; `a1_probe.py align`, `detectors`, `inside`, `glot`, `hvoice`, `onsets`)
- **The window, not the source (prediction 1: 3-8 kHz holds, 0.3-3 kHz missed).** Read 10-40 ms after each voice's own
  release, the breath after p t k is −9.9 / **−0.8** dB re the singers at 0.3-3 / 3-8 kHz (on the singer's release,
  as P1 read it: −9.5 / −7.6). Ours released a median 13 ms after the singer (median |error| 19 ms; 17 of 60 within
  10 ms; p 35 ms late).
- **The release detector, validated.** On the singers three rules agree within 10 ms on 80-95 % of p t k; on our own
  renders, where the release is known, the largest 6 ms rise of the 2-8 kHz level (C) reads 3.8 ms early (p t k) / 1.7
  (b d g), 50 of 60 within 6 ms. The bench men release p at 0.56-0.60 of the label, t at 0.35-0.51, k at 0.53-0.56;
  `REL_FRAC` (three other men) has 0.78 / 0.54 / 0.60. **For b d g the burst detector is not usable**: on d it fires
  before the hold's quietest point in 9 of 21 tokens, and the singers' 0.1-1 kHz level comes back at 0.78 / 0.88 / 0.90
  of the label (d / b / g), where `REL_FRAC` already is (0.77 / 0.85 / 0.68).
- **Inside the body** (`inside`, 9 h, 11 p t k): h runs at 707 cm³/s through 0.42 cm² of glottis; 10-40 ms after a
  release 275 cm³/s through **0.12 cm²** — the glottis is nearly shut again. By the source's law (amplitude ∝ Re² −
  1200²) that is −16 dB. People: about 0.3 cm² and 1000 cm³/s in h and in aspiration alike (Stevens' lecture table,
  read; Ohala 1974: the glottal resistance stays low for 50 ms after the release).
- **The glottis' timing** (`glot`, 24 tokens; prediction 2: the flow and the voice onset hold, the breath's rise +6.6 dB
  of the ≥ 8 predicted): re-adduction 50 / 80 / 110 ms → opening 0.12 / 0.30 / 0.37 cm², flow 272 / 486 / 548, source
  −18.9 / −8.3 / −5.5 dB re our h, voice onset 37 / 62 / 83 ms after the plan's release.
- **h.** The singers' h between vowels is voiced (share 0.79, 4 of 6 mostly voiced); ours never (0.01). Not at a phrase's
  start, our h is +4 dB (men) / +9 (women) over the singers at 0.3-3 kHz; **at a phrase's start +22**: the singers' h
  rises through its label (−36 −30 −26 −24 −16 dB by fifths, silence before); ours is at −10 … −4 and at −9 **before**
  the label. At 3-8 kHz ours is 19-28 dB over in every h.
- **Every phrase starts early.** In the 100-20 ms before a phrase's first label our sound is at −5 … −12 dB re the
  vowels whatever the first sound (vowel −5, nasal −4, glide −7, h −8, b d g −9, p t k −12; voiceless fricatives −54);
  the singers are at −33 … −46. The bench gives 0.40 s of breath before the first phone and the voice starts at ~0.3 s
  (`human_bench.LEAD`'s own comment). No phone's distance sees it (it lies before the first label); in every listening
  pair it is on both sides.

### 2. Releases from the singer (`HB_RELTOK=1`; prediction 3)
`runs/a1_rt` took every stop's release from the singer's burst: release ours − singer +13 → 0 ms, |error| 19 → 3 ms
(holds); stops paired −0.73 ± 0.19 dB (holds), vowels +0.017 ± 0.027 (holds), failing 1.6 % (holds), the breath on the
singer's release within 2 dB of our own (holds); **stop edges, test songs, 29.2 → 30.6: missed** (fit 36.1 → 28.2).
Most of the stops' gain was b d g released early (b −2.9, d −1.2 dB), which § 1 does not support: the holds' middle
third on the fit songs went +3.7 → +14.3 dB over the men (`runs/a1_rt_c`). **Kept for p t k only** (`runs/a1_k`, the
switch as it now is): release 0 ms (|3|, 52 of 60 within 10 ms), stops −0.23 ± 0.16 dB paired (t −0.41), liquids
−0.23 ± 0.16, vowels +0.008 ± 0.015, stop edges 36.1 / 29.2 / 28.9 → 34.6 / 28.1 / 28.3, failing 1.9 %.

### 3. The re-adduction time (prediction 4; rows with all stops' releases from the singer and the step-4 candidates)
| `SPEAKER_GL_READD` | voice onset ours (singers'), fit / test | breath on own releases, ours − singers, 0.3-3 / 3-8 kHz |
|---|---|---|
| 50 ms (now; `runs/a1_rt_c`) | 42 (47) / 40 (55) | −6.5 / −0.8 |
| 65 ms (`runs/a1_g65`) | 52 (47) / 53 (55) | −5.9 / +4.2 |
| 80 ms (`runs/a1_g80f`, fit songs) | 64 (47) | −3.5 / +8.9 |

The fit songs do not tell 50 from 65 (5 ms off either way; the objective's minimum lies between); the test songs do
(15 against 2 ms). The breath gains little at 0.3-3 kHz (−5.9, predicted ≥ −6: holds by 0.1) and brightens at 3-8 kHz
(+4.2, predicted ≤ +4: missed by 0.2). **Not refitted here**: a candidate (60-65 ms) for step 4's close, on rows with
the switch as it now is.

### 4. The breath's rise at a phrase's start (`SPEAKER_ONSET=1`; prediction 5: missed, off)
`runs/a1_on` against `runs/a1_k`: before the label −60 dB in every class (holds) — and the first 40 ms of a
vowel-initial phrase −60 too (the singers −8): our folds start well after the pressure passes their threshold, so the
voice is now late. Each phrase's first phone +2.2 ± 0.4 dB, first vowel +1.5 ± 0.4, vowels +0.33 ± 0.09, failing 3.0 %,
2 silent vowels (all missed); the phrase-initial h −4 → −13 dB (singers −26; missed). The switch stays in the code, off.
The rule needs the body's own delay from pressure to voice, which changes with the note and the pressure: the place for
it is the ear's first pass (hear our own onset, move the rise), as the pitch is done.

**What it says — the decision.**
1. **`V2_ASP` stays 9 and is not split.** The 25 dB between its two jobs was mostly timing: where the read window sat
   (3-8 kHz: gone on own releases), a release 13 ms late, and a breath that is up before the phrase (h at a phrase's
   start, +22 dB). What is left on own releases and away from phrase starts: h +4 dB (men), the breath after p t k −6 …
   −10 dB at 0.3-3 kHz — about 10-14 dB, and ×9 sits in its middle.
2. **Its owner is the flow after a release** (275 against 707 cm³/s), because the glottis must be nearly shut for our
   folds to start: opening it longer gives the breath and takes the voice onset (62-83 ms against the singers' 53).
   People's folds start while still apart. That is the fold question (step 8), with a test: voice onset within 8 ms of
   the singers' *and* the breath at 0.3-3 kHz within 4 dB, at one re-adduction time.
3. **Candidates for step 4's close** (off until then): `HB_RELTOK=1` (p t k released where the singer releases them);
   `SPEAKER_GL_READD` 60-65 ms (the singers' voice onset).
4. **A new fault, larger than the one asked about: every phrase starts ~100 ms early.** Next batch (a2): the breath's
   rise placed by the ear's first pass.
5. **Not touched:** the brightness (3-8 kHz: h +19-28 dB, the breath after a release at or over the men) — the jet
   source, step 6; the singers' voiced h between vowels — h's glottal opening is skill, with step 8.

**My errors.** `SPEAKER_ONSET`'s switch was first named `ONSET`, overwriting `score.ONSET` (0.45 s): the gate caught it
(vowel, plan, sound failed) before any row. `runs/a1_rt`, `a1_rt_c`, `a1_g65`, `a1_g80f` were rendered with b d g's
releases also taken from the burst, before the low band showed that detector wrong for them: their p t k readings
stand, their stop classes and holds do not. Prediction 1's first reading used detector A (8 ms early on ours); the
figures above are detector C's. The fit of the re-adduction time was started on those rows and not finished.

**Records.** `prototype/a1_probe.py` (`align`, `detectors`, `inside`, `glot`, `hvoice`, `onsets`, `firsts`);
`runs/a1/*.json`; rows `runs/a1_k`, `runs/a1_on` (the switches as they now are), `runs/a1_rt`, `runs/a1_rt_c`,
`runs/a1_g65`, `runs/a1_g80f` (b d g also from the burst: see errors). New switches, default off, gate green without a
re-record: `HB_RELTOK` (`human_bench.releases`), `SPEAKER_ONSET` (`score.breath`, `v2.lung(start=)`).

- Map: 03 (the breath is up before the phrase; the rise's placement), 11 (the two jobs of the breath noise), 12 (the release detector; read on own releases), 09 (the singers' releases), a discovery line each.
