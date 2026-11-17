# pop — the stops' release "pop" (user, 2026-11-17: "missing that chimera has are the consonant pops"); Opus 5.5

**Question.** Is the pop at a stop's release weaker in ours than in CHIMERA and the men, and in which part of the sound?

**Prediction.** Ours is weaker at the release, in the low band (CHIMERA's own log calls its pop "a pressure thump,
energy below 4 kHz").

**Method.** `prototype/pop_probe.py`, measurement only.
- **The release:** the largest 4 ms rise of the 1-8 kHz level in the stop's last 60 %.
- **What is read, over the 6 ms after it** (cut at the stop's end), dB re the next vowel:
  - peak: 0.1-8 kHz
  - thump: below 1 kHz
  - rise: the dB gained in 4 ms
- **Material:** atlas a-C-a, three contexts each: ours (`atlas.py ours`, tag c2 = the new default gating) and CHIMERA
  (`runs/cx1` renders). The men: NUS sung V-stop-V tokens.

**Reading.** (medians, dB re the vowel)

| stop | ours peak / thump | CHIMERA peak / thump |
|---|---|---|
| p | −36.8 / −29.5 | −19.6 / −8.9 |
| t | −28.3 / −23.7 | −30.1 / −15.9 |
| k | −18.1 / −41.8 | −29.0 / −22.3 |
| b | −3.3 / −2.5 | −26.8 / −28.7 |
| d | −3.1 / −3.0 | −33.7 / −25.4 |
| g | −10.2 / −9.1 | −33.6 / −31.9 |

- **CHIMERA's voiceless releases carry a low-frequency thump 8-20 dB stronger than ours** (p +21, t +8, k +20 dB).
  That is what the user hears as its pops.
- **Our voiced releases (b d g) are louder than CHIMERA's.** The missing pop is in p, t, k.
- Ours are sudden (the rise is 41-51 dB in 4 ms), so sharpness is not what is missing; the low band is.
- **The men's numbers are not usable.** NUS stop labels end after the voicing has begun: the "release" found is the
  voicing onset (+1 to +7 dB re the vowel, rise 6-10 dB in 4 ms). It needs a burst detector that does not lean on the
  labels (to do in the step).

**What this means.**
- A voiceless release's thump is the pressure built behind the closure leaving at once.
- Candidates, measured before any change:
  - (a) our oral pressure during a p / t / k closure: it should come near the lungs' pressure with the glottis open;
    a leak, the walls' give, or the glottis too narrow would lower it
  - (b) how fast the closure opens (the area's rate at release against published rates)
- **Goes into the plan as C4 (releases)**, after C3, unless C3's numbers show it sooner.

- Map: 09 (voiceless releases lack the low-band thump; CHIMERA's 8-20 dB stronger), a discovery line.
