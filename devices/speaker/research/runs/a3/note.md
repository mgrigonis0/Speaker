# a3 — step 4, the breath's rise placed by the ear per first sound (Opus, 2026-11-14 17:35 –)

**Question.** a2's single move of the rise landed vowel- and nasal-initial phrases but left glides 26 ms early, the voice
after a phrase-initial h 46 ms late and phrase-initial p / k short of burst pressure. With the ear moving the rise in both
of its passes, and a phrase-initial p t k shut from the file's start with the rise as built, does every phrase start
where the singer's does without costing its first phone? (Plan revision 11, decision 1.)

**Stage.** Step 4 (the breath at a phrase's start). Control (kind b): no physics changes; one switch,
`SPEAKER_ONSET=3` (`score.ear`: a move in each pass, total ≥ 0; `score.build`: a phrase-initial p t k's closure from
the file's start, `min(t_on, its closing time)`; `human_bench.render`: no rise for those phrases). No number.

**Rows.** Men's 64, `HB_EAR=0`, `V2_EXPSEAL=2 V2_EXP=12 HB_RELTOK=1`: `runs/a2_0` re-rendered (must equal its stored
scoreboard), `runs/a3` (`SPEAKER_ONSET=3`); women's 64 `runs/a3_w` (read only).

**Prediction** (plan revision 11, written before any row). `runs/a3` against `runs/a2_0` (and `a2_on`):
1. Voice onset re `t_voice`, class median, within ±10 ms for vowel, nasal, glide / liquid, voiced fricative, b d g and
   after h (a2_on: −6 / −16 / −26 / −26 / −21 / +46).
2. 100-20 ms before the first label ≤ −30 dB re the vowels for vowel, nasal, glide / liquid; ≤ −40 for p t k. h read only.
3. First 40 ms of a vowel-initial phrase within −14 … −2 dB (singers −8).
4. Phrase-initial p t k: no token worse than in `a2_0` by > 1 dB; burst (3-8 kHz, 0-10 ms after our release) ±1 dB of `a2_0`.
5. First phone paired vs `a2_0` ≤ +0.2 dB; vowels ±0.1; failing vowels ±1 point; 0 non-finite.
6. Women's 64: 0 non-finite; (1) within ±15 ms.
**Reason:** a2's first pass heard right; its remainder is the delay's dependence on pressure, which a second, smaller move
at a nearby pressure mostly removes; for p t k the release is the target and a sealed tract cannot sound.
**Risk:** the second move shifts the onset after pass 2 read the pitch (first vowel's first frames).
**On a miss** (decided in revision 11): per class, a class whose (1)-(2) hold takes a3; others as built; p t k as built if
(4) misses. No fourth design.

**Reading.** Rows `runs/a2_0` (re-rendered: every token's distance equal to the stored row's, max |Δ| 0.0 dB) and
`runs/a3` (men's 64, 0 non-finite). Reader `prototype/a3_probe.py starts` (the ear's own onset detector), validated on
`a2_0` against a2's note: vowel / nasal / glide / voiced fricative / b d g / after h −66 / −66 / −66 / −76 / −56 / −121 ms,
every class to the ms. Per render the two moves are in `rise.moves` (`runs/a3/starts_a3.json`).

| part | singers | `a2_0` | `a2_on` | `a3` | |
|---|---|---|---|---|---|
| (1) onset re t_voice: vowel (n 21) | | −66 | −6 | **+4** | holds |
| … nasal (7) | | −66 | −16 | **−6** | holds |
| … glide / liquid (10) | | −66 | −26 | **−16** (two at +124 / +283) | **missed** |
| … voiced fricative (3) | | −76 | −26 | **−6** | holds |
| … b d g (4) | | −56 | −21 | **−6** | holds |
| … after h (8) | | −121 | +46 | **+36** | **missed** |
| (2) 100-20 ms before the label: vowel / nasal / glide | −40 / −33 / −35 | −5 / −4 / −7 | −60 / −41 / −23 | **−60 / −52 / −41** | holds |
| … p t k (≤ −40) | −46 | −14 | −60 | **−60** | holds |
| … h (read) | −42 | −8 | −54 | −53 | |
| (3) first 40 ms, vowel-initial | −8 | 0 | −3 | **−3** | holds |
| (4) phrase-initial p t k (7): first phone vs `a2_0` | | | | **all 7 worse, +0.10 … +1.86 dB** (one > 1 dB) | **missed** |
| (5) first phone, paired | | | | −0.164 ± 0.099 dB (3 worse / 8 better by > 1) | holds |
| … vowels, paired | | | | −0.017 ± 0.012 | holds |
| … failing vowels | | 2.4 % | 2.2 % | 2.4 % | holds |
| … non-finite | | 0 | 0 | 0 | holds |

What the rows show:
- **Where the voice follows the rise, the second move lands it** (vowel +4, nasal −6, b d g −6, voiced fricative −6 ms;
  the second move was 0-46 ms).
- **Glides / liquids and the sound after an h do not follow it.** Glides: the second pass heard −26 ms and moved the rise
  +26 ms; the final onset is −26 again (8 of 10 sit at −26 … −6 for shifts of 46-112 ms). One (VKOW 11 p03) jumps from −66
  at shift 0 to +144 at 96 ms; two (JLEE / JTAN 15 p02) end +124 / +283 ms late. After h: the second pass heard +35 and
  moved the rise 29-37 ms earlier; the final onset is +36. So there the voice start is set by something other than the
  pressure — likely the gesture (the glide's narrowing; the h's re-adduction), not shown here: a question for step 8
  (folds that start under a narrowed tract and while still apart).
- **p t k shut from the file's start:** silent before the label (−60) but every first phone worse. The burst reader
  (detector C inside the label) does not work on phrase-initial labels (it fires 9-13 ms into the label on 5 of 7, reads
  −60 dB on both p's): part (4)'s burst figure is not read. The first-phone distances are.

**By the rule decided before the rows:** vowel-, nasal-, b d g- and voiced-fricative-initial phrases take a3; glide-,
liquid-, h- and p t k-initial phrases stay as built (the rise from 0, no closure change). Coded as the final
`SPEAKER_ONSET=3` (`score.RISE_FIRST`; the closure rule removed); renders of either group are a3's / `a2_0`'s exactly.
Typed text: not covered (`typed.py` passes no rise).

**The women's 64 (`runs/a3_w`, part 6; on the rule above, b d g included).** 0 non-finite (holds). Onset re t_voice:
vowel +4, nasal −11, voiced fricative −16 (one ms past ±15), **b d g +44** (missed): two phrases with the second move
16 ms later went +44 / +174 (NJAT 20 p05, MPOL 20 p05) — the voice dropped out of the closure and started after the
release. The men's b d g had one at +39 too. **b d g taken out of the rule** (`RISE_FIRST`: vowels, nasals, voiced
fricatives) — the running model's call after the women's row, beyond the rule written before the rows; b d g join the
glides: their onset is a cliff in the rise's place, not a slope.

**The re-adduction grid (revision 11 decision 2, row 2; `runs/a3_g050`, `runs/a3_g055`, `runs/a3_g060`, `runs/a3_g065`, fit songs, on a3's rule with b d g
included; the 25 p t k of ≥ 30 ms).** Voice onset time from each own release (detector C), singers 47 ms: ours 42 / 45 /
49 / 52 at 50 / 55 / 60 / 65 ms → |error| 5 / 2 / 2 / 5. 55 and 60 tie within 2 ms → **55 ms** (the shorter, by the rule
written first; 3-8 kHz on own releases −3.4 / +0.8 / +3.6 / +5.1 dB re the singers). Inside the bounds (40-110).
Judged on the test songs in the closing rows.

**My errors.** The burst reader of part (4) was not validated on phrase-initial stops before the row (the release
detector searches inside the label, which for a phrase-initial closure starts in silence). The first rows were started
with `--set HB_EAR=0`, which does not reach the measuring step (the recognizer ran; its columns are unused); later rows
set it in the environment.

**Records.** `prototype/score.py` (`SPEAKER_ONSET=3`, `RISE_EVERY`, `RISE_FIRST`, `ear`'s moves), `human_bench.py`,
`prototype/a3_probe.py`; rows `runs/a2_0` (re-rendered), `runs/a3`; `runs/a3/starts_*.json`; `runs/a1/onsets_a3.json`;
`runs/b2/eval.json`. Gate green; nothing default changed.
