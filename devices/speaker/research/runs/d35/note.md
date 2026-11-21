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
