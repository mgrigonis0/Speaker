# wd2: how near our singing is to real singers, and a search on it (night of 2026-12-22 / 23)

User 23:24: "woman's voice needs tons more work ... keep improving, and please dont stop so soon". The code sits in `../wd1/` (it shares that run's lines and scorers).

**Question.** Word clarity is one half of the aim. What makes her (and him) not believable as a person, can it be measured without a listener, and can
the body be moved toward real singers on that measure without losing words?

**Prediction.** A few causes (tilt, breath, too little movement) carry most of the distance.   *(Wrong: see "Taken apart".)*

**Tunnel check.** 1. Both voices are measured, hers first. 2. WavLM features of the first line of Row, sound by sound, plus spectra, resonances and
fluctuation. 3. Twenty VocalSet singers (CC BY 4.0) on the same line; each against the others gives the human spread. 4. One song only: every winner is
checked on other lines for words. 5. The ear decides; the measure was tested against about 30 past verdicts first.

**Mechanism.** `near.py`: each 20 ms frame's mean cosine distance to its 4 nearest frames in the real takes of the same sex, over the real singers' own
mean distance (1 = as near as a real singer is to the others). Layers 14-16.

## Evidence

### Judges tried
- **A public singing-quality rater** (CALMOS on SingMOS, `mos.py`, own loader): scores our man's Row 4.10 and the real singer 3.64. Useless here. Dropped.
- **near.py**, each past ear-approved change undone, one at a time (`near_layers.py`, `cand_ear_f.txt`, `cand_ear_m.txt`; plus = undoing it moves us away, as it should).
  Layers 14-16 were picked on the woman and hold on the man: hers 12 of 16 non-zero right, his 11 of 17. All the big ones agree (her `V2_EXP` 12 +11 %, breath onset
  group +6 %, `V2_BL` group +5 %, her own singing posture +3 %; his song postures +4 %, rounding +3 %) but one: **the older mass-model folds (`V2_GLOTTIS=mass`) come out nearer
  than today's (his -5.7 %, hers -2.4 %)**, though the user chose today's on high sopranos. Worth a listening pair for the man.
  A guide for searching, not a judge.
- Where we stand (row, layers 14-16): woman 2.33 today, 2.17 with stack 2; man about 2.06.

### Taken apart (her Row, WORLD, one property at a time replaced; layers 6 and 9, in real-singer sd)
| changed | distance |
|---|---|
| nothing | 8.0 / 12.6 |
| one fixed tone curve; breath amount; a real pitch line; real loudness; room; recording noise | no change (within 0.8) |
| each sound's average tone = the nine women's average | worse (an average person is blurred) |
| resonances sharper x1.25-2, or calmer in time | no change or worse |
| all resonances x0.84-1.12 | no change |
| her F1-F4 bent to the real medians | no change |
| **one real woman's tone, frame by frame** | **3.4 / 3.6** |
| the same, smoothed over 35 ms | 5.8 / 8.0 |
| the same, only its detail finer than 860 Hz on our broad shape | 5.9 / 6.8 |
| only in her vowels | 6.4 / 9.0 |
| only in her consonants, or only at the edges | no gain |
| in her vowels, only above 1.5 kHz | 7.2 / 9.8 |
| in her vowels, only below 1.5 kHz, or only above 4 kHz | no gain |

(`why.py` .. `why5.py`, `/tmp` room test described here; the donor is left out of the comparison set.)

**Reading.** No single knob. The gain comes from vowels whose 1.5-4 kHz shape belongs to one person and moves as a whole. So: search many numbers together.

### Facts on the way
- **Her third resonance in "oh"** falls to 2.4 kHz; the real women hold about 3.0 kHz (`formants.py`). Cause: the end posture `ow1n` (F3 2536 Hz in the tube). Her r has F3 1850-2050 (theirs 2200-2350), F1 +30 %.
- **His fourth resonance is 13-20 % high** (3.4 against 2.9 kHz), and at 3.4-4.2 kHz he is **+15 to +30 dB** over the real men in every vowel (`vspec.py`). Pulling F4 / F5 down in
  WORLD: 2.9 -> 2.4 and 6.0 -> 5.4 (`/tmp/w6`). Likely part of the buzz. To be reached by anatomy, not tried yet.
- Inside held vowels our tone moves a little *more* than real singers' at 1-5.5 kHz (her 1-4 Hz movement 4.0 dB against 2.5), not less (`fluct.py`).
- Refit of eight of her postures to F1-F4 alone (`vf34.py`, `../wd1/vfit/`): "ee" and the end of "oh" about neutral, the start of "oh" 10 % worse. Matching resonances alone is not enough. Dropped as a set.
- Folds that shut more (`V2_GEO_XR1_F` 0.012-0.019, `V2_GEO_CHINK_F` 0.65): 1-2 % nearer.

### Searches (`../wd1/opt.py`, CMA-ES, 16 candidates a round, 4 workers)
Cost: distance to real same-sex singers on Row and lines drawn anew each round from 16 practice lines (d1-d16), plus how well Whisper follows the words, plus (from search e on) the tone guard.
Judged on 18 lines no search sees (c1-c10, n1-n8). Only the running mean of a search counts as a result: its best single candidate is luck.

| search | what moves | unseen lines: words (log p / token) | tone outside real women | verdict |
|---|---|---|---|---|
| start (stack 2) | - | -0.90 | 3.7 | |
| a, b | one song only | - | - | -10 % on Row, held at other pitches and speeds, not on other lines. Learned by heart. Dropped |
| c (`f_c.json`) | 8 postures + 14 settings | -0.76 | **14.4** | clearer, 30 % nearer on Row, but +12-17 dB at 4.4-5 kHz: harsh. Not usable |
| e | c with the guard | stopped | 8-13 | the guard cannot undo it while the folds move |
| **c's postures, today's folds (`f_cp.json`)** | 8 postures + 5 settings | **-0.75** (+0.15 +- 0.09) | **3.2** | **kept.** Same gain, no harshness |
| g (`f_g.json`) | f_cp + 10 consonant settings | -0.75 (+0.15 +- 0.10) | 3.6 | nothing more. The settings stay as they were |

**Where the harshness came from** (one change at a time, line d1, base 3.8): `V2_GEO_XR1_F` 0.0147 -> 10.5, `SPEAKER_BREATH_FLEN` 0.91 -> 7.6, `V2_GEO_CHINK_F` 0.82 -> 6.0,
`V2_PIRI_X` -> 4.8; all postures together 3.0. A closeness measure alone rewards folds that shut harder. Do not let a search move them without the guard.

**How sure.** +0.15 +- 0.09 on 18 lines is a likely gain, not a proven one; the practice lines agree (-1.04 -> -0.74). Nearness outside Row moves little (-1 to -2 %).

### The 40-line test (`devlines.EXTRA` e1-e40, written after search h; `nlq.py`, `sweep.py`)
Everyday song-like lines no search had seen. Whisper's log p / token of the true words, her voice:
| | log p / token | against today |
|---|---|---|
| today's defaults | -1.72 | |
| stack 2 (`base2.txt`) | -1.02 | +0.71 +- 0.10, 34 of 40 better |
| **new mouth shapes (`f_cp.txt`)** | **-0.70** | **+1.02 +- 0.12, 38 of 40 better** |

From here on e1-e40 are practice lines. Tried and flat: search h (nine more postures: ax ih uu ae ey0n ey1n w er aw): words -0.74 -> -0.74, nearness -0.1 %. Dropped.
Conditions (`cond.py`, d1-d16): 5 / 10 semitones lower +0.08 / +0.06 (+-0.08): pitch is not the cause. 1.3 x slower +0.04, 0.8 x -0.27 +- 0.10: the short sounds and joins are.
What fails (free phoneme reading, `confus.py`): m -> n 13 of 23; v lost or l 11 of 13; dh -> l / d; d -> g or lost; th -> s; k -> t. Words: runs, love, come, above, of, green, candle, captain, sleepy, please.

### One setting at a time, her voice, 40 lines (`sweep.py`, `sweep_1.txt` .. `sweep_3.txt`; base `f_cp.txt`, -0.704; error of a mean change about +-0.02 to 0.05)
- **Winner: `SPEAKER_VFRIC_SET=V,DH,Z,ZH`** (v and dh get the slightly open folds z already has): **+0.124 +- 0.033** (25 lines up, 10 down), judging lines +0.097 +- 0.052 (12 / 5), the man +0.039 +- 0.017.
  The amount in force (`SPEAKER_VFRIC_ADD` 0.83) is the best: 0.75 +0.02, 0.65 -0.12, 1 -0.17. It answers the most frequent miss (v lost or l, dh -> l).
  **Against an earlier ear verdict:** d39 left v and dh out ("the singers' v is fully voiced"; the user chose set E, which had this among other changes). So it needs a listening pair of its own.
- Small on the practice lines, gone on the judging lines (dropped): `SPEAKER_NVN` 0 (+0.048), `V2_GJET` 0.4 (+0.040); together with the winner +0.158 there, +0.014 on the judging lines. Ten more within +-0.04.
- Near their best already: all consonant holds (longer or shorter is no better), velum timing and size, breath, jaw, resonance losses, r and l shapes.
- Clearly worse: `SPEAKER_VVO` 1 (-0.24), `SPEAKER_LOCUS` 0 (-0.16), `V2_FEM_Y` 0.78 (-0.17; 0.90 +0.04 +- 0.06), d-b-g hold 0.105 (-0.08), `V2_GLOTTIS=mass` (-0.08, and harsh: tone 10.6).
- m -> n: `murmur.py`, `mn_real.py`. In real singers the hums of m and n are nearly the same too, so the difference is in the move out of the lips. **Our hum is 10-13 dB too full at 600-900 Hz** (hers -19 against -31 dB re 0-600 Hz;
  his -13 against -25), his also at 2-4 kHz. Nose losses x2 / x4, the other sinuses, port size, slower or faster lip movement: no help for the words (-0.09 to +0.01). Open.

### The man, one setting at a time (base `base2.txt`, -0.613; `sweep_m0`)
`V2_PIRI_X_M` 2.0 instead of 2.5 takes his excess tone from 8.6 to 4.8 with the words unchanged (+0.046 +- 0.049). But the user chose 2.5 blind ("for man throat, I pick B", lr4), so it stays. Longer or wider epilarynx, less skew, mass folds: words unchanged.

**The man, long search** (`f_m.json`, 8 postures + 10 settings, 11 rounds): flat, stopped. On 40 lines its postures +0.050 +- 0.026 with the v / dh change, which alone gives +0.039. Dropped.
**The man against today, 40 lines:** today -0.98, stack 2 -0.61 (+0.37 +- 0.08, 31 of 40 better), with v / dh slightly open -0.57 (+0.41).
**Jaw rising for m b p** (`SPEAKER_LABJAW`, new, off; g_cons.py): 0.25 -0.01, 0.5 -0.03, 0.8 -0.11. No help. Stays off.
**Her final figures on the 18 judging lines** (`sweep_f`): today -1.88; stack 2 +1.03; + new mouth shapes +1.17; + v / dh +1.27 (+- 0.31, 15 of 18 better), tone 3.3 (today 3.6).
(Two scorers: `nll.py` with the full 30 s window and `nlq.py` with 8 s differ slightly in level. Compare only within one.)

**Reading.** Her words were held back by eight vowel shapes and by v / th closed too tightly by the folds. Both are fixed as far as a machine listener can tell. After that, six different directions gave nothing more: consonant settings, nine other
vowels, 80 single settings, the nose, the lips and jaw for m, the man's search. What is left (m heard as n, d lost, short words at a line's start) is not a matter of one existing setting.

**Heard:** pending. Her ladder `her_voice_ladder/her_A..D.wav` (key `../wd1/blind_key_her.json`); her pair `her_v_th_pair/v_th_1, 2.wav` (key `../wd1/blind_key_v.json`).

**Trace.** Off-by-default code: `SPEAKER_POSTX_F` / `_M` / `_K` (score.py), `SPEAKER_LABJAW` (g_cons.py). `SPEAKER_VFRIC_SET`, `SPEAKER_VFRIC_ADD` exist since d34 / d39. Sources: VocalSet (CC BY 4.0) only. Settings files: `../wd1/base2.txt`, `f_cp.txt`, `f_v.txt`; postures `f_cp.posture.json`.
