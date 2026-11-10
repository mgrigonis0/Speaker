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
