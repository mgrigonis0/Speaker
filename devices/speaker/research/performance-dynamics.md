# Performance dynamics: what moves in a real singing voice, and what ours lacks

_2026-10-31. Step 1 of "data-driven performance controls" (see `HANDOFF.md`)._

Measured with `prototype/perf_analysis.py` (numpy/scipy only), figure by `prototype/perf_figure.py`.
Numbers: `renders/perf_analysis.json`. Figure: `renders/perf_level_vs_brightness.png`.

## How it was measured

- 10 ms frames. F0 by YIN with octave-error folding. Level = 80 Hz–8 kHz band, dB. **Brightness (tilt)** = 2–5 kHz level minus 0–1 kHz level. Envelope flux = mean |change| of 1/3-octave bands (200 Hz–8 kHz) between consecutive voiced frames.
- **Steady notes** = voiced stretches where the vibrato-free pitch (2.5 Hz lowpass) moves slower than 250 cents/s for at least 300 ms. Glides and melody steps are cut out, so drift isn't confused with melody.
- Slow movement inside a note = 3 Hz lowpass (swells). Vibrato band = 3.5–9 Hz.
- **Our renders** are measured from `renders/tube2_ab_good_day.mp3`, which carries −14 dB reverb and mp3 encoding (the dry `.npy` files can't be re-rendered in this environment: numba and Praat aren't installable). To size that bias, the real clips were also passed through the same `wet()` and mp3. Bias found: flux −0.2 to +0.11 dB; level↔tilt correlation 0.04–0.32 lower. The slope (dB of brightness per dB of level) is unaffected (1.44 → 1.46), so it is the robust number for the level↔brightness comparison. The conclusions below rest on differences larger than the bias.
- These flux numbers use a different definition from the earlier "1.12–1.19 vs 0.77–0.92" (that code isn't in the repo). Only compare numbers within this table.

## Results

| | real soprano | real female (pop) | real male (Carnatic) | tube v2 woman | tube v2 baritone |
|---|---|---|---|---|---|
| envelope flux, dB | 1.69 | 1.27 | 1.48 | 1.52 | **1.05** |
| where the note's level peaks (0 = onset, 1 = end) | 0.35 | 0.59 | (no steady notes) | **0.07** | **0.00** |
| level halfway through, vs note peak | −0.6 dB | −1.7 to −2.8 dB | | −2.0 to −5.5 dB | −2.0 to −5.5 dB |
| level↔brightness, inside notes (corr) | **+0.68** | −0.06 | n/a | −0.10 | +0.12 |
| brightness change per dB of level (inside notes) | **+1.44 dB** | −0.06 | n/a | −0.03 | +0.02 |
| level↔brightness, whole clip (corr) | +0.71 | −0.13 | +0.38 | +0.19 | +0.01 |
| vibrato rate / extent | 6.6 Hz / 53 c | 5.8 Hz / 16 c | (ornaments) | 5.4 Hz / 29 c | 5.6 Hz / 34 c |
| vibrato cycle-to-cycle variation, rate / extent | 4% / 18% | 11% / 69% | | 8% / 26% | 10% / 35% |
| level AM at vibrato rate | 0.6 dB | 1.1 dB | | 1.5 dB | 1.1 dB |
| F0 drift <3 Hz / fine >12 Hz | 9.4 c / 3.8 c | 5.1 c / 1.0 c | – / 2.8 c | 6.9 c / 2.8 c | 5.2 c / 2.2 c |

(Note shapes are in the JSON under `note_level_shapes_db`: the note's level at 11 evenly spaced points, dB relative to its peak.)

**What this says**

1. **Pitch micro-movement is already right.** Vibrato rate, extent, its cycle-to-cycle irregularity, slow drift and fine fluctuation of ours all fall inside the real range. Adding more random wobble would not fix "static".
2. **Our notes never swell: they peak at the onset and only go down.** In real singing the level peaks mid-note (35–59% through) and moves in small swells (±1–3 dB). In ours the peak is at the onset (0–7% through), and the level is flat or falling from there. The biggest drops in ours (10–30 dB) are the deliberate 1.4 s final fade and dips before consonants, not the held part. Cause in code: `AV` is one flat step per syllable (`voice_engine2.build_segments2`, `vp = dict(AV=g, ...)`). So level only moves through the tube itself as the vowel changes (diphthongs, quieter low-F1 vowels) and through fades. Nothing ever grows.
3. **Our brightness doesn't follow our loudness.** The classical soprano gets 1.4 dB brighter for every dB louder inside a note (corr +0.68), and the Carnatic male is positive over the clip (+0.38). Ours is near zero. Cause in code: `Rd`/`OQ`/`TILT` change only through a per-syllable `loud` flag, never continuously with level.
4. **Not every style does this.** The pop clip shows no level↔brightness link (−0.06 inside notes). It is probably close-miked and compressed. So how strongly to couple them is a style choice (see the open question below).
5. **Baritone flux is the lowest of all** (1.05 vs real 1.27–1.69). The woman is inside the real range. This matches the HANDOFF note that the baritone sounds most static.
6. **Formant wander could not be measured** from these clips. LPC is unreliable at soprano pitch, on ornaments, and through reverb (the male gave a meaningless 63%). It needs a lower, steadier a cappella reference.

## What the literature says (the parts that shape the model)

**Loudness and brightness are one control (effort).**
- Raising the excess of lung pressure over the phonation threshold raises SPL by roughly 8–9 dB per doubling. Singers also roughly double pressure for each octave up ([Titze & Sundberg 1992](https://iro.uiowa.edu/esploro/outputs/journalArticle/Vocal-intensity-in-speakers-and-singers/9984719570502771); [Sundberg, Titze & Scherer 1993](https://iro.uiowa.edu/esploro/outputs/journalArticle/Phonatory-control-in-male-singing-A/9984719747402771)).
- More effort flattens the spectral slope (roughly −12 dB/oct breathy to −3 dB/oct pressed). Slope change raises perceived loudness more than tuning a harmonic to a formant ([Titze 2019](https://iro.uiowa.edu/esploro/outputs/abstract/Control-of-vocal-loudness-in-singing/9984719736602771)). Adduction trades flow amplitude against slope, so loudness in sones can stay constant while SPL changes ([Titze 2023](https://iro.uiowa.edu/esploro/outputs/journalArticle/Simulation-of-Vocal-Loudness-Regulation-with/9984719746802771)).
- The LF shape parameter Rd spans roughly 0.3 (pressed) to 2.7 (breathy) and tracks perceived effort ([EUSIPCO 2014](https://new.eurasip.org/Proceedings/Eusipco/Eusipco2014/HTML/papers/1569917253.pdf); [arXiv 2307.04702](https://arxiv.org/pdf/2307.04702)). So one effort value should drive AV, Rd and aspiration together.

**Notes and phrases are shaped.**
- In Sundberg's analysis-by-synthesis of a famous singer, most notes had their own small crescendo-decrescendo. Each pair of bars also carried a longer gesture of the same kind, and adding these rules step by step made the synthesis more convincing ([Sundberg, "Synthesis of singing"](https://publicera.kb.se/stm-sjm/article/download/40963/29824/86866)). The KTH rule system formalises phrase arches and amplitude envelopes ([Friberg, Bresin & Sundberg 2006](https://doaj.org/article/b9777deda14d4bfd918b6112f9f21c85)).
- In messa di voce (crescendo then decrescendo on one note), highly trained singers shorten the decrescendo relative to the crescendo. Where level plateaus, loudness can still be heard rising through stronger vibrato or timbre ([Titze et al. 1999](https://iro.uiowa.edu/esploro/outputs/journalArticle/Messa-di-voce--An-investigation/9984719748502771)).
- Level change is mostly nonlinear. Spectral balance follows level symmetrically whether rising or falling, and the SPL–balance link changes with F0 ([Collyer et al. 2007](https://labs.sonicfield.org/library/sound-pressure-level-and-spectral-balance-linearity-and-symmetry-in-the-imessa-d); [Collyer et al. 2009](https://labs.sonicfield.org/library/fundamental-frequency-influences-the-relationship-between-sound-p)).

**Pitch movements.**
- Singing F0 is notes plus four kinds of movement: overshoot, vibrato, preparation and fine fluctuation above about 10 Hz. Each one measurably affects how natural the voice sounds ([Saitou et al. 2007](https://staff.aist.go.jp/m.goto/PAPER/WASPAA2007saitou.pdf)). Our v1/v2 engines already use this model.
- Ten singers' vibrato rates sat between about 5.5 and 6.7 Hz, with extents around ±60 cents. Rate rises during the last few cycles of a long note ([Prame 1994](https://www.mmdigest.com/archives/Digests/199910/1999.10.13.09.html); [Prame 1993, via MCG](https://www.mcg.uva.nl/mcg-2023/papers/dhat-2/dhat-2.html)).
- Synthesis listening tests found that random fluctuation of vibrato rate and depth gave no preference over constant values. Adding the harmonic amplitude modulation caused by vibrato gave a clear improvement ([Maher & Beauchamp 1990](https://ccrma.stanford.edu/wiki/Vibrato)). Our tube produces that modulation physically (measured 1.1–1.5 dB). This agrees with result 1: don't spend effort on more pitch randomness.
- F1 can co-modulate with F0 during vibrato by about 5–6%, through larynx height ([ICPhS 1995](https://www.coli.uni-saarland.de/Phonetics/icphs/ICPhS1995/13_ICPhS_1995_Vol_1/p13.1_230.pdf)). We already move the pharynx ±10% (log area) with vibrato.

**Why synthesis sounds "buzzy".** Ternström & Howard proposed that perceived buzziness rises with more energy at 5–8 kHz and with steadier F0 ([PAS 2004](https://ncvs.org/archive/pas/2004/abstracts/ternstrom1.htm)). This is relevant to the fuzzy baritone highs.

**How expressive systems get their controls.** Corpus/performance-sampling singers (Vocaloid line) extract control curves from real performances ([Bonada & Serra 2007](https://repositori.upf.edu/items/e5fd582d-da51-4b24-a376-44289967d116)). A review of expression control compares rule-based, statistical and unit-selection approaches ([Umbert et al. 2015](https://staff.aist.go.jp/m.goto/PAPER/IEEESPM201511umbert.pdf)). For us, rules with parameters fitted to measurements fit best: they are real-time and need no corpus.

## Proposed performance model (not built; waiting for "go")

One hidden **effort** curve per note drives the voice. Everything else follows from it.

1. **Effort shape per note:** a quick rise, a slow swell peaking 35–60% through the note (±1–3 dB), and a shorter fall into the next note, plus a longer arch across each phrase. The held part never just decays. Keep the existing final decrescendo, but shorter than the crescendo (Titze 1999).
2. **Effort → sound, all together:** AV (level), Rd (lower = brighter, pressed), aspiration (less at high effort). The strength of the coupling is a style setting: the classical target is about +1.4 dB brightness per dB of level, the pop target about 0.
3. **Vowel level compensation:** singers keep level across vowels, but our tube gets quieter on low-F1 vowels and diphthong ends. Measure the tube's gain per vowel shape and divide it out of AV.
4. **Leave pitch movement as it is** (already in range). Only add Prame's small vibrato-rate rise near the end of long notes if a listening test asks for it.

**Pass criteria (offline):** the level peak inside held notes falls 30–60% through the note, with swells of ±1–3 dB; level↔brightness correlation inside notes > +0.5 with slope ~1–1.5 for the classical setting; baritone flux ≥ 1.27; no new clicks.

## Open questions for the user

- **Style:** classical (gets brighter as it gets louder) or pop (steady brightness)? Or a knob between them?
- **A reference recording:** a plain a cappella take in the target style, low voice, few ornaments. This would let us measure formant wander and the note shapes properly.
