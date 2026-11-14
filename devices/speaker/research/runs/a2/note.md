# a2 — step 4, the breath's rise placed by the ear (Opus, 2026-11-14 15:55-16:30)

**Question.** Every bench phrase starts ~100 ms early (`runs/a1` § 1, § 4: in the 100-20 ms before the first label our
sound is at −5 … −12 dB re the vowels, the singers at −33 … −46), because the breath rises from the file's start whatever
the phrase. A rule placed on our folds' threshold (`SPEAKER_ONSET=1`) made the voice late: the delay from pressure to
voice is the body's own and changes with the note and the pressure. If the ear hears our own voice onset in its first
pass and moves the rise by the difference, does the phrase start where the singer's does without costing its first phone?

**Stage.** Step 4 (stops; the breath at a phrase's start, plan revision 10, `runs/a1` decision 4). Control (kind b): no
physics changes; one switch, `SPEAKER_ONSET=2` (`score.ear`'s `rise=`, `human_bench.render`), default 0.

**Design** (written before any row). In `score.ear`'s first pass the body hears the sound it just made with the same
pitch track the ear reads (Praat, the control rate), takes the first voiced frame that starts a run of ≥ 3 voiced frames
(30 ms; hand-picked: a lone voiced frame in the rise's breath noise is not a voice) as its voice onset, and moves the
breath's rise later by `t_voice − onset` (never earlier than the file's start, as built; once, in the first pass — the
second pass is the pitch's). `t_voice` is `human_bench`'s: the first label, or the label after a phrase-initial h (the h
rides the rise). The rise's shape and length (0.45 s) and the pressure per note are unchanged; no number is fitted.
Each render's JSON records `rise` (t_voice, the onset heard, the shift).

**Rows.** Men's 64, `HB_EAR=0`, on the settings step 4 closes with (the hold `V2_EXPSEAL=2 V2_EXP=12`, `HB_RELTOK=1`):
`runs/a2_0` (without) and `runs/a2_on` (with `SPEAKER_ONSET=2`). Read with `a1_probe.py onsets` / `firsts`,
`s8_probe.py paired`, `b2_eval` (failing vowels), the scoreboard's `nonfinite`.

**Prediction** (written before any row; the targets of HANDOFF item 29 / `runs/a1` prediction 5). `runs/a2_on` against
`runs/a2_0`: (1) in the 100-20 ms before the first label ≤ −30 dB re the vowels (class median) for phrases starting with a
vowel, a nasal, a glide / liquid or h; (2) the first 40 ms of a vowel-initial phrase within 6 dB of the singers' −8 (−14 …
−2; as built 0, `SPEAKER_ONSET=1` −60); (3) each phrase's first phone not worse (paired mean ≤ +0.2 dB); (4) the
phrase-initial h's 0.3-3 kHz level in its middle half within 8 dB of the singers' −26 (as built −4); (5) vowels paired
within ±0.1 dB; (6) failing vowels within ±1 point; (7) 0 non-finite. **Reason:** the ear measures the delay where rule 1
assumed it, per phrase, so the voice lands on the label at any note and pressure; the pressure the voice starts with is
the one it started with as built (the rise is moved, not reshaped), so the first vowel keeps its level after its first
tens of ms. **Risk named in advance (not a change of the rule):** (4) is the least sure — the rise is placed for the
phone after the h, earlier than rule 1 placed it (h −13 there), so the h will be louder than −13.

**Reading.** Rows `runs/a2_0`, `runs/a2_on` (men's 64, 0 non-finite in either; commit in each scoreboard). The ear moved
the rise 46-185 ms later (median 56; after a phrase-initial h 105-185), recorded per render (`rise`).

| part of the prediction | singers | `a2_0` | `a2_on` | |
|---|---|---|---|---|
| (1) 100-20 ms before the label, vowel-initial (n 21) | −40 | −5 | **−60** | holds |
| (1) … nasal (n 7) | −33 | −4 | **−41** | holds |
| (1) … glide / liquid (n 10) | −35 | −7 | **−23** | **missed** (≤ −30) |
| (1) … h (n 8) | −42 | −8 | **−54** | holds |
| (2) first 40 ms of a vowel-initial phrase | −8 | 0 | **−3** | holds (−14 … −2) |
| (3) each phrase's first phone, paired | | | −0.106 ± 0.089 dB (4 worse / 6 better by > 1 dB) | holds |
| (4) phrase-initial h, 0.3-3 kHz, middle half (n 8) | −25.9 | −4.3 | **−7.4** | **missed** (≥ −17.9 needed) |
| (5) vowels, paired | | | −0.022 ± 0.015 dB | holds |
| (6) failing vowels (`b2/eval.json`) | | 2.4 % | 2.2 % | holds |
| (7) non-finite | | 0 | 0 | holds |

**Missed: two of seven parts. By the batch rule, no second design: stop, to Fable.**

What the rows show (`a2_0` / `a2_on`, our final voice onset by the ear's own detector, median, ms re `t_voice`):
- **The voice does not move one for one with the rise.** Onset re the label: vowel-initial −66 → **−6**, nasal −66 → −16,
  glide / liquid −66 → **−26**, voiced fricative −76 → −26, b d g −56 → −21; after a phrase-initial h −121 → **+46** (late).
  The onset moved by the rise's move +14 ms (vowels), −11 (glides), −16 (nasals), +22 (after h). For vowel-, nasal- and
  glide-initial phrases the first pass heard the onset the final render has (median 0 ms; after h +20, p t k +30): the miss is not when the ear listened but that the
  delay from pressure to voice changes with the pressure it is moved to — a single move assumes it does not.
- **Glides / liquids:** the voice still starts ~26 ms before the label, so its first frames sit in the 100-20 ms window
  (−23 dB). A second move would likely close it; that is a second design, not run.
- **The phrase-initial h is loud for a reason the rise does not reach:** −4.3 → −7.4 dB (singers −26), its fifths
  −18 −11 −8 −7 −8 against the singers' −36 −30 −26 −24 −16; the voice after it now starts 46 ms late. Ours is the open
  glottis' noise at the h's own flow (a1 § 1: 707 cm³/s), loud from the first fifth on. The risk named above, larger:
  not a placement question (a1 decision 5: h's opening is skill with step 8, the brightness step 6).
- **p t k at a phrase's start:** before the label −14 → −60 (singers −46); their voice now starts 64 ms after the label
  (after the release, as it should); but the three stop tokens worse by > 1 dB are all phrase-initial p / k (+1.2 … +2.2
  dB): the rise placed on the closure's label leaves less pressure at the burst. For p t k the time that matters is the
  release, not the voice.
- Voiceless fricatives: unchanged (their voice is 244 ms after the label; the shift is clipped at 0).

**For Fable** (not decided here): whether the rise is placed by the ear at all, and on what — (a) a move repeated until
the onset lands (a loop, not a single move), (b) per first sound: the voice for vowels / nasals / glides, the burst's
pressure for p t k, the h's own level from step 8's glottis; and whether the part that holds (vowel-initial and nasal
phrases: the lead silenced, the first 40 ms −3 against −8) is worth keeping alone. `SPEAKER_ONSET=2` stays in the code,
off.

**My errors.** None found in the rows. The prediction's part (1) for "glide / liquid" assumed the one-for-one move that
the reading disproves.

**Records.** `prototype/score.py` (`SPEAKER_ONSET=2`, `voice_onset`, `ear(rise=)`, `breath(start=)`), `human_bench.py`
(the rise passed to the ear; `rise` in each render's JSON); rows `runs/a2_0`, `runs/a2_on`; `runs/a1/onsets_a2_*.json`,
`runs/a1/hvoice_a2_*.json`; `runs/b2/eval.json` (both rows). Gate green; nothing default changed; no re-record.

- Map: 03 (the rise placed by the ear: vowel-initial phrases land, the voice does not move one for one with the rise), 02 (the ear hears the onset), a discovery line each.

**Decided (Opus 5.5 at the user's request, 2026-11-14 17:30; plan revision 11).** The rise stays the ear's, per first
sound: batch a3 (`SPEAKER_ONSET=3`) — the ear moves the rise in both of its passes for every first sound that needs the
voice (the sound after a phrase-initial h included); a phrase-initial p t k holds its closure from the file's start to the
singer's release with the rise as built; the h's level goes to step 8 (declared debt). a2 counts as a gain under the
two-batch limit; a3 is the last design on the phrase's start, with its per-class fallback decided in advance. Then step
4's close (revision 11 decision 2) and the cuts probe c1 (decision 3).
