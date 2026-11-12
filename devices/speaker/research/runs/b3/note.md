# b3 — step 3b-3: the vowel opens with the note (plan revision 6, row 3; Opus, 2026-11-12)

**Question.** With the map, the breath and two ear passes in force, does opening the vowel toward its open neighbour
until F1 = k × the note let the woman's body voice the notes it loses to the F0-F1 lock (S1), with k fitted inside
1.0-1.2, without moving the men?

**Stage.** 3b, its last batch (then 3b closes: revision 6, row 4).

**The rule** (`score.OPEN_K`, `SPEAKER_OPEN_K`, default 0 = off; `score.opened`, `score.vowel_notes`):
- each vowel target sings the highest of the target pitch over its span, smoothed as the breath's (`BREATH_TAU`);
- if F1 of the target (`sv_fit.formants4`, 47 cells, closed glottis: the S1 probe's F1) is under k × that note, the
  target moves along the straight line toward the open vowel of its row (front ii ih ey eh → ae; back and central
  uu uh oo ow0 ow1 aw ah → aa) until F1 = k × note (bisection, 8 steps), at most all the way; aa / ae do not move.
- Kind b (skill). Sources: Joliveau, Smith & Wolfe 2004 (Nature 427: sopranos raise R1 to the note toward the top of
  their range, by the jaw and the mouth); Henrich, Smith & Wolfe 2011 (JASA 129: R1:f0 tuning in sopranos over part of
  the upper range, all four vowels, once f0 nears speech R1); Garnier et al. 2010 (JASA 127: the tuning helps most when
  the first harmonic lies slightly under R1, the tract inertive). So people sit at k ≈ 1, slightly above.
- Hand-picked, declared: the open neighbour by row (the plan names "its open neighbour"; the row keeps F2); the note
  as the span's top (the resonance must clear the highest note). No other new number.
- Checked before the batch (held shapes, no render): F1 rises along every line in both bodies (man ii 350 → 678 Hz,
  uu 404 → 630; woman ii 366 → 748, uu 431 → 689), so the bisection is well posed.

**Rows** (64 phrases each unless said; map, breath 5.7 / s 1.0 / cap 15, two passes in every row):
| tag | body | k | what for |
|---|---|---|---|
| `b3_m0` | men | off | = `b2_ear2` re-rendered (its renders are not on disk): the check row; row 2's tool on it |
| `b3_w0` | women | off | the women on these settings (`w1` was the linear command, one pass, 5.7) |
| `b3_wk100` … `b3_wk120` | women, fit songs 05 / 11 (32 phrases) | 1.00, 1.05, 1.10, 1.15, 1.20 | the fit |
| `b3_wk` | women, all | fitted | judged on the test songs 15 / 20 |
| `b3_mk` | men | fitted | "men unchanged" |

**The fit.** k minimises the women's **vowel distance on the fit songs** (scoreboard, class vowel, `ours`): it is a
fit to the recordings — a silent or locked note costs, and so does a vowel opened further than the singer opens it.
If the grid is flat (all within 0.05 dB), k = the smallest value whose fit-song failing is within one vowel of the
grid's lowest (least change to the vowel). Failing / silent are read from `b2_eval.py --women` (silent counted).

**Prediction (written before any render).** Revision 3's, kept: the women's silent vowels 22 % → ≤ 3 %, failing
≤ 10 %, p90 < 50 cents (silent counted); k not at 1.2; men unchanged (revision 6, decision 2: every band's median
within ±1 dB of `b2_ear2`, failing ≤ 4 %, the slope / spread rule holding against constant pressure); the women's
5-8 and 8-12 kHz on their notes above the reference not beyond the women's own spread. **Mine:** k = 1.10-1.20.
Reason: the S1 probe's lock sits at top / F1 0.87-0.98 at 8-12 cmH2O, 12-24 % under F1 at 8 (revision 3), so the note
needs F1 ≥ ~1.06-1.3 × itself; the breath gives the women's high notes ~6-8 cmH2O, the lower half of that table.
The risk is named: at these pressures the lock may need k > 1.2 (then S3). Men: most of their vowels have F1 > 1.2 ×
the note (s2b: 5 of 368 above 0.75 F1), so ≤ 2 % of their vowels move.
Row 2's tool on `b3_m0`: revision 6's row D within 0.5 dB in every band (by note, slope, spread).

**Stop points.** S3 if k ends at 1.2 or the women fail > 10 %; S2 if the men's slope or spread rule breaks.

**Reading (2026-11-12 00:55-04:10). STOP POINT S3: the women fail > 10 % at every k (23.9-28.8 % on the fit songs).
The cause is mostly not the one 3b-3 was built for.** Gate green; nothing default changed.

| row | body, songs | k | failing | silent | p90 | blown renders (NaN / crest > 20) |
|---|---|---|---|---|---|---|
| `b3_m0` | men, 64 | off | 3.0 % | 1 | 15.9 | 0 |
| `b3_mk115` | men, 64 | 1.15 | **2.7 %** | 0 | 16.4 | 0 |
| `b3_w0` | women, 64 | off | 24.7 % (fit 26.6, test 22.7) | 97 of 425 | 22.3 | 2 / 9 |
| `b3_w0c` | women, 64, **constant 5.7** | off | 36.5 % | 145 | 21.9 | 1 / 12 |
| `b3_wk100` … `120` | women, fit (222 vowels) | 1.00 / 1.05 / 1.10 / 1.15 / 1.20 | 28.8 / 28.4 / 26.1 / 28.4 / 23.9 % | 61 / 61 / 53 / 55 / 45 | 20-28 | 2 / 7, … , 2 / 6 |

Fit objective (women's vowel distance, fit songs; off 12.9 dB): 12.76 / 12.57 / 12.94 / **12.08** / 12.32 → **k = 1.15**,
inside the bounds — but not a smooth curve (1.10 worse than 1.05): 8-9 of the 32 fit phrases are blown up (below).

1. **Men unchanged.** At k 1.15 one of 488 vowel targets moves; the scoreboard is identical to `b3_m0` in every class
   (±0.00 dB); revision 6's rule holds (slopes −0.6 / −0.5 / +0.3 at 2-3 / 3-5 / 5-8 kHz, spreads within the
   constant-pressure row's, medians within ±1 dB of `b3_m0` and inside the men's spread); failing 2.7 %. `b3_m0`
   reproduces `b2_ear2` to the decimal (scoreboard ±0.00, failing 3.0 %, p90 16).
2. **Most of the women's silence is a numerical blow-up of her folds, not the F0-F1 lock.** In 11 of the 64 breath
   renders (13 of 64 at constant pressure) the fold state diverges: on MPOL 11 p02 at 3.21 s (an h on a 524 Hz note) the
   glottal area goes −1.8e4 → 4e9 → −8e32 → 4e77 → 1e290 in five samples while the flow toggles to 0 every other
   sample — an explicit step past its stability limit on the stiff, hardening contact force (`v2.run`, `contact`,
   `ETA_H`); then the tract follows to NaN. The peaks sit on **h in 8 of 12, the rest on s / sh / t**: the folds
   abducted. The man's body never blows up (0 of 192 renders here, crest ≤ 8.2; the same phrase on his folds at 8
   and 12 cmH2O: finite). On that phrase the woman's stays finite at 6.5 and 7 cmH2O with the linear command and blows up at 8, but
   at constant 5.7 with the map other phrases blow up as well: pressure helps it, it is not the trigger. `v2.save`
   normalises by the peak, so a NaN makes the whole phrase silent and a finite blow-up squashes it under the pitch
   tracker's threshold: on the fit songs the blown phrases hold **36-41 of the 56-61 silent vowels** at every k.
3. **On the clean phrases the opening helps a little and stops short.** Failing 14.9 % (off) → 14.3 % (1.15) →
   13.9 % (1.20); silent 20 → 16 of 154-165. What still fails at k 1.15 (22 vowels):
   - **close vowels with F1 already 1.15-1.25 × the note** (iy / ih at 303-445 Hz, 11 of the 22): the lock at the women's
     pressures (5.7-7.5 cmH2O) sits further under F1 than k 1.2 reaches — revision 3's warning (12-24 % under F1 at 8
     cmH2O, lower at 5.7);
   - **open and mid vowels with F1 far above the note** (ah 300-352 Hz at F1/note 1.76-2.06, ow 368-370, ey 399, eh 453):
     not a lock. The female pitch map (built this batch, below) shows a **pressure ceiling**: at 5.7 cmH2O every vowel
     stops near 350 Hz (aa 351, eh 348), at 7.5 near 470, at 10 near 610 (~60 Hz per cmH2O). Her breath rises only above
     her reference note (195 / 0.625 = 312 Hz) and then keeps the ceiling ~1.13 × the note: the notes 300-450 Hz sit at
     the edge, and in lines they fall off it;
   - two short vowels off by > 100 cents (transitions).
4. **The breath is right for the women too.** At constant 5.7 the women fail 36.5 % (145 silent) against 24.7 % (97)
   with it: the ceiling in reading 3 is why.
5. **The female pitch map did not exist.** `renders/pitch_map_male.json` was the only map: 3b-2 tabulated the man.
   `V2_BODY=female pitch_map2.py build` (measured on the model, nothing fitted) → `renders/pitch_map_female.json`. Its
   rows: ii usable to 254 Hz at 5.7, uu 324, ow1 323, eh 348, aa 351; at 15 cmH2O eh has no usable point.
6. **Row 2's tool** (`m1.py balance / bynote / rule`). On stored tokens it prints revision 6's tables exactly (rows A, D;
   both references). On `b3_m0e1` (the men, map, breath, one pass = row D's settings, re-rendered) it gives row D within
   **0.20 dB** everywhere (by note, slope, spread; both references): passes. On `b3_m0` (two passes) the top note bands
   move up to 1.7 dB (19 and 59 tokens; the second pass jitters single tokens by 1-2 dB, the token medians move ≤ 0.1):
   not the tool. Read against 0.5-2 kHz, the breath's slope at 2-8 kHz is +3.6 to +4.9 dB per octave (re 100-500: ~0):
   the rule holds there too, with less margin.

**Corrected by `runs/s7` (Fable, 2026-11-12).** Reading 2's cause is not the folds: the breath noise's flow source
feeds itself (the folds are thrown apart afterwards). On finite renders most of her silence is the lock after all (49 of
74 silent vowels are close vowels above 300 Hz), and reading 3's ceiling is the model's fold scaling (her folds have the
man's pitch and threshold). Decisions: plan revision 7.

**Prediction:** women's silent 22 % → ≤ 3 %: missed (10-23 %); failing ≤ 10 %: missed; p90 < 50: held (20-28); k not
at 1.2: held by the declared objective (1.15), though failing alone is lowest at 1.20; men unchanged: held; women's
high bands: not read (the blown phrases spoil the medians). Mine, k 1.10-1.20: held, for a reason I did not have —
the lever is small because most of the silence was never the lock.

**My errors.**
- 3b-3 rested on S1's reading ("her silent notes are close vowels sung above their F1") without one look at which of
  the women's vowels were silent in lines. One table (silent by vowel and F1 / note on `b3_w0`) shows it before any k
  row: iy 34 of 46 silent, but also ah 12 / 72, eh 7 / 55, at F1 / note 1.5-2.
- I started the women's rows without checking that the female map existed; the first chain failed on it.
- `v2.save` has hidden NaN renders since the woman's body exists (step 1b): `w1`, `p3` (22 % / 26 % failing) were
  read without a finiteness check. Renders now record it (`health` in each render's JSON).

**For Fable (S3).** (a) The woman's folds diverge while abducted — a solver fault (explicit step, contact stiffness ×
her smaller mass and higher tension), a body change the plan reserves; until it is fixed no women's number is clean.
(b) The pressure ceiling of her folds (~60 Hz per cmH2O; 350 Hz at 5.7) against her breath's floor at 312 Hz: is
5.7 the floor for a woman, and is a ceiling that low hers or the model's (the fold question)? (c) k: 1.15 by the
objective, but the lock on close vowels needs more than 1.2 at her pressures — the coupling debt of revision 2.

- Rows on disk: `runs/b3_m0`, `runs/b3_m0e1` (men, one pass: row 2's check), `runs/b3_mk115`, `runs/b3_w0`,
  `runs/b3_w0c`, `runs/b3_wk100`, `runs/b3_wk105`, `runs/b3_wk110`, `runs/b3_wk115`, `runs/b3_wk120`; pitch in
  `runs/b2/eval.json` (keys `b3_*`, `_women` for hers); balances `runs/b3_m0/`, `runs/b3_m0e1/`, `runs/b3_mk115/`.
- Code (defaults unchanged, gate green, no re-record): `score.OPEN_K` / `opened` / `vowel_notes` (`SPEAKER_OPEN_K`,
  0 = off), `score.build(pitch=)`; `human_bench.render` passes the singer's pitch to `build` and records `opening` and
  `health`; `bench.py run --songs`; `m1.py` (row 2); `renders/pitch_map_female.json`.
- Map: none here, because 3b has not closed (the discovery lines — 04: the woman's folds diverge abducted, her
  pressure ceiling; 03: the breath matters more for her — go in with 3b's close, after Fable's decision).
