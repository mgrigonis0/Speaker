# M5 — stop release from the audio, and the closure voice bar (2026-11-03 night)

_Option A of `physics-hiss-burst-2026-11-03.md` §7 (derivable parts only). Measurement and a source search; **no model
change, no new model number**. Code: `prototype/m5_release_reference.py`; data `renders/m5_release_reference.json`._

## 1. What was measured and how
Real: NUS-48E men, sung, voiceless stops p t k before a vowel (CV, after a pause or consonant), files that passed the M4
alignment gate (label clock fixed). Ours: the row line render (`/tmp/probe_row_geo.pkl`, same code).
The first release measure (`probe_consonants.py`, ±10 ms around the label end) was contaminated by the vowel onset. Plots of
eight random real /t/ tokens (HF 1 ms envelope against the 80–500 Hz envelope) showed why: **the hand labels do not place
the burst**. In many tokens the HF burst sits 20–40 ms before the labelled start of the /t/, in others voicing is already
running through the whole label. So the release is searched in the audio: largest 3 ms rise of the >1 kHz envelope
(≥ 15 dB, post-rise 5 ms mean ≥ 12 dB over the pre-rise 10 ms median) anywhere in [label start − 70 ms, label end + 10 ms].
Rise time = 10 % → 90 % of the peak amplitude over the 1 ms envelope (2 ms window); duration = release → 10 dB under the
peak (cap 40 ms); level = envelope peak (>1 kHz) re the following vowel's middle-50 % rms (Massey's convention, but a
high-passed 2 ms peak: hand-picked, not the same instrument). Hand-picked conventions: 1 kHz, 2 / 1 ms, ±70 ms, 15 dB /
12 dB, 25 ms. Time resolution is 1–2 ms, so rise times near 1 ms are at the instrument floor.

## 2. Result: real men, sung, CV (median [IQR])
| ph | tokens | release found | rise ms | duration ms | level re vowel rms dB | voice already running at release |
|---|---|---|---|---|---|---|
| t | 213 | 73 (34 %) | 9 [1–19] | 32 [13–51] | −8.9 [−13.3…−5.9] | 26 % |
| k | 84 | 37 (44 %) | 3 [1–9] | 13 [6–22] | −8.5 [−11.3…−3.5] | 22 % |
| p | 11 | 6 (55 %) | 10 [3–21] | 22 [10–54] | −6.7 [−12.7…−1.4] | 33 % |

**Only a third to a half of the tokens show a ≥ 15 dB step**: the others have a closure floor (breath, leak, voice bar) too
high, or no distinct burst. The found set is biased to clear releases. Median release time vs the label start −13 ms (t),
−7 ms (k): the burst is at or before the label start, not at its end.

## 3. Ours vs real
Two stops of our line are usable (no noise source, so only the acoustic transient exists):
- "boat" /t/ (VC, word-final, vowel before): release found 2.9 ms after the event end (as it should be), rise 19 ms
  (real t IQR 1–19), duration 24 ms (IQR 13–51), **level −24.7 dB (real t −8.9, IQR −13…−6): ~12–16 dB low**.
- "row-boat" /b/ (CV): rise 10 ms, level −11.4; real b not measured (voiced stops carry voice in the closure; the step rule
  does not separate them).
The other stops in the line are in clusters (n-t, s-t, d-ʒ) or follow noise-free fricatives; the finder either fails or
catches the neighbouring sound; not used.
**Reading (indication, n = 1–2, not like-for-like: ours is word-final VC, real is CV):** the opening *speed* is not what
is wrong: our rise time lies inside the real IQR, so the hypothesis "our stops open ~4× too slow" (physics note §2) is not
supported by this measure and **no timing constant (CV_TRANS etc.) is changed**. The ~12–16 dB level deficit is what is
left. The part of a real release above that transient is turbulent noise at the constriction, which is the part that cannot
be derived from what was read (physics note §3, options A / B). Nothing to rerun in the gate: no audio changed.

## 4. Closure voice bar: tissue transmission data
Searched: neck / cheek / wall transmission of sound during closure. **No measured attenuation (dB vs frequency) through
neck or cheek tissue was found.** Read:
- Fujimura & Lindquist 1971 (JASA 49): sweep-tone through a throat vibrator, microphone at the lips. No tissue-radiation
  figure. Useful: bilabial-stop first resonance ≈ 189–204 Hz, bandwidth 62–73 Hz (Table II, male, avg of 3); text: stop
  F2 level ≈ 25 dB under the vowel's; wall contribution ~70 Hz to F1 bandwidth for a neutral vowel (House & Stevens,
  quoted); wall described as a "highly dissipative mass". (Read via a summarising tool; numbers to check against the PDF.)
- Czech silicone-wall rig (engmechx.it.cas.cz 2020/424) and ICVPB 2024 hard-wall rig: no transmission figure; they say the
  rig's wall mass / damping is lower than human soft tissue.
- **Dang, Wei, Honda & Nakai 2016 (JASA 139(1))** — the lead: *nostril-radiated sound is an important source of voice bars*
  in voiced stops, and the velum is not an on/off switch (MRI + intraoral / intranasal pressure + wall-vibration recordings
  + a two-layer diaphragm model of the velum). Quoted figures (abstract-level, via a summariser): spectral attenuation
  through the velum ≈ 20 dB below 1 kHz and slightly > 30 dB near 2.5 kHz (intranasal / intraoral ratio); velum model
  m = 2.95 g, Rm = 61.96 dyn·s/cm (Table II).
**What this changes for the body:** in our score the velum port is exactly zero for every oral stop (`score.py`: `vp` only
for nasals, `PT_VPC = 1e-6` otherwise), so no voice bar can reach the nose, while real closures of b / d / g sit −18…−27 dB
re the vowel (M4) and ours −41…−55. The nose and its sinuses are already in the network. A velum that transmits (a
compliant wall with the Dang parameters) is the **derivable candidate** for the closure
voice bar, instead of the unattenuated wall radiation we rejected. It is a model change and is **not made**: it needs the
paper read in full, the velum parameters declared (published: Dang Table II), and the user's go.

## 5. Declared numbers
Nothing here sets a model number. Measurement conventions in §1 are hand-picked and apply to the measurement only.

## 6. Limits
Hand labels; found-set bias (34–55 %); 2 usable tokens of ours; ours VC vs real CV; summariser-read sources (not checked
against PDFs); envelope floor 1–2 ms; the 80–500 Hz "voice already running" flag is a convention.

## 7. Correction after reading Dang 2016 (full PDF, via a summarising tool, same night)
"A study on transvelar coupling for non-nasalized sounds", JASA 139(1):441-454. The mechanism is **velar vibration** (a core
mechanism; strongest accelerometer peak ~160 Hz), **not an air leak**: leakage appeared only in one of three subjects (S3) and
**no residual port area is reported**, so the "small leak area" idea in §4 has no support. Nose vs wall: from the authors' 1993
data, 76 % of word-initial stop voice bars were stronger at the nostrils, 69 % of word-medial ones stronger at the laryngeal
wall (no dB comparison for voice bars). So the velum can cover word-initial voiced stops, not the medial ones (most stops in
singing): the laryngeal-wall path has no data yet. Published velum model, Table II: m 2.95 g, Km 2.38e4 dyn/cm, Rm 61.96 dyn.s/cm,
area 8.77 cm2 (S1; S2 8.20, S3 9.33), thickness 0.634 cm; Table III Ca 4.15e-4, Ra 8.96, Ca' 4.78e5 (exponent looks like a typo
for e-4), Ra' 0.90. The text gives Km in different units from Table II. Measured attenuation through the velum ~20 dB below
1 kHz, just over 30 dB near 2.5 kHz. Check all numbers against the PDF before use. Not built; needs the user's go.

## 8. Why the velum is NOT built yet (conventions check, 2026-11-03 22:10)
User: "yes, if it is not against our conventions". Checked: building needs every number declared at birth (published = read).
A second pass over Dang 2016 (still through a summariser: the shell cannot reach the JAIST host, 403) shows the published
numbers cannot be declared honestly yet:
- **Table II is internally inconsistent:** La printed 3.43e-2, but the paper's own definition L'a = m/A gives 0.336 (10x off);
  m/A^2 = 0.038 is close to 3.43e-2, so the label or the formula is wrong; Km is dyn/cm in the table, dyn/cm^2 in the text; the
  acoustic units (dyn s^2/cm^3, cm^3/dyn) are not the network's (cm^5). A 10x error in the velum mass is the whole result.
- **La, Ca, Ra, Ca', Ra' (Table III) are fitted values** (Ra to the /i/ oral-nasal difference below 1 kHz, Ca' and Ra' to the
  2.5 kHz peak, then refined against three subjects' recordings by analysis-by-synthesis): calibration constants of that
  paper, fitted on three subjects, not measured material properties. Using them is convention class (c) only if validated on
  data they were not fitted to.
- **Topology not confirmed:** a T-shaped RLC in a transmission line, series vs shunt placement unclear from the text; our
  network has no element joining two sections through a mass-spring-damper (a new element type in both `phys_tract.simulate`
  and `phys_glottis.simulate_bcm_chunk`).
Needed before building: the PDF itself (open access, JAIST `dspace02.jaist.ac.jp/dspace/bitstream/10119/13706/4/22290.pdf`,
the user downloads and attaches it): Eqs. 1-3, Tables I-III, Fig. 2 / the circuit figure. Then: declare the numbers, add the
element, check the closure level against the M4 b / d / g reference (-18...-27 dB) by spectrogram, run the gate.
