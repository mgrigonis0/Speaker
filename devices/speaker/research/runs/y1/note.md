# y1 — step 1 of `plan-2026-11-11.md`: yardsticks (opened 2026-11-11, no body change)

**Question.** Can event measures, each reading one thing the ear already named (cuts / clicks, stops, glides,
fricatives, pitch, spectral balance), find the faults the user heard in sessions 1-2 where he heard them, and agree
with his session 2 pairs on aspiration 9×? (Then: 1b a woman's body by anatomy on the NUS women; 1c the fast phrases
from typed text, own timing, tracked only.)

**Ground truth** (`research/listening/events.json`, written before any measure ran): 48 events located to phones of
the man's labels (stop 13, cut 10, pitch 8, fricative 6, balance 6, glide/nasal 5), 6 named but not locatable
(e.g. "next → nest": the man's labels have no k), and the 6 asp9-vs-1× pairs (ear: asp9 5, same 1, 1× 0).

**How a measure flags** (decided before the reading). Every measure gives, per token, ours − the same man at the
same timing. The tolerance is not hand-picked: it is the spread between men — for each phone, the same quantity
measured on the other men singing the same song (NUS pairs per song, `human_bench.PAIRS`), its |man − man| p75 over all
tokens of that phone (pooled by class when a phone has under 8 pairs). A token is flagged when |ours − man| exceeds it.
An event is flagged when any of its tokens is (phrase-level events: when the phrase's measure is beyond the men's p75
for phrases). Per measure two numbers: **hit rate** on its named events (plan: ≥ 75 %) and **flag rate on all other
tokens of the same phones** in the same renders — a measure that flags everything passes the hit rate and tells
nothing, so the hit rate is read beside it (guard added here, not a plan threshold).

**Pairs test.** For each of the 6 asp9 pairs, the measure's summed |ours − man| over its tokens in the phrase; it
"prefers" the version with the smaller sum (ties within 2 % = same). Plan: asp9 in ≥ 5 of 6.

**Prediction (before).**
- Stop measure (closing / hold / release 3-8 kHz, hold voicing 0.1-1 kHz, burst centroid) and cut measure hit ≥ 75 %
  of their events: session 1-2 complaints were made on renders the stop-edge table already calls off by 15-80 dB.
- Fricative measure ≥ 75 %; glide measure: w yes (largest bench gap), l "hiss" and nasal "muffled" uncertain → 60-80 %.
- Pitch: ≥ 75 % (29 % of vowels > 50 cents), but its false-flag rate will be high too (> 30 %): pitch error is
  everywhere, the ear named it only where it was worst.
- Balance (muffled): phrase-level, ≥ 75 % but with little contrast, since "muffled" is said of nearly every phrase.
- Pairs: stop and cut measures prefer asp9 in ≥ 5 of 6; **pitch, glide and balance will not** (aspiration does not
  touch them: expect 2-4 of 6, a coin). If so, the pairs criterion fits only the measures aspiration reaches — that
  is reported, not decided here (stop point S5 if it blocks the step).

**Change made before reading (declared).** With a p75 tolerance per feature and "any feature beyond", the other man was
flagged on more than half of his tokens, which makes every measure look sensitive. The rule became: each feature in the
men's median spread, a token scored by its worst feature, flagged above the p75 of the men's own scores (the other man
is flagged on 25 % by construction; `tol.json`: thresholds stop 4.4, fric 3.6, glide 2.6, cut 2.7, pitch 4.7). The
pairs test first used the worst feature too, against this note ("summed |ours − man|"): fixed to the sum over features
before the pairs were read as a result.

**Reading (2026-11-11 01:25; `yardsticks.py`, `check.json`, `valid.txt`). Step 1a fails its pass criteria; stop point S2.**

| family | events | hit | unnamed tokens flagged | named vs unnamed (AUC) | asp9 preferred (of 6) |
|---|---|---|---|---|---|
| stop | 23 | 74 % | 83 % | 0.46 | 1 |
| fric | 11 | 91 % | 93 % | 0.40 | 2 |
| glide / nasal | 10 | 100 % | 69 % | **0.69** | 0 |
| cut | 15 | 100 % | 71 % (phrases 98 %) | 0.51 | 2 |
| pitch | 12 | 25 % | 25 % (phrases 15 %) | 0.56 | 0 |
| balance | 9 | 100 % | phrases 83 % | — | 3 |

- **The hit rates mean little:** ours is beyond the men on 70-93 % of all stop, fricative, glide and cut tokens, named or
  not. The ear names only some of what is off, and the measures cannot tell which (AUC 0.40-0.56; chance 0.5). Only the
  glide measure ranks named above unnamed (0.69: the w's).
- **Pairs: no measure meets ≥ 5 of 6** (prediction: stop and cut would; **missed**). Most pairs come out "same":
  asp9 and 1× differ only at the few p t k and in breath noise, and two of the six phrases have no fricative at all.
  The ear's notes on these pairs speak of "less muffled" / "more natural" (p02, p06, p08, p12): what it preferred is
  probably the breath in the vowels, which the balance measure sees only partly (3 of 6, 1 against).
- **Known damage on the man's own recordings** (8 fast phrases): a 1 ms click at every consonant → cut flags 74 %;
  the stop bursts removed above 2.5 kHz → stop flags **40 %** (weak: the release window and its features do not isolate
  the burst); a 3 kHz low-pass → balance 100 %, fricatives 60 %.
- Pitch: 0 of 3 named vowels flagged (they are within the men's intonation spread once the other man's key is
  removed), phrase level 33 % vs 15 %: the "wrong notes" are not where this measure looks, or the men's own intonation
  spread is wider than what the ear forgives in ours.

**What this says (for Fable, S2).** Event measures of this kind do not locate what the ear names, because nearly
everything we make is outside the men's range; they can still say *how far* a class is off (the stop and fricative
features above give the size and sign: d hold voicing −16 dB, fricative level −19 → −10 dB with asp9, hold 3-8 kHz
−13 dB). The plan's two criteria assume a measure can pick the named events out of the rest; on today's renders
that is not possible, and the asp9 pairs differ too little in most measured tokens to test it. Options as I see them,
not decided: (a) use the measures as per-class gap sizes (like the stop-edge table) and leave keep / drop to the ear;
(b) replace the pairs criterion with identification tests (a-C-a, pick the sound), as the plan's answer to question 1
already suggests; (c) re-run the check when the stops and glides are closer, where named and unnamed might separate.
Steps 1b (women) and 1c (typed text) do not depend on this and are not started.

**Decision (Fable, S2, 2026-11-11 01:15): `plan-2026-11-11.md` revision 1.** Both 1a criteria withdrawn as ill-posed
(the notes name some faults, not all: unnamed ≠ good; the asp9 pairs differ only where few features look). The
yardsticks become a gap table validated by known damage (≥ 80 % touched, ≤ 30 % untouched), with three fixes: breath
after the release, burst as rise over the hold, pitch against the man's own track. Extra reading for it (existing
renders, the 6 pairs): asp9 moved the p t k breath after the release −8.7 → −3.5 dB re the man and the vowels' 8-12 kHz
band 4-14 dB toward him in 4 of 5 preferred pairs; 3-5 kHz unchanged — a lead for P1 / P2, post hoc.

- Map: `map/12-measures.md` discovery log (2026-11-11 line); overview none, because no part of the body changed.

---

## y1b — revision 1 carried out (Opus, 2026-11-11 01:20-02:00)

**Done:** the yardsticks rewritten as a gap table (`prototype/yardsticks.py`), validated by known damage on the men's own
recordings (`prototype/yardsticks_valid.py`, 64 phrases, `valid.json`), the baseline's table (`runs/s1_c2_asp9/yard.json`,
`yard_fast.json`), and every answered pair logged against every feature (`listening/agreement.json`).

**Found while validating (measurement bugs, fixed):** the frame times were shifted 4 ms late, so a frame stamped at a
stop's start read the vowel before it (closing hiss 45 % → 89 % seen); the burst detector took the largest level and
landed on the next vowel's onset (median 0.92 of the label, up to 1.32) — replaced by stage 1's rule (first 15 dB rise
above the minimum so far); the breath window ended at the label's end, a median 5 ms after the burst — now 10-40 ms
after it (breath 30 % → 93 %); the click crest smeared a 1 ms click over 8 ms frames — now 1 ms (80 % → 92 %).

**Known-damage test (pass: ≥ 80 % of touched tokens, ≤ 30 % of untouched):** 19 of 21 checks pass.
Kept: stop closing 89 %, hold voicing 91 %, breath 93 %; fricative level 100 %, colour 81 %, voicing 100 %; glide depth
100 % (filled in and silenced), hiss 95 %; cut jump 98 %, dip 90 %, crest 92 %; pitch offset 100 %, wobble 84 %; balance
1-2, 3-5, 5-8, 8-12 kHz 98-100 %. Untouched tokens: 0 % everywhere.
Dropped: burst level and burst rise (a removed burst seen 58-59 % after three detector fixes: with the burst gone the
detector reads the vowel's onset — a burst measure needs to know where the vowel starts; for step 4); the hold's
3-8 kHz level (77 %: two men's holds differ by 12.6 dB; dead holds are covered by cut dip); burst colour, fricative
peak, glide colours (no damage test). Reported but not validated: balance 0.5-1 kHz (79.7 %) and 2-3 kHz (38 %).
Two damages added beyond revision 1's list: a 10 ms cut, and a w made silent (the session 2 complaint; "filled in" is
the opposite direction).

**The gap table of the baseline** (`s1_c2_asp9`, 64 phrases; ours − man, median; share beyond the men's p75):

| | feature | median | beyond |
|---|---|---|---|
| stop | closing (3-8 kHz) | −10.5 dB | 64 % |
| | hold voicing (0.1-1 kHz) | **−18.7** | 70 % |
| | breath after the release | −2.1 | 70 % |
| fricative | level | −6.3 | **80 %** |
| | voicing | −7.5 | 70 % |
| glide/nasal | depth re the vowels | −0.7 | 37 % |
| cut | deepest level | −5.5 | 57 % |
| pitch | offset (\|.\| median 20 cents) | −17 cents | 27 % > 50 |
| balance | 0.5-1 / 1-2 / 3-5 / 8-12 kHz | +3.6 / +3.1 / −1.5 / −1.3 | 58 / 52 / 27 / 20 % |

By phone (where the ear's notes sit): **w depth −29.5 dB** (88 % beyond: "w is just silent"); **f level −35 dB**,
z −16, s −10, hh **+18** (ours louder at 9×); t closing −22; p and k hold voicing −23 (dead holds), their breath
+8 / +9 (louder than the men at 9×); d hold voicing −7.5, b −8.7. Glides other than w and nasals: within the men.

**Pairs log (sessions 1-2, 21 pairs):** no feature yet differs on 12 pairs. Best so far: stop closing 5 of 6,
cut jump 8 of 11, glide depth 5 of 7; worst: cut crest 4 of 12, stop breath 6 of 13. Nothing decides alone.

**Step 1a closes on revision 1's criteria:** every kept feature passes the damage test, the dropped ones have a line
why, the table exists (fast and full). Next: 1b.
