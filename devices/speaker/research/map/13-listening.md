# 13 Listening log — what the user heard (the first measure)

Synced through: R43 (2026-11-10) — listening notes through 11-10 12:59 are in.

The user's ear is the test the whole body is judged by (CONVENTIONS: judge the whole by ear and spectrogram). Every
listening note goes here, dated, with the render, the verdict in the user's words, and what it changed. Newest last.

| Date | Render(s) | User's words | What it meant / changed |
|---|---|---|---|
| 2026-10-31/11-01 | tube engine v3 step 1 | "still pretty plastic, no body" | strict anatomy audit → full physical engine (`../notes/anatomy-audit.md`, `../notes/engine-architecture.md`) |
| 2026-11-01 | `s2a_preview.mp3` | "definitely better" | interactive folds in the network kept |
| 2026-11-01 | s2l (S2m) | "same or slightly less [kazoo], nothing worse" | closure speed ruled out as kazoo cause |
| 2026-11-01 | S2o LF-through-tract test | (listening test) | 5-6.6 kHz excess is the source; ~12 kHz the tract (S5) |
| 2026-11-02 | s2z (S2z) | "at every vowel change a rough underlayer appears" | moving-wall flow ramped across chunks (fixed) |
| 2026-11-02 | `s2z_wall` | S2 closed (user decision) | voice source accepted with carried issues |
| 2026-11-02 | `s2z_pir` vs `s2z_wall` | "sounds better; the ~3 kHz region is now audible" | piriform from MRI confirmed |
| 2026-11-02 | `s2z_stageA_mid/loud` | good; "/i/ naturally has that sound" | Stage A merged; /i/ swell brightening not a defect |
| 2026-11-02 | `sb_a_lyric_5.7` (first lyric) | vowels recognisable; words mostly unintelligible | expected without noise / bursts; geometric model (b) deferred (user) |
| 2026-11-03 | row line (old) | "I had no idea what was being said"; "row" heard as "rah", r barely heard | Phase M / G: measured control, geometric articulators |
| 2026-11-03 15:45 | `judge_geo` vs `judge_old` vs VocalSet m1 | "new body is definitely better and more understandable than the old" | geometric body kept |
| 2026-11-03 15:48 | `judge_geo` word by word | r in "row" weak; t in "boat" almost non-existent; dʒ and t in "gently" weak; s t r of "stream" hardest; m weak | consonant work prioritised |
| 2026-11-03 18:26 | rebuilt noise | "so harsh … like quickly tuning a tv antenna … static" | noise from the mean jet (5 Hz) — later found to over-correct (published 500 Hz) |
| 2026-11-03 night | jet / velum auditions | hiss "adds towards the goal" but "ungodly artifacts on each consonant … like the organs spasming"; "almost cuts in the sound plus the click" | → rtMRI kinematics (M10) |
| 2026-11-04 night | stops3 (stop organs) | "not as harsh, but not near how real consonants sound" | stop organs kept |
| 2026-11-04 | `judge_harness_kin2` | "improvement! they glide … no artifacts like there used to be" but "mostly all of the consonants have the clicks, like an unpleasant artifact" | → M12-M15 click work |
| 2026-11-04 20:28 | `diag_kin2_lp12000` / `lp8000` | 12 kHz cut "removes a bit of the click, but just the very high end"; 8 kHz cut "softens the clicks, but doesnt remove them" | click mostly below 8 kHz; HF excess only sharpens it |
| 2026-11-05 13:39 | iteration 1 (`sc_i1c1b_*`, after C1 / C3-miss; i0 heard before) | row line "almost unchanged from what I previously heard"; sells and moon "not understandable at all, have no idea what is being said" | Whisper's 0.17 / 0.25 on fresh lines are guesses, not heard words; the ear is the word measure; → layer split test (VocalTractLab: control vs physics) |
| 2026-11-05 13:43 | VocalTractLab row line (`vtl_row_full`, 11-04) vs ours | "vtl is way better, except that it says rr like hh" (its uvular German r) | a 1D tube with VTL's control carries the words: our gap is in our chain (control or our physics), not in 1D itself; Whisper ranked them the other way (0.22 vs 0.33): not a word judge |
| 2026-11-07 14:40 | our plan through VTL's physics (`vtlplan_*`) vs ours (`sc_i2c3a_*`) | "Vocal tract still cleaner and a bit more understandable" | physics = cleanliness, a little intelligibility; VTL's own plan was "way better" → most of the word gap is our movement plan |
| 2026-11-07 18:15 | plan bench R21 (`vtlplan_row` vs `vtlplan_row_hw`; moon pair) | "row is better than row hw. rowhw has these small cuts after each consonant, whereas row is continuous"; moon: "no idea what is being said" in either | R21 off, parked; the fresh-line plan is lost even on VTL physics |
| 2026-11-07 18:20 | VTL's own plan on our timing (`vtlown_moon`, `vtlown_sells`) | "Give me the moon and rhe cold night? And then she sells red wine to you?" | understood: a working plan on our timing carries the words → our plan is the fault |
| 2026-11-08 00:38 | plan bench R25 (`vtlplan_*` vs `vtlplan_*_ema`) | "row ema almost sounds a bit better, but there's a click in the str in word stream. sells ema is way more understandable now. moon ema also sounds better, but still not so understandable" | R25 kept (connected-speech gesture times default); click in "str" listed |
| 2026-11-08 01:14 | plan bench R26 (`vtlplan_*_ema` vs `_cl`) | "t on gently and str on stream has those click and artifacts still. also, the new files didnt become more understandable" | R26 off |
| 2026-11-08 01:29 | plan bench R27 (`vtlplan_row_ema` vs `_rs`) | clicks "mostly gone now" | R27 kept: smooth release default |
| 2026-11-08 12:10 | iteration-end moon through our physics (`sc_i2end_moon`) | "the moon has many artifacts on consonants" | R29: confirmed by a validated click probe (26 clicks vs singers 0.2-0.4 /s); the loudest four are velum swings (R29b) |
| 2026-11-08 12:30 | `sc_i2vpt_moon` vs `sc_i2end_moon` | "the sound sounds very nasal. i2vpt clearly has less prominent clicks" | the slow swing buys fewer clicks and costs nasal time (open vowel time 0.49 → 0.83 s): R30 centred swing `SPEAKER_VPC` |
| 2026-11-08 12:49 | `sc_i2vpc_moon` | "two remainign clicks? thers a click on every consonant" | my "two remaining" was the velum clicks only; R31: the same plan through VTL physics has a fifth of the clicks → the consonant clicks are our physics; the probe misses some the ear hears |
| 2026-11-08 17:48 | `r32_vpms_moon` (R35b: `SPEAKER_VPM=1 SPEAKER_VPS=1`; the i2end comparison file was not sent) | "not only the artifacts didnt go away, but the vowels are cutting on consonants" | measured against `r32_base_moon` (= default body): level envelope (0.1-5 kHz, 5 ms) within 2 dB at every consonant, the same dips (g 0.31 s −25 dB; n-d-dh 2.00-2.11 s −25 dB; k of "cold" 2.33-2.49 s −73 dB, near digital silence; final t), edges over the singers' p90 4 → 3 → the cuts are in the default body too, not made by VPM / VPS; `m16_edges` does not see them (only 3-4 of 28 boundaries flagged) = a measure blind to what the ear hears. VPM / VPS stay off; `sc_i2end_moon` sent for the side-by-side |
| 2026-11-08 17:51 | `sc_i2end_moon` (after `r32_vpms_moon`) | "yeah, massive clicks and, doesnt cut the vowels so much, but still a bit" | both have cuts, `r32_vpms_moon` more. Measured (12 bands 150 Hz-5 kHz, 5 ms): overall spectral change the same (median 0.86 vs 0.83 dB / 5 ms), but VPM + VPS sharpen the switch at the two nasal-oral-stop joins, n→d of "and the" 2.00 s (flux 8.2 → 10.9) and d→n of "cold night" 2.69 s (3.8 → 6.8): with the measured swing the port is still wide at the nasal's end and `VEL_SHUT` cuts it with the stop's own closing gesture. Velum at its two-patch limit: no third velum change; VPM / VPS stay off |
| 2026-11-09 02:02 | `v2_moon_cand` (R36, engine v2) vs `sc_i2end_moon` | "give me one, and then quite unintelligible. clicks not so apparent, but a bit of hissy points in places" | v2's clicks are down by ear too; the hiss is the voiced sound ~15 dB too bright at 4-12 kHz (no √f losses in v2; noise sources off change nothing); words lost after "give me" (silent seals, loose pitch). Next: v2 losses, then voice bar |
| 2026-11-09 16:53 | `v2_moon_r37` (R37: √f losses, heat conduction, wall voice) | "sounds less synthetic, less hissy, but consonants are still artifacty and not natural, and, not really clicks, but short hisses are apparent, where the consonant is not comprised of an s sound" | losses kept; the short hisses are v2's jet noise (all gone with `V2_JET=0`): every narrowing gets the teeth-obstacle law at the /s/ gain — g / d / k releases and dh are non-strident; next: the noise law per place (obstacle only where the jet meets the teeth) |
| 2026-11-09 20:37 | human bench pairs (R41): `hb_pair_JLEE_sing_05_p01` ("she's wandering"), `hb_pair_JLEE_sing_15_p01` ("to the rush of day"); the man first, then v2 on his phones / times / pitch | "shes wondering what is pretty bad. to the rush of day sounds better" | first ear check of the bench: the per-phone distance agrees (13.4 vs 9.8 dB; men 8.8 / 7.2), the recognizer does not (ours 36 % vs 12 % right) → the recognizer is not a line ranker on its own; one pair, not yet a validation |
| 2026-11-10 12:59 | `atlas_w_s_now_vs_shape` (R42: a-w-a now / best simple shape, a-s-a now / best shape) | "second asa sounded more like asa, first awa sounded a bit more like agua, the second more like awa (but still not quite)" (11-09 23:19: "Asa sounds correct") | the atlas's "a better shape passes" verdict agrees with the ear for w and s; our w is heard as a closure (agua); → R43 plan shapes (w lips, velar contact) |

## Pending
- `r32_vpms_moon` vs `sc_i2end_moon`: heard 17:51 (i2end massive clicks, fewer cuts; vpms more cuts). Open: are vpms's clicks fewer / softer?
- Iteration-end render i2end (R28, `sc_i2end_*`): moon heard (12:10, artifacts); row and sells not commented on yet.
- `sc_i2vpc_moon` (R30: 0.10 s swing centred on the old midpoint, `SPEAKER_VPT=0.10 SPEAKER_VPC=1`) — heard 12:49: a click on every consonant (nasality not commented on yet) (`sc_i2vpt_moon` heard 12:30: fewer clicks, very nasal.)
- No render has been heard with the seal (M14) — its numbers failed before listening.
- Word judge (machine) last run 2026-11-04 (K0.1 / M16, `../notes/m16-k01-vtl-edges-2026-11-04.md`): singers 1.00, ours 0.33,
  VocalTractLab 0.22 (2026-11-03: ours 0). Stage K target K-a: ≥ 0.8 × the singers.
