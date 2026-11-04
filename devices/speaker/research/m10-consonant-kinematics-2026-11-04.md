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
