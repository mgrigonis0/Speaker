# d7 — voicing through voiced obstruents; the nasal murmur (Opus 5.5, 2026-11-18)

**Question.** d6's per-phone comparison with CHIMERA read our voiced obstruents as near-silent ("and the" −20 to −38 dB).
Is our voicing dying in them (step 1)? And what makes our nasals bright (step 2)?

**Prediction.** (Pass mark for step 1.) Our voice bar in b d g v z dh within the men's range (voiced fraction and the
60-500 Hz level re the next vowel).

**Method.**
- `voicebar_probe.py`: voiced fraction (Praat) and voice-bar level, men (six atlas men, NUS, n = 968), ours and
  CHIMERA (fast bench, `runs/d6base`).
- Praat voicing and level through the moon line.
- `nasal_probe.py`: murmur band levels re the next vowel, men (n = 653) / ours / CHIMERA. Murmur formants and
  bandwidths (Praat Burg).
- Atlas a-m-a / a-n-a with the nose's loss scaled (`V2_NOSE_PER`, a probe switch) and with the port shut
  (`SPEAKER_PORT_K=0`).

**Reading.**
1. **d6's "silent voiced obstruents" was wrong.** Our voicing does not die.

   | | b d g voiced | fricatives voiced | voice bar |
   |---|---|---|---|
   | men | 46 % | 100 % | −13.8 dB |
   | ours | 68 % | 100 % | −7.6 dB (louder) |
   | CHIMERA | 53 % | 100 % | −8.0 dB |

   In the moon line, "and the"'s d / dh are voiced 100 % at 64-71 dB (vowels 79). The d6 gap was CHIMERA being *louder*
   there: its consonants barely close, the "too smooth / subtle" the user hears. Step 1 is not needed. The line's first
   g (unvoiced, 28 dB) and the final t belong to C4.
2. **The nasal murmur is the fault.** Murmur re the next vowel (60-500 / 500-1000 / 1-2 k / 2-3 k / 3-5 kHz, dB):

   | | murmur bands |
   |---|---|
   | men | −0.3 / −19.8 / −18.7 / −13.2 / −19.2 |
   | ours (atlas a-m-a, a-n-a) | +1.7 / −0.6 / +2.5 / −3.1 / +0.8 |
   | ours (bench) | 2.5 / −13.2 / −12.4 / +6.3 / −6.4 |
   | CHIMERA (bench) | −1.6 / −21.5 / −17.7 / −6.7 / −10.8 |

   - **Our m / n radiate 0.5-5 kHz about as loudly as the vowel.** A man's murmur is 13-20 dB under it there: dark.
     This brightness, moving with the velum, is the wobble the user located (d6, variant 5).
   - Murmur formants (Praat): men F1 303 Hz (bandwidth 126), F2 1611 (424), F3 2478 (133), F4 3539 (405); ours F1 471
     (512), F2 1092 (479), F3 2367 (266), F4 3484 (268). Ours lacks the strong low first murmur peak.
   - **Not leakage:** with the port shut, the murmur goes to −56 / −95 dB, so all of it comes through the nose.
   - **Not mostly loss:**

     | nose loss | murmur 2-3 kHz | m distance |
     |---|---|---|
     | × 1 | −3.1 dB | 10.1 |
     | × 2.5 (CHIMERA's factor) | −5.3 dB | 9.3 |
     | × 5 | −7.4 dB | 8.7 |

     0.5-2 kHz stays near 0 dB. CHIMERA's compromise would not get us there either.
   - **Left as suspects:**
     - (a) the nose's geometry: one combined passage of 1.4-2.8 cm² ending in a 1.4 cm² nostril, a wide, short tube
       that radiates like a vowel tract; real nasal passages are paired, slit-like meatuses
     - (b) the closed mouth as a side branch: its antiresonance should dig out the m / n murmur's mid band
     - (c) the port's size (1.04 cm²)

**Next.** A frequency-domain model of our own nose (glottis → nostrils, with the closed mouth as a side branch), from
v2's geometry, against measured nasal geometry and published nasal transfer functions (Dang & Honda; Fujimura 1962),
before changing the nose. `V2_NOSE_PER` stays a probe switch (default 1).

- Map: 10 (the murmur is as bright as a vowel; not leakage, not mostly loss), a discovery line.
