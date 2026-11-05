# Speaker — Phase M: control measured from singers (2026-11-03)

Plan: `plan-2026-11-03-model-first.md` §6. Engine unchanged. Numbers: `renders/control_measurements.json`
(median [p25, p75], n). Fit group = men; **women held out** (compared, never used to set a number).
Scripts (`prototype/`): `m1_nus_durations.py`, `m1_label_check.py`, `m2_gts_durations.py`, `m3_row_measure.py`
(`python3 m3_row_measure.py` then `... timing`); figures `research/fig/m3_row_<singer>.png`.

## Data
- **NUS-48E**: 12 singers (6 M / 6 F by measured read F0: men 114–130 Hz, women 215–266 Hz), the same lyrics sung and
  read, hand phone labels; 97 label files, one wav per singer for the label check.
- **GTSinger English**: EN-Tenor-1 (M), EN-Alto-1/2 (F), natural singing (Control) + paired speech, manual phone
  alignment; labels only (its audio sits on a blocked host).
- **VocalSet "row"**: 9 men (m1–m7, m10, m11; m8 has no straight take, m9 sings an octave up), 9 women; no labels: all
  measured from formant / F0 / level tracks (per-singer formant ceiling chosen for the steadiest tracks).
- **Mainka 2015** (13 male singing students, MRI, speech-like vs singing): published summary numbers only so far.

## Checks
- **NUS labels vs the audio** (`m1_label_check`): strong-fricative and voiceless-stop boundaries sit ~20 ms
  (|offset| p50) from the acoustic edges, both edges shifted the same way (+10…+25 ms): durations biased ≤ 10 ms.
  Good enough for durations of 60–180 ms.
- **Held out (women):** NUS: 43 / 43 male medians inside the female inter-quartile range. Row timing (b, y vs the note
  change): women inside. **r length is not:** row men 0.118 s vs women 0.17 s, but NUS men 0.120 vs women 0.083 (the
  opposite way): r length is a singer / style choice with a wide range, not a sex difference.
- **Two corpora disagree on liquids and glides** (NUS r 0.120 s, GTS r 0.060 s): where a labeller puts the boundary of a
  gliding sound is a convention. **Decision:** r / w / y timing comes from the acoustic trajectories (row), not labels.

## Results, against the engine's hand-picked numbers
| Engine (`articulate.py`) | Now | Measured (sung, men; women similar unless noted) | Source |
|---|---|---|---|
| `DUR['stop']` | 0.06 | voiceless CV 0.117 [0.080, 0.157] (GTS 0.080); voiced CV 0.078 (GTS 0.050); "b" in row 0.065 half-depth | NUS, GTS, row |
| `DUR['fric']` | 0.08 | voiceless CV 0.131 (/s/ 0.177; GTS 0.120 / 0.140); voiced CV 0.062 | NUS, GTS |
| `DUR['nasal']` | 0.07 | CV 0.090 (GTS 0.080); coda 0.109 | NUS, GTS |
| `DUR['h']` | 0.08 | 0.083 | NUS |
| `DUR['liquid']` (r) | 0.07 hold + 2 × 0.035 | half-depth 0.118 [0.082, 0.151] (women 0.17); whole movement 0.245 [0.22, 0.38]; entry 0.153, exit 0.104 | row (acoustic) |
| `DUR['glide']` | 0.07 | w 0.128, y 0.162 (NUS labels; GTS 0.06–0.07) | NUS, GTS |
| `CV_TRANS` | 0.035 | r: entry 0.15 / exit 0.10 s (liquids are slow gestures). Stops: not measured here (published 25–48 ms) | row |
| `TAIL` | 0.25 | style: most singers stop within ~30 ms of fading 6 dB; some men decrescendo over 1–2 s | row |
| `LOWER` (fit: larynx −1.2 cm, hypopharynx +45 %) | fitted | singing vs speech: larynx −0.8 cm, hypopharynx area +21.9 % (volume +16.8 %), epilarynx no significant change | Mainka 2015 (published) |
| `VV_TRANS`, `VP_LEAD` | 0.12, 0.04 | **not measured** (need vowel-vowel sequences; velum timing needs nasal-flow or MRI data) | — |

Other measured control:
- **Consonants hardly stretch with the note:** onset consonant length rises only 0.01–0.06 s per extra second of the
  following vowel (NUS, GTS): the note's extra time goes to the vowel. Our fixed-length consonant model is right.
- **The pitch moves during the consonant:** the "b" of "boat" closes 20–30 ms before the pitch midpoint and releases
  0–15 ms before it; the "y" of "your" peaks 15–30 ms before it (men and women alike).
- **"Row" is nearly a pure [o] in these classical straight takes:** across the vowel F2 falls only ~5 %, F1 ~3–4 %
  (first two "row"s; the third runs into "your"). The earlier finding "no /oʊ/ glide" was **not a defect for this
  style**; a strong offglide would be wrong here (speech / pop may differ: GTS/NUS can tell, later).
- **r targets (acoustic):** F3 falls ~730 Hz to ~1640 Hz (women ~2160), F2 ~1015 Hz (women ~1270), level dips ~6 dB
  (women ~2.5 dB).

## Mainka et al. 2015, full text (read 2026-11-03, PMC4505946)
13 male singing students, 3 T MRI (52 sagittal slices × 1.5 mm, in-plane 1.3 mm), 5 German vowels, speech-like vs
singing. Reference plane = top of the arytenoid closure; epilaryngeal area 1.7 mm below it, hypopharyngeal area 10 mm
above it (≈ upper piriform sinuses).
| Measure | Change in singing | p |
|---|---|---|
| larynx height | −8 mm (one tenor: +12 mm) | < .01 |
| epilaryngeal area / volume | +12.1 % / +7.2 % | n.s. |
| hypopharyngeal area / volume | +21.9 % / +16.8 % | .001 / < .01 |
| epilarynx / hypopharynx area ratio | 0.29 → 0.26 | .05 |
| same, volume ratio | 0.27 → 0.24 | .01 |
| Hammarberg index (low peak − 2–5 kHz peak) | −4.5 dB on average (range −17.6…+4.1 per singer) | — |
Vowel affects every measure; the vowel × phonation interaction is not significant (the technique change is the same
across vowels). Absolute sizes are in the paper's S1 Table / the raw MRI (Zenodo 4954817), not in the text.
**For the model:** technique = larynx −0.8 cm, hypopharynx ×1.22, epilarynx kept (its ratio to the hypopharynx falls
by ~10 %). Our fit (−1.2 cm, ×1.45) exceeds the measured change; Phase G uses the measured one.

## Our singer measured the same way (`renders/m3_row_ours.json`, `renders/sb_b_row.mp3`)
| | Singers (men) | Ours |
|---|---|---|
| r half-depth width | 0.118 s | 0.044–0.079 s |
| r whole movement | 0.245 s | 0.07–0.12 s |
| r entry / exit | 0.153 / 0.104 s | 0.03–0.07 / 0.04 s |
| F3 at r / dip | 1640 Hz / 730 Hz | 1118–1455 / 1000–1350 Hz (too deep) |
| level dip at r | 5.9 dB | 10–13 dB (a gap: heard as a break) |
| "y" F2 peak | 1750 Hz | 1050 Hz (barely a y) |
| "b" closure vs the pitch change | −0.02 s (just before) | **+0.28 s (after)** |
| "row" vowel F2 change | −5 % | −0.5 % |

So the r is short, too deep and too quiet: a quick dip, not the slow glide the singers make; the y hardly moves; and
consonants sit after the note change instead of carrying it. These are control and articulator-target problems, which
Phase G is built to fix.

## Not done / open
- Mainka absolute sizes per vowel: in S1 Table (not fetched) or the raw MRI (reachable, CC0, needs airway segmentation).
- Stop bursts, frication levels and spectra in the row lines; VV and velum timing.
- Dresden measured-tract dataset and USC 75-speaker anatomy: figshare files are served from
  `s3-eu-west-1.amazonaws.com` (blocked; links expire in 10 s). Needed in Phase G, not M.
