# d56 — the overnight run: cluster overlap, turbulence onset, consonant brain with a guard (2026-11-29 23:12 – 11-30 05:30, Opus 5.5)

**User (23:10):** "Its fleece still clicks/hisses. What are next steps?" -> "all fixes at once in a long run" -> "Go".

**Question.** Can (1) a model of how the tongue hands one fricative to the next close the hole in "its fleece" and
"sweet swans"; (2) a turbulence onset in the glottal jet remove the constant noise layer (d55) without cost; (3) the
consonant brain, retrained on top with a guard against collapsed lines, find timing the rules miss?

**Prediction.** (1) yes for s->f; (2) yes; (3) small gains on groups d54 had not settled (sib, nasal).

## 1. Cluster overlap (score.py, switches off by default)
The hole at s->f: FFHAND released the s early while XART2's back-to-front rule started the f late: ~20 ms with no narrow
channel. D56S = `SPEAKER_FFHAND=0 SPEAKER_C1LAG=0.4 SPEAKER_XART2_KF=0.2` (the s's release waits 0.4 of the f's approach;
a fricative after a fricative starts at K 0.2), fitted to the singers' s->f joins (`d56_join.py`, `d56_fit.py`).
2-6 kHz across the join at 0/+10/+20 ms: ours +4.2/+3.8/+0.1 dB, singers +1.2/+1.4/+0.7 (before: -7/-9 dB).
Held-out, 22 lines: Whisper 0.714 (= D53K), clicks the same; only m0/m1 change (m0 smooth -2.398 -> -2.439, m1 +0.005).
SPEAKER_RTT (release-to-target) rejected: it muffled the s by 11 dB.
Open: s->w "tweet": our voicing starts 10-20 ms late after the s; a refit (D56W, FR_READD) matched the singers but was
mixed held-out; not kept. Our f is weak and dark after +30 ms.

## 2. Glottal turbulence onset (v2.py: V2_GJGATE, V2_GJENV, V2_GJSUB = fp[55])
`d56_noisefit.py`. A gate alone (Re_c 1200) = glottal noise off on vowels; best trade: V2_GJGATE=1200 V2_GJSUB=0.5 (half
the noise below Re_c). Held aa floor -21.8 -> -25.3 dB here (-23.6 -> -27.5 on the 22 lines; singer -34.1).
Held-out (D56G0.5): Whisper 0.668 (vs 0.714), smooth -2.580 (vs -2.578), clicks 5 vs 2. The new clicks are bare
voiceless-stop release bursts (night all, is calm, t->w) the noise used to mask. **Not kept**: the burst model must come first.

## 3. Consonant brain with a collapse guard (`d56_cbrain.py`, lines 120-199, 80 fresh)
Score = mean clarity + 1.0 x mean of the 4 worst per-line losses re the rules. Rules: -3.4657.
25 of 32 trials ran (stopped at the run time limit twice; the 7 left: glide hold 1.18, glide tin, h). **None passed.**
Best raw means: stop_vd hold 0.85 -3.4365 (+0.029), sib hold 1.18 -3.4407 (+0.025), fric hold 1.18 -3.4526 — each with
3-4 lines losing 0.2-0.6 ("work and the weather", "close enough to touch", "like we're not scared of what is coming next").
Jitter floor (`d56_floor.py`, sib hold 1.001): per-line sd 0.025, worst-4 -0.025. So those losses are real, not chaos:
the guard is right, and d54's gains (sib 1.1, nasal 0.9 = D54K) were likely of this kind too.

## 4. Pack: renders/listen_d56/<line>_men_A_B_C.mp3
A D53K (today) | B D56S (cluster overlap) | C B + V2_GJGATE=1200 V2_GJSUB=0.5 (cleaner voice, bare bursts).
itsfleece (m0), sweetswans (sw; B = A there: no s->f), sells, moon, oldmacdonald, home, ah_held. Clicks on these 6:
A 0, B 0, C 1.

**Reading.**
(1) Confirmed for s->f; not for s->w. (2) Partly: the noise layer is the laminar glottal jet's noise, and gating it works,
but it exposes the release burst as a separate fault — the next model to build. (3) Refuted: with the guard, no consonant
timing change beats the rules on fresh lines; per-line losses are well above the judge's jitter. The rules stand.
Nothing changed as default (D53K stays; D54K and D56S await the user).
