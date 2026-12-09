# lr1: copy synthesis — is the limit the physics or the rules? (2026-12-09)

**Question.** User go 12:01 on `research/plans/long_run_plan_2026-12-09.md`. Copy real singers into our own model's
controls frame by frame: if the copy sounds real, the rules are the limit; if not, the physics is, and the copy shows
where.

**Prediction.** Her tube follows real women closely; his falls short at 2.2-3.5 kHz (d114, sp5).

**Tunnel check.** 1. Man and woman. 2. WORLD envelope at the sung harmonics, 0.15-5 kHz, the shape only (a straight
line in log-frequency taken out: level and tilt belong to the source). 3. VocalSet Row, straight takes, the first line,
20 singers (CC BY 4.0). 4. Our engine with today's defaults. 5. "un-organic timbre", "muffled".

**Mechanism.**
- `prep.py` (stage A): per singer the line's audio, WORLD analysis, aligned phones, and notes that start at the real
  vowel onsets.
- `codebook.py`: 4000 postures per voice around today's vowel targets (the d37 prior's spread x 0.7, lips across
  their range), each with our tube's transfer (`score.frame_areas` + `v2.impulse`, the d114 glottal leak).
- `invert.py`: per 10 ms vowel frame, the codebook's fit to the real envelope at the sung harmonics (our source and
  radiation added, a line removed), Viterbi over each frame's 60 best with a smoothness and a vowel-anchor cost.
- `copy_synth.py`: the engine sings the line with the real timing, the real f0, the copied postures where no consonant
  holds the tract (new `score.X_HOOK`), and lung pressure following the real level (new `score.PL_HOOK`). Both hooks are
  None by default.

**Evidence.**

Shape error against the real singer, per vowel frame (`diag.py`, median, dB):

| Singer | Today's rule posture | Copied | Best single posture (the tube's floor) |
|---|---|---|---|
| male1 | 9.7 | 8.2 | 8.2 |
| male3 | 8.9 | 7.9 | 7.6 |
| male8 | 12.1 | 8.5 | 8.4 |
| female1 | 8.9 | 5.8 | |
| female3 | 7.9 | 4.7 | |
| female7 | 6.7 | 4.7 | |

- The men: the copy reaches the tube's floor, about 8 dB, and the floor is the problem. Real minus copy, by band:
  0.5-1.6 kHz −2 to −4 dB (ours too full), 1.6-3.5 kHz up to +6 to +8 dB (ours too empty: the ring region). No posture
  in 4000 gets there.
- The women: the copy roughly halves the gap to her (8 → 5 dB) and the residual is flat (±2-4 dB): her tube can follow
  a real woman; her rules don't.
- Rendered (`compare.py`, vowel shape error vs the original, median over 10 vowels): male1 today 7.7, copy 6.2; female1
  today 5.8, copy 5.0.

**Reading.**
- **Her limit is the rules** (the steering): the copied controls bring her near the real singer.
- **His limit is the physics:** even the best posture leaves his 1.6-3.5 kHz 6-8 dB empty and his 0.5-1.6 kHz too
  full. Before learning his steering, his tube must be able to make a real man's spectrum (open: what in the tube
  model, beyond posture and the anatomy numbers tried in d114, shapes that region).

**Heard.** Pending: `listen/male1_copy_original.wav`, `male1_copy.wav`, `male1_copy_today.wav`; the same for female1.

**Trace.** Data under `/home/claude/data/lr/` (codebooks, prepared lines, inversions).

## T batch 1: blind pitch ladders (heard)

User 2026-12-09 13:14 (key `blind1_key.json`, opened after):
- Overshoot (A today, B 0.1, D 0.2, C 0.3): "overshoot is B at max, C and D start sounding very off key". **0.1 is now the
  default** (SPEAKER_OVS_P).
- Fine fluctuation (B today, A 2.5, D 5, C 7.5 cents): "pitch fine - B at max, C and D Introduce pitch jitter". B was
  **today**: blind, the ear chose none added. Stays off.
- Preparation (A today, B 0.035, C 0.07, D 0.10 s): "I hear very little change, but If I had to say, C at max". **0.07
  is now the default** (SPEAKER_PREP_DT).
- Reading: the ear takes about a third of the measured overshoot gap and none of the fine-fluctuation gap; the blind
  setup worked (today was picked once, where nothing was wanted).

Round 1 (copy synthesis), user: "the "copy" has tons of artifacts. the "copy today" sounds pretty clean and I can hear
the humanification. But look at the frequency reproduction FFTs please. the mids are muddy on ours [...] the real
singers have way more spectrum clarity."
