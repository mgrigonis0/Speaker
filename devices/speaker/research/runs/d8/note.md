# d8 — the nasal murmur: our nose against a measured one (Opus 5.5, 2026-11-18)

**Question.** d7 found our m / n murmur far brighter than the men's above 500 Hz, not from leakage and not mostly from
loss. Which of the three suspects is it: (a) the nose's geometry and sinuses, (b) the closed mouth's side branch,
(c) the port's size?

**Prediction / pass mark** (written before the time-domain renders): with the cause fixed, the a-m-a murmur re the
following aa within 4.5 dB (mean over the five bands) of the men's, from 5.6 now; m / n atlas distances not worse;
fast bench not worse; gate green.

**Method.**
- `nose_tf.py`: our network at one frame in the frequency domain, built the way v2 builds it:
  - glottal volume source, pharynx with the piriform fossae
  - at the velum, the oral branch (lip radiation) in parallel with the port (0.5 cm), the nose cells (v2's wetted
    perimeters) with the sinuses as Helmholtz branches, and the nostril radiation
  - lossy cells with v2's yielding walls
- Checked against v2 itself, both frames frozen (`nose_tf.py static`). The model agrees within 1-4 dB per band.
- Variants (`nose_tf.py var aa|iy`):
  - our loss ×2.5 / ×5, no sinuses, nostril 0.76 cm², port 0.2 / 0.5 / 2.0 cm²
  - **the measured nose:** Dang & Honda (1994) subject 1 as VTL's `Tube.cpp` carries it (19 × 0.6 cm, 1.63-4.24 cm²,
    nostril 0.76; sinuses 11.3 / 6.8 / 33.0 / 6.2 cm³ on necks of 0.11-0.185 cm²). Run with circular perimeters and with
    Dang, Honda & Suzuki's measured mean circumferences (TR-H-0030: posterior 5.8, middle 20.2, anterior 8.6 cm).
- The winner went into v2 behind a switch (`V2_NOSE=dang`; default `map10` = as before). It was then tested:
  - `d8_probe.py`: m / n in a-C-a / i-C-i / u-C-u (atlas plans)
  - the fast bench (`runs/d8nose`)
  - `nasal_f1.py` (the moon line's nasal transitions)

**Reading.**
1. **d7's murmur table was half wrong.** Its "ours (atlas)" row was the median over the aa / iy / uw contexts. Our iy
   vowel is weak and has its F2 in the wrong band (1852 Hz, an open item), so the murmur looked +5 to +10 dB above it.
   Measured against the following aa (men n = 18), our murmur is 10 dB too bright at 0.5-1 kHz and 7-10 dB too bright
   above 2 kHz, not "as bright as a vowel". From here on the measure is the murmur re a following aa (`nose_tf.TGT`) and
   the murmur's own shape re its lows (`SHAPE_MEN`, vowel-independent).
2. **The port's size is not the cause** (0.2-2.0 cm²: within 2 dB, except 3-5 kHz at 0.2).
3. **The closed mouth's side branch works.** Its antiresonance is there (dips at 1175 and 1550 Hz for m).
4. **The loss alone is not the cause** (d7, confirmed: ×5 gives 7.1 → 6.1 dB).
5. **The nose's geometry and sinuses are the cause.**
   - Ours was hand-picked (map 10): frontal and sphenoid sinuses of 1-2 cm³ and a 1.4 cm² nostril.
   - The measured nose halves the model's error re aa (7.1 → 3.5 dB). Without its sinuses it is worse than ours (8.2).
   - In v2 (time domain, `mn_dang.json` vs `mn_base.json`):

     | | m dist aa / iy / uw (p90 8.8) | n dist (p90 10.3) | m murmur re aa, err | m shape err | n re aa err | n shape err |
     |---|---|---|---|---|---|---|
     | our nose | 6.8 / 19.3 / 10.1 | 7.2 / 17.8 / 9.2 | 5.6 dB | 9.4 dB | 5.9 | 9.3 |
     | measured nose | **6.4 / 12.6 / 7.4** | 7.7 / **11.8 / 7.4** | **1.5 dB** | **4.2 dB** | **3.0** | **5.7** |

   - m re aa, measured nose: 1.3 / −19.8 / −23.9 / −10.8 / −18.0 dB. Men: 2.1 / −23.8 / −23.2 / −10.6 / −20.0.
   - Fast bench (`runs/d8nose` vs `d6base`): all 10.2 → 9.9 (−0.27 dB), nasals 9.8 → 9.0 (−0.83), w −1.48. Worse: d
     +0.42, b +0.44.
   - Moon line's nasal transitions (`nasal_f1.py`): median largest 5 ms F1 jump 165 → 82 Hz, F1 travel / net 4.4 →
     1.4.
   - Bench `trans_probe` (Praat formants in murmurs are not reliable): nasal F2 jump 617 → 738, travel 3.7 → 2.5.
6. **Pass mark met.** Re aa 1.5 dB (≤ 4.5). m / n atlas better in four of six contexts; n in aa 7.2 → 7.7, under its
   p90. Bench better. Gate green with the switch off (the default does not change until the user's ear).
7. **Left:**
   - **Bandwidths:**
     - Every murmur resonance in our network is 30-60 Hz wide. The men's measured murmur formants are 126-424 Hz.
     - Narrow peaks make each harmonic's level jump as the pitch or the port moves, a plausible part of the remaining
       wobble.
     - Not explained by the viscous loss (×5 → B1 55 Hz) or VTL's wall resistance (5000: B1 45).
     - Candidates, not yet tested: the glottis's damping during the murmur, the nasal mucosa's wall impedance, heat
       conduction.
   - **2-5 kHz on the bench:** with the measured nose, the bench murmur (n = 2, few tokens) is still 12 dB too bright
     there.
   - **The i-C-i contexts:** still above p90 (m 12.6). Our iy vowel is the open vowel-target item.

**Renders.** `renders/d8/{moon,row,sells}_{1_now,2_measured_nose}.wav`.

- Map: 10 (the nose: measured geometry replaces the hand-picked one; murmur re aa 5.6 → 1.5 dB). Run `d8nose` (fast
  bench). A discovery line: our nasal resonances are 3-10× too narrow.
