# d17 — locating the remaining wobble by ear (Opus 5.5, 2026-11-18)

**Question.** After d16 (fast ear removed) the user still hears the wobble: "a really fast octave up and down on
consonants", worst in the moon line. d6's ear test put most of it in the nose (no nose: "loses a lot of it"). Which
part is it now?

**Prediction.** One variant removes most of it; that names the part. Candidates and what the measures say:
- d8: our nasal resonances are 30-60 Hz wide (men 126-424). The sinuses' pole-zero pairs (450-1000 Hz) are lossless
  Helmholtz branches.
- d6: the velum swings 0 → 1 cm² in 35 ms (a 100 ms velum halved the nasal F2 jump).

**Method.** The moon line, the best settings so far (`V2_RADKIN=0 V2_AADD=0 SPEAKER_EAR_HUMAN=1`), seven times in
`renders/d17/moon_variants.mp3`, each after 1-7 beeps:
1. now (best so far)
2. no nose (`SPEAKER_PORT_K=0`)
3. the measured nose without its sinuses (`V2_SINUS=0`, new probe switch)
4. a slow velum (`SPEAKER_VPT=0.12`)
5. no pitch correction (`SPEAKER_EAR_N=0`)
6. no hiss or breath noise (`V2_JET=0 V2_ASP=0`)
7. CHIMERA

Side measure (`nose_tf`):
- The nose's wall resistance ×3-30 does not widen the nasal peaks (B1 stays 35-50 Hz; the walls are mass-controlled
  there).
- VTL's damped sinus walls (R 6500) widen B1 40 → 75 Hz and smooth the ripple 1.8 → 1.1 dB.

**Reading.** Waits for the user's ear.

- Map: a discovery line when the part is named.
