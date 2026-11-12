# 05 Lower tract — epilarynx, pharynx, piriform, larynx height

Synced through: R27 (2026-11-08) — checked R1-R27: no run touched the lower tract (the 3.2 vs 2.4 cm epilarynx inconsistency below is still open).

## Human
- Singer's formant (F3-F5 cluster near 2.5-3 kHz) needs the lower pharynx ≥ ~6× the epilarynx outlet (Sundberg 1974).
- Singing vs speech (Mainka et al. 2015, 13 male singers, MRI, CC0): larynx −8 mm, hypopharynx area +21.9 %, epilarynx
  n.s.; epilarynx / hypopharynx ratio 0.29 → 0.26.
- Piriform sinuses add zeros at 4-5 kHz; valleculae, laryngeal ventricle (Helmholtz, extra formant ~3 kHz: Honda et al.).
- Larynx rises with pitch, lower with loudness (PMC4838265).

## Data we hold
| What | Numbers | Where | Status |
|---|---|---|---|
| Mainka 2015 full text + raw MRI | above | `/home/claude/data/mainka`, `../notes/control-measurements-2026-11-03.md` | verified (text read; raw not measured) |
| Story 1996 epilarynx | 2.4 cm, 0.30 cm² median | `g_tract.EPI` | verified (published table) |
| Piriform (Dang & Honda MRI means) | — | engine-arch S1b | verified |
| VocalSet men "row" LTAS / formants | singers F3 ~2490, F4 ~2880 (cluster); 2.5-3 kHz −18 dB re strongest band vs ours −47 (Story path) | `../notes/row-comparison-2026-11-02.md` | verified |

## Our model
- Epilarynx tube 2.4 cm / 0.30 cm² + singer technique (larynx −0.8 cm, hypopharynx ×1.22, Mainka) in `g_tract.py`;
  piriform branches in `phys_tract.py`; no ventricle, no valleculae.
- Status: built partially; ring 2.5-4 kHz ~5 dB weak (handoff).

## Discoveries
- 2026-11-01 (old engine): no F3-F5 cluster forms at any ratio in the 5-cosine tube.
- 2026-11-02: Story-model /a/ 8-20 dB weaker at 1-3 kHz than the MRI /a/ it was fitted to (short epilarynx); vowel targets
  were a speaker's, not a singer's → recalibrated to VocalSet singers.
- 2026-11-03: Mainka's measured technique replaces the fitted one (−1.2 cm, ×1.45 was too much).
- 2026-11-01 S2n: ~12 kHz part of the kazoo is the tract (piriform resonances, 1D limit → 06 / S5).
- 2026-11-12 r7 (`runs/s7`, `runs/r7`): **the piriform branch edge.** The branches' inertance was built from the first
  frame; when the tract cell they join narrows, its resonance passes the explicit step's limit (1 of 256 renders at her
  pressures). That cell's half of the edge (inertance, viscous and boundary-layer terms) is now read from its area now
  (`V2_BRANCH`, default 1); the men within 0.02 dB.

## Couplings
- Loads the folds (04: epilarynx sets interaction strength); sets vowel colour and ring (06); larynx height changes length (08).

## Open questions
- **Inconsistency:** the loss perimeter treats the first 3.2 cm as epilarynx (`phys_tract.EPI_LEN`, MRI /a/) while the
  geometry's epilarynx is 2.4 cm (`g_tract.EPI`): 0.8 cm of pharynx gets the narrow-tube losses. Small; to align.
- Ventricle and valleculae (ring); larynx height following pitch and loudness (not driven yet).

## Full history (from `../notes/engine-architecture.md`, read in full 2026-11-04)
- S3a (11-01): vowel substrate = Story 1996 MRI PCA (2 modes 88 %) + Mainka singer lower tract → **F3 / F4 cluster emerges
  on /a/ (2651 / 3085 → 2460 / 2910 Hz)**.
- S2o / S2v: epilarynx width sets the tract's feedback on the folds (interaction); widening moves NAQ / MFDR toward singers
  but would lose the singer's formant (outlet ≤ 1/6 of lower pharynx, Sundberg 1974): not a fix. Open: whether a supine
  speaker's MRI epilarynx (0.21 cm²) is narrower than a classical singer's.
- S1b: piriform sizes from Dang & Honda 1996/97 (3 men: depth 1.6-1.9 cm, volume 1.11-1.48 cm³, zeros 4.10-4.36 kHz replicas):
  1.75 cm × 0.74 cm² → /a/ zero 3.99 kHz, F5 3.49 kHz freed. User: "~3 kHz region now audible".

## Ring and vowel recalibration (from `../notes/row-comparison-2026-11-02.md`)
- Singers' vowel targets (VocalSet men, scales straight, F0 ≤ 200 Hz, Praat Burg, 7-10 singers, Hz F1/F2/F3/F4): a 661 / 1083 /
  2584 / 3227; e 537 / 1604 / 2365 / 3066; i 354 / 1916 / 2392 / 3045; o 548 / 981 / 2573 / 3094; u 411 / 1009 / 2365 / 3012.
  Our MRI-based vowels were systematically low (o F2 −27 %, u F1 −30 %, i F2 −19 %).
- 11-02/03 fit (old articulator): shared epilarynx 2.8 cm / 0.5 cm² on every vowel (singers keep the tube on all vowels; the MRI
  speaker only in /a/), larynx −1.2, hypopharynx +45 % → cardinal vowels within 3.5 %; "row" 2.5-3 kHz −47 → −29 dB (singers −18).
- **Ring 2.4-3.3 kHz 10-25 dB weak on all vowels (11-03, old articulator); narrower epilarynx made it WORSE in our model**
  (0.2 → rms 21.2 dB, 0.5 → 14.2, 0.7 → 14.1) — against the Sundberg expectation: unexplained. Handoff 11-04: ring ~5 dB weak
  on the geometric body (2.5-4 kHz) — not re-measured with the same method since.

## Human — from `../notes/voice-research.md` (2026-10-31 survey; secondary sources, status: summary)
- Singer's formant centre ~2620 Hz bass, ~2800 baritone (ICPhS 1995); **F4 tied mainly to the larynx tube** (KTH 1995); stays put
  across vowels.
- Styles are tract shapes: "yawny" (wide mouth, longer tract, F1-F2 close) vs "twangy" (shorter tract, wide lips, narrow mouth,
  F1-F2 far) (Story, Titze & Hoffman 2001). Belt: high larynx, narrower pharynx, R1 on 2F0, CQ > 50 %; classical: low larynx,
  wide pharynx.

## Ring: source or tract? (Phase R)
- Zhang 2023 / UCLA 2025 (epilaryngeal constriction, open PDF, checked): the epilarynx changes the SOURCE little; the ring gain is
  mainly tract acoustics → fix the ring in the tract / technique, not the folds. (Our S2o finding: epilarynx width sets the
  tract's feedback on the glottal flow — consistent in direction, magnitude unresolved.)
