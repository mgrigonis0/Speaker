# Routine 1 — Stage B audit (2026-11-02, branch `stage-b` at `ebcd31f`)

Plan audited: engine-architecture.md "Stage B plan (agreed with the user 2026-11-02)" (builds 1–5, two models, temporary turbulence source, pass criteria, listening check, UI mockup alongside) and the S3 pass criteria it inherits (plan-review-2026-11-02: R1:f0 tuning reachable, singer's formant cluster reachable). User's outcome: a singer that sings words; at Stage B's end sung lyrics with sonorants and closures, judged by ear.

Checked from code and fresh measurements, not from the handoff. New measurement scripts (no engine change):
- `prototype/r1b_sung_vowels.py` → `renders/r1b_sung_vowels.json`: the lyric's vowels as `singer.sing` actually plays them.
- `prototype/r1b_cons_in_context.py` → `renders/r1b_cons_in_context.json`: nasals and /r/ as played in the lyric.
- Gate rerun on `stage-b` (see "Gate" below).

## Status per planned part

| Part / criterion | Status | Evidence |
|---|---|---|
| (1) articulation model → area function + length | built, **failing as played** | `story_vt.py` (Story 2005 tiers I–IV) correct per paper; the fit passes on its own (6.8 %). But `articulate.build` maps every frame onto **one phrase-mean length** (18.09 cm), so the sung vowels are off: /u/ F1 +13 %, F3 +23 %; /ɪ/ F1 −10 %, F3 −11 %; /o/ F3 +10 % (criterion 5–10 %). /ɑ ʌ e/ pass. |
| (1) side-cavity sizes from the model | not built | Story's model has no side-cavity output. |
| (2) side cavities (sublingual, interdental; S1 list also valleculae, ventricle) | not built | no code; `build_voice(ventricle=False)`. |
| (3) closures b d g | partial | isolated shapes close (`sb_consonant_check`); in the lyric /g/ closes (0.007 cm²). No b/p in the lyric; the bilabial closure is lost in context (see /m/). Singer floors closures at 0.01 cm² (lips still radiate). P/T/K = B/D/G (no voicing/abduction difference). |
| (3) nasals m n ng | built, **failing** | Isolated: N1 323 / 339 / 358 Hz (target 250–300), Z1 m 629 (750–1250), n 1575 (pass), ng none. **In the lyric:** N1 377 / 340 / 324, n zero 423/1011 (fail), **/m/ in "moon's" never closes the lips (min area 0.09 cm²)**: it is a nasalised vowel. |
| (3) sonorants l r w j | /r/ **failing in context**; /l/ isolated pass, not in lyric; **w, j not built** | /r/ tuned row passes only in Story's own context (F3 1735). Played in "-ver" and "ri-": **F3 2301 / 2274 Hz** (target 1300–1800), F3−F2 6.4 Bark (an /r/ has F3 near F2). `articulate` ignores the consonant's own q1/q2 and the tested shapes are not the sung ones. |
| (4) coarticulation timing | built (set, not measured) | CV 35 ms, VV 120 ms: inside published ranges. Consonant holds (`DUR` 60–80 ms) hand-picked, no source. Two-stage release (S3) not built. |
| (5) lyrics → phonemes | not built | `LYRIC` hand-written in ARPAbet. |
| model (b) geometric articulators | deferred by user | user decision 2026-11-02. |
| temporary turbulence source | not built | `articulate.py` docstring: "to come". |
| fricative spectra < 5 kHz vs published | not built | needs the source. |
| R1:f0 tuning reachable; singer's formant cluster reachable | not tested | inherited S3 criteria, no script. |
| gate, no regressions | partial | gate checks only the old MRI-vowel path; **the articulated path (`sing(art=…)`) is not in the gate**. Rerun result below. |
| lyric phrase tuning (gate PH ≤ 15 c) | **failing** | per-note cents 6, 2, **71, −53, −24**, 14, 12, −10, 9, **128**, 11. |
| lyric clicks / snap (gate PH: 0 events > 8×, snap ≤ 5.2) | **failing** | saved `sb_a_lyric_5.7.json`: 179 events, snap 21.9. |
| listening check (user's phrase) | done (draft) | user: vowels recognisable, words mostly unintelligible. |
| UI mockup alongside B | not built | no mockup in the repo. |

## Skipped
- Side cavities (sublingual, interdental, valleculae, ventricle) and the model's side-cavity sizes.
- /w/, /j/.
- Lyrics → phonemes (text is hand-coded).
- Temporary turbulence source and fricative check.
- R1:f0 tuning and singer's-formant-cluster checks (S3 criteria).
- Two-stage release (S3).
- UI mockup (due alongside B).
- Gate coverage of the articulated singer.
- Model (b): user-deferred (not a silent skip, listed for completeness).

## Compromised
- One tract length per phrase: Story's length tier (larynx height, lip protrusion) is fitted, then thrown away when singing (declared in `articulate.py`, but its cost was never measured: up to 23 %).
- Consonant shapes superimposed on our vowel substrate, ignoring Story's consonant q1/q2: validated shapes ≠ played shapes.
- Closures floored at 0.01 cm² in the singer (the engine itself is stable to 10⁻⁴).
- Voiceless = voiced (P=B, T=D, K=G, F=V, S=Z, TH=DH): no glottal abduction for voiceless consonants, though /h/'s abduction dip exists.
- Hand-picked numbers: consonant holds `DUR`, `H_ADD` 0.35, `L_MAX` 4 dB, `KIN_A` 0.1 cm², explicit-loss cap 0.2, `A_WALL` 0.2 cm², slope limit 3×, airway-floor weight (25 % ≙ 5 %).
- Story's statistical vowel modes stand as the articulator (declared departure from the anatomy principle; standing now that (b) is deferred).
- /r/ "formant-tuned" row picked because the "best fit" row fails.

## Unverified / possibly hallucinated
- Nasal antiresonance targets (Fujimura 1962) from teaching material, primary not read; /r/ targets from an abstract (both declared in the doc).
- Nasal port 1.04–1.26 cm² (Story Table I) not checked against measured velopharyngeal openings in nasals.
- Doc's lyric numbers "events ≥ 20× 52 → 43, snap max 167 → 35" are not in any saved file; the saved JSON reports 179 events (gate threshold 8×) and snap 21.9.
- Doc's "true closures: N1 323 / 327 / 357" is not what `renders/sb_consonant_check.json` holds (323 / 339 / 358, A_CLOSED 0.01): the JSON was not regenerated.
- "Vowels within 6.8 %" is true of the bare fitted shapes only; with the singer's lower tract the fit error reaches −7.9 % (/u/ F2), and as played up to 23 %.

## Mistakes
- **/m/ lip closure lost**: the singer's lower-tract stretch (`vt_model.singer`, re-interpolation) blends the one closed lip section with its open neighbour; mid-glide /m/ in "moon's" has 0.09 cm² open lips. The same resampling widens the fricative constrictions (played 0.09–0.20 cm² vs Story's 0.05–0.10), which will matter for the turbulence source.
- **Vowel formants as sung fail the criterion** while the doc reports the stage-1 vowel criterion as passed.
- **/r/ reported as pass** from the isolated check; as sung it is not an /r/.
- HANDOFF on `stage-b`: "Current state" and "Structure" are stale (still say S3 not started, closed lips 213 Hz, no `story_vt` / `articulate`); engine-architecture's Stage A heading still says "in progress".
- `sb_story_check.py` has no main guard: importing it re-runs the fit and rewrites `story_q.json`.

## Gate (rerun on `stage-b` in this session, 410 s)
20 / 25 pass. Fails: S1 piriform zero 3973 Hz (known); PH 5.7 click events **39** (handoff and committed `gate_last.json` say 29 at the same code); PH 5.7 snap 9.7; PH 10 snap 6.1; LT did not run here (VocalSet references not fetched in this sandbox: environment, not code; committed run: 3 bands outside, pass). Regressed: VC 100 Hz 0.24 → 1.13 dB (known, accepted). The PH 10 phrase improved (cents 9.7, 0 click events vs baseline 4).
- The 29 → 39 difference at identical code with seeded noise means the click count is **not reproducible across machines** (likely numba / numpy versions or the rebuilt pitch-map cache): the gate's click criterion needs a tolerance or a fixed environment before it can flag regressions reliably.
- None of these checks run the articulated (lyric) singer.

## Digest and recommendation
Built and solid: Story's model, stable closures, a moving velum, the controller, a first sung lyric. But what is *sung* has not been checked the way the parts were: three of the shapes that pass in isolation fail as played (vowel lengths, /m/ closure, /r/), the lyric fails the gate's tuning and click limits, and the gate does not look at the articulated path at all. Several planned parts are not built yet (turbulence, side cavities, w/j, text → phonemes, UI mockup).

**Recommended next step:** before the pitch feed-forward or the turbulence source, make the played shapes the tested shapes: (1) per-frame tract length in the singer (or a length-preserving grid), (2) closures kept through the lower-tract resampling, (3) consonants checked in their sung context (nasals, /r/), and (4) add the lyric to the gate. The pitch swings may partly come from (1) and (2), so this goes first.

## Fixes applied (2026-11-02, user: "fix what is appropriate now, then continue")
Fixed: per-frame tract length (vowels as played 7.4 %); closures and constrictions kept through the grid; consonants re-measured in context (/r/ F3 1246–1285 Hz, near-miss carried; nasals left for the planned nasal step); gate AR checks + click tolerance; `sb_story_check` main guard; HANDOFF current state. Details: engine-architecture "Stage B: Routine 1 fixes".
Left on purpose (later planned parts): turbulence source, side cavities, w/j, text → phonemes, nasal N1, voiceless consonants (with the turbulence source), UI mockup.
