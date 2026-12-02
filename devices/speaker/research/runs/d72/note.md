# d72 — the piriform fossae at their height, not a rounded cell (2026-12-02 09:05-09:20, Opus 5.5)

**Evidence.** The live preview (source/core/preview.h) held an oo 4-7 dB off the Python's at 1-10 kHz with identical
controls; the difference was the network: `build` joins each piriform fossa to tract cell
`int(round(2.0 / (L0 / ncell)))`, rounded once per line from its first frame's length and its cell count. With 52 cells
the preview's oo joined cell 6, the Python's (48 cells) cell 5. User 09:05: "If that fix is what makes sense, do it now".

**Question.** Does the fossa's joint jump with the line's first length and cell count, and does a joint at its height
(2.0 cm above the glottis at every sample) remove the jump without changing the sound elsewhere?

**Prediction.** Cell 5 vs 6 changes a held oo by several dB above 1 kHz (the fossae's zero moves); a joint between
cells, moving with the length now, makes that change continuous; on a whole cell it is the old edge exactly.

## Model (v2: V2_PIRIC, off by default)
Each fossa keeps one edge (no new cells or edges). With the switch its tract end is a point between the two cells
around fi = PIRI_X / l now (l = L / ncell): the edge reads the pressure interpolated there, its tract half uses the
interpolated area (inertance, viscous R with the slit rule, the boundary layer), and its flow leaves the two cells in the
same shares. A first version with one edge per candidate cell (weights summing to 1) was dropped: it made a path
cell k -> fossa -> cell k + 1 around the tract (2 dB at a 5 % share). PIRI_X = 2.0 cm as before (V2_PIRI_X only for
checks). impulse() passes the joint too. Gate: unchanged off (sound print 0.00 dB).

## Checks (held oo, 48 cells, L 19.01 cm; `V2_PIRI_X` placing fi; bands 100 Hz-1k / 1-4k / 4-10k, mean |dB|)
| position (cells) | vs 5.0 |
|---|---|
| 5.0 vs the old edge at 5 | 0.00 / 0.00 / 0.00 |
| 5.002 | 0.00 / 0.11 / 0.06 |
| 5.01 | 0.00 / 0.50 / 0.25 |
| 5.02 | 0.00 / 0.91 / 0.43 |
| 5.05 | 0.00 / 1.32 / 1.62 |
| 5.1 | 0.00 / 1.75 / 3.65 |
| 5.25 | 0.01 / 2.55 / 3.50 |
| 5.5 | 0.00 / 3.1 / 5.4 |
| 6.0 (the old rounding's other cell) | 0.00 / 3.9 / 6.8 |
Continuous from zero, steep near a whole cell (the fossae's zero moving against the harmonics), no jump. The network
built at another first length (18.40, 17.60) leaves a held oo / ee / ah unchanged with the switch (0.0 dB).

## Lines (`d60_poem.py` stanza 1, renders/poem/d72_off vs d72_on, on - off re the band below 1 kHz)
Now's a time to write +0.6 / +0.1 dB (1-4k / 4-10k); See offer words +0.3 / -0.1; When possible to ride a dragon
+0.7 / +0.3; When alone is night +0.7 / +0.1. Small here: these lines' rounding landed near the height.

**Mechanism.** A quantised joint: a body part placed by rounding at build, so its position (and the fossae's zero)
jumped with things that have nothing to do with it (the line's first sound, its cell count).

**Trace.** Not traced per sample (a joint's position, read from the build and the kernel's fi per sample).

**Tunnel check.**
1. Found by the preview's comparison; a body part placed by its anatomy, not a tuning.
2. Other parts placed by rounding at build: the velum port (`int(vp_frac * (ncell - 1))`, a share of the length, no
   length jump but a cell jump with ncell), the l's pocket split, the leak's `leak_at`. Not changed.
3. Complete: every side branch at its anatomical position, continuous.
4. Every line (the fossae act on every voiced sound); audible mostly where the old rounding landed far.
5. The user hears stanza 1 off / on.

**Reading.** Prediction right: the jump was the rounding (cell 5 vs 6: 3.9 / 6.8 dB above 1 kHz on oo); the joint at its
height is continuous and equal to the old edge on a whole cell. On stanza 1 the change is under 1 dB.

**Heard.** Pending (stanza 1: renders/poem/d72_off vs d72_on).
