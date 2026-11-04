# M10 — consonant kinematics: real tissue vs our articulators (2026-11-04)

## Data obtained
- **USC 75-Speaker Speech MRI database** (Lim et al. 2021, Sci Data; figshare 13725546, open): mid-sagittal rtMRI
  83 fps, 2.4 mm pixels, with denoised audio; 35 men; VCV lists (aCa / uCu / iCi for p t k b d g, th s sh m n l, f v r h w y).
  Downloaded here (by HTTP range, `remotezip`): men sub004, sub006, sub009, vcv1-3 rep 1, to /home/claude/data/usc75.
  Scanner-noise residue makes the audio unusable for fine acoustics (HF floor fluctuates); the images are usable.
- Ostry & Munhall 1985 (ultrasound, 3 men): tongue DORSUM movements 6-9 mm, peak velocity 50-90 mm/s.
- Tongue tip numbers in mm/s not found in an open source yet.

## Look at the images (sub009 "aataa", frames 36 ms apart, `fig/m10_rtmri_aataa_sub009.png`)
The /t/ closure is made by the **jaw and the whole tongue rising together**; the tongue-palate gap in /a/ is about
6 pixels (~1.4 cm) and closes over about 3 frames (~100 ms): ~15 cm/s on average.

## Ours (row line, chunk-to-chunk, score.build)
- Tongue tip travel per consonant up to **4.9 cm**, peak **~200-240 cm/s** (gently / down / the / stream); /t/ of "boat"
  1.5 cm, 78 cm/s. Tongue body up to 108 cm/s at vowel changes. Real: ~1-1.5 cm, ~15-25 cm/s (tip, image estimate),
  dorsum 5-9 cm/s (Ostry & Munhall).
- Why: the consonant gesture lasts CV_TRANS = 35 ms (real closing ~100 ms), and several vowel targets park the tip at a
  floor value (y = 2.10 for aa, eh, oo, ah, aw) far below where a real tip rests, so every alveolar consonant from those
  vowels is a ~5 cm jump. No jaw: the tongue alone travels what jaw + tongue share in a real mouth.
- Reading: the "organs spasming" the user hears is, literally, articulators moving ~10x faster and up to ~4x further
  than tissue does. Not fixed yet.

## M11 — measured kinematics and the change built (2026-11-04, `prototype/m11_rtmri_kinematics.py`, `renders/m11_rtmri_kinematics.json`)
Method: surface edge along fixed image columns (mid-oral, back, lips) per subject, half-way intensity threshold, sub-pixel,
3-frame smoothing, jumps > 0.5 cm / frame masked (conventions, measurement only). 3 men (sub004 / 006 / 009), vcv1-3.
- All movements: amplitude median 1.0-2.3 cm, peak speed median 9-24 cm/s (p75 up to ~58), 10-90 % time 0.1-0.4 s.
- Into / out of a full constriction (gap < 0.3 cm): closing 1.6 cm, **96 ms 10-90 %** [48-447], 23 cm/s [11-45];
  opening 1.7 cm, **120 ms** [48-312], 19 cm/s [12-44]. Read speech, not singing (declared).
Built in `score.py` (`SPEAKER_KIN`, default ON):
- gesture times = measured / 0.507 (min-jerk 10-90 fraction): 0.189 s closing, 0.237 s opening, glides included
  (replaces hand-picked CV_TRANS 0.035 / GLIDE_TR 0.04 as gesture times);
- in a cluster a gesture starts no earlier than the previous consonant's hold end (floor CV_TRANS), so s keeps its groove
  before t;
- overlays in a fixed order (closures last, then onset time) instead of weakest-first (that order flip jumped the tip
  186 cm/s at t -> r); lip aperture: the narrowest request wins;
- contact anchored on the singers' closure times: the gesture share at which the closure first closes is found by
  bisection on the geometry, and the paths are shifted so contact = t_on and release = t_off (no new number;
  `A_CONTACT` = the network's closed area 0.01 cm^2).
Result: tip peak 240 -> 42 cm/s (p95 30), all closures close inside the score spans; row line HF impulses 8 -> 7;
gate 23 / 11 / 6 unchanged in count, **lyric clicks 89 -> 45, lyric snap 11.4 -> 9.3, lyric pitch 14.6 -> 13.6 cents,
vowel worst error 9.4 -> 9.1 %**. Harness "dur" now reads the longer transitions (the measure takes our token window from
the score): not comparable with before. Not yet listened to. Still no jaw; vowel tip rests unchanged (the Ruthven-posture
conditional mean keeps /a/ tip low too, so the rest position is not the fit's fault alone).

## M12 — what the remaining clicks are (2026-11-04, measurement)
User on kin2: "mostly all of the consonants have the clicks, like an unpleasant artifact". All strong HF impulses of kin2
sit at stop releases and stay with the jet source off (they are the release transient of the body). Shape vs real
(NUS men sung, releases found by M5, 2-12 ms window after release, > 2 kHz): **real releases keep going after the
transient** - the first 4 ms hold 19-44 % of the window's energy (b .32, d .34, t .19, p .44, k .20, g .33), kurtosis
2.5-6; **ours 61-73 %** (b .67, t .73, d .61, t of "stream" .63), kurtosis up to 11.7: a bare transient with little
frication / aspiration behind it = a click.
Tried (OFF, not kept): faster jet-speed state `SPEAKER_JETFC` 40 / 500 Hz: helps the voiceless /t/ (share .73 -> .46 /
.04, the 500 Hz one overshoots) but not b / d, and the pitch snap p99 rises 15 -> 24. Open: why voiced releases make no
post-release noise (pressure behind the closure, flow, jet gate) - probe the network at the d release next.

## M13 — inside the network at the releases (2026-11-04, `singer.PROBE`, chunk-end snapshots)
- During every "closed" stop, 40-120 cm^3/s still flows through the constriction boundary (b 110-120, d 51-57, t 62-64,
  floor A_CLOSED 0.01 cm^2): the closure is a 1.1 mm hole for the 1D solver; the pressure behind voiced stops stays at
  2-3 cmH2O (lung 5.7) and the release has little to release.
- Test (OFF, `SPEAKER_SEAL=1`): interior floor 1e-4 (geometry floor 1e-3 still applies), last section kept at 0.01 for
  the lip radiation: the through-flow only fell to 36-60 cm^3/s (it is mostly the oscillating acoustic flow through the
  inertance, which a smaller hole barely stops), pressure spikes up to 304 cmH2O, clicks 7 -> 10. Not kept.
- Reading: a closure in the body is a CONTACT (zero area, tissue against tissue), which the 1D tube cannot represent with
  a small area. Needed: a contact element at the boundary (flow blocked when the walls touch, released continuously as
  they part), the way the fold contact is modelled; then the pressure builds and the release is a real burst.
