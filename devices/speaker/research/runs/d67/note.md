# d67 — every consonant's tongue body in context; the L / R audition (2026-12-01 07:22-, Opus 5.5)

**Evidence.** User 07:22: "all of the consonants, where applicable, need to be hardened ... in 'when alone is night' it
sounds like N in 'when' has the softness symbol on it ... measuring all producible consonants where it's applicable by
word phonetics"; "an audition of a bunch of different words containing Ls and Rs".

**Question.** Which consonants are softer (or harder) than real English, in which contexts?

**Prediction.** Coronals after front vowels too soft (the body borrowed from the vowel).

## The audition
renders/words/default and renders/words/lat_er66_cbody-1: 12 lines, l and r at the start, after a consonant, at the end,
between vowels, syllabic, clusters, r-coloured vowels, both, the user's line.

## The measure (`d67_cbody.py`, table: cbody_table.txt)
dF2 / dF3 = the vowel's F2 / F3 15 ms inside its edge minus its middle, per consonant, side (VC / CV) and vowel class;
relative to the vowel, so the long tract's general darkness cancels. GT tenor speech / sung, NUS sung (n 5-614 per cell)
vs ours (the 289 GTSinger phrases, today's default).
- **n at a syllable's end is softer than real** (F2 rises into it more): VC front -1 vs -37 / -52 / -60 (the n of
  "when"), back +110 vs -20 / +21, mid +92 vs +32 / +2. Coda n +40..+110 Hz too soft in every vowel class.
- t d at a syllable's end: F3 falls into them (-86..-214 vs ~0): the place (d65's ALVPLACE fixes it).
- **Labials and glides move far too much:** m dF2 -223..-471 vs -30..-178; b / f / v likewise; w -306..-673 vs
  -87..-338; y +456..+576 vs +56..+303; r dF3 -459..-708 vs -19..-158. Their gestures drag the vowel's body and lips
  much further than real singers' and speakers' do: large, slow glides into and out of every consonant (the "buttery").
- l after a front vowel harder than real (-370 vs -107..-209); after back / mid vowels softer (+90 / +19 vs -71..+25).
- after s / z the vowel onsets read +230..+1200 (the voice's late return, d57: frication still in the vowel's onset).

## Trajectories from the acoustic landmark (`D67_LM=1 D67_OFF=.015,.03,.05,.08`; the new default, lines:L66)
Labels differ (a labeller starts the vowel at its first pulse after the release, our plan at the release's start); from
the steepest level change instead:
- the labials' and w's exaggeration mostly goes (m / f / w within ~100 Hz of the reals; b / p still -100..-200 at 15 ms).
- **coronals next to back and mid vowels: the reals' F2 rises toward the alveolar locus, ours hardly**: n CV back
  +378 vs +44, n VC mid +202 vs +32; t VC mid +271 vs -370; d CV mid +167 vs -17; s CV back +268 vs -237; z VC mid +191
  vs -172; dh, sh likewise. Our coronals' body is further back (harder) than the tenor's and NUS's; SPEAKER_CBODY = -1
  (now default, chosen by ear) moves it further. The reals' coarticulation also lasts to 80 ms (+40..+140); ours is gone
  by 50.
- l after front / mid vowels -550 / -151 vs -223 / -17 (darker than real); r after front -323 vs -131; y +583 vs +367;
  g after mid +33 vs +404.
- **the n's murmur:** in "when alone" ours F1 / F2 / F3 ~340 / 745 / 2080 through the closure; the men's n murmur F2
  1445-1519 (d62, n 850+). Open since d48-d50 (the nose hum); a murmur that low is dull and muffled.

**Mechanism.** Two, both in the plan's consonant gestures: (1) a coda n's body follows the vowel (and its locus pulls it
forward); real n holds a body further back; (2) the labial and glide gestures (m b p f v w y r) carry too much of the
body and lips with them, or too far: the vowel is bent much more and longer than in real English.

**Tunnel check.**
1. The whole consonant inventory, both sides, three vowel classes, against two singers' corpora and speech.
2. Places: each consonant's body target and its coarticulation weight (the planner), the lips' gesture size (labials,
   w), the r and y targets' strength, the place (t d n l), the voice's return (s z). Not yet: timing (how long the
   transitions take).
3. Complete: each consonant's own body / lip posture and the weight of its pull on the vowel, fitted to these
   transitions (a locus model for every consonant, not only coronals), as the brain's gesture targets.
4. Every consonant.
5. User hears the audition.

**Reading (landmarks).** The labial excess was mostly a labelling difference. The real differences: the coronals' body
sits further back than real English (the hard setting adds to it), the n's murmur is ~700 Hz too low, l / r / y overdone.
The user hears our n as soft while its body is harder than the reals': the softness is not the body (the murmur?).

**Reading (labels).** Prediction partly right: the coda n is softer than real (the user's "when"), but the bigger finding is that
our labials and glides bend the vowels 2-4x more than real English: exaggerated, slow transitions.

**Heard.** User 07:30 on the audition: lat_er66_cbody-1 "sounds way more intelligible. waaaay more understandable -
this is real progress".

**Trace.** Measured on renders (289 phrases); per-consonant traces next when fitting.
