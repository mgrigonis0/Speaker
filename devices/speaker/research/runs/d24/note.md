# d24 — the stop release ("cold" clicks, "beAut") (Opus 5.5, 2026-11-19)

**Question.** Why does the k of "the cold night" sound like a click / "ts", and is the cause the release opening, the noise source or the glottis?

**Prediction.** The opening rate is wrong for velars (too slow / too fast) or the jet noise at a velar is too strong and too high.

**Reading.** - Opening rates from the plan (d24_burst, d24_release): p 34.7, t 24.4 cm²/s, inside Poort 1995. `V2_REL` (measured rates per place, forced from the plan's release) changes little. The velar's 15 is not grounded (Stevens & Bickley 10-50); 30 and 50 tried on the line: no change to the missing low band.
- The line's k carried the tip and blade up with the dorsum (a palatal channel in front of the closure). `SPEAKER_VELTIP=1` keeps them down. Geometry fix, the burst's spectrum barely moved.
- NUS labels put a voiceless stop's end at the vowel onset, not the release (the men's k before ow ao uw aa: label end 60 ms after the detected release). Earlier burst comparisons that used the label end were measuring voice onset. Fixed in d24_line_k (release found from the 2-8 kHz rise; floor from the stop's own peak when the closure is digitally silent).
- The real burst of the men's k before a back vowel: energy at 300-1800 Hz (formant-shaped breath), level -12.8 dB re the vowel. Ours: 25 dB short below 2 kHz, about right above. Jet off (V2_JET=0, V2_JAQ=0) changes nothing; a palate-wall dipole (`V2_WALL`, Stevens 1998) adds 2-4 kHz only. What is missing is the breath right after the release.
- Cause: the glottis. Ours peaked 10 ms before the release and closed over 50 ms (fitted in M9 on the old body), so it was closing while the velar opened: flow 10-40 ms after the release 190 cm³/s, opening 0.08 cm². Below Re 1200 the breath source is zero. Isshiki & Ringel 1964 (via Rothenberg): ~650 cm³/s about 10 ms after an aspirated release.
- Glottal peak at the release (`SPEAKER_GL_PEAK=0`; Ridouane 0-10 ms, so still inside the published range), re-adduction 70 ms (`SPEAKER_GL_READD=0.07`): flow 578 cm³/s (Isshiki & Ringel ~650), VOT 54 ms on the bench phrases (men 56). Two independent measured targets, one setting.
- Breath level release → voicing, VCV (V2_ASP 9): p -12 to -20 (men -18), t -20 to -29 (-22), k -17 to -22 (-17). The line's k -15 (men -14.4). V2_ASP 1 still lands ~19 dB short, so the x9 stays a flagged calibration.
- Still off: VOT by place (ours p 54 > k 40; men p 24 < t 38 < k 70). One glottal schedule for all places; the place effect isn't modelled yet.

New switches (all default off / as before): `SPEAKER_GL_PEAK`, `V2_REL_K`, `V2_WALL` / `V2_WALLD`, `SPEAKER_VELTIP`, `V2_REL`.
Renders: renders/d24/{moon,row,sells}_{A,B}.wav. A = the agreed set; B = A + VELTIP + GL_PEAK 0 + GL_READD 0.07.
