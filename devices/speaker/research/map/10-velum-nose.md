# 10 Velum and nose

Synced through: R35b (2026-11-08) — "Our model" and "Open questions" checked against `singer.VEL_SUP` / `VEL_MEM` (R10, R13, R14).

## Human
- Velopharyngeal port opens for nasals; many classical singers open it slightly on [a] (Sundberg 2007).
- The velum is not an on/off switch: its vibration carries the voice bar into the nose; transvelar attenuation ~20 dB
  below 1 kHz, > 30 dB near 2.5 kHz (Dang, Wei, Honda & Nakai 2016).
- For oral sounds the raised velum is pressed against the posterior pharyngeal wall (static support).
- Nasal cavity ~11 cm, ~23 cm³; sinuses add pole-zero pairs (Dang & Honda 1995; Pruthi 2007).

## Data we hold
| What | Numbers | Where | Status |
|---|---|---|---|
| Dang 2016 velum | area 8.77 cm², thickness 0.634 cm, mass 5.894 g (2 layers), stiffness 2.38e4 dyn/cm per layer, damping 61.96 | `singer.py` VEL_* | verified (Table I / II read); Table III rejected (inconsistent) |
| Nasal murmur of singers (NUS) | m −3.9 dB, n −4.5, ng −3.5 re vowel; centroid ~460-506 Hz | M4 | verified |

## Our model
- Port area from the score (nasals; shut at oral stops `SPEAKER_VELSHUT`; **swing time `SPEAKER_VPT`, default = `CV_TRANS` 0.035 s (`SPEAKER_VPC=1` centres a slower swing on the old midpoint, R30): the whole 1.09 cm² in 35 ms, ~30 cm²/s, hand-picked, never measured**); membrane (`SPEAKER_VEL`, on): one mass on
  2 springs / dampers between the velum cell and the nose; nose + paired sinuses; nostril radiation.
- **Static support during oral stop holds** (`SPEAKER_VELSUP=1`, R10 / R14, **off**): in chunks inside a stop hold (the score's
  [t_on, t_off], port closed) the membrane's displacement toward the nose is held at 0 (contact, inelastic; toward the
  mouth it stays free; outside holds nothing changes). No new number.
- Status: built; N1 too high; **default body: membrane without static support → vents 230 cm³/s in /t/ holds (R13)**;
  the support is built and works (R14) but is off because the line got worse while closures leak.

## Discoveries
- 2026-11-03 M6: membrane matches the paper's attenuation below 1 kHz (−19.5..−21 dB); /b/ closure ~16 dB too loud.
- 2026-11-04 M8: velum still open in the "gently" /t/ after /n/ → no pressure, no burst → `VEL_SHUT`.
- 2026-11-04 rs1 / rs3: under a sealed closure the membrane bulges 2-14 cm³ (flows to 480 cm³/s), venting the oral
  pressure into the nose; not the spike's cause, but unphysical: needs the static support of a raised velum.
- 2026-11-04 Stage K data: our membrane under 6 cmH₂O would bulge ~1 cm (no static support); real velums are held by
  levator tension and contact. Dang 2016 has an open copy (JAIST); Kuehn & Moon 1998 closure force paywalled. Substitute:
  measure velum movement during closures in rtMRI (35 men) (`../notes/stage-k-data-2026-11-04.md`).
- 2026-11-04 M17 (first pass, 34 men, `../notes/m17-rtmri-body-2026-11-04.md`): **[INVALID — M18, 2026-11-05: `../notes/m18-rtmri-edges-2026-11-05.md`]** the velum moves 0.2 mm median (p75 0.5) during stop holds — real velums do
  not bulge under closure pressure; ours (free drum-head) would move ~10 mm → static support needed (K1.3).
- 2026-11-05 M18: the velum's oral-surface edge sees nasal lowering (4.7 mm [2.4-6.1], 48 tokens; port 4.1 mm) — the
  M17 rigid patch could not (hits its ±6 px limit in every nasal). Stop holds in the 6 validated men: median 0.25-0.56 mm
  but p90 4.6, max 12 mm, tail not checked by eye → **no bound claimed yet**. Physics stays: a free membrane would bulge
  ~1 cm; static support still needed (K1.3).
- 2026-11-08 (R13 / R14): without support the velum membrane vents **230 cm³/s** in /t/ holds (= 11 cm³ of
  displacement); a pressure ratio hid it (R10 withdrawn). Support during stop holds stops it (0.2 cm³/s) but the line gets
  worse while closures leak (holds hiss through the floor). Built, off (`SPEAKER_VELSUP`).
- 2026-11-08 R29 / R29b (moon through our physics): the loudest clicks (+23...+31 dB, at 0.78, 1.48, 1.56, 1.84 s) sit inside
  vowels on a velum swing (shut at 0.78 / 1.47 / 1.82, open at 1.57); 12 of 26 clicks within 25 ms of a port crossing (chance
  17 %). With a 100 ms swing (`SPEAKER_VPT=0.10`) the crossing-aligned clicks fall 12 → 2 and the loudest four are gone; the
  total only 26 → 22. Ear (R30, 12:30): `sc_i2vpt_moon` "sounds very nasal", clicks "clearly less prominent".
- 2026-11-08 R30: the nasal sound has a cause on paper: R29b's slow swing starts the opening 65 ms earlier and ends the closing 65 ms
  later, so the port is open in the moon's vowels for 0.83 s against the default's 0.49 s ("moon and" open 1.3-2.0 s). New
  `SPEAKER_VPC=1` (with `VPT=0.10`) centres the swing on the old one's midpoint: same mean port area in the vowels (0.162 vs
  0.160 cm²), crossing-aligned clicks 12 → 3, total 26 → 23, but two strong clicks stay (0.81 s +20, 1.53 s +26 dB) and the
  vowel time above 0.1 cm² is 0.63 s. Ear pending (`sc_i2vpc_moon`).
- 2026-11-08 R33 (per-boundary record, 0.778 s): **the velum click is the port gating a sounding branch** — the flow through the
  velum boundary goes 15 → 0.1 cm³/s within 0.5 ms; the HF burst is largest in the nose (+29...+37 dB) and starts at the port.
  The port's inertance ∝ 1/a and resistance ∝ 1/a² choke the flow only in the last ~10 % of the area, so a 35 ms swing cuts the
  nasal branch within a millisecond. The modelling answer is the real velum's swing time and timing (MOCHA EMA velum coil, D9;
  USC rtMRI velum), not a smoother; R29b's 0.10 s was an assumption.
- 2026-11-08 R34 (M27, MOCHA msak0 velum coil, 460 sentences; checks: M26 closing reproduced; coil lower in the nasal than its
  own high point near it in 96.5 % of 2640): with speed-based marking (20 % of peak speed) the velum lowers in **0.07 s 10-90 %**
  [0.05-0.10] (2.6 mm, 4.1 cm/s), its 90 % point **at the nasal's onset**; it rises in **0.07-0.08 s** [0.05-0.11], its 10 % point
  **at the nasal's offset**. Ours (hand-picked): 18 ms, finished 48 ms before the onset / starting 40 ms after the offset → the real
  swing is ~4 × slower and sits on the nasal's edges. (Coil movement, not port area; one man, read speech.) The vowel-midpoint
  reference failed its check (83 %: vowels next to nasals are nasalised).
- 2026-11-08 R35 / R35b: the measured swing (`SPEAKER_VPM=1`) and the port area per sample (`SPEAKER_VPS=1`, PCHIP through the
  chunk values; the solver had interpolated the port linearly per 10 ms chunk) together remove three of the moon's four velum
  clicks (1.48 / 1.53-1.56 / 1.84); the one at the closing after "me" (0.81 s, +18 dB) survives both — not the swing speed, not the
  chunk corner. Two-patch limit reached on the velum; the last one goes back to the port's physics near closure. Ear pending
  (`r32_vpms_moon`).
- 2026-11-12 s8 (`runs/s8` § 2): after revision 7's three repairs the men's nasals moved −0.082 ± 0.015 dB, paired per
  token (11 of 108 tokens by more than 0.3 dB, largest 0.54 on n, all toward the singer); liquids did not move (the
  class median's −0.13 was two tokens swapping). Which repair (the branch edge or the noise's smoothing): not traced.

## Couplings
- Reads 09 (oral pressure), 01 (port plan); drives the nose (sound), voice bar (07), pitch (nasal coupling changed note
  errors, M6).

## Open questions
- **The velum's own swing time** (`VPT` / `CV_TRANS` 0.035 s hand-picked; 0.10 s is an assumption): not measured — rtMRI (D3, USC 75) has the
  velum in its VCV items; sung nasals not read. The ear on 0.10 s (R30): fewer clicks but "very nasal" (the swing's extra open time);
  centred version `SPEAKER_VPC=1` pending the ear. Also: the moon's vowels read 15-20 dB darker above 1.2 kHz than the NUS men's (R30 lead,
  vowel colour, not velum).
- Two asymmetric nasal passages (planned in the architecture, not built: one passage + paired sinuses).
- Static support (contact with the pharyngeal wall, levator tension): built as one-sided contact (R10 / R14); no measured
  bound on how far a real velum moves under closure pressure (M17 invalid, M18 no bound) — the physics only says a free membrane
  would bulge ~1 cm. To be switched on with the seal as one subsystem (09, PLAN §5b).
- Second layer of Dang's model (above 1 kHz 5-15 dB small); N1.

## Full history (from `../notes/engine-architecture.md`, read in full 2026-11-04)
- Stage B(a)2 (11-02): nasal N1 326 / 342 / 359 Hz (target 250-300); Z1 m 630 (750-1250 indicative), n 1577 (pass).
- B(a)3: Story's VCV demo port 0.1 cm² choked running voicing (250 cm³/s through 0.1 cm² needs ~5 cmH₂O) → Table I a_np
  (1.04 / 1.09 / 1.26 cm²), port 40 ms before closure to 40 ms after release.
- Job 1: **sinuses are paired** (left / right) → N1 /m/ 285, /n/ 308, /ŋ/ 303 Hz (was 300 / 335 / 328); antiresonances /m/ 600,
  /n/ 942 still below indicative targets (primary Fujimura not read). Scan: nasal length, velum position, cross-section had
  small effects; sinuses off +50 Hz.
- S1: nasal coupling on /a/ only ~1 dB F1 attenuation; sinus zeros faint (vs Sundberg 2007, Dang & Honda).

## Velum ON gate effect (from M6)
- Velum membrane ON: PH 10 clicks 30 → 7, snap p99 12.2 → 8.2, max cents 20.5 → 15.1; lyric clicks 91 → 99; no vowel formant shift.
  **Reading: the nose acts as a pressure relief at closures** — it softened releases while closures leaked; with a real seal the
  same relief becomes the 2-14 cm³ bulge (coupling to 09).

## Human — from `../notes/voice-research.md` (2026-10-31 survey; secondary sources, status: summary)
- Nasal murmur N1 250-300 Hz, second 750-1000 Hz; place in the zero: /m/ ~1000-1200, /n/ 1600-1900, /ŋ/ higher (Stevens via
  Taperte); nasalised vowels: pole ~250-450 Hz, weaker wider F1.

## Dang 2016 detail (from M5 §7, full PDF via a summarising tool)
- Mechanism: **velar vibration** (strongest accelerometer peak ~160 Hz), not an air leak (leak in 1 of 3 subjects; no residual
  port area). From the authors' 1993 data: **76 % of word-initial** stop voice bars stronger at the nostrils; **69 % of
  word-medial** stronger at the laryngeal wall → the velum covers word-initial voiced stops; medial ones (most stops in singing)
  need the laryngeal-wall path (no data). Velar area S1 8.77 / S2 8.20 / S3 9.33 cm²; Table III exponent looks like a typo.
