# m1 — step 3b of `plan-2026-11-11.md` (revision 3): what is the vowels' 0.5-2 kHz offset? (opened 2026-11-11 03:25)

**Question.** Re 100-500 Hz our vowels' 0.5-1 and 1-2 kHz bands sit ~+5 dB above both reference men on 31 of 32 fit
phrases (`runs/b1/grid.json`), unmoved by lung pressure. Is it **A** the pulse (our first harmonics weak), **B** the
resonances (F1 / F2 too sharp while voicing: too little loss), or **C** the recordings' low end (microphone, room)?
Measuring only: no body change, gate untouched.

**Prediction (before; Fable, revision 3): B.** Close vowels' 0.5-1 kHz gap ≤ +1.5 dB while open vowels' ≥ +5; H1−H2
within ±2 dB of the men; F1 while voicing narrower than the published range.

**Batch.**
- (a) baseline `s1_c2_asp9`, 64 men's phrases: balance per vowel token, re 100-500 Hz and re 0.5-2 kHz, by vowel height
  (close F1 < 450 Hz: iy ih uw uh; open F1 > 550 Hz: aa ae ah ao aw ay) and by man; again with `HB_ROOM=1` and with a
  250-500 Hz reference (reading C). Known damage on the men's files: a 3 kHz low-pass, a +5 dB shelf under 500 Hz.
- (b) per vowel ≥ 120 ms, ours and the man at his pitch: H1−H2, H1−A1, A1−A3 (dB), ours − man, beside man2 − man.
- (c) model: held aa at 195 Hz, 5.7 and 7.76 cmH2O: OQ, AC flow, minimum flow, MFDR from `ug` vs map 04's human values.
- (d) model: the F1 bandwidth while voicing (harmonic glide across F1, or the tract's response with the mean glottal
  area) vs published values.

**Reading (2026-11-11 03:45; `m1.py`, results in this folder; baseline re-rendered as `runs/m1_base`, identical to
`s1_c2_asp9`: 10.6 dB, change 0.00). Prediction B partly met: the cause is a mix of B and a pulse fault that is not A
as posed; C is out. → stop point S3.**

(a) Vowel balance, median over 380 vowel tokens (64 phrases), ours − man (man2 − man in brackets), dB:

| reference | 0.5-1 | 1-2 | 2-3 | 3-5 | 5-8 | 8-12 |
|---|---|---|---|---|---|---|
| re 100-500 Hz, all | **+4.1** (0.0) | **+3.0** (+0.1) | −0.9 | −2.6 | +1.1 | −7.5 (−0.3) |
| close (iy ih uw uh) | +2.7 | +3.0 | −1.7 | −4.0 | −1.3 | −10.9 |
| open (aa ae ah ao aw ay) | +4.8 | +3.0 | −0.9 | −0.9 | +1.9 | −4.7 |
| re 250-500 Hz, all | +3.7 | +2.7 | −0.9 | −2.7 | +0.8 | −7.8 |
| re 0.5-2 kHz, all | — | — | **−4.9** | **−6.5** | −3.3 | **−11.6** (−0.2) |
| re 100-500, room tail on ours | +4.1 | +3.1 | −0.7 | −2.6 | +1.2 | −7.6 |

- **C is out:** the room tail moves no band by more than 0.3 dB, and the 250-500 Hz reference gives the same offset.
  The men's median difference is ≤ 0.5 dB in every band, so the medians measure us, not the references.
- The offset is on every man (JLEE +4.5, VKOW +4.6, JTAN +1.9 at 0.5-1 kHz). Open vowels +4.8, close +2.7: in the
  direction B predicts, short of its numbers on both ends (predicted ≤ +1.5 / ≥ +5).
- Known damage on the men's files: a 3 kHz low-pass is flagged on 97-100 % of tokens in the 3-12 kHz bands and 0 % below.
  A +5 dB shelf under 500 Hz moves the median exactly (−4.7 dB) but flags no single token: two men differ by 5-7 dB per
  token (p75). **The medians are reliable; per-token flags cannot see an offset of this size.**

(b) Harmonics per vowel ≥ 120 ms on the same note (311 vowels; ours − man, median; man2 − man in brackets):
- **H1−H2 −0.6 dB** (+0.3), within ±2 (prediction met): H1 and H2 sit right against each other, so A as posed (weak
  first harmonics) is out.
- **H1−A1 −3.8** (−0.1); open vowels −5.1, close −1.4: the F1 harmonic stands ~4-5 dB too far above H1.
- **A1−A3 +4.6** (−0.2): 2-3.5 kHz sits ~5 dB too far below the F1 harmonic.

(c) The pulse (held aa, `pulse.json`), against the one human in map 04 (PMC10497319, S2: 7.76 cmH2O, 133 Hz; AC 507,
OQ 0.63, MFDR 544 L/s², minimum 23 mL/s): ours at 7.76 cmH2O and 141 Hz gives AC 510, OQ 0.55, **MFDR 1013 (×1.9)**,
**minimum 0 (no leak)**. The flow spectrum falls **−15.5 to −17.0 dB/oct from 0.5 to 4 kHz** (5.7 and 7.76 cmH2O,
133-190 Hz) against the −12 dB/oct of Fant that map 04 uses as the modal source slope. At 0.5-1 kHz it is −20 to
−22 dB re H1, about what −12 dB/oct gives, so **the steep slope sits above 1 kHz.**

(d) Resonance widths (`bw.json`; −3 dB, from output / glottal flow per harmonic on a 3 s F0 glide; 10 Hz bins, not
validated on a known resonator):

| | closed glottis B1 / B2 | voicing 5.7 cmH2O B1 / B2 | voicing 7.76 B1 / B2 | published, men |
|---|---|---|---|---|
| aa (F1 625) | 30 / 38 | 50 / 70 | 60 / 60 | closed: B1 ~35 open vowels (Fujimura & Lindqvist 1971); 50-90 all resonances without phonation, wider during it (Hanna 2016) |
| ii (F1 325) | 51 / 41 | 80 / 70 | 80 / 80 | closed: B1 ~70 close vowels (F & L 1971) |
| uu (F1 395) | 35 / 49 | 60 / 80 | 60 / 80 | as ii |

- With the glottis closed, our B2 (37-49) and close vowels' B1 (35-51) are below both references; open B1 (30) about
  F & L's 35, below Hanna's 50. R37 already recorded B1 30-37 / B2 37 against Hanna's 45 / 60 and left it.
- Voicing widens ours ×1.6-1.9. Even so, our voiced widths (50-80) sit at the floor of Hanna's range *without*
  phonation. Prediction met: narrower than published. A peak's height goes as 1 / B: half the width → +6 dB.
- The PMC2677316 table (measured male /ɑ/ B1 96 Hz vs Fujimura & Lindqvist's 41) was seen only as a search snippet
  (the page is behind a check): not used as a number.

**What it means.**
1. **The 0.5-2 kHz offset is B, the resonances.** F1 and F2 are too sharp (too little loss), so the harmonics near them
   stand out: H1−A1 −3.8 and the band +3 to +5. The pulse's low end is right (H1−H2 −0.6), and so is its level at 0.5-1
   kHz. The open/close split agrees in direction. Our widths are below the human floor before phonation is counted.
2. **"Muffled" proper is a second cause, the pulse above 1 kHz:** a flow slope of −16 to −17 dB/oct against −12, which
   leaves 2-5 kHz 5-6.5 dB short against the vowel's body (A1−A3 +4.6). The tilt lives in the closure, which is not
   abrupt enough at the tail even though its peak (MFDR) is ×1.9. A smooth return phase of the triangular glottis (R40:
   tilt −4.6 → −18 dB) is a candidate, not a finding.
3. **Both are body, under every calibration of steps 4-6** (burst, hiss and breath ride on the same tract losses and
   pulse). Plan revision 3 §4: a cause named → **stop point S3**, before 3b-2's map is tabulated (F0 under F1 depends on
   B1).
4. Couplings to weigh at S3: wider B1 also loosens the F0-F1 lock (S1's debt, the forbidden band 371 → 660 Hz) in the
   right direction; more loss lowers every level (aspiration ×9 and jet gains were fitted on the narrow tract);
   P2's "boundary-layer loss off" raised 0.5-1 kHz +0.9, the same sign as B.

Revision 3's cap stands: one body batch on "muffled" after `m1`, then step 4.

- Map: overview none, because no part changed (a measurement; S3 decides) · nodes 04, 06 (discovery lines) · parameters / DATA none, because no number changed
