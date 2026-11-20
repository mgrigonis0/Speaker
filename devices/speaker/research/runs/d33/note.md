# d33 — intelligibility run: an ASR meter, stop clusters, the w's F3, voiceless stops' breath (Opus 5.5, 2026-11-20)

**Question.** The user (20:25): push the model toward singing anything intelligibly and organically. Heard on US (made the
default, HANDOFF 59): "sweet" with a "kw" colouring ("kweet", no actual k), the l of "cold" weak. What fails most
broadly, and why?

**Prediction.** The new w's low F3 (~2000 Hz vs the men's ~2400) makes a velar pinch (F2 rising into F3): "kw".

**Reading.**
1. **Intelligibility meter** (`asr.py`, `asr_suite.py`, runs/asr): Whisper small.en on 14 sung lines (6 check lines + 8 new,
   measured syllable timing). A man's NUS recording: word-perfect. US (default) 0.662 mean word accuracy. Its errors
   match the user's ear: the P11-era render was "Sleeps run slim in sleep line"; US hears "Sweet scrunch swim in sweet
   line"; "the cold night" -> "the midnight"; "home" -> "phone"; "brown" -> "run", "grain" -> "rain".
2. **Stop + sonorant clusters were cut to 20 ms.** The timeline's "release a stop before the next consonant" rule (for
   "boat gently") also cut every stop before r l w y (b r, g r, p l, k w, t w ...) to its 20 ms floor. Men sung b+r
   60 ms, g+r 80, p+r 130, t+r 120, k+r 130 (labels, n 72-217). `SPEAKER_STOPSON=1` (new, off): the rule skips a
   following sonorant (its gesture overlaps the closure and starts at the release). Suite (tag SO): 0.670 (US 0.662);
   **"The quick brown fox jumps over the lazy dog" 0.56 -> 1.00**; "grain" now heard as a stop ("pain"); but
   "Twinkle twinkle" -> "Quinto, Quinto" (the t's hold now exposes the w's "kw").
3. **The new w is a large win, its cost is "kw"**: the same 6 w-heavy lines with the old w (P11 era + STOPSON): 0.28;
   with the MRI-shaped w: 0.51. Old: "we will row a red wine river" -> "Leelalorola, red, blind, rainbow" (the user's
   "we" -> "lee"); new: "We will roll a red wine river".
4. **The w's F3 is structural**: refits with the MRI shape prior from 5 cm only (front free, kept >= 0.6 cm^2), with
   protrusion free (restarts at 0.3 / 0.5 cm), and with the prior on 5-10 cm only (pharynx free): F3 1981-2046 every
   time (target 2400). In our tract a w made with a velar constriction and rounded lips sits at F3 ~2000-2050; only the
   front-pinched (l-like) fits reached higher. Story's own MRI /u/ renders F3 2084. The men's w (~2400) differs from a
   /u/ in something our anatomy lacks (candidates: the sublingual space, a more anterior dorsum constriction); needs w
   shapes (USC 75-speaker rtMRI, D7). Fits kept in /tmp only (not adopted).
5. **Voiced stops are voiced** (`d33_vbar.py`): ours voiced through the closure (share 1.00, voice bar -4..-10 dB re
   the vowel); sung men b 0.73 / -10.1, d 0.85 / -10.4, g 0.48 / -20.4. Not the "grain" -> "pain" cause.
6. **Voiceless stops have almost no release breath** (`d33_burst.py`, 2-8 kHz in the 15 ms after the release re the
   vowel): sung men p -9.9, t +3.4, k -2.6 dB; ours p -63.9, t -39.5, k -45.1 (b d g in range). Engine trace of "coat"'s k
   (`scratch/d33_rel.py`): 5.2 cmH2O behind the closure, the release jet only 3-15 m/s in its first 20 ms. D24 had
   matched the breath after the release with LeTalker's source x9 (V2_ASP 9: k -17..-22 vs men -17); D25's glottal jet
   law (V2_GJET=1) replaced it, fixed vowel HNR (24.7 vs 24.3) and the onset click, and lost ~25 dB of aspiration and h.
7. **h / aspiration is one engine problem** (`scratch/d32_h.py`, `scratch/d33_hspec.py`): the h's flow is realistic
   (570-630 cm^3/s, an effective glottal opening ~0.23 cm^2, jet ~27 m/s); the engine's supraglottal drop is tiny
   (0.03-0.21 cmH2O; the epilarynx is NOT the bottleneck, a d32 guess, withdrawn). GJET x4 raises h 11 dB with the same
   spectrum; GJET=0 (LeTalker, V2_ASP 1) gives h -9.6 dB (men -10) but centroid 6.3 kHz (men 1.6-2.1). Suite lines with
   GJET=0 V2_ASP=9 (+STOPSON): 0.647 vs 0.662 — "how" comes back, but "home" stays "phone" and the pangram worsens
   ("quid-brung fox stumps"): the breath must have the men's level AND their formant-shaped spectrum. One law gives the
   pulsing slit jet (vowels) and the wide steady jet (h, aspiration) the wrong ratio by ~20 dB.
8. The "cold" l: the word's real loss is the silent breath after its k (2.44-2.49 s silent) and a short vowel; the l
   itself shades out of the ow (both back, F2 ~900-1000).

**Changes.** `SPEAKER_STOPSON` (off; set SO = defaults + it, `sets/SO.env`). Tools: `asr.py`, `asr_suite.py`,
`d33_vbar.py`, `d33_burst.py`. The d33 epilarynx switch was written and removed (its premise was false).

**Next, in order.** (1) The glottal noise source for an open glottis: level and spectrum of h and of the breath after
p t k (the men: h -10 dB, centroid 1.6-2.1 kHz; bursts above), without moving vowel HNR — a source law that scales with
the jet's geometry (literature: Krane 2005; Zhang, Mongeau & Frankel 2002 on glottal-jet broadband sound; Stevens 1998
ch. 2.3). (2) w shapes from w (USC rtMRI) for its F3. (3) Stop + sonorant holds (STOPSON) once the w's "kw" is gone.
Listening: `renders/asr/listen/{n0,n7,n2,n1}_US_then_SO.mp3`.

**Literature for (1)** (searched at the run's end). Zhang & Mongeau 2006 (JASA, confined pulsating jets in a laryngeal
model): the broadband component is quasi-steady once turbulence is established, and its power rises with the 8th power
of jet velocity (free subsonic jets); ours is a dipole law (v^6), calibrated on s. Zhang's thesis (Purdue 2003) gives
empirical non-dimensional relations for the amplitude and spectrum of confined-jet noise at the glottis: a measured
replacement for the s-calibrated law at the glottis. In voiced phonation the broadband noise comes as a short burst late
in each cycle (vortex formation; PMC8627194), and breathy-phonation noise lies mostly above 2-3 kHz (Samlan & Story
2011): the vowel's breath and the steady open-glottis jet (h, aspiration) are different regimes, which is why one gain
cannot fit both.
