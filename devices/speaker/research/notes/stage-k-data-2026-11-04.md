# Stage K (consonant body) — data for every part, before planning (2026-11-04)

User (21:56): "dont make compromises, if you need something, tell me, or if you can find a substitute, go find it."
For each part of the consonant body the map marked "no data", here is what was found, what substitutes it, and what
only the user can supply.

## The big find: USC 75-speaker database also has 3D volumes (Lim et al. 2021, figshare 13725546, open)
- **3D volumetric MRI, 75 speakers (35 men, 40 women), 1.25 mm isotropic, 200 × 200 × 100 mm field**, two repetitions each
  of 33 held sounds: 12 vowels in b_t words, **sustained consonants** afa ava atha(θ) atha(ð) asa aza asha agea aha
  ama ana anga **ala** ara, and postures **breathe, clench, tongue, yawn, tip, hold**. ~19 MB per volume
  (`dataset_3d_only.zip`, 92.6 GB, readable file by file by HTTP range with `remotezip`).
- Checked on sub004 /ala/: midsagittal and coronal slices are clean; the two **lateral channels beside the tongue** are
  visible in coronal slices behind the alveolar contact (`fig` not kept; reproducible).
- **2D rtMRI video for all 75 speakers** (`dataset_2drt_video_only.zip`, 2.55 GB, downloaded whole in seconds to
  `/home/claude/data/usc75/video.zip`): VCV in a / i / u for p t k b d g θ s ʃ m n l f v r h w j, 83 fps, 2.4 mm.
- Subjects sheet: sex, age, height, weight (`Subjects.xlsx`). Men: sub004 006 008 009 013 015 019 020 022 023 025 028 029 030
  033 034 035 037 038 039 040 045 046 050 051 052 053 056 057 062 065 067 068 072 073.
- Caveat (declared): read speech, supine, sustained consonants are held longer than sung ones.

## Part by part
| Part | Map said | Found / substitute | Remaining need |
|---|---|---|---|
| **Jaw** | no data | rtMRI: chin / lower-incisor edge per frame, 35 men × VCV (jaw–tongue share of each closure); 3D "clench" = jaw-closed reference per man; Birkholz 2013 gesture timing (τ 15 ms) | none |
| **/l/ side channels** | no data | 3D /ala/ for 35 men (channel areas and lengths measurable); Zhang & Espy-Wilson 2003 (read): two parallel lateral paths ~4.1 cm from 13.9 cm, supralingual branch ~3.1 cm, zeros 2390 / 4160 Hz, /l/ formants 390 / 780 / 3670 Hz; Narayanan 1997 channel areas 0.05-0.5 cm² (via Szalay 2025, read) | none |
| **Cavity expansion in voiced stops** | no data | Ohala & Riordan 1979 (abstract, read): without enlargement voicing dies **5-10 ms** after closure; lasts longer for /b/ than /d g/ and after high vowels (wall compliance). Measurable ourselves: pharynx width and larynx height in b d g vs p t k, 35 men, rtMRI. Our singers' target: voiced share b 0.80, d 0.83 (NUS, M4) | Westbury 1983 (JASA 73:1322, paywalled) to cross-check our measurement — **user, if possible** |
| **Velum static support** | no data | Dang 2016 **open copy found** (JAIST repository: `dspace02.jaist.ac.jp/.../22290.pdf`): velum area 8.2-9.3 cm², thickness 0.634 cm, 0.5-0.7 g/cm², vibration peak ~160 Hz; no static displacement data. Physics check: 6 cmH₂O on 8.77 cm² against 2 × 2.38e4 dyn/cm gives **~1 cm bulge** — real velums do not do this (levator tension + contact with the pharyngeal wall). Substitute: measure velum displacement during closures in rtMRI (35 men; a 1 cm bulge is 4 pixels, easy to see or rule out) | Kuehn & Moon 1998 closure-force numbers (JSLHR 41:51, paywalled) — **user, optional** |
| **Voice bar** | "needs tissue data" | Birkholz & Zhang 2025 (read): unattenuated wall radiation matches shape; level checked against our M4 depths (b −26.5, d −17.7 dB re vowel) | none |
| **Consonant shapes per vowel context** (Birkholz 2013 method) | not held | rtMRI VCV in a / i / u, 35 men; 3D sustained consonants (in a only) | none |
| **One turbulence law incl. glottis** | Birkholz 2014 law read | 3D constriction areas and teeth distances for s ʃ f θ (35 men) give √A and obstacle distance from anatomy | none |
| **Front-cavity HF ringing / 3D question** | decision pending | 3D fricative volumes give the real front-cavity shape (width / height, not only area) for 35 men: the data to decide whether 1D cross-modes matter at 10-20 kHz | the decision itself is the user's |
| **Formant transitions** (never measured) | — | Jongman 2000 F2 onsets / loci (read); NUS sung audio | none |
| **Sung (not spoken) articulator kinematics** | no data | **none open**: searched (USC data are speech; zenodo 7595164 is counting at 10 fps). Substitute: speech kinematics with singers' timing (NUS) — declared | if you know a singing rtMRI dataset (e.g. Echternach / Freiburg) or can ask for one, it is the only true source |
| **Löfqvist & Yoshioka 1980** (abduction per obstruent / cluster) | summary | located in Haskins SR-59/60 (DTIC ADA082034 p. 103); the fetch tool cannot page that far | **user: the PDF** |

## What this changes
- Most "no data" blocks for the consonant body are lifted by one open database we already used for 2D, plus its 3D half.
- The velum membrane must get static support (tension / contact), and the rtMRI will say how much it may move.
- The 3D volumes also feed slice 2 (40 women's vowels → female body) and the 1D-vs-3D decision.

## Substitutes for the paywalled sources (user 22:15: "can't cross paywalls, find substitutes")
| Paywalled | Substitute (open, read) | What it gives | Against ours |
|---|---|---|---|
| **Westbury 1983** (cavity enlargement) | **Rothenberg 1968, *Breath-Stream Dynamics*, §7** (rothenberg.org, full monograph online); Ohala 1974 aerodynamic model (Berkeley); Ohala & Riordan 1979 abstract | Measured cavity-wall compliance (one subject, ~5 cmH₂O): bilabial lax 0.68, alveolar lax 0.53, alveolar tense 0.38 ml/cmH₂O; with lax cheeks up to ~4. Passive yielding alone keeps voicing **~20-30 ms**; active pharyngeal expansion **~6-8 ml typical, up to ~10**, time constant ~70-90 ms; tongue base ~0.5 cm forward, larynx < 0.2 cm down before release (Perkell x-ray); steady voicing needs ~50-100 ml/s glottal flow. Ohala 1974 model: +2 cm³ over a 100 ms closure | Our walls' static compliance (all cells, 3 cm² tube, perimeter × dx / k_w): **~1.0 ml/cmH₂O** — inside the measured range → the passive part is right; the **active 6-10 ml is missing** (our b / d voicing stops early, M14). Measurement in USC rtMRI (35 men) remains the cross-check of the active part |
| **Kuehn & Moon 1998** (velopharyngeal closure force) | none with numbers found open (Europe PMC copy of a related paper rate-limited; cleft-palate archive copy is closure geometry, not force) | — | Substitute stays: **velum displacement during closures in rtMRI** (our membrane would move ~1 cm; real limit to be measured), plus Dang 2016 open copy for mass / area |
| **Löfqvist & Yoshioka 1980** (glottal opening in clusters) | **Ridouane, Fuchs & Hoole** (open, read; reports L & Y 1980a / b and Yoshioka et al. 1981); **Hoole & Bombien 2014, J Phon 44** (open, read; 5 German speakers, transillumination) | L & Y: s + stop clusters → **one** glottal peak (during the fricative); fricative + aspirated stop → two; "n fricatives → n peaks"; the glottis never holds a static open position. Hoole & Bombien: peak opening at **~1.1 of the occlusion for /p/ (just after release), +0.2 /t/, +0.3 /k/**; fricatives at mid-occlusion; fricative gestures ~18 ms longer than stops; VOT /t/ − /p/ 11 ms, /k/ − /p/ 15 ms | **Our rule "one abduction per obstruent" is wrong for /s/ + stop** ("stream"): the /t/ gets its own peak before release → aspirated, while English /st/ is unaspirated with one peak in the /s/. Stage K item. Our /t/ peak timing (GL_PEAK before release) vs measured just after release: check |
| **Sung articulator kinematics** | Traser et al. 2014 (PLoS ONE, open, read): 15 untrained men singing /a/, upright vs supine (0.25 T, 1.42 mm) | Supine changes jaw protrusion, larynx height and tilt, tongue position (p < 0.02; magnitudes only in figures) | USC data are supine speech: a known bias on jaw / larynx; timing from singers (NUS). Still no open sung-consonant rtMRI |
| Tongue-tip speed (Lorraine HAL / PMC copy) | blocked by bot checks | — | our M11 tissue speeds stand (rtMRI, 3 men → extend to 35) |
