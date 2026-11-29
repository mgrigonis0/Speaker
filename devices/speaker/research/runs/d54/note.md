# d54 — whole-line judging and the consonant brain (2026-11-29 02:35-, Opus 5.5)

**User (02:35):** "no hand fixes. make c default and go on next training step".

**Question.** Does a whole-line judge (our render of a singer's own sung phrase, scored by how readily Whisper hears its
words) rank brain versions as the held-out 22 lines do, and can the consonants' timing be trained on it?

**Prediction.** The judge ranks the known velum versions in the held-out order; per-group hold and movement-time
scales find a few small gains that also hold on the 22 lines.

## 0. C is the default
SPEAKER_VBADJ = runs/d53/vbadj_keep.json (the learned velum corrections); renders sample-identical to D53K; gate
re-recorded (ab5a0f9).

## 1. The judge (`d54_lines.py`)
289 phrases of the GTSinger tenor (EN-Tenor-1, Control_Group; 36 pop songs, none of the 22): split at breaths, one
note per syllable (a melisma: its first note held), dictionary words only. Score: Whisper's mean log-probability per
token of the phrase's words on our render of its words and notes (asr_lp's smooth clarity).
First 40 phrases, the known velum versions: rules -3.356, C (kept corrections) -3.357, v3 all -3.399, v1 -3.533 nats
/ token: the held-out order (22 lines: -2.574, -2.578, -2.662, ~-2.80). ~250 s per setting on 2 cores.

## 2. The consonant brain (`score.CB`, SPEAKER_CBRAIN; `d54_cbrain.py`)
Residual on the rules: per consonant group (voiceless stops, voiced stops, sibilants, other fricatives, nasals, l / r,
w / y, h) a scale of the hold and of the movement time in / out; {} or all 1 = the rules exactly (checked, 22 plans).

## 3. Pass 1 (`d54_cbrain.py`, lines 0-39; 32 settings, x0.8 / x1.25)
Training 40: -3.357 -> -3.293 (kept: hold p t k 0.8, b d g 0.8, f v th dh 1.25; movement b d g 1.25). A resume bug
(restarted from the base, not the best) kept h hold 0.8 wrongly: fixed, h not kept.
Held-out 22 (D53K: Whisper 0.714, smooth -2.578, clicks 2): all four 0.654 / -2.591 / 5; most lines clearer ("She
sells" +0.40, moon +0.25, Mary +0.20) but d / g lines collapse ("Old MacDonald" -> gibberish, darling -> "barlin'").

## 4. Pass 2 (`d54_cbrain2.py`, 80 fresh lines 40-119; x0.9 / x1.1 and back to the rules)
On the fresh 80: rules -3.489, pass 1 -3.466 (pass 1 holds up out of its sample, smaller), pass 2 -3.421. Kept: hold
p t k 0.72, b d g 0.8, f v th dh 1.25, s z sh zh 1.1, m n ng 0.9, w y 0.9, h 1.1; movement b d g 1.25.
Held-out, each alone (Whisper / smooth vs -2.578 / clicks): sib 0.699 / +0.034 / 3; nasal 0.697 / +0.017 / 4; h 0.706 /
-0.002 / 3; p t k 0.702 / +0.002 / 4; f v th dh 0.693 / -0.007 / 4; w y 0.699 / -0.019 / 2; b d g hold 0.659 / -0.024 /
5; b d g movement 0.701 / -0.018 / 3. All together: "Old MacDonald" loops again, Whisper -1.32.
Together: **D54K = sib 1.1 + nasal 0.9: Whisper 0.723, smooth -2.542 (+0.036; 5 better / 3 worse), clicks 2**;
+ h (D54KH): 0.720, -2.542 (h adds nothing; dropped). D54K's losers: "Swing low" 0.60 -> 0.30, "home ... range"
0.67 -> 0.50, "Old MacDonald" smooth -0.25 (words intact), "yellow grain" -0.16; gainers: "sweet swans" 0.33 -> 0.67,
"quick brown fox" 0.44 -> 0.78 ("jumps", "dog" now heard), "She sells" +0.50, Mary +0.13, "home" +0.27.

**Reading.** The whole-line judge ranks versions as the held-out lines do (section 1), and training on it finds gains
that carry to fresh phrases of the same songs, but not all carry to the 22: every voiced-stop change (b d g shorter or
slower) and the longer fricative hold help the tenor's pop phrases and break the d / g of the nursery lines. Its mean
over 40-80 lines hides a few collapsed lines; a guard against collapse (worst-line loss, or the 22 as a second judge
during training) is what the next run needs. Two learned changes survive alone and together: sibilants held 10% longer,
nasals 10% shorter (D54K). The prediction ("a few small gains that hold on the 22") held for two of eight.

## 5. Listening
`renders/listen_d54/{sells,sweetswans,quickfox,mary,swing,home,oldmacdonald,moon}_men_A_B.mp3`: A today's default
(D53K) | B + the consonant brain's two kept changes (D54K, SPEAKER_CBRAIN=runs/d54/cb_D54K.json). Defaults unchanged.
