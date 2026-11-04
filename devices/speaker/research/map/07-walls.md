# 07 Walls (yielding tissue) and the voice bar

## Human
- Walls yield (mass-dominated, highly dissipative): closed-tract resonance 150-200 Hz, ~70 Hz of F1 bandwidth from walls
  (Fant 1972; Fujimura & Lindqvist 1971; House & Stevens).
- During voiced closures the voice keeps sounding: the voice bar. Sources: wall / neck vibration and **nostril radiation
  through the vibrating velum** (Dang, Wei, Honda & Nakai 2016).
- Voiced stops keep voicing because the cavity expands (walls yield, larynx lowers, cheeks / pharynx expand) — textbook
  (Stevens 1998, Ohala); our data on active expansion not yet read.

## Data we hold
| What | Numbers | Where | Status |
|---|---|---|---|
| Closure depth of real singers (NUS men) | b −26.5 dB re vowel [−36.8..−18.2], d −17.7, g −25.9; voiced share b 0.80, d 0.83 | `renders/m4_consonant_reference.json` | verified |
| Tissue transmission (neck / cheek) | **no measured attenuation found** | `m5-release-voicebar-2026-11-03.md` §4 | searched, none |
| Wall parameters | Fant / Hanna values (Stage A calibration) | `phys_tract.py` | verified |

## Our model
- Mass-spring-damper per cell (wall coupling shrinks near closure: `A_WALL`); wall radiation implemented (`wrad`) but OFF
  (`singer.WALL_RAD` 0: unattenuated radiation darkened vowels 4 dB and raised snap 4.4 → 16.8).
- No active cavity expansion.
- Status: walls built; voice bar via walls off; expansion missing.

## Discoveries
- 2026-11-03 slice 1: wall radiation (unattenuated) tried and turned off; needs tissue data.
- 2026-11-03 M5: our closures −41..−55 dB vs real −18..−27 → the voice bar is missing; velum transmission is the
  derivable candidate (→ 10).
- 2026-11-04 M14: with a seal, voiced stops lose pressure drop → voicing stops sooner than real; expansion is the missing part.

## Couplings
- Absorbs volume in closures (09), radiates the voice bar (sound), sets low-frequency damping (06).

## Open questions
- Measured skin / neck vibration transfer (accelerometer studies) for wall radiation.
- Active cavity expansion in voiced stops: data (intraoral pressure and voicing duration in voiced stops; larynx lowering).
