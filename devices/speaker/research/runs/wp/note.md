# wp — walls probe: where a voiced hold's sound leaves our body, and human wall values (Opus, 2026-11-13, after st4-b / st4-c)

> **Reviewed (Fable, 2026-11-13, `runs/s10`, plan revision 10):** the rows stand. Corrected: (c) "the laryngeal path is
> missing" was read at 8 ml of expansion — at 12 ml on the smooth early rise the holds reach the men's level; and the B1
> "toward people" is over-damped walls (closed-tract resonance 239-263 Hz, 139-148 Hz wide; people 150-200, 75-100).

**Question.** `runs/st4c`: the folds vibrate in our b d g holds (0.3-0.5 of the vowels' glottal swing) but the hold
radiates 8-12 dB under the men. Which path carries the hold's sound out (lips, nostrils, walls; the pharynx's share), and
do the walls at Ishizaka's measured values keep the folds going and radiate more?

**Stage.** Step 4 (stops), the voice bar; probe only, nothing in the body changes (decision for revision 10).

**Probe** `prototype/wall_probe.py`: v2 from a patched scratch copy (no numba cache); `WP_SRC` restricts the radiated
outflow to one path (they add); `WP_M` / `WP_C` set the tract and nose walls' mass and compliance per unit area. Rows on
`st4b_probe.py`'s 12 b d g holds (the first 12 phrases with one), bench settings, ear passes off. Wall values: ours m 3.0
g/cm², C 0.94e-5 cm³/dyn/cm² (30 Hz); Ishizaka (via Chen, map 07): C 1-3e-5, m 1-2, r 800-2000 (ours 1375) → probe row
m 1.5, C 2e-5 (the middles).

**Prediction** (written before any row was read):
1. As built, the walls carry the hold: walls-only within 1 dB of all paths at 15-50 ms; lips and nostrils each ≥ 6 dB
   under. The pharynx walls ≥ half of the walls' power (the largest yielding surface next to the source).
2. Passive walls alone (`V2_EXP=0`): glottal AC under 0.2 in ≥ 8 of 12 holds by 30-50 ms (tense walls, Westbury ~10 ms).
3. Ishizaka's values, expansion off: AC at 15-30 ms ≥ 0.30 and the hold +3 to +6 dB louder than passive as built
   (2.1 × the compliance, half the mass: more wall motion per pressure).
4. Ishizaka's values with the expansion as built: hold level within 6 dB of the men's (−17 dB re the vowels, 0.1-5 kHz;
   ours as built −21 to −26 on these 12).
5. *(added after rows 1-9 were read, before these two ran)* Ishizaka's walls with the expansion smooth and early
   (`V2_EXPSEAL=2`): AC at 30-50 ms ≥ 0.30 and the hold at 30-50 ms within 4 dB of the men (−17.5 on these 12), no step.
   Vowels: B1 of a held aa (lips open) moves by ≤ 15 Hz with the softer walls (the walls' resonance per unit area is
   29 against 30 Hz).

**Reading** (rows in `runs/wp/*.json`; levels per hold re the TOTAL sound's vowels; the men on the same 12 holds:
−19.6 / −17.5 dB at 15-30 / 30-50 ms).

| row | walls | expansion | glottal AC 15-30 / 30-50 | hold, dB 15-30 / 30-50 |
|---|---|---|---|---|
| `base_all` (all paths) | ours | step (as built) | 0.48 / 0.30 | −21.5 / −26.3 |
| `base_lips` / `base_nose` / `base_wall` / `base_phar` | ours | step | (same) | −72.9 / −47.8, −154 / −158, **−21.9 / −28.6**, −29.1 / −34.8 |
| `pas_all` | ours | off | 0.09 / 0.08 (11 / 8 of 12 under 0.2) | −47.3 / −48.9 |
| `ish_all` | Ishizaka | off | 0.08 / 0.06 (9 / 10) | −43.9 / −47.7 |
| `ishe_all` | Ishizaka | step | 0.59 / 0.48 | −20.2 / −23.3 |
| `ishs_all` | Ishizaka | smooth, early (`V2_EXPSEAL=2`) | 0.55 / 0.43 | −20.3 / −26.1 |

Held vowels, closed glottis (`v2.impulse`, F / B in Hz), ours → Ishizaka's walls: aa F1 623 → 656, B1 30 → 50, B2 38 → 44;
ii F1 339 → 381, B1 50 → 91; uu F1 397 → 435, B1 35 → 68.

1. **The walls carry the hold: holds** (walls −21.9 against all −21.5; lips 50 dB under, nostrils nothing). **The pharynx
   walls ≥ half: missed** (7 dB under the walls' sum): the oral walls behind the closure carry most of it.
2. **Passive walls stop the folds: holds** (11 of 12 under 0.2 by 15-30 ms).
3. **Human wall values alone keep voicing: missed** (AC 0.08; 9 of 12 under 0.2), though +3.4 dB louder (inside +3 to
   +6). Westbury's lax-wall 80 ms is not reached by Ishizaka's middle values in our tract: without the active expansion no
   wall value sustains a hold here (Westbury: active enlargement sustains it "virtually indefinitely").
4. **Hold within 6 dB of the men with Ishizaka's walls and the expansion: holds** (−20.2 / −23.3 against −19.6 / −17.5;
   as built −21.5 / −26.3: the late hold 9 → 6 dB short).
5. **Smooth early expansion on Ishizaka's walls: AC ≥ 0.30 holds** (0.43); **within 4 dB at 30-50 ms: missed** (8.6
   short). **Vowels within 15 Hz: missed** — B1 widens 20-41 Hz and F1 rises 33-42 Hz.

**What it says.** Three faults stack in our voice bar: (a) the expansion's step (a transient; a smooth early rise
removes it); (b) the passive walls, at ours or at human values, cannot hold voicing: the active expansion must carry it,
and with human walls a smooth one does (AC 0.43 at 30-50 ms); (c) with the folds moving, the late hold still radiates
6-9 dB under the men: the path Dang et al. (2016, map 07) found carrying 69 % of word-medial voice bars — the
laryngeal / neck walls — is not modelled; ours leave through the oral walls only.
Ishizaka's walls also widen B1 toward the people's closed-glottis values (aa 50 against Hanna's 49; ii 91 against
Fujimura & Lindqvist's 77): the "resonances too sharp" fault of batch m1 (B), which revision 4 tried with the boundary
layer. They raise F1 35-40 Hz, which every vowel would carry.
**Not changed:** nothing in the body; gate green. **For the decision (revision 10):** the human walls are a body change
that moves every vowel: a batch of its own judged on the vowels and the ear first, then the expansion's smooth rise on
it, then the laryngeal path (data first: Dang et al.'s levels).
