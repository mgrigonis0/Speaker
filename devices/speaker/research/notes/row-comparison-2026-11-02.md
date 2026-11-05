# "Row, row, row your boat" — our singer vs VocalSet male singers (2026-11-02)

Why the lyrics are not understandable (user: "I had no idea what was being said"). Test line: "Row, row, row your boat,
gently down the stream" (C C C D E | E D E F G, C3). References: VocalSet 1.1 `excerpts/straight/m*_row_straight.wav`,
9 male singers (m9 sings an octave up: excluded), fetched with `tools/remote_zip.py` into `prototype/refs/` (not in git).
Ours: `prototype/sb_listen_b.py row` → `renders/sb_b_row.mp3`, durations from m1's vowel onsets (eyeballed).
Figures: `fig/row_ref_spectro.png` (m1, m4, m7), `fig/row_ours_vs_m1.png`.

## Findings (measured)
1. **Vowels far too dark: no singer's formant.** First "row" vowel, LTAS re its strongest band (singers median [IQR] vs ours):
   1–1.5 kHz −22 [−25, −21] vs −31; 2–2.5 kHz −20 [−26, −14] vs −35; **2.5–3 kHz −18 [−22, −15] vs −47**; 3–3.5 kHz
   −30 vs −42; 6–8 kHz −39 vs −52. Formants (Praat Burg, median over 0.5 s): singers F1 404–681 (median ~520), F2 ~880,
   **F3 ~2490, F4 ~2880 (clustered)**; ours 487 / 739 / 2186 / 3112: F2 and F3 ~15 % low, F3–F4 spread, no cluster.
2. **Stage B lost part of the ring:** the Story-model /a/ is 8–20 dB weaker at 1–3 kHz than the MRI /a/ it was fitted to
   (same singer lower tract; the fit matched F1–F3 frequencies, not levels; Story's epilarynx is short: narrow over ~4
   sections then widening, vs ~7 in the MRI shape). The gate's VocalSet check (LT) still runs on the MRI path, and the
   AR vowel check compares only F1–F3 frequencies: neither could see it.
3. **The vowel targets are a speaker's, not a singer's:** even the MRI /o/ is darker than the singers' "row" vowel. Our
   whole vowel calibration (S1, Story fit) targets one speaker's spoken MRI vowels (Story 2008); classically trained
   singers (VocalSet) have a formant cluster at ~2.5–3 kHz from the lower tract (narrow epilarynx, low larynx, wide
   pharynx; Sundberg).
4. **/r/ too short:** in "row row row" the singers' r is a ~0.2 s glide with F2/F3 dipping to ~1.1 / 1.6 kHz; ours is a
   ~0.08 s level dip with little formant movement (hold 70 ms + 35 ms ramps, hand-picked).
5. **Consonant noise too weak / absent at high frequencies:** singers' t, dʒ, s are broadband up to ≥ 8 kHz; ours faint.
   Ours also has level gaps where the singer stays continuous (3.6–3.75 s, 5.0–5.7 s).

## Not yet measured
Consonant durations per singer (needs segmentation), formant transitions into / out of each consonant, level of each
consonant re the vowel, "down" pitch (−93 c in ours).

## Vowel recalibration to the singers (2026-11-02/03)
- **Singers' vowel targets** (`prototype/sv_vowel_targets.py` → `renders/sv_vowel_targets.json`): VocalSet male
  `scales/straight` a e i o u, frames voiced with F0 ≤ 200 Hz within 10 dB of the loudest; Praat Burg; medians over 7–10
  singers (Hz): a 661 / 1083 / 2584 / 3227; e 537 / 1604 / 2365 / 3066; i 354 / 1916 / 2392 / 3045; o 548 / 981 / 2573 /
  3094; u 411 / 1009 / 2365 / 3012 (u F2 spread 880–1874: tracker misses, low weight). Our MRI-based vowels were
  systematically low (o F2 −27 %, u F1 −30 %, i F2 −19 %...).
- **Model change** (`articulate.LOWER`): a shared epilarynx tube on every vowel (2.8 cm = our speaker's /a/ tube; the MRI
  speaker has the tube only in /a/, singers keep it on all vowels), larynx lowering and hypopharynx widening as
  `vt_model.singer`, all three shared. Fitted (`prototype/sv_fit.py` → `renders/sv_fit.json`; old coefficients kept in
  `story_q_mri.json`): epilarynx 0.5 cm², larynx −1.2 cm, hypopharynx +45 %; cardinal vowels within 3.5 % of the singers'
  F1–F4 (u F2 −9 %, F4 +7.6 %). Vowels VocalSet does not sing: MRI formants × the singers / MRI ratios of the nearest
  cardinal vowels (ordered; F3, F4 at low weight): F1, F2 within 2 % (ah, aw F3 −7…−9 %: uncertain targets; ae at its
  length bounds, 14.9 cm).
- **Row line after:** pitch within ±15.5 cents on every note ("down" −93 → −10). First "row" vowel: formants 587 / 926 /
  2459 / 3125 (singers ~520 / 880 / 2490 / 2880); 2.5–3 kHz −47 → −29 dB (singers −18 [−22, −15]); 3–5 kHz now inside the
  singers' range. Figure `fig/row_ours_vs_m1_after_vowels.png`.
- **The ring (2.4–3.3 kHz) is still 10–25 dB weak on all vowels** (`fig/sv5_spectra.png`; gate sv_job: 20–21 of 40 bands
  outside the singers' IQR ± 3 dB, rms 14.2 dB over 1–4 kHz).
  - Not the epilarynx width (`prototype/sv_ring_scan.py`, vowels refitted per width, sung through the full singer):
    0.2 → rms 21.2 dB, 0.3 → 16.9, 0.5 → 14.2, 0.7 → 14.1 (narrower is worse in our model).
  - Not jet loss, frication noise or aspiration (a held /i/ unchanged by each switched off).
  - **Partly effort:** the same five vowels at 8 / 10 cmH₂O: rms 9.9 / 8.8 dB, bands outside 14 / 11. But our glottal NAQ
    at 5.7 (0.106) already equals the singers' loud /a/ (S2w: soft 0.154, loud 0.103), so loudness does not explain it all:
    the rest is in the tract's high-frequency losses / F3–F5 placement or the source's high-frequency content. **Next.**
