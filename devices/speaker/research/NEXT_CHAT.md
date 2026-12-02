# UPDATE 2026-12-02 ~04:40 (d56-d71, Opus 5.5) — read this first
**Start with `research/SESSION_2026-11-30_12-02.md`** (rules incl. the new objective / tunnel-check / trace rules, every
default change with the user's words, switches built but off, findings, open list, tools, ear log, next steps).
Defaults now add: CLOSFRIC 1, V2_LATERAL 1, SPEAKER_ERFIT d66, SPEAKER_CBODY -1, V2_OPOLE 2, V2_LEAK 1. Gate passes.
Next: the Max for Live prototype (ask: Mac / Windows, Python?) or the overnight consonant fit.

# UPDATE 2026-11-28 ~15:00 (d51, Opus 5.5) — read this first
State: branch stage-b, pushed. Defaults = d50's + SPEAKER_OWL 1, SPEAKER_VFHOLD 1, SPEAKER_XART 2 (XART2_K 0.35),
V2_GPOLE3 3 (D51G: Whisper 0.600 -> 0.699). Gate passes. Note: research/runs/d51/note.md.
- For the ear: V2_SINUS=ms (two real sinuses) and SPEAKER_VNAS 0.04 (vowels nasal as the singers'): listen_d51 C / D.
- Waiting: renders/listen_d51/{home,mary,oldmacdonald,clementine,moon}_men_A_B_C_D.mp3.
- Open: the voice pulse's top above 16 kHz, the f's 16-20 kHz, the murmur's 1.5-2 / 3-4 kHz, the nasal release, the
  vowel after a nasal (ours too nasal at its start, oral by its end).

# UPDATE 2026-11-28 ~12:00 (d50, Opus 5.5) — read this first
State: branch stage-b, pushed. Defaults = d49's C (FRONT_K 0.65, FFHAND) + SPEAKER_AFFR 1 (affricates split by the
singers' closure share). Gate passes. Note: research/runs/d50/note.md.
- Waiting for the ear: renders/listen_d50/{home,jingle,fox,row,swing}_men_A_B.mp3 (A before | B the j / ch).
- Open, in the order found: (1) the top layer above 16 kHz in every sound (+12..+16 dB in vowels over the singers):
  the glottal jet's noise switched within each cycle + the voice pulse, a source-model run; (2) "Old" -> "ulg": the
  posture path's F3 dip / F2 overshoot (singers barely glide before l); (3) the nasal hum's 0.5-2 kHz balance (port
  position 0.48 tried: no); (4) the z too voiced / quiet (voiced 0.8 vs 0.3); (5) s -> f join recoverability timing.

# UPDATE 2026-11-28 ~10:30 (d49, Opus 5.5) — read this first
State: branch stage-b, pushed. Defaults = d48's C (SPEAKER_LDGEOM 0.5, V2_JLAB 1.5, V2_SINWALL 1) + d49's o fix
(SPEAKER_VOPEN_SKIP 'ow1n oo oy0': d37's override had hidden d40's o postures). Gate passes. Note: research/runs/d49/note.md.
- For the ear: SPEAKER_FRONT_K 0.65 (sung s front) + SPEAKER_FFHAND 1 (s -> f release) = listen_d49 C.
- Waiting: renders/listen_d49/{home,mary,oldmacdonald,seashells,coat}_men_A_B_C.mp3.
- Open: s -> f join (recoverability timing, Chitoran et al. 2002; XART / FRONTINC / JET2 switches built, off), "on the
  range" -> "hunger", v too loud, nasal release slow, murmur 0.5-1 kHz excess.

# UPDATE 2026-11-28 ~07:00 (d48, Opus 5.5) — read this first
State: branch stage-b, pushed. Defaults unchanged (d46's B). Note: research/runs/d48/note.md.
- d48 (switches OFF): SPEAKER_LDGEOM 0.5 + V2_JLAB 1.5 = the f's labiodental geometry (fixes the "its fleece" high
  artifact; clarity level); V2_SINWALL 1 = sinus mucosa walls (hum to singers', mixed clarity); SPEAKER_VFIT48 rejected.
- Waiting for the user's ear: renders/listen_d48/{mary,home,fields,london,clementine}_men_A_B_C.mp3.
- Open: v too loud; nasal release slow; ng before k/g heard as n; murmur 0.5-1 kHz excess. New meters: d48_phones (phone
  recognizer), d48_vn, d48_mbw, d48_ltas, d48_nasfit, d48_fspec, d48_v. d47's F0SHAPE2 still waiting (B slightly better).

# UPDATE 2026-11-27 ~19:00 (d47, Opus 5.5) — read this first
State: branch stage-b, pushed. Defaults = d46's B: organic attacks off (SPEAKER_ORGANIC ''), d38's F0SHAPE. Gate passes.
Note: research/runs/d47/note.md.
- d47 built the carry-over note-change model (switches OFF): SPEAKER_F0SHAPE2 1 + SPEAKER_F0FRESH 1 +
  SPEAKER_F0SHAPE2_ADJ=$(cat research/runs/d47/adj.json). Matches the singers' timing / speed per step class; falls'
  overshoot short; Whisper 0.655 -> 0.584 (n2, m2, m3, m5) with the smooth meter level: check before any default.
- Waiting for the user's ear: renders/listen_d47/{home,mary,happy,twinkle,clementine}_men_A_B.mp3 (A today | B new).
- Men only (sopranos parked by the user).

# UPDATE 2026-11-26 ~01:30 (d46, Opus 5.5) — read this first
State: branch stage-b, pushed. Defaults = d45's batch (user's go 19:19). Gate passes. Note: research/runs/d46/note.md.
- The unstable pitch = the organic attacks never arriving on short notes ("home home on" 235 c flat through its middle).
  SPEAKER_ORG_ARRIVE 0.5 (off): the attack decays to 5 % by half the note; middles > 50 c off 17 % -> 0 %.
- Waiting for the user's ear: renders/listen_d46/{home,mary,happy,twinkle,clementine}_men_A_B_C.mp3 (A today | B attacks
  off | C attacks arriving). Next by the atlas: the oral closing's last 30 ms, ow / uw A2, s / sh spectrum, f / v.

# UPDATE 2026-11-25 ~21:00 (d45, Opus 5.5) — read this first
State: branch stage-b, pushed. Defaults = d43's C (unchanged). Gate passes. Note: research/runs/d45/note.md.
- d45 fit d44's batch (switches OFF): SPEAKER_SONVOICE 1 + SPEAKER_GL_READD 0.03 (glottis around p/t/k; sonorants after
  voiceless consonants voiced), V2_PGAP 0.1 + SPEAKER_H_ADDV 0.8 (h between voiced sounds as breathy voice, -10 dB),
  SPEAKER_VPMARGIN 0.2 (velum contact margin), and with the gap SPEAKER_VFRIC_ADD 0.83 + SPEAKER_H_ADD 0.75.
  22 lines: Whisper 0.580 -> 0.631, nats +0.117 (9 better / 2 worse), clicks 10 -> 5.
- d44's "speech-tilted source" was wrong (held-vowel fit: today's source is near-optimal); marked in d44's note.
- Waiting for the user's ear: renders/listen_d45/{home,mary,coat,twinkle,swing}_men_A_B.mp3. Open: "Happy" initial h
  voiced; the oral closing approach's last 30 ms; ow / uw A2; s / sh spectrum; f / v; closures.

# UPDATE 2026-11-25 ~10:30 (d44 learning run, Opus 5.5) — read this first
State: branch stage-b, pushed. Defaults = d43's C (HANDOVER, TEETHI, H_ADDV 0.95, VPSHIFT 0.03; user's go 08:26).
Gate passes. Note: research/runs/d44/note.md (ranked gaps), atlas.md, literature.md.
- Learning infrastructure: d44_corpus.py (NUS, GTSinger incl. paired speech, VocalSet, Libri, ours, VTL),
  d44_tokens.py -> research/runs/d44/tokens_*.parquet (every phone measured), d44_atlas.py (singers' range vs ours).
  VocalTractLab 2.4.2 installed + backend source at /home/claude/ref/vtlsrc/be. Data under /home/claude/data.
- Ranked gaps: (1) the voice source is speech-tilted (A1-A3 / A1-A2 3-9 dB steep on front / mid vowels; pulse skew is
  the lever that keeps H1-H2); (2) voiceless abduction ~2x too long (VOT 72 vs ~37-44 ms; sw / tw / kw sonorants
  devoiced, -13..-24 dB vs singers -1..-2); (3) intervocalic h voiced but +8 dB too loud; (4) velum: no contact margin
  (VTL has one; SPEAKER_VPMARGIN added, off) + the last 30 ms of the closing approach; (5) s / sh energy too low in
  frequency; (6) f / v / z; (7) bursts bright, closures digitally silent.
- Waiting for the user's choice of fix batch. Nothing in the voice changed in d44.

# UPDATE 2026-11-25 ~04:30 (d43, Opus 5.5) — read this first
State: branch stage-b, pushed. Defaults = d42's C (V2_OPOLE 3, V2_GWALL 2, V2_RADDIR 1; user's go 02:49). Gate passes.
Note: research/runs/d43/note.md.
- New switches, OFF: SPEAKER_HANDOVER (t -> s hand-over keeps the tongue fully driven; the "its" s rose 11 dB in 2 ms),
  V2_TEETHI (incisors interpolated between frames; the s cut off in one sample), SPEAKER_H_ADDV 0.95 (smaller glottal
  opening for an h after a voiced sound: "home home" had a 40 ms silent gap, Whisper "Honk honk"), SPEAKER_VPSHIFT
  (velum lowering later before a nasal; helps "range" at 85 % only).
- Waiting for the user's ear: renders/listen_d43/{home,mary,coat}_{men,soprano}_A_B_C.mp3 (A defaults | B HANDOVER +
  TEETHI + H_ADDV 0.95 | C B + VPSHIFT 0.03). Nothing default before a go.
- Open: "ring" = the nose's coupling at a vowel's end (front vowels before nasals lose 330 Hz F2, singers 57; port size
  barely matters: the nose model); initial h voiced 0.00 vs singers 0.45.

# UPDATE 2026-11-24 ~07:00 (d42, Opus 5.5) — read this first
State: branch stage-b, pushed. Defaults = d41's + SPEAKER_NVN 2 + SPEAKER_ORGANIC (11 values, SW 0) (user's go 05:29).
Gate passes. Note: research/runs/d42/note.md.
- Harsh s / sh / h measured vs NUS singers (d42_fric.py): s +9 dB too loud (C3's jet gain was set re the old glottis'
  vowel; d36's geometric glottis is 6.6 dB quieter at the same pressure), sh / h / vowels too strong above 8 kHz,
  the soprano's anTelope t burst has its energy above 11 kHz (+5 dB re 2-6 kHz; singers -22).
- New switches, OFF: V2_OPOLE (oral jet's second source pole, k 3), V2_RADDIR (listener's radiation: power response of
  the lip piston); refit of V2_GWALL 8 -> 1.4 (2 with RADDIR). B = OPOLE 3 + GWALL 1.4: clarity -0.007 nats, Whisper
  0.585 -> 0.609; C = B + RADDIR 1, GWALL 2: -0.033 / 0.573. Cost: the z's hiss -6 -> -12 dB re singers; click events
  5 -> 9-10 on stop releases.
- Waiting for the user's ear: renders/listen_d42/{home,mary,happy,shells}_{men,soprano}_A_B_C.mp3. Nothing default
  before a go. Open: the z's jet speed, the s's front cavity, the soprano's ~14 kHz front-tube resonance, f's 10.5 kHz.

# UPDATE 2026-11-24 ~05:30 (d41 end, Opus 5.5) — read this first
State: branch stage-b, pushed. Defaults = d40's B (PREPHON + VFIT40 on top of E). Gate passes. Note: research/runs/d41/note.md.
- New switches, OFF: SPEAKER_NVN=2 (velum trough between nasals, measured speed: fixes "home/on" nasal vowels; 22 lines
  +0.042 nats, Whisper 0.619 -> 0.633); SPEAKER_ORGANIC with 11 values (attack by melodic step, d41 fit); SPEAKER_SKIN
  (slower sung consonants: matched the joins, clarity -0.378, REJECTED); SPEAKER_VVO (slow vowel-to-vowel move: does not
  reproduce the joins).
- Waiting for the user's ear: renders/listen_d41/{home,mary,happy,wing}_{men,soprano}_A_B_C_D.mp3 (A defaults | B +
  NVN 2 | C B + organic attack with the singers' wander | D without the wander). Nothing default before a go.
- Open (the user's chosen progression, gesture overlap): singers' vowels flow (F2 moving ~70 ms after a consonant,
  bending ~110 ms before the next); ours plateau. Two models failed: settle the measure first (note §4 reading).
- User rules: no acting after feedback without a go; ear is the judge; model, not duct tape; long runs = progression.

# UPDATE 2026-11-24 ~00:45 (d40 end, Opus 5.5) — read this first
State: branch stage-b, pushed. **E (d39) is the default** (user 2026-11-23 22:06); gate re-recorded and passing. Run note:
research/runs/d40/note.md.
- New switches, all OFF, all measured against NUS-48E singers (tools d40_*.py):
  - SPEAKER_PREPHON=1: a voiced phrase start begins with the folds together and the breath rising to start the voice on
    the first sound (the onset threshold now from the geometric folds' own law). Fixes "Wing" -> "chwing" (pre-voice
    noise -20 -> -46 dB; singers -32).
  - SPEAKER_VFIT40=1: all 19 vowel postures refitted to the NUS men's vowel quality at our body's size (their F1-F3 x
    0.911), engine-corrected once (renders/g_vowels_d40.json; a 2nd pass made it worse: note §6). For "Home home on the range" -> "hung hung ... ring".
  - SPEAKER_ORGANIC="0.332,247.166,0.183,113.186,0.161,11.467,0.334": per-note pitch attack (a third of notes from below,
    ~2.5 st, relaxing 0.16 s; 18 % from above) + slow wander, fitted to the singers' distributions (score.organic_pitch).
  - SPEAKER_NDECAY=-3: notes ease off (-3 dB/s from the vowel onset; singers' median -3.8).
- Suites (22 lines, men; smooth meter vs D40A / Whisper): B (PREPHON + VFIT40) +0.042 / 0.608; C (+ ORGANIC) +0.082 /
  0.612; D (+ NDECAY) +0.079 / 0.625; A 0.560. A 2nd vowel pass (size ratio re-measured on its own renders) was worse
  (-0.009 / 0.580): reverted, the ratio fixed at 0.911 (d40_vfit.S_BODY), the 1st pass regenerated: full set D40F +0.074 /
  0.586 (= D within noise). The o of "home" still undershoots before the m (F1 377 vs 410): open.
- Waiting for the user's ear: renders/listen_d40/{home,mary,happy,wing}_{men,soprano}_A_B_C.mp3 (A defaults | B phrase
  start + vowels | C B + organic pitch + note decay). Do NOT make anything default before the user's go.
- Open: the click on the t of "anTelope" (not found by any meter: burst and voicing tail as the singers'; our closure is
  digital silence) -> ask which file; voiced stops' closure voicing at a phrase start; F2 inside held vowels moves less
  than the singers' (69 vs 299 c/s); pitch-loudness / pitch-brightness coupling weaker (0.54 / 0.05 vs 0.72 / 0.23).
- User rules: no acting after a feedback message without an explicit go; the ear is the judge; nothing added for effect;
  model, not duct tape; long runs when asked.

# UPDATE 2026-11-23 ~15:40 (d39 end, Opus 5.5) — read this first
State: branch stage-b, all pushed. Defaults unchanged (all d39 switches off). Gate passes. Run note: research/runs/d39/note.md.
- The user asked (12:38) for a 4-5 h run, "dont compromise quality", "model instead of duct tape": d38 steps + the click.
- The click on the h is in A (defaults) too: three causes, three switches (V2_GJT 0, SPEAKER_H_ADD 0.9, SPEAKER_VINPHASE h),
  each measured on NUS singers' h (voicing, level, noise shape, onset click meter). "words" -> "wirth": the z had no hiss
  (SPEAKER_VFRIC_ADD 0.92 + SPEAKER_VFRIC_SET Z,ZH) and the d's tail squeezed it (SPEAKER_HOMORG). Built too: SONHOLD,
  VINPHASE all (+ VVIN 0.28), LCLUS (off, not in the candidate).
- Waiting for the user's ear: renders/listen_d39/{words,mary,happy,home}_{men,soprano}_A_C_D_E.mp3 (A defaults | C d38 |
  D C + d39 | E D + vowel in-phase everywhere). sets/D39.env = E; D = E with SPEAKER_VINPHASE=h. Smooth meter D +0.065,
  E +0.014 (22 lines); click events over the 22 lines A 24 -> D (G) 6 (d39_click.py). Do NOT make anything default before the user's go.
- Next candidates (note §7-8): vowel brightness (men ~3.6 dB dark above 1.5 kHz: not the source but the formants: all ~4-11 % lower than the NUS men, ah / eh F1 -20 / -13 %, note §8); per-consonant cluster timing (SPEAKER_MAXCONS 0.74 as one cap was mixed: note §9); gesture
  blending across articulators (k's body during a z); the sung h before a pause half voiceless (soprano voices all).
- User rules: no acting after a feedback message without an explicit go; research = long research; the ear is the judge;
  nothing added for effect; model, not duct tape.

# UPDATE 2026-11-23 01:51 (d38 end, Opus 5.5) — read this first
State: branch stage-b, all pushed. Defaults unchanged except SPEAKER_INHALE 0 (user: no breath anywhere). Gate passes.
Done in d38:
- Long research (user asked for LONG research, not look-ups): `research/runs/d38/research.md` (+ notes_sources.md,
  notes_planner.md, measures *.txt, scripts prototype/d38_*.py). Also in the claude.ai project as
  claude/speaker-research-planning-2026-11-23.md.
- Built as switches, all OFF by default: SPEAKER_F0SHAPE=1 (note change centred 23 % into the new syllable's first voiced
  onset consonant, library-fitted overshoot / preparation; score.note_f0, used by line_probe.render_ours and typed.py),
  SPEAKER_VPSON=1 (velum closes into a glide / liquid right after a nasal: our w after n had been fully nasal),
  SPEAKER_WHOLD=0.145 (sung w length). SPEAKER_WOPEN exists (lip scale), left at 1 (lips not the bottleneck).
- Listening: renders/listen_d38/{words,mary}_{men,soprano}_A_B_C.mp3 (A defaults, B +F0SHAPE, C +VPSON +WHOLD).
User verdict (01:51): "words sounds like wirth" (the w is there now, the vowel/ending still wrong). "C has organicity".
"there are CLICKS now, I heard one on the h consonant." -> OPEN: find the click in C (suspects: F0SHAPE's fast pitch
moves / preparation near a voiceless consonant or h; VPSON's velum timing). Do NOT make C default before the click is gone.
Next candidates (proposal in research.md §7): fix the click; "words" vowel er / -ords; sonorant holds follow the note;
vowel moves through the consonant; liquid shortening in clusters.
User rules: no acting after a feedback message without an explicit go; "dont build anything" was the last instruction;
research means long research; the user's ear is the judge; nothing added for effect (what is sung matters).

# UPDATE 2026-11-23 (d38, Opus 5.5) — read this first
- Breath before phrases is OFF (user: "dont even put in breath anywhere"; SPEAKER_INHALE 0).
- d38 was research only (no engine change): `research/runs/d38/research.md`. Main lead: singers move to the new note at the
  START of a voiced consonant (half done ~30 ms in); ours steps the pitch at the vowel, so in "than words" the w sits on the
  old note. Proposal steps 1-6 there, each a switch, default off, judged by the user's ear. Awaiting the user's go.
- User rules still hold: no acting after a feedback message without an explicit go; research = LONG research; the user's
  ear is the final judge; nothing added "for effect" (what is sung matters).

# UPDATE 2026-11-22 (d36-d37, Opus 5.5) — read this first, then the rest below (older)

- **Pitch is solved by design:** `V2_GLOTTIS=geo` (VocalTractLab's geometric vocal fold model after Titze; F0 is the
  command, the flow and tract stay physical) is the default since the user's ear (06:41: "high sopranos are better -
  better clarity"). The pitch map and the ear's corrections are off (EAR_N 1 keeps its onset alignment); SPEAKER_PREBREATH
  0.05 opens the glottis before a phrase. §4-§5 below (the fold lock, the Titze-Story rebuild) are history: runs/d36.
- **New defaults in d37:** reflex-resonance vibrato (SPEAKER_VIB=2), r with an open channel (ROPEN), her own vowel
  postures (FEMV, K 0.5). Gate is glottis-aware; references re-recorded.
- **Clarity meters:** Whisper word accuracy is noisy (±0.04 men / ±0.15 soprano per suite); use `asr_lp.py` (smooth,
  nats/token, se over lines) and `asr_words.py` (per word). The user's ear and Whisper disagree at least once (d36), so
  singers' measures lead and Whisper guards. The base is co-tuned on Whisper: single realism fixes score slightly worse.
- **Waiting for the user's ear:** `renders/listen_d37/*.mp3` (switches listed in runs/d37/note.md, run summary).
- **User's working rules (2026-11-22):** don't start acting after a feedback message without a go; for long runs, model
  our model (no copying numbers as a model; keep our design's strengths, upgrade it); defaults may change on measurements
  when both benchmarks agree, listed and reversible, the user's ear the final veto; progress messages every ~2 h.

# NEXT_CHAT — start here (written 2026-11-21 21:10, end of the d34-d35 chat, Opus 5.5)

Repo: GitHub `mgrigonis0/Speaker`, branch **`stage-b`**. Code: `devices/speaker/prototype`. Last commit of this chat
is the one that adds this file. This file is the complete handover: read it whole, then
`research/SESSION_2026-11-18_19.md` (older rules, tools, ear log; sections 1-9), HANDOFF.md items 51-63, and the run notes
`research/runs/d34/note.md`, `research/runs/d35/note.md`.

---------------------------------------------------------------------------------------------------------------------

## 0. The user and how they work with us

- **Goal (the user, 2026-11-21):** "an engine that can sing anything for me, in either female or male voice and in all
  ranges, also in various formants [voice colours]". Clarity first (intelligible, organic), then range, then colour.
- **What they want next:** "big quality improvement runs" — long autonomous runs (they asked for 2-3 h, 3-4 h, ~7 h
  ones; the last one ran ~4 h). They decide by ear; they listen to mp3s we send and report what they hear.
- **Their latest verdict (21:00, after d35):** "I feel an improvement, but it is not substantial enough to raise my
  eyebrows." Specific: (1) "I love you more than ?earth? can say" (the word "words" blurs); (2) "Mary had a little
  lamb" — unintelligible after "lamb" (maybe "snow" at the end); (3) **"to" in "Happy birthday to you" has a sudden pitch
  bend upward at the end of the oo** (the soprano's; measured +140..+176 cents, and +440 cents on the B4 "to" just
  before the y of "you": the fold-tract F1 lock — see §4); (4) "high pitch — model starts breaking pitches"; (5)
  "amazing grace words feel muffled" (not yet measured); "the improved varied [voices] sound way better but has this
  pitch bend at one point".
- **Agreed next step (21:04):** the BIG change — rebuild the vocal folds' pitch control (§5). The user asked to switch
  chats first and record everything (this file).
- **Standing rules (from SESSION §1, still valid):** model, don't duct-tape: every fix names its physical cause and a
  measured target; label honestly (modelled / fitted / hand-picked / published). Use references and data freely.
  **Commit every step and push** (`git -c push.negotiate=true push -q origin stage-b`). Commit messages end with
  `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` and `Claude-Session: <this chat's session URL>` (the new
  chat uses its own URL; this chat's was https://claude.ai/code/session_01RQmNixTCbHHnm5gdrgbdGT). Short plain replies,
  a recommendation, honest about what did not work. Send listening files as mp3 with "old first, then new".
- **Rule we bent (be upfront about it):** SESSION §1 says a default changes only after the user approves by ear. In
  d34-d35 many defaults were changed on measurements (ASR, pitch, library data) and only heard in mixed listening
  sets. They are listed in §2 with revert sets. The user has heard the results and called them an improvement, not
  individually approved. Ask whether they want per-change A/B or accept measurement-led defaults during big runs.

## 1. Setting up a fresh container

1. Attach the repo (add_repo mgrigonis0/Speaker, push access), clone to `/home/claude/speaker`, branch `stage-b`.
2. `bash tools/setup.sh` (pip: numba scipy matplotlib cmudict praat-parselmouth openpyxl torch transformers; NUS + bench
   data) then `bash tools/setup.sh library` (the word library ~3 GB: LibriSpeech+MFA, **GTSinger English incl.
   EN-Tenor-1, EN-Alto-1/2**, index `/home/claude/data/refs_index.json`) and `bash tools/fetch_phase_data.sh` (VocalSet,
   MRI, DVTD). Data is never in git (licences: research/DATA.md). /home/claude/data was ~10 GB here.
3. Whisper (`openai/whisper-small.en`) downloads on first use of `asr.py` (Hugging Face cache).
4. `cd devices/speaker/prototype && python3 gate.py` must print `gate: all pass`. (The map check needs every
   `research/runs/*/` folder to hold a `note.md` with `# dNN — title (...)` and bold **Question.** / **Prediction.** /
   **Reading.** parts.)
5. **Pitch maps are in git** (`renders/pitch_map_*.json`) and stamped with the body (`body_hash`). If `pitch_map2`
   prints "WARNING ... is stale", rebuild them (§3). A stale map was the cause of the d35 wobble.
- Machine: 2 cores. Background jobs die a few minutes after a reply ends: keep long work in the foreground (timeout up
  to 10 min per call; chain calls) or keep the turn going. numba caches compiled code; module globals freeze at first
  compile, so **every new engine switch goes into the fold array `fold_arr()` / `fp[...]` (now up to fp[26]) or the
  `v2.run` arguments**, never a plain global read inside the njit loop.

## 2. The current defaults (body.json) and how to revert

All engine/plan defaults live in `prototype/body.json` (value, kind, since, why); `cfg.py` sets them as env defaults
(env overrides). Set I (2026-11-19) and everything up to d33 were approved by ear. Added since, **not individually
approved** (heard only in mixed listening sets):

| since | switch = value | what | revert |
|---|---|---|---|
| d34 | SPEAKER_EAR_HI_K=1.5 | the ear's pitch tracker spans the sung notes (was a fixed 70-400 Hz: the old "ceiling") | 0 |
| d34 | V2_GJRE=1200, V2_GJT=8 | turbulent excess of the glottal jet above Re 1200 (h, aspiration) | 0, 0 |
| d34 | SPEAKER_OPEN_MODE=jaw, _OPEN_JAW_MAX=2.0, _OPEN_K=1.35 | resonance tuning by jaw opening (F1 >= 1.35 x note) | line, 1.2, 1.15 |
| d34 | SPEAKER_VLEAD=1 | phrase-initial vowel starts with the voice (was silent) | 0 |
| d34 | SPEAKER_SCLUST=1 | s + voiceless stop: one glottal opening (unaspirated) | 0 |
| d34 | SPEAKER_FLAP=1 | American flaps (little, lady); lyrics keeps CMU stress | 0 |
| d35 | V2_ZIP=0.03 | zipper closure of the fold edge (source tilt = men's) | 0 |
| d35 | V2_FEM_X=0.89, V2_FEM_Y=0.86 | the woman's tract ratios fitted to sung women/men formant ratios | 0.956, 0.767 |
| d35 | V2_CTV=1.0 | cricothyroid stiffening with voiceless abduction | 0 |
| d35 | SPEAKER_EYN=1 | ey glide refit (d32 fit) | 0 |
| d35 | V2_GWALL=8 | glottal noise as a wall source (h spectrum) | 0 |

Revert sets: `sets/PRE_D35.env`, `sets/PRE_D34.env` (use `env $(cat ../sets/PRE_D34.env) ...`). **A reverted body needs
its own pitch maps** (`PM_TAG=x` + rebuild, §3) or the pitch will be off.

## 3. How to run things (prototype/)

- **Sing anything:** `python3 sing.py "words" "C4 D4/0.5 ... " --voice baritone|tenor|alto|mezzo|soprano|bass
  [--s 0.4] [--colour breathy,airy,pressed,dark,bright,ring,vibrato,big,small] [--transpose st] -o out.wav`.
  One melody token per dictionary syllable (it tells you the count). Voices: `voices.json` (V2_VOICE = s, 0 man .. 1
  woman, from Roers et al. 2009 fold lengths).
- **Intelligibility (Whisper word accuracy):** `python3 asr_suite.py TAG [lines] [--norender|--noasr]` ->
  renders/asr/TAG/*.wav, research/runs/asr/TAG.json. Env: `SUITE_SET=1` (14 lines, default) / `2` (8 public-domain song
  lines m0-m7) / `3` (all 22); `SUITE_SHIFT=st` (women: alto +10 with V2_VOICE=0.6, soprano +15 with V2_VOICE=1). Use
  the **clipped mean** (negative line scores = hallucinations) — snippet: `np.mean([max(0,r['acc']) for r in
  json.load(open(f))['lines'].values()])`. Whisper varies +-0.03-0.05 between near-identical renders: judge
  per-line changes, not one decimal. Real singers on the same meter (`d34_ref_asr.py`): altos 0.8-0.9 at C4-B4.
  ~12-15 min per suite of 14, ~25 min for 22 with 2 running in parallel.
- **Pitch:** `python3 d34_pitchacc.py TAG [shift]` (share of vowel frames within 50 cents, share > 3 st, voiced; set
  the same env as the render, incl. SUITE_SET and V2_VOICE). `scratch/d35_track.py LINE t0 t1` (pitch vs written note
  every 20 ms), `scratch/d35_bycons.py` (pitch change in the last 40 ms before each consonant; men from the library: hh
  -81, f -46, th -47, t -49, p -34, k -54, s +2, z -81, d -17, b -37 cents), `d35_wobble.py` / `d35_wobble_men.py`.
- **Source:** `d35_pt.py [word] [midi]` (OQ, SQ, ClQ, HNR, AC / DC flow, MFDR/AC, Ps / Pt swing; Holmberg 1988 men:
  OQ .60, SQ 1.82, ClQ .22, AC 0.26 l/s, DC 0.12 l/s; women AC 0.14, DC 0.09). `d35_source.py refs M|F` / `ours
  [midis]` (H1-H2, H1-A1, A1-A3, HNR on sung /a/; note: the refs label prints midi+138 in the old output, fixed now).
  `d35_fratio.py` (sung women / men formant ratios: 1.111 / 1.139 / 1.149).
- **Folds / range:** `d34_folds.py [Pl,..] [f0,..]` (held vowel, command sweep: output F0, glottal swing, true F0 by
  zero crossings; `WORD=me|ma`, V2_* env), `d34_range.py male|female [midis]`, `scratch/d34_ma.py` (held "ma" ladder).
- **Pitch maps:** `python3 pitch_map2.py build` (the man / V2_BODY), `PM_BUILD=1 V2_VOICE=<s> python3 pitch_map2.py
  build` for each voice type s in {-0.26, 0, 0.22, 0.60, 0.74, 1}, `V2_BODY=female python3 pitch_map2.py build`;
  ~1 min 45 s each. `PM_TAG=x` keeps a candidate body's maps apart (`pitch_map_*_x.json`). After adopting a body
  change: rebuild (or copy the tagged maps over the defaults) and re-stamp: `python3 -c "import json,glob,pitch_map2 as
  P; h=P.body_hash(); [json.dump(dict(json.load(open(f)), body_hash=h), open(f,'w'), indent=1) for f in
  glob.glob('../renders/pitch_map_*.json')]"`.
- **Gate:** `python3 gate.py` / `python3 gate.py record` after an approved body change. `gate.py` holds F0_Q1 = 176.4
  (the folds' pitch at Q = 1 with the zipper); a fold change moves it — update the constant with a comment.
- **Word bench:** `python3 d27_bench.py TAG` (41 words vs library men per phone; D34 2.95).
- **Listening files:** concat helper (ffmpeg, 0.6 s gaps, loudnorm -18): see `/tmp/cat.sh` in the old chat — recreate:
  `ffmpeg -i a.wav -f lavfi -t 0.6 -i anullsrc=r=44100:cl=mono -i b.wav ... -filter_complex "...concat...,loudnorm=I=-18"
  -b:a 128k out.mp3`. Put them in `renders/listen_dNN/` (mp3s are committed; wavs are git-ignored).

## 4. What we know about the remaining core problem (read before §5)

**The folds lock to the vocal tract's first resonance (F1) and then flip.** Evidence (d34-d35):
- Held vowels: commanded pitch is pulled under F1 (lock band ~0.8-0.95 x F1) and then jumps above it (male "ma" stuck
  at ~580 Hz for commands 650-900; her "me" 350 -> 279 Hz). Lines: dives into closures, +370 cents jump in a voiced
  closure ("a da"), the soprano's "to" -> y flip (+440 cents).
- **Mechanism, proven:** with the folds fed only the slow part of the supraglottal pressure (diagnostic `V2_DIAG=2`)
  the lock, the "a da" jump and half the closure dives vanish. It is level-2 source-tract coupling (Titze 2008). Our
  supraglottal pressure at the glottis swings ~18-20 cmH2O peak-to-peak at 5.6 cmH2O lung pressure (trace columns 6-8 of
  `v2.LAST_TRACE`: Ps, Pt, glottal flow).
- **Tried, not the fix:** wider epilarynx (0.5-1.0 cm^2), Titze 2002 intraglottal pressures (V2_GPRESS=titze), body-cover
  fold (V2_FOLD=bc), mass law QB=0 / 0.5 (Titze-Story constant cover mass; stops voicing high up), fold length /
  thickness laws V2_QL / V2_QT, zipper closure (V2_ZIP; helps tilt, not the lock). A **posterior leak** (DC flow,
  V2_PGAP / V2_PGAP_F / V2_PGAPQ / V2_PGAPH) damps the lock strongly (held "me" glides through F1) but costs ASR in
  every form (men: devoiced b/d/g, consonants; women: breathy) — rejected for both. Workarounds in place: jaw opening
  keeps F1 above the note (OPEN_*), the cricothyroid (CTV) keeps pitch up at voiceless consonants, rebuilt maps.
- **Why our folds may be too easy to drag:** pitch is set by ONE scalar Q (Ishizaka-Flanagan 1972): masses / Q,
  stiffness x Q, fixed thickness and length. At high pitch the folds become very light, so acoustic pressure moves
  them. Titze & Story 2002's muscle rules (`archive/phys_glottis.ts_rules(act_ct, act_ta, act_lc)`, from the old engine)
  keep the cover mass ~constant (d ln m / d ln f = -0.01), stiffness ~f^2, length ~f^0.27, thickness ~f^-0.22, and
  change the vibrating depth (body vs cover; register).
- **Also open, linked:** the man's flow pulse is too skewed (SQ 2.72, ClQ 0.15 vs men 1.82 / 0.22) while the glottal
  AREA opens and closes evenly (~2 ms each) -> his fundamental is ~8 dB weak (H1-H2 -6 vs men +3); the woman's H1-H2
  +2.6 vs real +7.5 at A3.

## 5. The agreed next run: rebuild the folds' pitch control (plan)

1. **Measure real singers crossing F1** (new tool): library women (NUS F, GTSinger altos) singing /i/ /u/ and y / w
   glides at A4-C5 (F0 above F1): F0 steadiness through the vowel and the glide (jumps > 100 cents per 10 ms, sd),
   and the same for men's /i/ /u/ at E4-A4. This is the target "no flip" in numbers. Also measure in vivo-like
   references from literature for supraglottal pressure ripple if available.
2. **Fold model:** replace the Q scaling with physiological control: inputs = cricothyroid (CT) and thyroarytenoid (TA)
   activations (and LCA adduction), mapped with Titze & Story 2002 rules to the body-cover parameters per frame (cover
   and body masses, stiffnesses, length L, thickness T, cover depth); the IF72 / body-cover dynamics in `v2.run` with
   per-sample parameters (pass arrays; LG already per-sample via V2_QL code path; masses via qm/qk). Keep the old path
   as a switch for A/B. Pitch control: the ear and the pitch map then act on CT (and TA by register: chest = TA high,
   head = TA low).
3. **Validate on the folds alone:** held vowels sweep through F1 (`d34_folds.py`): no lock band; phonation threshold
   pressure vs F0 near Titze 1992 (0.14 + 0.06 (F0/F0n)^2 kPa); flow pulse OQ / SQ / ClQ / MFDR vs Holmberg; source
   spectrum vs `d35_source.py refs`.
4. **Then the whole voice:** rebuild all pitch maps; suites (men SUITE_SET=3; alto +10; soprano +15), pitch accuracy,
   wobble / bycons, ranges (`d34_range.py`), the user's problem lines (n5, m0, n2, Happy birthday ladders via sing.py),
   gate (update F0_Q1).
5. **Listening set** for the user, old then new: n5, m0, n2, coat, Happy birthday soprano ladder (the "to" bend), a
   high-note ladder.
Risk: this touches the core of the approved voice; expect more than one run. Keep it a switch until the ear approves.

## 6. Other open items (after the folds)
- "words" in n5 -> "earth"/"your"/"you": w with "kw" colour (our w F3 ~2000; every high-F3 w shape is heard as l —
  `d32_shape.py` fits with BACKMIN/FRONTMIN found F3 only via a low-pharynx constriction) and a weak r after consonants.
- f / v: f too dark (centroid ~2100 vs men 3150-4060) and v vowel-loud; `SPEAKER_LABIODENT` + `V2_DIPLO` fix f's
  spectrum but v gets louder and ASR drops (0.679 -> 0.656). Folds stop (not breathy) when slightly abducted
  (`SPEAKER_VFRIC_ADD`): another fold-model limit.
- Stop bursts 20-40 dB weak; pitch dips before stops (t -131, p -98 vs men -49 / -34: coupling).
- "Amazing grace" muffled: unmeasured — check consonant levels (g r s h) and the vowel tilt on n2 before changing.
- Women: posterior chink is anatomically normal (Soedersten & Lindestad 1990) but costs ASR in our model; revisit
  after the fold rebuild.

## 7. Where everything is
- Run notes: `research/runs/d34/note.md` (range, breath noise, voices, colours, jaw tuning, VLEAD, flaps, SCLUST),
  `research/runs/d35/note.md` (wobble = stale maps, leak experiments, zipper, woman's formants, CTV, EYN, GWALL).
- HANDOFF.md items 62 (d34), 63 (d35). SESSION_2026-11-18_19.md §8-9.
- Listening: `renders/listen_d34/`, `renders/listen_d35/` (the latest: `male_*_d34_then_final.mp3`,
  `happy_birthday_*`, `soprano_n5_before_then_now.mp3`).
- Scores at the end (clipped ASR / pitch within 50 c): men 22 lines 0.725 / ~0.93; soprano +15 0.564 / 0.87; alto +10
  0.609 / 0.93; per-run JSONs in `research/runs/asr/` (GW3 = final men, SOPF2 / ALTF2 = final women).
- Claude.ai project doc `claude/speaker-overnight-2026-11-19.md` mirrors the short state.
