# d44 — learning run: what male singers do, and where we stand (2026-11-25 08:36-, Opus 5.5)

**User (08:26-08:36):** "this has been loooooong in development ... make C default, but how do we proceed?" -> "you need
more data, like waaaay more ... most of it you'd spend measuring and learning" -> "I feel like thats not enough, and
need more learning" -> "go, run all of it" (data at scale, articulator data, VocalTractLab as a reference, literature,
then a ranked gap list; men only; nothing in the voice changes).

**Question.** What do male singers do, measured at scale and with their spread, and where — and why — does our voice
leave that range?

**Prediction.** The biggest gaps are the ones the ear already named: the s too loud and bright, the nose's coupling
before nasals, the z too weak, the phrase-initial h never voiced; plus consonant timing (our consonants faster than the
singers').
(Partly right: those are there, but the biggest finding is upstream of all of them — the voice source. Our vowels are
speech-tilted; singers' vowels carry 3-9 dB more energy at F2 / F3 for the same F1, which is also why every hiss of ours
stands out. Second: our voiceless consonants keep the glottis open about twice as long as singers do.)

## 0. What was built (all reusable)
- **Data (men):** NUS-48E 6 men sung + the same lyrics read; GTSinger EN-Tenor-1 (2 063 phrases: plain singing,
  breathy / falsetto / mixed / pharyngeal / glissando, and the same lyrics **spoken by the same singer**); VocalSet
  (downloaded: 11 men, 1 991 files: long tones pp / straight / forte / messa / vibrato, arpeggios, scales, techniques);
  LibriSpeech 1 500 men's utterances with MFA phones (speech baseline); USC 75-speaker rtMRI, 15 speakers (552 MB,
  downloaded; see §6); Ruthven MRI (velum closure labels, no audio). VocalTractLab 2.4.2 (JD3) installed and its
  backend source cloned (`/home/claude/ref/vtlsrc/be`).
- **`d44_corpus.py`**: one view of every corpus (utterances, phones in ARPAbet, notes, mode); also our plans and
  VocalTractLab renders. **`d44_tokens.py`**: every phone token measured once (level re vowel, band shape, centroid,
  edges, voicing, f0 / attack / vibrato, F1-F3 trajectories, bursts, VOT, closure) -> `tokens_*.parquet`
  (NUS 34 k, GTSinger 89 k, Libri 109 k, VocalSet 5.6 k, ours, VTL). **`d44_atlas.py`**: per-singer medians -> the
  singers' median, range and IQR per measure x grouping, speech beside it, ours / VTL placed as z (`atlas.md`).
  Probes: `d44_vot.py` (VOT from the signal), `d44_tilt.py` (H1-H2, H1-A1, A1-A2, A1-A3), `d44_effort.py`,
  `d44_vtlglot.py`, `d44_vtl.py` / `d44_vcv_ours.py` (sung V-C-V in VTL and in ours), `d44_nasvcv.py`.
- **`literature.md`**: VTL's noise sources and velum rules, nasality thresholds, h, sung vs spoken consonants.
- Label conventions differ (NUS / GTSinger hand / forced labels vs our plan's event times): measures that hang on a
  boundary (VOT from labels, closure level, F2 at 5 % after a fricative, durations of r / w) are flagged and were
  re-measured from the signal where it mattered (VOT). Formants: our body is 0.911 x the singers' size (S_BODY), so our
  F1-F3 sit ~9 % low by design; band levels are confounded by that, the source is read through the formants instead.

## 1. Same singer, singing vs speaking (GTSinger tenor, paired lyrics)
Singing moves: fricatives 5-7 dB QUIETER re the vowel (s -14.5 vs -9.5, sh -11.7 vs -6.2, z -13.5 vs -9.0, f -24.1 vs
-17.1); vowels 2-8 kHz 6-10 dB stronger re their total (1-2 / 2-4 / 4-6 / 6-8 kHz +5.7 / +7.7 / +7.9 / +10.3 dB);
F1 up (aa 513 -> 697, ow 427 -> 616, iy 310 -> 403), F2 of front vowels down (iy 2120 -> 1910); h after a vowel voiced
1.00 (speech 0.52); vowels 2.5 x longer; consonants about the same length (s 120 vs 110 ms, k shorter 90 vs 120).
VocalSet men, long tones, pp -> straight -> forte: 1-2 / 2-4 / 4-6 kHz -16.6 / -18.9 / -44.5 -> -11.0 / -11.9 / -36.1 ->
-9.7 / -8.3 / -33.3 dB; H1-H2 +9.4 -> -2.4 -> -3.4. Singers' effort reshapes the source by ~10 dB.

## 2. Ranked gaps (ours = today's defaults, the 22 lines unless said)

1. **The voice source is speech-tilted.** *(Corrected in d45: on held vowels per vowel and pitch, against the singers'
   spread, today's source is already near the best a skew / phase / adduction grid gives (error 1.87 vs 1.82); the
   line-based gap below is coarticulation and per-vowel A1-A2 (ow, uw postures), not the source. Kept for the record.)* Through the formants (`d44_tilt.py`, vowels 120-260 Hz, middle 60 ms):
   A1-A3 singers aa 18.7 / 21.6 (GTSinger / NUS), eh 15.7 / 18.4, iy 18.3 / 19.2; ours aa 21.9, **eh 23.2, iy 23.9**;
   A1-A2 eh singers 7.5 / 9.3, ours **15.6**, ow 6.7 / 8.0 vs **17.7**. Our F2 / F3 are 3-9 dB weak for their F1.
   - Pressure is not the lever: ours 5.7 -> 14 cmH2O moves 4-6 kHz only +3 dB, and the s re the vowel goes -10.9 ->
     -1.2 dB (singers' hiss gets *quieter* re the vowel when they sing). VTL behaves the same (+4 dB at 4-6 kHz over that
     range); in VTL the spectrum is set by the glottal shape: modal -> pressed +8 dB at 4-6 kHz at the same pressure.
   - Our folds use Birkholz 2019's speech-optimal male rest gaps (0.3 / 0.6 mm, chink 0.5); VTL's modal is 0.1 / 0.2 mm.
     Firmer adduction pulls A1-A3 to the singers and puts the s at -16.5 re the vowel (singers' sung a-s-a -12.7) but
     drives H1-H2 to -5..-14 (singers -2..+4): too pressed. **Pulse skew 0.4** (a faster closing, same adduction) keeps
     H1-H2 at ours' 0 and lowers A1-A3 2-8 dB (aa 22.9, eh 18.7, iy 14.3, ow 17.8, uw 25.3): singers' "flow" voice is
     a fast closing with a long open phase, not a pressed one. Per-vowel residuals remain (iy / uw overshoot).
   - Why it matters for the ear: against a dull vowel every s / sh / f / t burst stands out (the d42 "harsh" s was
     measured re the vowel), and pressure (louder singing) makes it worse in ours, better in singers.
   - **Fix plan:** fit the closing phase (skew, phase lag) and adduction jointly to the singers' H1-H2, A1-A2, A1-A3
     per vowel and pitch (NUS + GTSinger) and to VocalSet's pp / straight / forte steps as an effort axis (the
     breath rule then moves adduction and closing with pressure, as singers do).

2. **Voiceless consonants keep the glottis open about twice too long.** VOT from the signal: singers sung t 37 ms, k 44,
   p 26 (NUS; 3-60 ms across singers), ours **72 / 72 / 76**. And sonorants after a voiceless consonant (sw, tw, kw, sl,
   pl, tr): singers voiced 1.00 at -0.6..-2.3 dB re the vowel (n 131-249); ours voiced 0.0-0.6 at **-13..-24 dB**
   ("sweet", "twinkle", "queen", "swing"). Our abduction is centred on the consonant and spans its transitions; the
   singers re-adduct at the release. **Fix plan:** abduction peak at the release, adduction completed by a sung VOT
   fitted to the singers (t ~37, k ~44, p ~26 ms), checked on the sonorant voicing after it.

3. **The h between voiced sounds is now voiced but too loud:** singers -9.7 dB re the vowel (voiced 1.00, n 289);
   ours +0.9 / -5.5 ("Oh no, no" for "home home"). H_ADDV 0.92: -4.4..-10.3 (median -6.8), still voiced 1.00; 0.90
   stops the voice. VTL's h -12 dB. Singers' h is breathy voice with a strong drop in amplitude: a chink (posterior
   leak) with the folds still vibrating, rather than a wider membranous gap. **Fix plan:** h as a chink + reduced
   amplitude (the geometric glottis' chink area is a separate parameter), fitted to level -10 and voicing 1.00.

4. **The nose's coupling before nasals.** Front vowels before m / n: singers' F2 holds (-11 / -26 / -57 Hz at 70 / 85 /
   95 %), ours collapses (-101 at 85 %, -327 at 95 %; V-C-V iy_n -476 at 95 %). VTL: -7 / -27. Two causes, separated:
   - **The port opens from the start of the velum's movement.** VTL's velum must pass a contact margin (VO from -0.1
     to 0.5 cm², the port shut while VO <= 0) and opens 30 ms before the nasal with a 12 ms time constant, to 0.5 cm²
     (ours 1.04-1.26). `SPEAKER_VPMARGIN` (new, off): margin 0.3 on our V-C-V gives the same F2 as a shut port
     (iy_n 90 %: -23 vs default +58 / port shut -17; singers -53). 0.17 on the 22 lines: 85 % -27 (singers -26).
   - **The oral approach in the last 5 % is too strong**: with the port shut, iy_m 95 % -282 (singers -122), iy_n -125
     (-63), uw_m -322 (-81). **Fix plan:** margin fitted (0.2-0.3) + the closing approach's last 30 ms (the same
     timing question as d41's join measure).

5. **s / sh spectra: energy too low in frequency.** s centroid ours 5.6 kHz (lines) / 5.7 (V-C-V), singers 6.9 / 7.7,
   VTL 5.9; ours 2-4 kHz +5.7 dB, 8-11 kHz -8.3 dB re the singers. sh: +6.4 dB too loud, 6-8 kHz -9 dB. Both 1-D
   synthesizers put the s's front-cavity peak too low: the front cavity / incisor geometry for s (peak c / 4L: 7 kHz
   needs ~1.25 cm, ours ~1.75 cm). **Fix plan:** the s / sh front geometry from MRI (incisor-to-lip distance, the
   sublingual cavity for sh), then the level re a re-tilted vowel (gap 1 first: it moves every "re vowel" number).

6. **f / v / z.** f +9 dB too loud with its spectrum inverted (1-6 kHz -10..-13 dB, centroid 10.5 kHz vs 7.0: a
   resonance of our labiodental channel); v +8 dB too loud (V-C-V) and 2-8 kHz -21..-22 dB (lines); z -8 dB too weak (d42's
   source pole cost). **Fix plan:** the labiodental geometry (VTL's labiodental source: 0.15 cm past separation, flat
   to 6 kHz, gain 3 vs the obstacle's 10) after gaps 1-2.

7. **Stop bursts too bright, closures digitally silent.** Burst 11-16 / 16-22 kHz re 2-6 kHz: singers -25 / -38 (t),
   ours -13 / -18 (z +3.3). Closures: singers -40..-52 dB re the vowel (from the signal), ours -80..-102 (digital
   silence; a real recording has the room / mic floor and wall radiation). The release from absolute silence is what
   the ear hears as a click. **Fix plan:** wall radiation of the closure (voice bar for voiced; the flesh radiates)
   and the burst's high-frequency source (d42's soprano t residual).

8. **Timing.** Sonorant holds short in the plan (r 31 ms vs the singers' medians 70-152, w 59 vs 80-131, y 88 vs 79-184) —
   partly label convention; vowel share of the note matches (ours 0.50-0.69 vs 0.48-0.70). Pitch: vibrato rate /
   extent in range (5.4-5.9 Hz, 13-16 c vs 5.6-5.9 Hz, 12-20 c); singers scoop -44 c into a phrase-initial vowel.
   Formants: within our size scaling; aw F1 low (541 vs 695 x 0.911 = 633).

## 3. VocalTractLab as a reference (source read: `be/src/VocalTractLabBackend`)
- Same nose as ours (Dang & Honda subject 1, the four sinuses), so the coupling difference is the velum's rules
  (`GesturalScore.cpp`): opening 30 ms before a nasal (20 after a plosive, 5 after a fricative, 35 after l), closing
  30 ms after; target VO 0.5 cm² with tau 12 ms; VO's range starts at -0.1 (closure firmness). Ours: Story's a_np
  1.04-1.26 cm², EMA min-jerk (10-90 % 70 ms), port proportional to the movement.
- Noise sources: one per constriction (tongue / lower-lip regions, Amin < 1 cm²), obstacle at the incisors when the
  exit is <= 2 cm away else a wall source; lingual fc = 0.15 v / d, labiodental and glottal 6 kHz; gains 10 / 5 / 3 by
  analysis-by-synthesis (Birkholz 2014). Ours follows it already (C3), plus d42's second pole.
- Glottis: kinematic geometric glottis with shapes modal (rest 0.1 / 0.2 mm, chink 0.05 cm²), pressed (0 / 0.1, 0.025),
  breathy (0.2 / 0.3, 0.1); pressure moves the spectrum little, the shape a lot.
- On our sung V-C-V (VTL's German phone set; no r / w): VTL's s -9.9 dB re the vowel (singers -12.7, ours -6.6), h -12
  (singers -9.5, ours -2.1), nasal murmur +3 (singers -2.4..-3, ours +7), b / d / g -25..-27 (singers -11..-16,
  ours -9..-11). VTL is closer to the singers on the h, the s level and the velum; neither gets the s's spectrum.

## 4. Literature (details in `literature.md`)
Nasality is heard from a port of 0.01-0.02 cm² (Story & Bunton); sung voiceless closures are the shortest of styles
(Vurma 2024: 75 ms vs 85 / 94); intervocalic [h] voiced > 50 % in most languages, initial ~30 % (Garellek); voicing
modulates frication (Jackson & Shadle 2000); singing compresses the vowel space; velum coordination in singing differs
from speech (Blaylock et al. 2014, rtMRI).

## 5. Not done
- **rtMRI velum timing (USC, 15 speakers downloaded):** an automatic velum region at 84 x 84 px is not reliable
  without a tissue-boundary tracker; a pixel-nasality correlation (audio murmur index) lit up the whole tongue. Next:
  the USC air-tissue boundary segmentation, or label 20 frames per speaker by hand.
- The atlas' z-scores still include boundary-dependent measures; §2 uses only those re-measured or robust.

**Reading.** The data say the first job is the voice source, not another consonant: our phonation is a speech voice
(rest gaps and closing tuned for speech), so sung vowels are 3-9 dB weak at F2 / F3 and every consonant is loud next
to them; singers sing with a fast closing and a long open phase. Second, the glottis' timing around voiceless
consonants (aspiration twice the singers', sonorants after them devoiced). Third, the velum's contact margin (a VTL
mechanism we lacked). The s / sh spectrum and f / v are geometry, after the source.

## 6. Result
Nothing in the voice changed (new switch SPEAKER_VPMARGIN off). Proposed fix batch, in order: (1) source fit (skew /
phase lag / adduction) to H1-H2 / A1-A2 / A1-A3 per vowel + VocalSet effort; (2) voiceless abduction timing to sung
VOT + sonorant voicing; (3) the h as chink + amplitude; (4) velum margin + the last 30 ms of the closing approach.
Then re-measure the atlas (every "re vowel" number moves with (1)) before the s / sh / f geometry.
