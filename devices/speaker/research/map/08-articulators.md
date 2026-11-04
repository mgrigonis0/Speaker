# 08 Articulators — tongue, jaw, lips, teeth (geometry)

## Human
- Tongue (muscular hydrostat), jaw carrying tongue and lower lip, lips; the /t/ closure is made by the jaw and the whole
  tongue rising together (USC rtMRI, sub009 "aataa").
- Tissue speeds: tongue tip ~1-1.5 cm, ~15-25 cm/s per consonant; dorsum 5-9 cm/s, 6-9 mm (Ostry & Munhall 1985).
- Transitions: fast local release then slower tongue body + jaw (Manuel & Stevens 1995); CV F2 transitions 25-48 ms.
- Sopranos tune R1 to f0 (Joliveau 2004) — later, styles / female.

## Data we hold
| What | Numbers | Where | Status |
|---|---|---|---|
| Ruthven et al. 2023 rt-MRI masks (5 adults, 392 hand-labelled frames) | walls + tongue outlines; geometric tongue fits 94 % of frames within 2 mm | `/home/claude/data/ruthven`, `g_anatomy.py`, `g_tongue.py` | verified (measured) |
| Area rules (Baer et al. 1991) | pharynx 0.865 S^1.81, mouth 1.27 S^1.40, lips 2.0 h^1.97 | `g_tract.py` | verified (published) |
| USC 75-speaker rtMRI (3 men, VCV) | kinematics (see 01) | `/home/claude/data/usc75`, `renders/m11_rtmri_kinematics.json` | verified (positions not yet measured) |
| VocalSet singers' vowel targets (men; women lowest notes) | F1-F4 | `sv_vowel_targets*.json` | verified |
| Story 1996/1998/2008 area functions | shape checks | `story_q*.json`, G-a.2 | verified |
| Story, Vorperian et al. 2018 (age / sex scaling) | region-by-region warping | — | checked, not read (PMC bot check) |

## Our model
- `g_tongue.py` (body circle, root, jointed blade + tip), `g_tract.py` (outline → nearest gap → area; lip tube), vowel
  fits (`g_vowels.py`, limits mu ± 5 sd), consonant targets beyond the wall (`g_cons.py`); `/l/` = 0.1 cm² midline gap.
- **No jaw.** Vowel tongue-tip rests sit at the fit limit in aa / eh / oo / ah / aw.
- Status: built, partial.

## Discoveries
- 2026-11-03 G-a: men's vowels pass 5 / 5; shape vs Story male fails (cannot open pharynx / front as wide); women
  (anatomy scaled only) fail 2 / 5 → region-by-region scaling needed.
- 2026-11-04 M10: tongue does the jaw's share → too far, too fast; tip rests at the fit floor.
- 2026-11-04 (continuous areas, `SPEAKER_AREA`): the min-preserving resample flipped a cell 0.5 ↔ 4.7 cm² at the incisor
  boundary (a click at every consonant) → series-inertance mean.

## Couplings
- Driven by 01; makes the areas for 06 / 09 / 11; length changes with 05 (larynx) and lip protrusion.

## Open questions
- Female / child / older bodies: region-by-region scaling (Story, Vorperian 2018) not read (PMC bot check) — G-a.3 fails.
- Jaw: positions and speeds from the USC rtMRI (data in hand, not measured); tongue rests per vowel from rtMRI.
- /l/ side channels; sublingual and interdental side cavities.
