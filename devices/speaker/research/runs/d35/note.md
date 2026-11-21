# d35 — the pitch wobble (the user's ear, 2026-11-21 12:45)

**Question.** The user hears a jumpy pitch wobble in male lines (n5 "I love you…", "Mary had a little lamb"), worse as
notes rise; women "a womanly man"; "Amazing" -> "mazing".

**Prediction.** The wobble is the in-vowel pitch (the ear's corrections).

**Reading.** Wrong. `d35_wobble.py` (ours) / `d35_wobble_men.py` (NUS / GTS sung vowels, same tracker):
- inside vowels ours is *steadier* than the singers (detrended sd 9.5 vs men 20.4 / women 18.4 cents);
- **at every voiceless consonant our pitch dives**: the F0 change over the last 40 ms before the consonant, median
  hh -305, f -265, s -168, t -162, p -133, k -91 cents (men, all consonants: median -13, 10th percentile -105);
  voiced consonants -30..+30;
- **in a voiced closure the folds jump up**: "a da" +370 cents during the d (`scratch/d35_fall.py`).
Both are the fold-tract coupling of d34 (the folds follow the vowel's falling F1 into the closure, then lock
above it): with the diagnostic decoupling (V2_DIAG=2: the folds feel only the slow supraglottal pressure) the dives
halve (t -172 -> -89, p -200 -> -121) and the d's jump vanishes (+370 -> +19). Our supraglottal pressure swings
18 cmH2O peak-to-peak at the glottis during a vowel at 5.6 cmH2O lung pressure (new trace columns Ps, Pt, flow).
A wider epilarynx (0.5 / 0.8 cm^2) does not remove either.
- `V2_CTV` (new, off): the cricothyroid stiffening the folds with a voiceless abduction (Loefqvist et al. 1989):
  falls -74 -> -64 cents only (the dive starts before the abduction).

**So.** One cause behind the high-note pitch errors (d34), the jumps and the wobble at consonants: the coupling is too
strong. Next: find why our supraglottal pressure is so large (a numerical or physical glottis-tract junction effect vs
the published in-vivo ripple) and fix it at the cause.

## Part 2 — the run (2026-11-21 16:00-)

**The posterior leak (measured DC flow).** Men keep ~0.12 l/s flowing at closure, women ~0.09 (Holmberg et al. 1988,
via Alku 2003); ours sealed (0). `V2_PGAP` (d34's posterior gap) at 0.055 cm^2 gives the men's DC flow (124 cm^3/s)
and halves the supraglottal swing (18 -> 7-9 cmH2O): the "a da" jump goes (+370 -> < 80 cents), the dives before t / p
halve, the held "me" glides through its F1 (300 -> 272, 350 -> 323, 400 -> 413, 500 -> 524 Hz; was locked). But the
gap's jet makes the vowels noisy (HNR 9-16) and every noise re-fit lost the aspiration after p t k (i-C-i / u-C-u
-31..-42 dB vs men -20; `V2_GJTF` LeTalker growth form, off). ASR 22 lines 0.706 -> 0.529 (G3). `V2_PGAPQ` (new):
the leak is a thin laminar slit (Re ~450) and radiates no noise; still ASR 8 lines 0.741 -> 0.468 (0.055) / 0.621 (0.03).
Not a default as is.

**The wobble is mostly the pitch map.** Frame-by-frame on n5: inside short notes the pitch hunted +-40..60 cents at
~10 Hz with +136 / +229 cent overshoots at note starts. Without the ear the raw output was +70..+250 cents off,
climbing through the line: the pitch map (note -> fold tension) was measured on an older body. The ear's 0.15 s-
smoothed corrections of such large errors leave the hunting. Rebuilt (`pitch_map2.py build`): raw error +5..+45, with
the ear mostly within +-10 cents. Maps are now per voice type (`pitch_map_s<s>.json`, all six of voices.json; another
s takes the nearest), carry the body they were measured on (`body_hash`) and warn when body.json has changed since
(`PM_TAG` tags a candidate body's maps). Pitch within 50 c: men 0.92 -> 0.95; soprano 0.73 -> 0.83 (> 3 st 0.05 ->
0.02). ASR men 0.706 -> 0.670, soprano 0.436 -> 0.481 (word swaps on "cold", "walk", "jumps").

**The source is too pressed** (`d35_source.py`: H1-H2, H1-A1, A1-A3 on sung /a/ at the same pitch, ours vs the
library). Real women at A3 +7.5 / +0.4 / 32.1 dB, real men +3.3 / -3.6 / 23.4; our woman -1.5 / -8.4 / 20.4, our man
-5.8 / -12.2 / 19.5: the fundamental ~9 dB weak, too much 2-3 kHz — the abrupt closure (MFDR / AC flow 2500/s; men
~900/s with an AC flow of 0.26 l/s). `V2_ZIP` (new): the folds' free edge closes along its length over a displacement
range (a zipper; tri_area / contact reused) — AC flow 214 -> 245-308 (men 260), the tilt darkens. Leak 0.03 (quiet) +
zipper 0.03: men's source at 54 / 57 / 60: H1-H2 +1.9 / +0.4 / -0.8 (men +2.8 / +3.3 / +1.7), H1-A1 -0.7 / -1.5 / -4.1
(-5.0 / -3.6 / -1.8), A1-A3 29.2 / 28.1 / 29.8 (24.0 / 23.4 / 21.9). Candidate set S, on test.

**Candidate S on test** (leak 0.03 quiet + zipper 0.03, own maps): soprano pitch 0.83 -> 0.90 (> 3 st 0.00), but
men's ASR 0.670 -> 0.557: with a leak the voiced stops lose their voicing (b 0.97 -> 0.27 of frames, d 0.84 -> 0.37,
g 0.69 -> 0.19: "jingle" -> "chintle"). `V2_PGAPH` (the gap closes in voiced holds, with the R39 expansion's spans)
restores it (0.91 / 0.54 / 0.66) but not the ASR (8 lines 0.70 -> 0.41). Anatomy agrees with dropping it for men:
incomplete posterior closure is normal mainly in women (Soedersten & Lindestad 1990), men and professional singers
close. `V2_PGAP_F` (new, off): the woman's chink x her fold share s; at 0.035 cm^2 (quiet, closing in holds) her
minimum flow is 83 cm^3/s (women ~90) and her source nearer the women's, but soprano ASR 0.48 -> 0.24. Off.

**Zipper closure, default** (`V2_ZIP` 0.03, body.json): the men's source tilt A1-A3 22.9 / 21.0 / 17.8 dB at D3 / A3 /
C4 (men 24.0 / 23.4 / 21.9; was 16.4 / 19.5 / 10.2: the d27 brightness debt, the "squeaky" highs); AC flow 214 -> 251.
22 lines 0.670 -> 0.696, alto 0.585 -> 0.557, soprano 0.481 -> 0.431 (noise level); pitch at Q = 1 163.9 -> 176.4 Hz
(gate constant updated; the maps absorb it). Open: the man's fundamental is still ~8 dB weak (H1-H2 -6 vs +3): his
open quotient is right (0.55-0.60, men 0.60) and the glottal area opens and closes evenly (~2 ms each); the flow's late
peak (skew) is the difference. Neither a wider epilarynx (0.45 / 0.6) nor Titze's pressures change it.

**The woman's formants** (`d35_fratio.py`, library sung vowels, 9 vowels x 40 tokens, notes < 300 Hz): women / men
F1 / F2 / F3 1.111 / 1.139 / 1.149; ours 1.061 / 1.227 / 1.160 — her F1 too low and F2 too high: a man's F1 with a
woman's F2, "a womanly man". Her tract ratios refitted (V2_FEM_X / _Y, grid on both): 0.89 / 0.86 (were Vorperian's
0.956 / 0.767) -> 1.104 / 1.126 / 1.156. Soprano suite 0.431 -> 0.515, alto 0.557 -> 0.635, pitch unchanged.
Default.

**Pitch at voiceless consonants** (`scratch/d35_bycons.py`, the change over the last 40 ms before the consonant, median
cents; men from the library by the same method: hh -81, f -46, th -47, t -49, p -34, k -54, s +2): ours with today's
maps hh -418, f -343, s -293, th -276, t -137. `V2_CTV` (cricothyroid with the abduction, Loefqvist et al. 1989) 1.0:
hh -157, f -100, th -65, s -192, t -131; 2.0 overshoots (f +86, th +72).
- **Cricothyroid, default** (`V2_CTV` 1.0): 22 lines 0.696 -> 0.698 (the pangram, "Twinkle twinkle", "Clementine",
  "Amazing" heard). Women with all of today's defaults: soprano 0.564 (pitch within 50 c 0.87), alto 0.609 (0.93).
- **ey, default** (`SPEAKER_EYN=1`, d32's fit, rejected in d34 under the old body): 22 lines 0.698 -> 0.734 ("words
  can say" heard — was "see"; "Amazing place" — was "Amazingly").
- `sing.py` "Happy birthday" up each range (`renders/listen_d35`): all word-perfect; pitch within 50 c baritone (top
  A3 / D4 / G4) 0.94 / 0.94 / 0.87, soprano (top F#4 / B4 / E5) 0.93 / 0.91 / 0.78 (median error 2-22 cents).
- **h too bright** ("home" -> "phone"): our h in "home" / "he" had 30-36 % of its energy above 4 kHz (centroid ~3150;
  men 1600-2100); the glottal noise had the teeth's (obstacle) spectrum, flat after radiation. `V2_GWALL` (new): a
  wall-source roll-off (Stevens 1998), a second pole at k x the corner: k 2 -> 900-1250 Hz (too dark), 4 -> 1100-1430,
  8 -> home 1651, hat 1705, how 1223 Hz. On test.
- `V2_GWALL` 8, default (aspiration p/t/k mean -20.5 dB, men -19.7; 22 lines 0.734 -> 0.725, noise).
- The man's weak fundamental: his flow pulse is too skewed (speed quotient 2.72, closing quotient 0.15; Holmberg's
  men 1.82 / 0.22) while the glottal area opens and closes evenly: the air columns' loading. Open.
- A small chink for her (`V2_PGAP_F` 0.012, quiet, closing in holds; own map): soprano 0.564 -> 0.419, pitch 0.87 ->
  0.88. Rejected: she stays sealed.

**End of the d35 run — defaults added:** pitch maps rebuilt per voice type with a staleness stamp; V2_ZIP 0.03;
V2_FEM_X 0.89 / V2_FEM_Y 0.86; V2_CTV 1.0; SPEAKER_EYN 1; V2_GWALL 8. Scores (clipped Whisper word accuracy; pitch
within 50 cents): men 22 lines 0.706 -> 0.725 (pitch 0.92 -> 0.93-0.95); soprano 0.436 -> 0.564 (0.73 -> 0.87); alto
0.585 -> 0.609 (0.93). In-note hunting +-40..60 cents -> mostly +-10..20; dives before h / f / th -418 / -343 / -276 ->
-157 / -100 / -65 cents (men -81 / -46 / -47). Open: dives before stops (t -131, p -98 vs men -49 / -34; the coupling),
the man's skewed pulse, the w's "kw", f / v.
