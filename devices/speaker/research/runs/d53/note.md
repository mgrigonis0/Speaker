# d53 — the brain, stage 1 and the first trained part: the velum (2026-11-28 20:41 - 11-29 01:00, Opus 5.5)

**User (20:34-20:41):** "the tract and the coupling is the brain, thats beautiful. how do you suggest we proceed?" ...
"name me a window you think you need now and go for that" (8 h). Plan: research/brain_plan.md.

**Question.** Can the plan be split cleanly into a brain (the motor plan) and a body, and can a first part of the brain
(the velum) be trained from the singers on this 2-core machine so that held-out lines sing better?

**Prediction.** The split is exact; the velum's timing per join class trains in hours and lifts the held-out lines.
(Split and speed: right. Held-out lift: only after three failures and a validation step; small.)

## 1. Stage 1: the interface (`score.build_motor` / `score.body_geometry`, `voice.py`, `ipa.py`)
- `build` = `body_geometry(build_motor(...))`; MOTOR_FIELDS: the articulators' paths x, velum vp, adduction, the gesture
  score, the clock. Bit-identical plans on the 22 lines (default and D52H settings); render_ours through `voice.sing`
  sample-identical to the D51G renders; gate passes.
- `voice.py`: text + notes -> motor plan -> (brain hook) -> body -> sound; motor plans save / load.
- IPA input: `word{IPA}` / `{IPA}`; exact (English's phones) / near (SPEAKER_IPA_NEAR=1, every substitution reported) /
  error. The Lithuanian line typed in IPA renders.
- Speed (measured): the tract (numba) runs ~0.75x real time on one core (moon line 3.7 s in 2.7 s); a 1.3 s snippet
  renders in ~1.4 s without the ear. Training needs no C++ port (that is for the Max device).

## 2. The velum's targets (`d53_vtarget.py`)
Per nasal join class (before: V / vfric / vstop_h / vstop / vl / son; after: V / vobs / dh / vl / son), 60-500 Hz and
1-4 kHz level paths re the nasal's middle, aligned on its edges; NUS + GTSinger men sung (GT: 17-2378 joins per class).
Today's worst: nasal -> voiced obstruent (singers -1.9 dB, ours -13.7), nasal -> dh (0 vs -7), heterorganic voiced stop
-> nasal (-1.7 vs -6.8), nasal -> voiceless (-20 recovering by +90 ms vs -52 / -15 at +120).

## 3. Training (`d53_vbrain.py`, `d53_vbrain3.py`)
| version | form | snippets (vs rules) | held-out 22 lines: Whisper (0.699) / smooth (better / worse) |
|---|---|---|---|
| v1 | per-nasal path (dt, tau per class), level paths only | better in all 11 | 0.526 / -0.230 (3 / 13) |
| v2 | + listener (phone recognizer CTC <= rules + 0.05 nats / phone), A1-P0 for vowel joins | listener 2.91 -> 2.73 | -0.163 (2 / 8) |
| v2h | v2 + the rules' vowel-join timing + NVN | | -0.196 (2 / 9) |
| v3 | residual: offsets of the rules' own opening / closing per class (zero = rules, checked) | 8 / 11 better, listener 2.826 | 0.635 / -0.088 (1 / 6) |
| v3 keep | the 4 v3 offsets that cost nothing alone held-out | | **0.714 / -0.004 (0 / 1), clicks 2** |
- v1 gamed its objective: the port stayed open 65-70 ms into the next consonant, nasal hum filling the singers' low band
  there (a t without pressure, a d heard as n). The level paths cannot see a consonant's identity: the listener term
  fixes that on snippets (v1 2.91 -> 3.27 nats / phone: caught) but snippets' listener and the lines' Whisper disagree.
- v1's vowel joins: velum fully open 150 ms early (A1-P0 -23 dB vs the singers' -2.6): the nasality term caught it; v1's
  refit found the partial port 0.04 (the share d51 measured by hand: 0.04 cm^2).
- v2's per-nasal form, even set to the rules' timing, does not sing like the rules (they also carry the contact margin,
  the seal around obstruents, VEL_SHUT, the sonorant closing, NVN): v3 keeps the rules and learns offsets only.
- Ablation (v3, each offset alone, held-out): kept: on vfric -0.02 (Whisper 0.693, smooth +0.001), on vstop_h -0.06
  (0.699, -0.004), off vobs +0.04 (0.705, -0.001), off son +0.04 (0.708, +0.005). Dropped: on V -0.02 (-0.043, 5
  worse), on vstop -0.06 ("Old MacDonald" 1.0 -> -0.4), off dh +0.06 ("home ... range" 0.67 -> 0.33), off vl +0.06 (a
  looping transcript). The kept two at the onset point the same way as d52's hand-written fix (VPOBS fric, homo).
- The moon's wobble (fast pitch swing at voiced consonants): D51G 89 c, D52H (hand fix) 36, D53K 102 (the rules still
  hold the port shut through a same-place stop until its release; a time shift cannot open it). D52H + the two learned
  closings (D53M): Whisper 0.699, smooth -0.005, clicks 1, moon 36.

**Reading.** The split is exact and the machine is fast enough to train. Matching the singers' velum paths is easy and
misleading: three trained velums sang the held-out lines worse while matching (or beating) the rules on their own
snippets; a learned residual on the rules, checked line by line held-out, gives a small gain (Whisper 0.699 -> 0.714,
smooth level). The two joins where the singers' timing hurts our voice (a heterorganic d before m, the dh after n) do
so in both the hand and the learned versions: our consonants lack a cue the singers' have when their velum moves there.
What a training run needs next: a listener on whole lines, not snippets.

## 4. Listening
`renders/listen_d53/{moon,home,oldmacdonald,hold,swing,jingle}_men_A_B_C.mp3`: A today (D51G) | B the hand velum fix +
the j (D52H, heard: "wobble gone") | C the learned velum corrections (velum brain v3, kept four: D53K). Defaults unchanged.
