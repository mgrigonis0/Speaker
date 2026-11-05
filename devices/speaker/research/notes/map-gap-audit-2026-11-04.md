# Gap audit — everything we have vs the knowledge map (2026-11-04 ~21:20)

User: "before that, go over everything we have, compare it against the map, see if there are gaps".
Checked: every engine switch (19) and module constant (~60) in `prototype/`, the data on disk and in the fetch scripts,
the 155 result files in `renders/`, all research notes (2026-10-31 → now), the commit history (listening notes), and the
anatomy checklist (`anatomy-audit.md` 26 subsystems + the architecture's signal chain).

## A. Gaps in the map itself — fixed now
1. **No listening log.** The user's verdicts (the first measure) lived in commits and scattered notes → `map/13-listening.md`
   (17 dated entries, 2026-10-31 → 2026-11-04).
2. **No parameter register.** ~60 numbers the body runs on had their source only in code comments → `map/parameters.md`
   (node, value, kind, source) + all 19 switches with defaults; 9 switches were not mentioned anywhere in the map.
3. **Data status was wrong.** The map said "in hand" for USC rtMRI, Mainka raw MRI and the Dresden dataset: **none is on
   disk in this container** (wiped between sessions; Mainka folder empty, GTSinger partial). `map/12-measures.md` now
   says per set: on disk now / fetch command.
4. Missing node items added: our subglottal resonances (03), liveliness never re-measured on this engine (04), onset types
   (04), epilarynx inconsistency (05), two nasal passages (10), female / child scaling (08), constraints on the whole
   (real time, licence) in the overview.
5. Run artefacts (`harness_*`, `m14_*` per render, ~100 files) are not listed one by one; the tools that make them and the
   reference results are (12).

## B. Knowledge / data gaps (we cannot build these correctly yet)
| Gap | Node | What would close it |
|---|---|---|
| Jaw positions, tongue rests per vowel | 08 | **data exists** (USC rtMRI, fetch again): measure positions, not only speeds |
| Active cavity expansion in voiced stops | 07, 09 | intraoral pressure / voicing in voiced stops; larynx lowering in b d g (literature + rtMRI) |
| Velum static support when raised | 10 | velopharyngeal closure force / contact (literature) |
| Tissue transmission for the voice bar (neck / cheek) | 07 | accelerometer studies (none found yet) |
| Sung (not spoken) articulator kinematics | 01 | sung rtMRI (Echternach et al.: abstracts only) |
| Coarticulation model | 01 | Birkholz 2013 PLoS ONE (open, not read) |
| Region-by-region body scaling (women, children) | 08 | Story, Vorperian et al. 2018 (PMC bot check) |
| Fricative spectra reference (published) | 11 | Jongman et al. 2000 (not read); NUS M4 in hand |
| Critical Reynolds number 1800; Löfqvist timing numbers | 11, 04 | primaries not read |
| Release reference for p / k (n = 1 each in the shape measure) | 09 | recompute on all 96 NUS files (in hand) |
| Vowel-to-vowel and velum timing (`VV_TRANS`, `VP_LEAD`) | 01 | sung vowel sequences / nasal timing data |

## C. Body gaps (parts missing or stand-ins), by node
- 01 coarticulation from data; sung kinematics. · 03 lung volume / recoil. · 04 onset types, registers, breathy / female,
  aspiration from the glottal jet (stand-in). · 05 ventricle, valleculae, larynx height driven by pitch / loudness.
- 06 3D / high-frequency layer; 1D ringing at releases. · 07 voice bar (wall radiation off), cavity expansion.
- 08 **jaw**, /l/ side channels, sublingual / interdental cavities, scaling for other bodies.
- 09 tissue contact (gradual, peeling), two-stage release; seal built but off. · 10 velum static support; two nasal passages.
- 11 published turbulence law (500 Hz speed, v³√A, place colour, tapers) for every jet incl. the glottis.

## D. Measurement gaps
- Word judge not run since 2026-11-03 (~13 renders). · Liveliness measures (flicker, swells, body with pitch, brightness
  with loudness) only on the old engine. · No 1-ms-scale edge measure that separates singers from ours (the click).
- No render with the seal has been listened to (failed numerically first).

## E. Inconsistencies and hand-picked numbers
- Epilarynx length 3.2 cm (loss perimeter) vs 2.4 cm (geometry).
- 15 hand-picked numbers still in the body (`parameters.md`, kind "hand"): CV_TRANS floor, GLIDE_TR, MAX_CONS, VV_TRANS,
  VP_LEAD, ONSET / RELEASE / ADD_ONSET, H_ADD, loudness-loop constants, A_WALL, KIN_A limits, CONTACT depth, vowel-fit
  limits, OBS_RAMP, TEETH_REACH, TURB_A / A_SHUT.

## F. Process gaps
- Data does not persist between sessions: each session must check and fetch (handoff checklist step 3).
- The map existed only from today; earlier knowledge was reconstructed from notes — entries before 2026-11-04 are as good
  as those notes (statuses carried over, not re-verified).

## Digest
The map now holds everything we have. The biggest gaps are not in the map but in the body and the data: the jaw (data in
hand, not measured), how a singer keeps voicing through b / d / g (no data yet), the velum's support (no data), the voice
bar (no tissue data), and the published noise law. Measurement gaps: words, liveliness, and a click measure.
