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
