# K0.2-K0.4 / M18 — edge-based rtMRI measures: built, validated on one man, NOT valid across the 34 men (2026-11-05)

Tools: `prototype/m18_rtmri_edges.py` (measure), `m18_summary.py` (per-man validation + measures), `m18_qa_sheet.py`
(lines on every man), `m18_larynx_pitch.py` (larynx vs sung pitch). Data: USC 75 2D rtMRI (2.4 mm, 83 fps), men's vcv1,
vcv2, bVt and postures lists, r1 + r2. Output `renders/m18_rtmri_edges.json`, `renders/m18_summary.json`.
Read speech, supine (declared bias).

## Verdict (short)
- **M17 (first pass, 11-04) is invalid**, not only its line measures:
  - its "jaw ~40 % of /t d/" divided by the invalid alveolar-gap measure (`m17_summary.py`);
  - its stop-hold frames came from the audio without the audio → video offset found here (median −67 ms, see below), so
    "late closure" frames partly fell after the articulatory release;
  - its velum patch held the hard palate too (a static anchor), and the same rigid-patch tracker sent to the velum here
    hits its ±6 px limit in every nasal (it cannot follow a velum).
- **M18 works on sub004** (every known contrast right, below) but **fails its per-man validation in most men**, so no
  K0.2-K0.4 number from the 2D rtMRI is fit to drive the body yet. **Nothing from M18 goes into the model.**

## Method (measurement conventions only; module docstrings have the full list)
- **Aperture by intensity deficit** (partial-volume width): along a line, from the darkest point near a reference, out to
  the soft-tissue peak each side; aperture = Σ clip((T − I) / (T − A), 0, 1) × step × 2.4 mm (T = tissue line between the
  peaks, A = the file's 1 % air level). Linear below one pixel, where a threshold run (M18 first version, also built)
  sees no gap. Place aperture = minimum over a fan of parallel lines: lips (cols 18-24), front / tip-blade (26-36), back /
  velar (40-54), velopharyngeal port (rows 22-34), pharynx at three levels (rows 44 / 50 / 56) — on sub004, mapped to each
  man by M17's registration.
- **Jaw**: underside of the chin (sub-pixel edge, 10 vertical lines, median), plus M17's patch tracker for comparison.
- **Velum oral surface**: half-way edge between the velum's tissue peak and the oral air under it (7 vertical lines).
- **Audio → video offset per file** from the closures themselves (centre of the place's closed plateau in the video
  minus the audio closure centre, /a/ and /o/ tokens, 12 per file); a file is used only if its 12 offsets agree within
  60 ms (IQR), else its word assignment is not trusted.

## Validation on sub004 (passes)
| Known contrast | sub004 |
|---|---|
| Lips closed at p b, open at t d k g | lips at closure 2.7-4.2 mm vs 6.1-15 mm |
| Tip closed at t d, open at p b k g | front 1.5-4.4 mm (all contexts) vs 19 mm (p b after /a/) |
| Dorsum closed at k g | back 0.0-3.2 vs 16-18 mm (p b after /a/) |
| Pharynx: /a/ narrow, /i/ wide | 9-15 mm (aCa, pot, bought; levels 44-50) vs 25-30 mm (iCi, bit, bait, boot; level 44) |
| Jaw: bat / pot / bought low, beat / boot high | −5..−10.5 vs +0.3..+4.5 mm (re the man's mean, r1 + r2); chin edge and patch agree within ~1-2 mm |
| Lips: rounded boot / boat / butte small | 4-7 mm vs bat 18-23 mm |
| Velum lowers for m n, port opens | oral surface 5 mm lower; port 5-7 mm (orals 0) |
Caveat: the deficit floor at a closure is 2-4 mm, not 0 (the contact line is darker than bulk tissue): closures are
read relative to the other places, never as absolute zeros.

## Across the men (fails)
Per-man checks, fixed before the full run (`m18_summary.py`): a man's part is used only if its contrast holds.
| Part | without offset (34 men) | with offset + alignment gate (23 men left) |
|---|---|---|
| lips | 29 | 17 |
| front | 33 | 17 |
| back | 25 | 14 |
| port (nasal > oral by ≥ 2 mm) | 15 | 5 |
| velum (nasal lowering ≥ 1.5 mm) | 8 | 6 |
| jaw (bat-beat ≥ 2 mm and chin / patch r ≥ 0.8) | 3 | 12 |
| pharynx (pot-bought vs beat-bit-boot ≥ 3 mm) | 31 | 21 |
- **117 of 210 files dropped**: 86 "unaligned" (closure offsets scatter 0.1-0.9 s: the 18 audio utterances do not map
  one-to-one onto the 18 words, or the place lines miss the structure in that man), 24 bVt with no aligned VCV file,
  7 audio segmentations failed (sub029 entirely).
- **Audio lags the video**: median −67 ms [p10 −98, p90 −43] over the aligned files (closure centres). Consistent within
  a man; cause unknown (recording / denoising chain) — any use of this dataset's audio for timing must correct it.
- Two systemic causes: (1) **line placement**: lines drawn on sub004 and carried by a whole-image registration land
  off the small structures (chin, velum, port) in other men (QA sheet: `m18_qa_sheet.py`); (2) **word assignment** from
  the audio fails in many files.
- **Velum (the K1.3 question)**, in the 6 validated men (32 p b t d holds after /a o/): hold movement median 0.25-0.56 mm,
  but p90 4.6 mm, max 12 mm — the tail is either edge failures or real; **not checked by eye, so no bound is claimed.**
  Nasal lowering 4.7 mm [2.4-6.1] (48 tokens) and port 4.1 mm [2.5-5.4] are consistent with the measure seeing the velum.
- **Larynx vs pitch** (`m18_larynx_pitch.py`, 3 men, 6 files, search ±12 px): larynx higher at the high sung note in 5 / 6
  (4.6-17.8 mm); sub009 r1 reversed (F0 668 Hz, likely falsetto / F0 error). Too few to call validated.
- Cavity expansion (pharynx / larynx in voiced vs voiceless holds): medians ≤ 1.2 mm, i.e. ≤ half a pixel, with IQRs
  wider than the effect — at this data's resolution limit, as M17 already suspected.

## What it means
- 2D rtMRI at 2.4 mm resolves the **large** facts (which place is closed, nasal port, vowel pharynx, jaw for open vs close
  vowels in sub004) but not, with this tooling, the **millimetre** facts K1 / K2 need (jaw share of a closure, 1-2 mm
  cavity expansion, sub-mm velum stillness) across many men.
- Routine 2 run (below) because the tracking failed its criterion after several steps on the same problem.

## Routine 2 (2026-11-05)
1. **Aim:** clear words; Stage K K0 measures exist to give the jaw, the velum's support and the voiced-stop cavity
   expansion real numbers before K1 / K2 build them.
2. **Trajectory:** M17 lines (invalid) → M18 threshold edges → intensity deficit → offset correction → per-man gate.
   Each step fixed a real fault; the result still fails in most men. Circling on measurement technique.
3. **Biggest gap / critical path:** the jaw (K1.1) is on it; the velum needs only a coarse bound (a free 1 cm bulge vs
   "held"); cavity expansion has published values (Rothenberg 1968: active 6-10 ml, τ 70-90 ms; tongue base ~0.5 cm,
   larynx < 0.2 cm).
4. **Zoom out:** jaw and tongue kinematics are normally measured with EMA / X-ray microbeam (sub-mm, 100-500 Hz, a
   lower-incisor sensor), not 2.4 mm MRI. Candidate open sets: MOCHA-TIMIT (CSTR), mngu0 (one man, licence), Haskins
   Production Rate Comparison (8 speakers, jaw sensor); availability to be checked. Per-man placement from each man's own
   anatomy (or a trained segmenter, e.g. Ruthven et al.'s) would fix cause (1) for the MRI; cause (2) needs per-word
   alignment by the closures themselves.
5. **Cost:** ~3 h on K0.2-K0.4 today; the remaining 2D work (per-man placement for 34 men + alignment) is another session
   for facts EMA gives directly.
6. **Recommendation:** stop the 2D rtMRI for jaw and cavity; take the jaw from EMA (find an open set), cavity expansion
   from the published values (declared kind "published"); keep the rtMRI only for the velum bound, after an eye check
   of the large-movement tokens; then K0.5 / K0.7 from the 3D volumes (downloaded: ala, asa, asha, afa, atha for 35 men
   to `/home/claude/data/usc75_3d`), whose method needs its own validation first (teeth are as dark as air in MRI).
   **User decision** (plan change for K0.2 / K0.3's data source).
