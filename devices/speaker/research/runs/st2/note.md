# st2 — fast-mode step 2: glides and liquids (Opus 5.5, 2026-11-14 22:15 – 2026-11-15 03:05)

**Question.** Do w, l (and r, y) sound like themselves in our tube when their openings are set on the sound atlas?

**Prediction.** (Fast mode, user 2026-11-14: one step, the user's ear decides; the bench only catches breakage.) w and
ng from R43's measured fixes inside the men's p90 on the atlas; l's distance falls with a wider opening to a plateau; r and
y already pass; on the bench nothing else worse by ~1 dB.

**Reading.** Atlas (isolated a / i / u contexts against the six men, `atlas.py refs`; scan `/tmp/glscan.py` style):
as built l 9.4 (p90 10.1, a-l-a −29 dB vs −21), w 19.6 (−42 dB), r 8.0, y 7.1, ng 15.7 (a-ng-a −45). With R43's
`SPEAKER_WLIP=0.25` + `SPEAKER_VELAR2=1`: w 7.5, ng 10.8 (a-ng-a −24), k / g not worse. l by `SPEAKER_LAREA` (new, g_cons)
0.10 / 0.18 / 0.25 / 0.35 cm²: 9.4 / 7.8 / 7.6 / 7.5 dB → 0.25. Bench `runs/st2_m` against `s4c_m`: all −0.29 dB, test
songs −0.35, liquid / glide −1.59, **w −10.74** (22.6 → 11.9), ng −3.19, l −2.27, b −2.03, iy −0.75; aw +1.02 (3 tokens);
0 non-finite. **The user (2026-11-15 03:01): "better, not by a lot, but definitely improves intelligibility."** Into
`body.json`; gate re-recorded.

- Map: 08 (w, l, velars by the atlas, in body.json), a discovery line.
