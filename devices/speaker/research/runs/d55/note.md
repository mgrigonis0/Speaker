# d55 — the noise layer under every render (2026-11-29 15:16-, Opus 5.5)

**User (15:16):** "I want to address the underlying layer of noise, why is it there (I mean in all cases all the time)".
Also: "sweet swans swim in sweet wine" heard as "tweet twine" in both A and B (d54); d54 B "slightly better, no big change".

**Question.** What is the constant noise layer, and which part of the model makes it?

**Prediction.** It is the glottal noise source running through every voiced sound.

## 1. Measured (`d55_noise.py files`): voiced frames (periodic, loud), 2048-sample frames
| | HNR (Boersma) | between the harmonics, 0-4 kHz | 4-8k | 8-12k | 12-16k | 16-20k (re 0-4 kHz) | rests |
|---|---|---|---|---|---|---|---|
| ours D53K, 22 lines | 21.4 dB | -23.6 dB | -36.9 | -45.5 | -61.9 | -58.9 | -58.4 |
| GTSinger tenor, 40 phrases | 26.5 | -34.1 | -31.4 | -41.7 | -53.6 | -61.0 | -45.0 (room) |
Our floor between the low harmonics is ~10 dB over the singer's, while our 4-16 kHz is 4-8 dB under his: the noise sits
in the band where his voice is clean, and his brightness up high is missing. Rests are quiet (his are room noise).
(d50 had vowel HNR 24.7 vs men 24.3 by another measure; on this one the gap is 5 dB.)

## 2. Which source (`d55_noise.py probe`, probe 2): held aa at C3, 2.5 s
| setting | HNR | between harmonics |
|---|---|---|
| default | 20.1 | -21.8 |
| glottal noise off (V2_GJET 0, V2_ASP 0) = jet gain 0 = laminar gate 1200 | 21.9 | -28.2 |
| no noise, no flutter / no jitter | 22.6 / 22.0 | -28.8 / -28.9 |
| no noise, no vibrato | 28.9 | -33.6 |
| no noise, steady pitch (no vibrato, flutter, jitter) | 36.9 | -35.7 |
| noise on, steady pitch | 24.8 | -24.3 |
Two parts: (a) the glottal jet's turbulence noise (V2_GJET = 1, "no Re threshold"): ~6-11 dB of the floor. The vowel
jet's Reynolds number stays under the critical 1200 (Re max 650-1050, d34) — by LeTalker's law it is laminar and makes no
turbulence there; the default makes it anyway. (b) The pitch's own irregularity (the noise-driven vibrato, SPEAKER_VIB 2):
~5-7 dB; flutter and jitter ~0.5 dB.

## 3. The laminar gate as it exists (V2_GJGATE 1200, d51), 22 lines (D55G) — a probe, not a fix
Between-harmonic floor -23.6 -> -32.4 (singer -34.1), HNR 21.4 -> 23.2; Whisper 0.714 -> 0.680, smooth -0.028 (5 / 4),
clicks 2 -> 15: the gate switches the noise on and off where Re crosses 1200 (consonant edges, h). The turbulence's onset
needs to be a smooth transition (as the flow's turbulence grows over a range of Re), not a switch.

**Reading (so far).** The constant layer is real and measurable: noise between the low harmonics ~10 dB above the
singer's, from the glottal noise running at laminar flows, plus a wobblier pitch than his. Open: a turbulence onset over
a Re range (laminar vowels, turbulent h / aspiration, no switching), and why our 4-16 kHz is darker than his (the voice
pulse's closure, not noise). Nothing changed. Listening: `renders/listen_d55/ah_held_A_B_C.mp3` (A default | B glottal
noise laminar below Re 1200 | C no noise, steady pitch), `{moon,sells,mary}_men_A_B.mp3` (A D53K | B the gate).
