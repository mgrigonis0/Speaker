# 08 Articulators — tongue, jaw, lips, teeth (geometry)

Synced through: R43 (2026-11-10) — "Our model" and "Open questions" checked against `g_*.py` and `score.py` (R11, R23).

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
| USC 75-speaker rtMRI (2D VCV; M11 3 men, M17 / M18 34 men) | kinematics (see 01); jaw / apertures (M18: valid on sub004 only) | `/home/claude/data/usc75`, `renders/m11_rtmri_kinematics.json`, `renders/m17_*.json` | verified (M11); **M17 invalid**; M18 fails per-man validation (jaw 12 / 23 men) |
| MOCHA-TIMIT msak0 EMA (Wrench 1999; one man, 460 sentences, 500 Hz; lower incisor, lips, tongue tip / blade / dorsum, velum coils) | jaw per vowel / consonant, jaw share, kinematics (M19) | `/home/claude/data/mocha` (user upload; not in git; licence non-commercial) | verified (measured) |
| Story, Vorperian et al. 2018 (age / sex scaling) | female landmarks, four segments warped | `../notes/sources-read-2026-11-04.md` §2 | verified (read 11-04, Arizona copy) |
| VocalSet singers' vowel targets (men; women lowest notes) | F1-F4 | `sv_vowel_targets*.json` | verified |
| Story 1996/1998/2008 area functions | shape checks | `story_q*.json`, G-a.2 | verified |

## Our model
- `g_tongue.py` (body circle, root, jointed blade + tip), `g_tract.py` (outline → nearest gap → area; lip tube), vowel
  fits (`g_vowels.py`, limits mu ± 5 sd), consonant targets beyond the wall (`g_cons.py`); `/l/` = 0.1 cm² midline gap.
- **No jaw — and R11 shows why that is not the next fix:** our consonant and vowel targets are absolute positions in the
  skull frame (tongue tip / blade / body points and lip opening against the fixed palate and teeth), and the tube is computed
  from those positions alone; a jaw carrying tongue and lower lip with the targets unchanged (motor equivalence) changes no
  area at any moment unless it moves on its own clock. What of M19 reaches the tube is the constriction's own speed, now the
  default gesture times (01, R25). The jaw earns a place only where a part needs it on its own clock (vowel-to-vowel jaw
  opening in singing; /l/ with a low jaw and side channels).
- Vowel tongue-tip rests sit at the fit limit in aa / eh / oo / ah / aw.
- Vowels vs the NUS singers (R23): inside their IQR except **AH F2 ~1030-1140 Hz (singers 1285-1678)**.
- Status: built, partial.

## Discoveries
- 2026-11-03 G-a: men's vowels pass 5 / 5; shape vs Story male fails (cannot open pharynx / front as wide); women
  (anatomy scaled only) fail 2 / 5 → region-by-region scaling needed.
- 2026-11-04 M10: tongue does the jaw's share → too far, too fast; tip rests at the fit floor.
- 2026-11-04 (continuous areas, `SPEAKER_AREA`): the min-preserving resample flipped a cell 0.5 ↔ 4.7 cm² at the incisor
  boundary (a click at every consonant) → series-inertance mean.
- 2026-11-04 Story & Vorperian 2018 read (`../notes/sources-read-2026-11-04.md` §2): women VTL 15.6 vs men 17.6 cm; four segments warped separately
  (female landmarks [0 .2412 .5666 .9090 1]); the pharynx shrinks more than the mouth; folds and larynx height not scaled.
  Published recipe for the female body (our uniform scaling failed G-a.3).
- 2026-11-04 Stage K data: USC 75 also holds **3D volumes** (1.25 mm, 35 men / 40 women, 33 held sounds incl. ala asa asha
  afa ama ana anga ara, clench, yawn) and 2D video for all 75 (downloaded) → jaw, /l/ lateral channels (seen in sub004),
  context shapes, female vowels (`../notes/stage-k-data-2026-11-04.md`). Zhang & Espy-Wilson 2003 /l/: lateral paths ~4.1 cm, supralingual 3.1 cm, zeros 2390 / 4160 Hz.
- 2026-11-04 M17 (first pass): jaw does ~38 % [15-71] of the /t d/ closing after /a/ (n 45), ~3-10 % after /o e/. **[INVALID — M18, 2026-11-05: `../notes/m18-rtmri-edges-2026-11-05.md`]**
  (divided by the invalid alveolar-gap measure; frames without the audio → video offset).
- 2026-11-05 M18 (`../notes/m18-rtmri-edges-2026-11-05.md`): edge / intensity-deficit apertures + chin edge. sub004: jaw bat / pot /
  bought −5..−10.5 mm vs beat / boot +0.3..+4.5 (two methods agree); across men the jaw check passes in 12 / 23 only →
  no jaw number from 2D rtMRI. Routine 2: jaw from EMA (lower-incisor sensor, sub-mm) instead — user decision.
  Line air-run measures invalid (bone dark = air); edge-based pass next.
- 2026-11-05 M19 (`../notes/m19-mocha-jaw-2026-11-05.md`, EMA, MOCHA msak0, one man, 460 read sentences): **jaw from a
  lower-incisor sensor**. Vowel jaw openings (median mm below his high jaw): a 4.7, e 4.0, o 3.2, @ 2.5, ii 2.1, uu 1.2;
  consonants: s / z 0.6 (highest) < t d n 1.4-1.6 < p b m 2.0-2.3 < k g ng 2.7-3.1 < l 3.2. **Jaw share of a closure
  10-30 %** (tip after open V 0.18, lips 0.15, dorsum 0.11; s 0.29) — M17's 40 % was invalid. Validated: open > close
  vowels, s highest. Licence: non-commercial (statistics only; ask permission before any sale).
- 2026-11-07 (R23, M25): NUS men sing English vowels central (iy 389 / 1976, uw 396 / 1312 fronted, ah 558 / 1437 Hz);
  ours inside their IQR except **AH F2 ~1030-1140 (low)**; VTL's German vowels are more extreme. Held, ours ≈ VocalSet.

- 2026-11-09 R42 (sound atlas): **our w shuts the lips** (a-w-a −42 dB re vowel, men −21; heard as b / p in R41) — a simple shape
  with the lips at 2.5 cm² and a 0.22 cm² narrowing passes (19.5 → 5.4 dB, men's p90 10.1). Also inside the men's range with a
  better simple shape: ng (15.5 → 6.3), m (10.1 → 6.4), v (10.1 → 8.1), s (wider channel, 0.22 cm²), ch, jh. These are plan targets
  (`g_cons`), not physics.

- 2026-11-10 R43: **velar contacts ran past the velopharyngeal port**: next to /a/ the shifted body circle (R 3.24 cm) lay on the wall
  3.4-9.4 cm behind the incisor, past the junction of velum and posterior pharyngeal wall (8.15 cm, from the wall's heading) → the
  closure sat behind the nasal branch (ng silent); next to /u/ it ran forward to 1.2 cm. Published lingua-velar contact ~5-6 cm from the
  lip opening (ICPhS 1995 p13.3). `SPEAKER_VELAR2`: smallest forward / back move keeping the contact 3.5-8.15 cm behind the incisor,
  root never moves back, airway behind the branch ≥ 0.15 cm² (first pass pinched it to 0.02-0.06). /w/ lips 0.07 → 0.25 cm²
  (`SPEAKER_WLIP`, calibrated on the atlas). Atlas: w 19.5 → 7.5 dB (passes), a-ng-a 15.5 → 8.8; lines (held out): w gap +13.2 → +2.9,
  ng +5.1 → +2.9. Off until heard.
- 2026-11-15 st2 (`runs/st2`, fast-mode step 2): **w lips 0.25 cm², the velar fix (R43) and l open 0.25 cm² go into
  `body.json`**: bench w 22.6 → 11.9 dB, l −2.3, ng −3.2, liquids / glides −1.6; the user hears better intelligibility.

## Couplings
- Driven by 01; makes the areas for 06 / 09 / 11; length changes with 05 (larynx) and lip protrusion.

## Open questions
- Female / child / older bodies: region-by-region scaling (Story, Vorperian 2018, read 11-04) not built — G-a.3 fails.
- Jaw: positions and speeds per vowel and consonant from the USC rtMRI (M17 invalid; M18 not valid across men; **M19 EMA: one man, measured** — more men / singing would need more data); tongue rests per vowel from rtMRI. **Whether a jaw moves any area at all** depends on a plan that gives it its own clock (R11): not designed.
- **AH F2 target** (R23): one change on the plan bench — vowel target vs NUS (`score.py` / `g_vowels`) — proposed 11-08, not run.
- /l/ side channels (ours is a 0.1 cm² midline gap; R19: shut to 0 in our plan, open at 0.25 cm² in VTL's lateral channel; with the R25 timing the l of "gently" opens, the l of "cold" before /d/ still shuts, R25b); sublingual and interdental side cavities.

## Full history (from `../notes/engine-architecture.md`, read in full 2026-11-04)
- S3e (11-01): the 1996 MRI /i/ was a near-fricative (0.094 cm²): /i/ 20-23 dB weak, half the flow → 2002 session /i/
  (0.35 cm², Story 2008) used. VocalSet singers sing /e i o u/ within a few dB of /a/.
- Intrinsic vowel pitch comes out reversed (/i/ lower than /a/ at equal CT; real +4-5 %, mostly tongue / hyoid pull on the
  larynx → an articulator-larynx coupling, not built).
- S3d: F1 crossing 2·F0 in /i/ → /o/ pulled F0 165 → 188 Hz and surged ~10 dB (F0-F1 interaction; real singers tune F1 with
  jaw / tongue / lips: formant tuning belongs in the articulators).
- Stage B(a) (11-02): Story 2005 model implemented from the paper (tiers I-IV, Tables I-III); vowels fitted to our MRI within
  2.7 % (6.8 % with an airway floor: the formant-only fit had pinched /ʌ/ to 0.058 cm² and choked the phrase); /ʊ/ still
  pinches. Consonant shapes: liquids pass with tuned rows (/r/ F3 1743 Hz); played-vs-tested mismatch (Routine 1): frames
  rebuilt on the grid, each frame's own length (worst vowel 7.4 %).
- Stage B(b) geometric model deferred 11-02 (user), un-deferred 11-03 (model-first plan) → Phase G (`g_*`).

## Geometry risks (from `../notes/plan-G-2026-11-03.md`)
- Gap → area conversion is the weakest link (published rules differ by region and speaker); held-out MRI checks G-a.2 /
  G-a.3 (both partly failed); fallback 3D.
- One person's outline as reference (Ruthven S4); check against the other singers' outlines (Mainka 13) for spread.
- Lips / teeth not in the singer MRI: front dimensions from Vorperian 2009 / Story 2018 (not read); USC 75 would measure them.
- Slice 1 correction: vowel targets had no physical limits (tip near-closure 0.04-0.06 cm², lips 7.8 cm²) → voicing stopped
  in "row" / "boat"; limits from Story's MRI vowels (no section < 0.09 cm² between epilarynx and lips; lips 0.11-5.03 cm²).

## From M4 first side-by-side (11-03)
- Our holds were class medians; the men differ by phone (b 0.088, d 0.052, g 0.087 s): pooled classes hide them (ours d 0.11, dh 0.10,
  m 0.14 s at the time).

## Human — from `../notes/voice-research.md` (2026-10-31 survey; secondary sources, status: summary)
- Tongue shape sets F1 / F2; the cavity behind the lower incisors affects F3; length and larynx height the higher formants
  (Sundberg); jaw opening raises F1, rounding lowers all, larynx lowering lengthens and darkens.
- Tract length 16.9 cm men / 14.1 women (Goldstein 1980), ~8 cm at birth; **female pharynx ~37 % shorter** (Story et al. 1997);
  female / male formant ratio 1.03-1.30 by vowel and formant (non-uniform; Ananthapadmanabha); Peterson & Barney 1952 formants
  for men / women / children (in `../notes/voice-research.md`).
- **A voice's identity lives in its neutral tract shape; the two vowel modes are similar across talkers** (Story 2013) — a
  scaling idea for other bodies.
- Formant tuning: sopranos R1 ≈ F0 (600-1000 Hz, Joliveau 2004), R2 tuning at extremes; tenors none strong (Henrich 2011).
- Ancestry effects on tract dimensions small, entangled with language (Xue & Hao 2006): continuous parameters, not categories.
