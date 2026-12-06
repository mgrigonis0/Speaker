# Speaker — data: what we have, what it is good for, what we still need (live, 2026-11-05)

One list of every data set and published source the body or its measures rest on. Update in the same commit as any run
that adds, uses or invalidates data (`RUNS.md`). Data files are not in git; the container is wiped between sessions:
re-fetch with the tool named. **For the bench: `tools/setup.sh` (one command: packages, NUS labels, the bench's eight sung
files first, then every NUS wav, then torch for the recognizer); the atlas's templates of the six men (`renders/atlas/refs.npy`,
statistics, not audio) are in git.** Licences: data marked **non-commercial** give statistics only, never shipped audio or
tables; if Speaker is ever sold, ask the authors or replace the source.

## 1. Data sets (recordings, scans, measurements)
| ID | Set | What | Where / fetch | Licence | Status | Used for |
|---|---|---|---|---|---|---|
| D1 | NUS-48E (12 singers, sung + read, phone labels) | sung consonants, timing, releases, VOT | `/home/claude/data/nus*`; `tools/fetch_phase_data.sh` + `tools/fetch_nus_all_wavs.py` | re-upload labelled CC BY, provenance unclear: statistics only | verified (label clock fixed, M4) | consonant references (M4, M5, M8, M14, M15, M16), holds (Phase M) |
| D2 | VocalSet (men / women, row line, scales, male long-tone /a/) | real singing, vowels, LTAS, clicks | `prototype/refs/vocalset`; `fetch_phase_data.sh` | CC BY | verified (uncalibrated: within-file levels) | vowel targets, brightness, word judge reference |
| D3 | GTSinger English (Zhang et al., NeurIPS 2024): 3 studio singers (EN-Tenor-1 man, EN-Alto-1/2 women), 48 kHz / 24 bit, manual word + phone TextGrids, music scores (musicxml), technique groups + Control_Group (natural) + Paired_Speech_Group (same lyrics spoken) | sung English words and clusters NUS lacks; note changes against real scores; sung vs spoken | `/home/claude/data/gtsinger/English` (all 2033 files, 0.67 GB, fetched 2026-11-18 from huggingface.co/datasets/GTSinger/GTSinger, reachable from the workspace); word index `prototype/gts.py index|find` (558 words, 5200 tokens; e.g. down 28, give 12, one 17, cold 3, night 15; no boat / gently / moon) | CC BY-NC-SA: statistics only | fetched, indexed | word comparisons (d15-) |
| D4 | Ruthven et al. 2023 rt-MRI masks (5 adults) | midsagittal walls, tongue outlines | `/home/claude/data/ruthven` | CC BY | verified | the geometric tongue and walls (`g_anatomy`, `g_tongue`, `g_tract`) |
| D5 | Mainka et al. 2015 singer MRI (13 men) | speech vs singing tract | `/home/claude/data/mainka` | CC0 | verified | singer's larynx / hypopharynx (LARYNX_DROP, HYPO_WIDEN) |
| D6 | Dresden Vocal Tract Dataset (1 man, 1 woman) | 3D tracts + measured transfer functions | `/home/claude/data/dvtd` | CC0 | verified | area → sound check (G-a.2 L3: 1D flat cuts fail 7/16) |
| D7 | USC 75-speaker, 2D rtMRI (35 men used) | VCV, bVt, postures, 83 fps, 2.4 mm | `/home/claude/data/usc75`; figshare 26416990 | CC BY | **audio lags video ~67 ms** (correct per file); M11 timing used; M17 invalid; M18 valid on sub004 only | kinematics (M11); large contrasts only |
| D8 | USC 75-speaker, 3D volumes (35 men, 40 women) | held consonants (ala, asa, asha, afa, atha …), vowels, clench, yawn; 1.25 mm | `/home/claude/data/usc75_3d` (ala asa asha afa atha r1, 35 men fetched 11-05); figshare 26420580 via `remotezip` | CC BY | fetched, **not yet measured** (teeth dark like air: method needs its own check) | /l/ side channels, front cavity of s sh f th, women's vowels |
| D9 | MOCHA-TIMIT msak0 (1 man, 460 sentences, EMA 500 Hz + EPG) | jaw, lips, tongue tip / blade / dorsum, velum coils | `/home/claude/data/mocha` (user upload 11-05, re-uploaded 11-08 v1.1; re-upload if wiped; server closed to our tools; maps0 also uploaded 11-08: **no velum coil, no labels** per its README) | **non-commercial** | verified (units, frame) | jaw positions and share (M19); EPG: no midline tip contact for this speaker |
| D10 | Story 1996 / 1998 / 2008 area functions; Story 2005 model | MRI vowel shapes, male + female | in code (`vt_model.py`, `story_vt.py`) | paper | verified | S1 checks, vowel substrate (old line) |
| D11 | Whisper small.en | word recognition (judge) | `/home/claude/data/whisper` | MIT | verified | K-a word score |
| D13 | M25: NUS men's vowel formants, running sung English (`renders/m25_nus_vowels_sing.json`) | vowel targets for words | derived from D1 | statistics only | verified (probe checked on VTL) | R23 |
| D14 | TADA 0.982 (Haskins; Nam, Goldstein, Saltzman): English gesture dictionaries (`gest/english/gparams.txt`, `seg2gest.txt`, `coupling.ph`) + code | gesture targets, natural frequencies (C 8 Hz, fricatives 10, glottis 16, V 4; critically damped), onset in-phase / coda anti-phase coupling, activation spans (onset C ~60° of the cycle, V ~200°) | user-attached zip, unpacked at `/home/claude/ref/tada` (NOT in git) | **non-commercial, no redistribution** (Haskins): reference only, values cited, no files or code copied into Speaker | read 2026-11-08 (code read, not run: MATLAB) | plan timing rebuild (R25-) |
| D15 | wav2vec2 lv-60 espeak phone recognizer (Xu, Baevski & Auli 2021; `facebook/wav2vec2-lv-60-espeak-cv-ft`) | which phone a listener trained on human speech hears | `/home/claude/data/hf` (downloaded by `prototype/phone_ear.py`; needs `pip install torch transformers` from PyPI, the pytorch.org index is blocked here) | Apache-2.0 | checked on NUS men's sung phones: 72 % right (vowels 48 %) | human bench (R41) |
| D12 | VocalTractLab (GPL) | a working articulatory synthesiser | `/home/claude/ref/vtl` (build per `tools/vtl/README.md`) | GPL: read / run only | **reference bench since 2026-11-07** (PLAN §5b: plan bench / physics bench; its targets are German, not ours) | how a working plan and physics sound; split tests R18-R23 |
| D16 | Multilingual Spoken Words Corpus (MLCommons; Mazumder et al., NeurIPS 2021): 340k keywords, 23.4 M one-second clips cut automatically from Common Voice, 50 languages (English 1957 h) | almost any English word, spoken, many voices; home microphones, automatic cuts: for 'how people say X', not fine detail | huggingface.co/datasets/MLCommons/ml_spoken_words (not fetched) | CC BY 4.0 | candidate | spoken word checks |
| D17 | LibriSpeech (Panayotov et al. 2015) with Montreal Forced Aligner word + phone times (gilkeyio/librispeech-alignments): dev-clean, test-clean, train-clean-100 parts 0-3 | how people *speak* a word: many men and women, read speech, clean | `/home/claude/data/libri` (6 parquet, 2.4 GB, fetched 2026-11-18); with D1 + D3 in the unified index `/home/claude/data/refs_index.json` (`prototype/refs.py index / find / load`; 25,152 words, 410,521 tokens). Re-fetch all: `tools/fetch_word_library.sh` | CC BY 4.0 | fetched, indexed | word comparisons (d23-) |
| D18 | Annotated-VocalSet (Zenodo 7061507; CC BY 4.0) | per-note start / end, sung F0, MIDI, **lyric syllable** for all VocalSet files incl. the excerpts (Row Row Row Your Boat (English), Caro mio ben, Dona nobis pacem; straight / vibrato / spoken) of all 20 singers: women singing English words with note timing | `/home/claude/data/annot_vocalset/x` (csv only; the zip's ContourPlotter.exe not extracted) | CC BY 4.0 | fetched 2026-12-05 | her line bench (her words, consonants, joins vs 9 women) |
| D19 | LM-SSD, Larynx Microphone Singer-Songwriter Dataset (Zenodo 20287765) | 4 amateur singers (2 F, 2 M), English pop, close mic (no guitar crosstalk takes: 60, women 78 min, men 113 min), lyrics | `/home/claude/data/lmssd/LM-SSD` | CC BY 4.0 | fetched 2026-12-06 | women / men singing English words |
| D20 | AlbumDB (Zenodo 19683001) | 10 raw dry lead vocals, one male indie singer | `/home/claude/data/albumdb/stems_raw` | CC BY 4.0 | fetched 2026-12-06 | the man's "ring" |
| — | SingVERSE (Amphion, HF `Amphion/SingVERSE`, arXiv 2509.20969; checked 2026-12-05 at the user's request) | 18 h paired noisy / clean singing; 17 singers: 10 music-academy students (covers, mostly Mandarin; English: Perfect, Days, Letting Go, You're Beautiful, Que Sera Sera, Yesterday Once More, Wonderful Tonight, Just the Two of Us, Nothing's Gonna Change My Love for You), 7 concert sets whose clean vocals are stems extracted from official releases (Taylor Swift, Ed Sheeran, Jay Chou, ...) | not fetched (singer / song columns read over HTTP ranges) | tagged CC BY 4.0, but the tag cannot cover the concert stems (commercial releases), and no rights statement for the students' covers | **not used**: licence not trustworthy; no lyrics or timing; gender unlabelled | — |
| — | Also rejected 2026-12-05: GTSinger (CC BY-NC-SA, notes only as before), Opencpop (CC BY-NC-ND, Mandarin), CrawlSinger-OS (tagged MIT but repackages GTSinger / M4Singer / Opencpop; Mandarin; mostly synthetic) | | | | | |
| — | LibriTTS-R (Koizumi et al. 2023) | **not a reference for us**: its audio is LibriTTS restored by a neural model (Miipher), so its fine detail is generated, not measured | openslr.org/141 | CC BY 4.0 | rejected 2026-11-18 | — |

## 2. Published numbers the body runs on (sources read)
Every number in the body is in `map/parameters.md` with its kind (pub / meas / cal / hand). The published sources read
first-hand are listed in `notes/sources-read-2026-11-04.md`; the ones read only through a summary are flagged there and in
`map/open-items.md` D. Key ones: Titze & Story 2002 (fold rules), Hanna et al. 2016 (tract losses), Lulich 2012
(subglottis), Dang 2016 (velum), Massey 1994 (release rate, transient level), Birkholz 2014 / Stevens 1998 (jet noise law),
Birkholz 2013 (coarticulation), Rothenberg 1968 (cavity expansion), Hoole & Bombien 2014 (glottal timing in clusters),
Story & Vorperian 2018 (female body), Jongman 2000 (fricatives), Monson 2014 (high frequencies).

## 3. Needed to progress (research still to do), by plan step
| For | Need | Candidate | Status |
|---|---|---|---|
| P0 organ budget | which acoustic cues listeners use for each English consonant, with sizes | speech-perception literature (e.g. Stevens 1998 ch. 7-9; Jongman 2000; Kent & Read) | to read |
| Closures per sample | how real contact forms and peels (contact length vs time) | EPG of other speakers (MOCHA female has EPG; ACCOR / other EPG sets); Fuchs; Hanson & Stevens 2000 two-stage release | to search |
| Jet noise | the law's gains and spectra from a source we can read in full | Birkholz 2014 PDF (read via fetch only), Stevens 1998 ch. 3, Narayanan & Alwan 2000 | partly read |
| Voice bar | skin / neck vibration transfer to the air | accelerometer studies; VocalTractLab's laryngeal-wall path (read) | to search |
| Jaw across people | jaw in more than one man, in singing | Haskins HPRC (8 speakers, EMA), mngu0; singing: none open found | to check access |
| Velum support | how far a raised velum moves under oral pressure | rtMRI (D7) with an eye check of the large tokens; Kuehn & Moon 1998 (paywalled) | open |
| High frequencies | 3D front-cavity response, sibilant spectra | D8 volumes; Blandin 2021 / VocalTractLab3D methods | open (now affordable offline) |
| Lyrics front end | English text → phonemes for any lyric | CMU dict (in use), syllabification rules | partial |

## 4. Access (hosts)
The sandbox reaches: zenodo, github, pypi, huggingface (+ its storage hosts), figshare + its S3 host. Closed: the CSTR
data server (MOCHA, mngu0: user downloads), sail.usc.edu, publisher PDFs behind bot checks (never worked around).
Allowing a host is the user's setting (claude.ai → Settings → Capabilities).
