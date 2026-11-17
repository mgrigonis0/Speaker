# d1 — the moon line, phone by phone (Opus 5.5, 2026-11-17)

**Question.** Why is "Give me the moon and the cold night" the most unintelligible line? The user: "like the formants
swapping quite chaotically". Asked to track the design problem, not to patch.

**Prediction.** Before measuring:
- the voiced fricatives (v, dh × 2) lack noise
- the nasals (m × 2, n × 3) are off
- the fast clusters (n d dh, l d n) blur into spurious vowels

**Method.** `prototype/line_probe.py moon`, measurement only.
- **Ours:** the product path (the typed line, the plan's own phone times).
- **CHIMERA:** the same phones, durations and pitch.
- **Scoring:** each phone scored like the atlas: distance to the six men's template for that phone, against the men's
  p90.
- **Per consonant:** the 4-8 kHz noise and the 0.1-0.5 kHz murmur re the line's vowels.
- **The body:** the plan's narrowest oral cell and velum port, 10 ms steps.
- Rows: `line_moon.json`. The segmentation's two 30 ms "vowels" (between d and dh, and between d and n) are artefacts
  of the probe, not sounds.

**Reading.** (distance dB; men's p90 in brackets; * = over)

| phone | ours | CHIMERA | what the body did (ours) |
|---|---|---|---|
| g (line start) | 12.6* (10.5) | 9.6 | |
| ih | 9.5* (9.2) | 5.1 | |
| **v** | **12.2* (9.3)** | 7.8 | the **velum is open (1.04 cm²) through the v**: it opens 0.55-0.57 s, while v is held 0.55-0.61; murmur −3.2 dB (CHIMERA −7.2) |
| **m (after v)** | **12.0* (8.8)** | 9.2 | follows a nasalised v: no oral release into the m |
| iy | 8.2 | 5.2 | |
| dh | 8.2 | 6.6 | noise −42 dB |
| ah | 6.7 | 7.4 | |
| m | 10.6* (8.8) | 5.9 | |
| uw | 7.1 | 7.5 | |
| n, n, n | 9.3 / 9.0 / 9.2 (10.3) | 5.8 / 6.0 / 6.7 | pass, but CHIMERA's are much closer |
| d, d | 9.9 / 10.5 (12.3) | 9.2 / 11.0 | the closures hand over continuously (no vowel gap) |
| **dh (2nd)** | 9.3 (10.3) | 7.8 | **noise −74 dB**: its gap is 0.014 cm², so the C2 lower taper (gain × A / 0.15) leaves 10 % |
| k | 9.6 (11.3) | 10.7 | |
| l | 8.8 (10.1) | 7.3 | |
| ay | 5.3 | — | |
| t (final) | 14.3* (13.0) | 13.6 | |

- **Not confirmed:** the vowels pass, and the clusters hand over without spurious vowels. "Formants swapping" is not
  the vowels.
- **Confirmed and found:** the failures are consonants in the line's first second ("give me") and the voiced
  fricatives.

**The design problems behind them** (not patches):
1. **The velum ignores obstruents.** The plan opens the port for a nasal on a fixed lead: VP_LEAD 40 ms plus the swing
   (`score.build`), whatever is held then.
   - Before m, it opens in the middle of the v, so v becomes a nasal: no pressure, no frication, a murmur. "Give me"
     → "gimme" with a nasal smear.
   - An obstruent needs a sealed velopharyngeal port (the oral pressure has nowhere else to come from). The velum's
     anticipation of a nasal runs through vowels, not through obstruents (Bell-Berti 1976; Moll & Daniloff 1971).
   - The plan has no such constraint. Every obstruent + nasal sequence is hit ("give me", "big man", "it's not",
     "and" before a nasal).
2. **The voiced fricatives' noise follows each glottal pulse.** C2's onset limit falls at once and rises over 3 ms,
   so in a voiced fricative it restarts on every pulse. The noise never builds (z 4-8 kHz −54 dB, men −20; runs/c3).
   - The limit was meant for the implosion, a gesture-rate event; the glottal pulse is not one. The limit should act
     on the gesture's envelope (the flow averaged over the pulses), with the noise itself still pulsing. CHIMERA's
     voiced fricatives (v −30, dh −37 to −38) keep their noise.
   - The slow-fall attempt (runs/c3a) went at it the wrong way: it slowed the envelope's fall, and made a closure run
     away.
3. **dh's gap is narrower than C2's lower taper allows.** dh at 0.014 cm² against the taper's full gain at 0.15 cm².
   VTL's 0.15 was calibrated with its own geometry, where dh is wider. The taper encodes "an implosion", but uses area
   as the proxy, so a narrow but held fricative is silenced. The proxy is wrong. The implosion is a closing gap (area
   falling fast), and that is what the onset limit (problem 2's fix) handles. The lower taper should go once 2 is fixed.
4. **The line's first stop** (g from silence, 12.6) and the **final t** (14.3) are C4's releases.

**Order proposed.** 1 (velum seal: a plan rule, all obstruent + nasal sequences) → 2 + 3 together (the noise envelope
at gesture rate, the area taper removed) → C4. Each with its pass mark written first. The moon line is re-heard after
each.

- Map: 01 / 10 (the velum's anticipation crosses obstruents), 11 (the onset limit at pulse rate; the area taper as a
  wrong proxy), a discovery line each.

## How CHIMERA does the same things (read 2026-11-17, before any change; user: "see what and how chimera does it")
**The velum** (`phonetics/planner.rs`, `control/articulators.rs`):
- A nasal's velum gesture runs from t0 − 20 ms to t1 − 20 ms, with a 50 ms ramp in and 30 ms out, toward a port of
  **0.45 cm²** ("ample for the murmur").
- Obstruents carry **no velum target and no seal rule**: CHIMERA has none either.
- Its v keeps its frication anyway, for three reasons:
  - (a) the port is under half of ours (our plan: 1.04-1.09 cm², `SV.CONS[..][7]`)
  - (b) it starts opening later (lowering begins 70 ms before the nasal, reaching the port near its onset), where
    ours is full open 40 ms before the onset
  - (c) its velum is a "bounded" key: it follows the gesture's own ramps, because with the weighted mean "a
    strength-4 gesture at 5 % activation already took 80 %", which "spread nasality far into neighbouring vowels".
    They hit the same problem and fixed it in the blending.
- So the seal rule (problem 1) is physiology CHIMERA does not have. Its port size is a number to check against data
  (ours may be twice too big).

**The noise** (`airway/network.rs::compute_noise`, `voice/human_airway.rs`):
- **One law for every jet, glottis included:** amplitude = gain × (Re² − Re_c²) for Re > Re_c = 1800, with Re from the
  instantaneous |U| and the hydraulic diameter (Re = 2|U| / (ν √(πA))). Bounded at very high Re (÷ (1 + x / sat),
  Re 12000).
- **No onset limit, no envelope, no lower area taper.** The noise pulses with the voice in z / v / dh by itself, and
  is injected downstream in the flow's direction (upstream when the flow reverses).
- **Smooth geometric weights only:**
  - constriction source: full below 0.35 cm², none above 0.9
  - teeth source: by the distance behind the incisors (0.15 → 0.5 cm in, fading 2.6 → 4 cm) × the jet's area
    (0.2 → 0.5 cm²)
- **Why it has neither implosion bursts nor silenced voiced fricatives:** the law. Re² ∝ U² / A, and as a gap closes
  U falls with it, so the source fades. Our law (Stevens: p ∝ U³ A^−2.5 = ρ v² (v/c) √A) grows without bound as A
  shrinks at nearly constant U (the flow's inertia). That is the implosion burst C1 counted: 49 of 81 clicks while
  closing. C2's onset limit and lower area taper suppressed the symptom, and as side effects silenced v / z / dh
  (problems 2 and 3).
- **So problems 2 and 3 share one design cause: the source law's dependence on area.** The limit and taper are
  patches on it.
- **The candidate:** the Re² − Re_c² law (Flanagan & Cherry 1968; Sondhi & Schroeter 1987; CHIMERA; our own
  aspiration already uses it, with Re_c 1200 on the glottal width). It replaces the limit and the taper.
  - Kept: C3's measured fronts, the Strouhal corner, the continuous position.
  - One law for every jet (the map's open item "one published law for every jet including the glottis").
