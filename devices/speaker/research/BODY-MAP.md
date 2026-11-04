# Speaker — the body map (living document; started 2026-11-04)

**Rule (user, 2026-11-04 20:45 / 20:53):** "always keep a mental note of how the whole process works" … "every time something
new gets added or you make a discovery when building something, the map gets populated". This file is the overview; the
**knowledge lives in the node files `map/01..12`** (human physiology with sources, the data we hold, our model, a dated
discovery log, couplings, open questions); how to add: `map/README.md`.
Every proposal names where it sits on this map and which couplings it touches; every result updates the map (status,
couplings found). Routine 1 and 2 check it. If the map and the code disagree, the code is measured and the map fixed.

## 1. The chain (one body; arrows = what drives what)
```mermaid
flowchart LR
  subgraph CONTROL["Control (the singer's plan and reflexes, 100 Hz chunks)"]
    SCORE["score: notes, lyrics, gesture times"]
    EAR["ear: pitch + loudness reflexes"]
  end
  LUNGS["lungs: breath pressure Pl"] --> SUB["subglottal tree"]
  SUB --> GLOT["glottis: folds + posture (CT TA LCA IA PCA)"]
  GLOT --> TRACT["1D tract: pharynx, epilarynx, piriform, oral cavity"]
  TRACT --> LIPS["lips: radiation"]
  TRACT --> VEL["velum: port + membrane"] --> NOSE["nose + sinuses: radiation"]
  JAW["jaw (MISSING)"] -.-> TONGUE["tongue"] --> TRACT
  JAW -.-> LIPSHAPE["lip shape"] --> TRACT
  WALLS["yielding walls"] <--> TRACT
  TRACT -- "flow through narrow openings" --> JET["jet noise (stand-in law)"] --> TRACT
  GLOT -- "glottal flow" --> ASP["aspiration (stand-in)"] --> TRACT
  TRACT -- "pressure loads the folds" --> GLOT
  LIPS --> SOUND(("sound"))
  NOSE --> SOUND
  WALLS -. "voice bar (OFF)" .-> SOUND
  SOUND --> EAR
  SCORE --> LUNGS & GLOT & TONGUE & LIPSHAPE & VEL
  EAR --> LUNGS & GLOT
```

## 2. Parts: what each one is, what it reads, what it drives
| Part | State / physics | Reads | Drives | Status |
|---|---|---|---|---|
| Score | notes, phones, gesture envelopes (rtMRI speeds, singers' closure times), velum, abduction | lyrics, MIDI | every articulator target per chunk | partial: speech kinematics; overlay rules |
| Ear / reflexes | pitch reflex (130 ms delay), loudness loop (157 ms); integrate only on consonant-free stretches | radiated sound | CT command, breath pressure | built |
| Lungs | pressure source Pl (phrase onset 0.45 s) | score, loudness loop | subglottal pressure → everything downstream | built (no volume, no recoil) |
| Glottis | layered-cover folds (12 × 5), contact, posture from 5 muscles, ripple | Psub, Psupra (tract), posture | glottal flow = voice source; abduction at voiceless sounds | built; aspiration a stand-in |
| 1D tract | transmission line, 176.4 kHz, ~47 cells; losses (sqrt(f) to 8 kHz), Borda-Carnot at narrowings | areas per cell, flows | pressures / flows everywhere; back-pressure on the folds | built; valid < ~5 kHz |
| Contact (M14) | closed cells pass no flow, open continuously | true open area | pressure build-up behind closures | built, OFF |
| Walls | mass-spring-damper per cell (yield) | cell pressure | absorb volume; would radiate the voice bar | built; radiation OFF |
| Velum | port area + Dang drum-head membrane | score, pressures | nasal coupling, transvelar voice bar | membrane has no static support |
| Nose | nasal tract + sinuses, radiation | velum | nasal murmur | built; N1 high |
| Jet noise | statistical source, speed from 5 Hz mean flow, law ρv²(v/c) | flow through narrowings | hiss, part of bursts | stand-in; published: 500 Hz, v³√A, place colour |
| Tongue / lips | geometric outline → area function; virtual targets beyond the wall | score | all areas | built; no jaw; no /l/ side channels |
| Radiation | lips + nostrils (piston) | exit flows | the sound | built; no 3D above 5 kHz |

## 3. Couplings that matter (each one found or confirmed by measurement)
- **Tract ↔ folds:** the vowel shape loads the folds and pulls the pitch (articulated glides swing pitch ~±130 c before
  feed-forward; S2/B).
- **Breath ↔ pitch:** pressure raises F0; compensation in the singer (Hz per cmH₂O).
- **Firmness ↔ breath:** TA follows pressure (keeps flow human; caps against period doubling).
- **Closure → pressure → voicing:** a sealed closure raises oral pressure, the transglottal drop falls, voicing stops
  unless the cavity expands (walls; active expansion MISSING).
- **Closure pressure → velum membrane → nose:** with a seal, the membrane bulges 2-14 cm³ and vents into the nose (M14
  rs3). Any seal needs a supported velum.
- **Closure → release → jet + front cavity:** built pressure + opening rate make the burst; the jet speed must follow
  within ~1 ms or the burst stands bare (M14); the front cavity rings at 14-18 kHz in the 1D tube (M15).
- **Voiceless stops:** glottal abduction timing ↔ intraoral pressure ↔ aspiration after release (VOT).
- **Nasal → following oral stop:** velum shuts during the stop; nasal flow must find a path (spike chain, 4.13 s).
- **Jaw → tongue + lips:** every closure movement is shared; without the jaw the tongue moves too far and too fast.
- **Control rate ↔ physics:** 10 ms chunks; anything faster (releases) must run per sample inside the chunk.

## 4. Each audible feature ← the parts that make it
| Feature | Made by |
|---|---|
| Pitch, vibrato | CT command, reflex, breath, tract load |
| Vowel colour | tract areas (tongue, lips, larynx height), losses, piriform |
| Loudness / brightness | breath, fold contact, epilarynx |
| Voice bar in b / d / g | folds + cavity expansion + wall / velum radiation |
| Stop burst | seal + pressure (lungs, glottis) + release rate (tongue, jaw, tissue) + front cavity + jet |
| Aspiration (t, p, k) | glottal abduction + glottal jet noise |
| Frication (s, sh, f, th) | narrow opening (tongue / lips, teeth) + jet law + colour by place + > 5 kHz acoustics |
| Nasal murmur | velum + nose |
| /l/, /r/ | tongue shape (side channels for /l/), transitions |
| Consonant edge softness | all of the above together (see `consonants-whole-view-2026-11-04.md`) |

## 5. Nodes
01 control · 02 ear · 03 breath · 04 folds · 05 lower tract · 06 acoustics · 07 walls · 08 articulators · 09 closures ·
10 velum / nose · 11 turbulence · 12 measures · 13 listening log · parameter register — files in `map/`.

## 5b. Constraints on the whole
- Real time in Max for Live on an Intel Mac (C++ port, Stage E): the 1D core at 176.4 kHz is the budget; full 3D is out;
  any added layer must fit. The offline prototype is ~40x slower than real time (numba) — real cost not yet measured in C++.
- Licence: VocalTractLab is GPL (yardstick only; our code from papers).

## 6. Change log of the map
- 2026-11-04: created from the code and today's measurements (M14 seal, M15 ringing, rs3 velum, ear check).
- 2026-11-04: knowledge layer added: 12 node files populated from all research notes since 2026-11-01 (anatomy audit,
  S1-S2, Stage A / B, Phase M / G, slice 1, M4-M15, Routines), with data sources, status and discoveries.
