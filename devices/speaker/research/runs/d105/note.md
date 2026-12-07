# d105: how real singers sing, per sound and situation, over time (2026-12-07)

**Question.** The user 2026-12-07 01:00: "first do a deep analysis on all the singing you have and make some points". How do real singers behave per sound and situation, over time?

**Prediction.** Clear, repeatable behaviours per sound class with sizes and spreads; women and men differ mostly in where the rings sit.

**Tunnel check.** 1. Both voices. 2. Vowels, consonants, joins, pitch, noise. 3. All the clean real singing on hand (80 takes, 24 singers). 4. Every aligned phrase. 5. "make some points".

User: "first do a deep analysis on all the singing you have and make some points, then we'll start to try to use those
points on our model. I can be the ear".

**Mechanism.**

**Recordings** (all CC BY 4.0, 80 takes, 24 singers):
- LM-SSD close mic: woman 4F (12 takes); men 1M (6) and 2M (6);
- AlbumDB lead vocal (10 songs, one man);
- VocalSet "Row, row, row your boat", straight and vibrato: 9 men and 11 women.

**Women's data is thin.** Only 4F sings varied words; the VocalSet women sing one song. So every "woman" row about
consonants comes from one singer.

**Method:**
1. Phrases were cut at silences, and their words found with Whisper. LM-SSD phrases were kept only if their words
   match the song's lyrics.
2. Each phrase was aligned phoneme by phoneme: `d105_align.py`, wav2vec2-lv-60-espeak-cv-ft (Apache-2.0).
3. Features were kept over time (`d105_feat.py`):
   - 1/12-octave spectrum every 5 ms;
   - pitch every 5 ms;
   - partials 1-30 every 10 ms;
   - noise between partials by octave.
4. Events were measured at acoustic landmarks (`d105_analyse.py`): the vowel entry (steepest rise at 0.5-4 kHz) and the
   vowel exit (steepest fall). The phoneme labels only say what each event is.
   - 12,996 events: 7,535 vowels and 5,461 consonant spans.
5. Summaries are per singer first, then across singers, as median and range (`d105_points.py`, `d105_extra.py`).
6. Figures (`d105_figs.py`):
   - `fig_entry_a/b` and `fig_exit_a/b` (ms × 1/12 octave);
   - `fig_cons_0..3` (each consonant over its span);
   - `fig_vowels` (resonance envelope from the partials, note middle and end);
   - `fig_pitch`.
7. Tables: `points_tables.txt`.

**Evidence.** Points:

**Vowels: where the rings and the weight are** (envelope = partial levels re the strongest partial; `fig_vowels`)

1. **High cut.** The envelope falls steeply above its ring: by about 3.3 kHz it is 40 dB below the strongest partial
   (median for men and women; singers range 1.5-4.8 kHz). Sung vowels carry little above about 4.5 kHz.
2. **Front vowels (ee, the "ay" of "day").** There is a deep valley at 1-1.6 kHz, about −30 to −37 dB. Above it, a
   narrow ring stands 15-24 dB over the valley: at about 2.3 kHz in men and about 2.6 kHz in women.
3. **"oh".** The weight sits at 0.4-0.6 kHz. The valley at 1.5-2 kHz is about −37 to −40 dB. The ring is at about
   2.5 kHz (men) or 3.0 kHz (women), 14-22 dB over the valley.
4. **Open vowels (ah, eh, uh).** These have no separate ring, only 2-8 dB over the valley: a smooth slope.
5. **Women's rings** sit roughly 10-20 % higher than men's on the same vowel.
6. **A held note darkens** (corrected in d106: a pop-singing trait in both sexes, about −2 to −15 dB; the classically
   trained VocalSet singers hold steady, −2.5 to +4 dB; the per-vowel numbers below came mostly from the pop men). From the note's start to its end, the partials at 0.7-5 kHz fall 2-8 dB, and the
   level drops 2-3 dB in the last fifth. Women stay within about 1-2 dB. Diphthongs move in the second half of the
   note (ay: 0.7-1.4 kHz −16 dB).

**Noise between the partials**

7. **Men:** −25 dB at 125-500 Hz, −16 dB at 1 kHz, −8 dB at 2-4 kHz. **Women:** cleaner at 250 Hz-1 kHz (−28 to
   −33 dB), and the same at the top. It stays steady across the note. Women are not breathier; they are cleaner in
   the low middle.

**Consonant into vowel** (`fig_entry`)

8. **Vowels arrive fast.**
   - After voiceless stops and fricatives, every band is within 3 dB of the held vowel 0-35 ms after the opening.
   - After voiced stops and nasals, the slowest region is 0.7-1.4 kHz, at 30-40 ms.
   - After l, r, w and y, 1.4-5 kHz takes 40-60 ms (the glide of the rings).
9. **Hiss strength.** Just before the vowel, the fricatives' top is 15-25 dB above the vowel's own level there.
   - s: 5-11 kHz.
   - sh: from about 3 kHz up.
   - f: weaker (+6 dB at the top). th: weaker still (about −2 dB).
10. **Nasals, l and r** keep the lowest partials at the vowel's level (0 to +7 dB at 80-300 Hz). 0.7-5 kHz sits 10-33 dB
    lower (nasal m: −23 to −33 dB at 2.8-5 kHz).

**Vowel into consonant** (`fig_exit`)

11. **Vowels close from the top down, early.**
    - Before stops and fricatives, 0.7-5 kHz starts falling 50-90 ms before the closure, while 80-300 Hz holds until the
      closure (±25 ms).
    - Into a pause (the note's end), everything above 300 Hz eases down over about 100 ms, and the fundamental lasts
      about 25 ms longer.

**Consonant lengths between vowels** (median, men / women)

12. Lengths:
    - s 195 / 215 ms; sh 190; f 150; th 140;
    - p 100; k 80; b 80; g 65-77;
    - z 100; v 85;
    - m 95-100; ng 90-140; n 55-65;
    - l 55-65; r 50-60; w 55-76; y 85-115;
    - t and d between vowels are mostly flapped: about 30 ms, fully voiced; dh 30-42.
13. **Voicing.** Voiced stops (b, g, unflapped d) are voiced for only 30-40 % of their closure; z about 55 %.

**Pitch**

14. **Between notes**, the pitch changes across the consonant. It is halfway at about 60 % of the consonant, and takes
    0.22 s (men) or 0.28 s (women) from 10 % to 90 %.
15. **Vibrato** is about 5.2 Hz (men) or 5.5 Hz (women), about 105 / 60 cents peak to peak. It varies widely by singer
    and style. Notes settle on pitch within about 0.1 s.

**Already seen against ours** (d104, same phrase): our man fills the 1-2 kHz valley of ee and is 10-20 dB too strong at
0.6-4 kHz. That breaks points 1-2.

**Reading.** See the points / findings above.

**Heard.** Not a listening item (a measure). Figures `fig_*.png` sent 2026-12-07.

**Trace.** `d105_align.py`, `d105_feat.py`, `d105_analyse.py`, `d105_points.py`, `d105_extra.py`, `d105_figs.py`.
