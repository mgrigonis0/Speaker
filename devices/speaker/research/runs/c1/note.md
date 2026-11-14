# c1 — the sudden cuts: what each one is (Opus 5.5, 2026-11-14 19:40-20:30; plan revision 11, decision 3)

**Question.** Session 5 heard "cuts in sound, a bit glitchy"; s5 counted sudden cuts (the 0.1-5 kHz level falling > 20 dB
within 6 ms) where the singers have almost none (women 38-50 against 3). Is each cut the recordings' room (our renders
are dry), the glottis not opening before a voiceless closure, or the voice running into the closure? Measuring only.

**Prediction** (revision 11, written before the rows): ≥ 60 % of the women's cuts at a vowel's end into a voiceless
sound or the phrase's end, with our glottis still adducted (≤ 0.05 cm²) at the cut and the pressure across the folds
falling through their offset threshold within the 6 ms; the room removes < 25 %.

**Method.** `prototype/c1_probe.py run <tag> [--women]` on the closing rows (`runs/s4c_m`, `runs/s4c_w`): s5's
detector on ours, on the singer, and on ours through the recordings' measured 100-300 Hz room tail (`room.tail`); each
phrase with a cut rendered again in memory on the bench's own path, its last synth's glottal area (min, per sample),
flow and the plan's areas read at each cut. The in-memory render equals the row's (r = 1.00000) on 39 of 40 phrases; one
(MPOL 11 p06, 1 cut) does not (r 0.13, not explained) — its reading is in the file but not trusted. The pressure across
the folds is not returned by `v2.synth`: not read.

**Reading** (`runs/c1/s4c_w_women.json`, `runs/c1/s4c_m.json`).

| | singers | ours | through the room tail | under a vowel, into a voiceless sound | elsewhere |
|---|---|---|---|---|---|
| women | 3 | **37** | 36 | **31** (84 %) | 6 |
| men | 0 | **14** | 9 | 7 | 7 (in s / k / t labels) |

At the women's 31 vowel-end cuts (medians): 10 ms before the vowel's label ends; the glottis' mean opening 0.042 cm²
over the 40 ms before and **0.038 at the cut** (≤ 0.05 in 26 of 31: adducted); its vibration (p95 − p5 of the area)
**0.088 → 0.022 cm²** from the 10 ms before to the 10 ms after; the mean flow **74 → 116 cm³/s** (the glottis begins to
open); the tract's narrowest area **0.158 cm² at the cut, 0.091 at +6 ms** — the mouth is still open. Men's 7 the same
(vibration 0.143 → 0.046, flow 82 → 125, tract 0.098 / 0.052; their adducted glottis sits at 0.066, the man's size). The
men's other 7 are inside s / k / t labels, where the tract shuts within 6 ms (0.083 → 0.012): the voice or the jet into a
closure.

**Against the prediction.** Place: holds (84 %). Glottis adducted at the cut: holds (26 of 31). The pressure part: not
read; and the closure is not what takes the voice — the tract is open at the cut. Room < 25 %: holds for the women (3 %);
the men's 36 % (5 of 14) are cuts the tail fills.

**What it says.** **Our voice stops within ~10 ms when the glottis starts to open for a voiceless consonant, with the
mouth still open.** People's voice fades through that opening (their folds keep vibrating while they part); ours only
vibrate when nearly shut — the same fold fault as a1 (the breath after a release; the voice onset) and a3 (onsets that do
not follow the breath). Not the room, not the closing path's speed (the faster closure added cuts because it brings the
opening and the closure together).

**For the decider (stop point S2):** whether the cuts wait for step 8's folds (vibration while abducted), or step 5 gets
a skill-side interim (the glottis' opening before a voiceless consonant later or slower, kind b) — and whether step 5
starts before either.

**Records.** `prototype/c1_probe.py`; `runs/c1/*.json`. Nothing in the body changed.

- Map: 04 (the folds stop at once as the glottis opens), 09 (the cuts at vowels' ends), a discovery line each.
