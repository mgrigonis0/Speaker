# d23 — a library of real words, and what it says about ours (Opus 5.5, 2026-11-18)

**Question.** The user on d22: the moon line still sounds alien. Their proposal: gather as many real spoken and sung
words as possible and get a feel for how words should sound.

**Prediction.** If ours is alien by design rather than by detail, the same deviations recur across words (a whole
vowel set, a whole consonant class), not one word at a time.

**The library** (`refs.py`; `data/refs_index.json`: 25,152 keys, 410,521 word tokens):

| source | what | tokens |
|---|---|---|
| NUS-48E sung | 12 men + women, phones only: words as phone runs | 7,192 men's |
| NUS-48E read | the same singers reading the same lyrics: paired speech | 7,192 men's |
| GTSinger English | studio sung, word + phone TextGrids | tenor 2,108; altos 3,092 |
| LibriSpeech | dev-clean, test-clean, train-clean-100 shards 0-3; read speech with MFA word / phone alignments (gilkeyio/librispeech-alignments, CC BY 4.0); fetched 2026-11-18, 2.5 GB | 189,550 men's |

- Every word of the three lines now has real tokens, e.g. boat 29 spoken, gently 15, moon 17, cold 47 + 3 sung,
  night 127 + 12 sung, give 120 + 6 sung, the 12,366 + 100 sung, down 265 + 10 sung (men).
- `word_compare.py LINE WAV [words]`: each of our words against its real tokens (up to 40 sung + 40 spoken, men),
  phone by phone. It flags where ours sits outside the real 10-90 %.
  - per phone: duration, voicing, F0 and its steps, level, F1 / F2 at 20 / 50 / 80 %, obstruent band shares
  - a picture per word: ours + 4 sung + 4 spoken (`word_*.png`)

**Reading** (moon line, d22 render):
1. **Our vowels sat back of real English.** `d23_vowels.py`: every vowel's mid F1-F3, men, sung (NUS + GTSinger;
   150 each) and spoken (NUS read + LibriSpeech).

   | | aa | ah | ao | uh | ow | ey | ay start |
   |---|---|---|---|---|---|---|---|
   | our target F2 | 1082 | 1023 | 877 | 1012 | 964 | 1637 | 1082 |
   | sung men's F2 | 1268 | 1368 | 1128 | 1428 | 1153 | 1903 | 1443 |

   - The targets came from VocalSet's classical cardinal a e i o u (isolated, dark) and MRI-mapped extras. Every vowel
     was darker and further back than sung English.
   - In the words: "and" F2 1133 (real 1662), "night"'s ay 1082 (real 1604), "the" 1047 (real 1460).
   - Refitted all 20 targets (monophthongs at 50 %, diphthong starts / ends at 25 / 90 %) to the men's sung English
     (`d23_fit.py`, `renders/g_vowels_eng.json`, `SPEAKER_VSET=eng`). Fits within ~5 % on F1 / F2, except ii F2
     1863 (target 2193) and ey1 1766 (2036): the posture prior.
   - After: the F2 flags on ay, "and", "the" and ih clear.
2. **Rendered F1 runs ~50-150 Hz above the targets** (ih target 479 → 525 in "give"; ah 646 → 700). The real words'
   vowels are lower still: unstressed "the" 412, "moon"'s uw 344. Open: the reduced vowels (AH0 = schwa, d18's 'ax'
   536 / 1430 measured), and why the rendered F1 sits above the target.
3. **Nasal murmurs:** F1 450-590 Hz against the real ~280-320 (d8's open item: the murmur F1 and bandwidths).
4. **Stops:** g / k / d / t put their energy at 0.5-1 kHz with 1-4 kHz 10-20 dB under the real (no burst in the
   mids), and k's release hisses at 4-8 kHz (d22). C4.
5. **Pitch:** our F0 within phones is ~3× steadier than the real (largest 5 ms step 0.1 vs 0.3-0.8 st), with no
   vibrato.
   - `SPEAKER_VIB=1`: the men's vibrato as measured (5.2 Hz, sd 0.20 st, 780 long vowels), on notes ≥ 0.4 s.
   - Its onset (0.15 s delay, 0.25 s fade-in) is not measured: flagged.
6. "cold"'s ow before dark l: real F2 827, ours 1246. The l's darkening of the vowel is missing.

**Renders.** `renders/d23/{moon,row,sells}_{7b_english_vowels,7c_english_vowels_vibrato}.wav`. Both are d22's set
(RADKIN 0, AADD 0, EAR_HUMAN, LOCUS, EXP 3, NVN) plus `SPEAKER_VSET=eng`; 7c adds `SPEAKER_VIB=1`.

- Map: 03 (vowel targets refitted to sung English), 04 (pitch: vibrato). A discovery line for the library.
