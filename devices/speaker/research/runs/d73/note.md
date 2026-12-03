# d73 — brain or body, per fault the user heard (2026-12-03 03:53-04:20, Opus 5.5)

Step 4 of the plan the user agreed on 2026-12-02 20:25 (licensing, speed, tempo, synced playback done; then short
tests to put each fault in the brain or the body before any body fix or long training run). User 03:53: "go".
Nothing in the voice changed. Scripts: `d73_vowels.py`, `d73_singer.py`, `d73_glides.py`, `d73_loud.py`; results in
the json files next to them; listening pair `listen/party_jaw_0.wav` vs `listen/party_jaw_1.0.wav` (not in git: wav).

**Question.** For each fault in the user's takes ("meaowsic", "pur-teh", the loud ending, the y glide, the vibrato
that "sounds amateurish"): is it the brain (what the planner commands: postures, timing, breath, pitch) or the body
(the physics turning a commanded tube into sound)?

**Prediction.** oo / ee: the body or the posture table (the user's takes measured F1 ~500-570 Hz, far from the
fitted targets); the loud ending: the brain (the same breath rule for every note); r and y: the brain's timing;
vibrato: the brain.

**Evidence.** Six measurements, one per fault:

**1. oo and ee: three readings in one unit** (F1 / F2 / F3 Hz; target = the posture table's shape through the
physics as a still tube, `v2.impulse`; command = the tube the planner commands over the vowel's middle; sound = Burg
LPC on the render; want = the men's sung vowels the targets were fitted to, d40)
| case | want | target | command | sound |
|---|---|---|---|---|
| uu held ("who", 2 s) | 343 / 1129 / 2142 | 322 / 1087 / 2055 | 322 / 1087 / 2055 | 342 / 1044 / 2061 |
| uu in "music" (0.4 s notes) | | 317 / 1093 / 2054 | 317 / 1093 / 2054 | 337 / 1051 / 2056 |
| ii held ("he") | 334 / 1961 / 2393 | 314 / 1862 / 2421 | 314 / 1862 / 2421 | 326 / 1870 / 2356 |
| ii in "party" (tongue hard / middle / soft, no flap) | | 314 / 1862 / 2421 | 314 / 1862 / 2421 | 366 / 1918-1922 / 2345 (all four) |
| uu in "music", Jaw 0.5 / 1.0 | | | 429 / 1208 / 2149; 511 / 1203 / 2240 | 441 / 1177 / 2185; **542 / 1157 / 2198** |
| ii in "party", Jaw 0.5 / 1.0 | | | 427 / 1689 / 2376; 504 / 1588 / 2403 | 444 / 1697 / 2345; **556 / 1561 / 2410** |
| Voice +-0.5, Larynx 0, Breath 12, breathy | | | | shifts of the tract's size only (uu F1 308-402) |
At the body's defaults every vowel is on its target, in command and in sound (the physics adds +10-50 Hz to F1, -40
to F2: small). The user's takes (F1 ~500 on oo, ~550 / 1700 on ee) are reproduced only by the **Jaw knob**
(SPEAKER_SINGJAW, d61): it lowers the tongue body, blade and tip by the jaw's opening on every vowel (`score._jaw`), so
a close vowel opens into its open neighbour (oo -> "ow", ee -> "eh"). The Tongue knob does not touch either.

**2. The loud ending** (level per vowel, dB re the line's median vowel, the middle 60 % of each; `d73_loud.py`)
- "dance music christmas party" on the user's own pitches (50 41 38 43 45 48 55, from his take): default -7.2 ... +1.2,
  the last ee +1.1; **with Jaw 1.0 the last ee +5.5** (12.8 dB over the lowest note).
- A real tenor (GTSinger EN-Tenor-1, 86 natural takes, 1360 vowels; statistics only) against the model (5 lines, 58
  vowels), one regression, dB ~ semitones + log2 duration + stressed + last in the line:
| | dB / semitone | dB / duration doubling | stressed | last in line |
|---|---|---|---|---|
| tenor, natural (Control_Group) | +0.41 | +0.48 | +0.53 | **-0.99** |
| tenor, asked for vibrato | +0.33 | +0.48 | +0.46 | -1.55 |
| model | +0.18 | -0.53 | -0.46 | **+0.75** |
The model's rise with pitch is not too steep (the breath rule: pressure x 2 per octave above the reference). What it
lacks is what a singer does with a line: unstressed syllables and line ends softer, long notes a little louder.

**3. The r colouring ("pur")** (F3 over vowel + r; onset = when F3 has fallen half way, as a share of the vowel)
- tenor (67 vowels before r): onset 0.37 (IQR 0.06-0.89), depth 541 Hz (336-789), F3 down to 1990 (1623-2215)
- model (heart hard dark start far party): onset 0.87 (party 0.68), depth 790 Hz, F3 down to **1573**
The model's r does not start early; it is **deeper** than the sung r (F3 400 Hz lower): its posture is the library
men's spoken r (d26: F 409 / 1098 / 1497), stronger than a singer's.

**4. The y into oo** (F2: from the y's peak to within 20 % of the oo's end)
- tenor (58 "you" / "knew" ...): 143 ms (IQR 85-222); y F2 1893, oo F2 **1365**
- model (you music few use): 183-208 ms; y F2 1730, oo F2 **1065**
The glide is ~50 ms slow, and it lands on a back oo (F2 1065) where the tenor's oo after y is fronted (1365).
Back oo + the Jaw knob's open F1 = "ow": the "meaow".

**5. Vibrato** (vowels >= 0.6 s; cents re the vowel, 0.25 s drift removed; half peak-to-trough)
| | rate Hz (IQR) | extent c | period CV | extent CV | onset s |
|---|---|---|---|---|---|
| tenor, natural | 6.1 (5.3-7.1) | 9 (6-17) | 0.37 | 0.50 | 0.18 |
| tenor, asked for vibrato (labelled) | **5.9 (5.9-6.25)** | **58 (44-72)** | **0.15** | **0.25** | 0.19 |
| model (default depth 18 c) | 6.5 (**5.7-8.3**) | 19 (**10-36**) | 0.25 | 0.42 | 0.15 |
The model's vibrato is a noise-driven resonator (`vibrato2`: Q 2.8, 30 % sine) with a lognormal depth per note (sd
0.6): its rate wanders (to 8 Hz) and its depth jumps note to note. A trained vibrato is steady in rate (period CV
0.15) and depth (0.25); the model sits between the tenor's natural wobble and his vibrato, with the irregularity of the
first and the depth of neither: the "amateurish" sound. (The model's sample is small: 8 vowels.)

**Mechanism.**
- oo / ee: the Jaw knob's rule (d61) moves the whole tongue with the jaw on every vowel. Singers open the jaw and
  keep the tongue's height on close vowels (the tongue rises inside the opened jaw); the rule lacks that compensation.
  Brain (a control rule), not body: the body sounds every commanded shape as its tube.
- The loud ending: the Jaw rule opens the last ee (+4 dB), and no phrase rule softens a line's last, unstressed
  syllable (singer -1 to -1.5 dB; model +0.75). Brain.
- "pur": the r posture is the spoken-library r, deeper than a sung one. Brain (its target).
- "meaow": a slow y and a back oo after it, then the Jaw knob. Brain (timing and the vowel's context).
- Vibrato: the pitch command's design. Brain.

**Tunnel check.**
1. Each fault was measured on the knob settings the user could have used, not only the defaults: the Jaw knob was
   found that way. His exact knob settings are not known (asked).
2. The physics' share was measured separately (command vs sound): small everywhere (F1 +10-50 Hz).
3. Other close vowels (ih, uh) and other glides (w) take the same Jaw rule and glide timing: not measured here.
4. Every line with a close vowel and the Jaw knob up; every line end; every r; every held note's vibrato.
5. The user hears the Jaw pair (party_jaw_0 vs party_jaw_1.0) and says whether it is his "teh" and "meaow".

**Reading.** Prediction half wrong: the vowels are not the body's or the posture table's (on target at the defaults,
command and sound agreeing); they open with the **Jaw knob**. Every fault is the brain's: the Jaw rule without tongue
compensation, no phrase-level dynamics, a deep spoken r, a slow y onto a back oo, an irregular vibrato. **No body fix
is needed before training** (step 5 empty on this evidence). The long brain runs get their targets: jaw-tongue
compensation, line dynamics (stress, line end, duration), the r's depth, glide timing and the oo after y, a steady
vibrato, plus the overall quality the user asked for (2026-12-02 20:27: "if a run is long, I expect quality
improvement overall").

**Heard.** Pending: the Jaw pair (`listen/party_jaw_0.wav`, `listen/party_jaw_1.0.wav`).

**Trace.** Not traced per sample: formants of still tubes (`v2.impulse`), Burg tracks of renders and of the tenor,
pitch from pitch_ac; the jaw rule read in `score._jaw`.
