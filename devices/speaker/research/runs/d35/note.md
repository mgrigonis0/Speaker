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
