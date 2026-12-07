# d106: the d105 points checked on the Ghosthack dry vocals (2026-12-07)

**Question.** The user 2026-12-07 02:11: "I have found good material ... just analyze for now". Do the d105 points hold on these professional dry vocals?

**Prediction.** The same points within the d105 ranges; pop singers may differ from the classical VocalSet singers.

**Tunnel check.** 1. Both voices. 2. The d105 measures. 3. Four professional dry singers. 4. All their aligned phrases. 5. "just analyze".

User: "I have found good material for you of professional singing, the Dry folder contains them. just analyze for now".

**Material.** Ghosthack sample packs, the Dry files only:
- woman "female17" (Advent 2017 Day 1; left channel, because its two channels differ);
- woman "jaki" and man "rock" (Advent 2020 Day 16);
- man "demitri" (AC2024 Day 22: the lead intro and chorus; harmonies left out).

About 40 s per singer, 159 held vowels and 86 consonant spans. Two singers per sex, so this is a check, not a new
corpus.

**Licence.** Royalty-free for making music. AI training is not addressed in the pack's notes. The material is used
for analysis only until that is settled.

**Mechanism.** The same d105 code (`d106_run.py` reuses d105's align / feat / analyse). The comparison table is in
`compare.txt` (`d106_compare.py`).

**Evidence.** Agrees with d105:
- The front-vowel ring and valley. ee ring at 2.5 kHz (men) or 3.0 kHz (women), 22-26 dB over the 1-2 kHz valley.
- Women's rings sit higher than men's.
- Vowels close from the top 45-65 ms before a consonant.
- Pitch changes take about 0.2 s.
- Vibrato 5.5-5.8 Hz.
- Notes settle on pitch within 0.06-0.09 s.

**Sharper in these professionals:**
- **Vowels arrive faster:** 0.7-5 kHz within 3 dB of the held vowel 2-12 ms after the opening, against 20-40 ms in d105.
- **Lower noise at 250 Hz-1 kHz** (−28 to −35 dB).

**Correction to d105 point 6.** Checked singer by singer, the darkening over a held note is a pop-singing trait in
both sexes, not a male trait:
- the darkening at 0.7-5 kHz from the note's start to its end: 1M −4.9, 2M −4.8, AlbumDB −6.8, 4F −2.7, rock −7.6,
  demitri −1.6, jaki −2.3, female17 −15.4 dB;
- the 20 VocalSet (classically trained) singers stay between −2.5 and +4 dB.

**Differs (only 2 singers each, so weak):**
- the men's high cut is lower (2.2 kHz; d105: 3.3 kHz);
- the women's is higher (3.7 kHz);
- the women's pitch is halfway through a change already before the consonant (2 singers).

**Reading.** See the points / findings above.

**Heard.** Not a listening item (a measure).

**Trace.** `d106_run.py align|feat|analyse`, `d106_compare.py`.
