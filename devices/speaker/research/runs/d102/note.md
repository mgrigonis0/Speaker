# d102: how real voices sound, by band and by situation (LM-SSD, AlbumDB)

**Question.** The user 20:40: use the new material "not for pitch ... for understanding how a voice sounds, the
frequency constructions per time while singing and in consonant changes, vowels, where the rings are, where the weight
is per time per situation"; 3F excluded ("weird phasing wobble"). Where do ours differ?

**Prediction.** The man darker than real men above 2.5 kHz (d78: our male H1-A3 ~16 dB vs trained men ~1; the user:
"man's voice is ... more muffled").

**Mechanism.** `d102_ltas.py`: long-term spectrum of voiced frames: weight 100-500 Hz, body 0.5-1.5 k, presence 1.5-2.5 k,
ring 2.5-4 k, air 4-8 k (dB re the voiced total), tilt. `d102_situ.py`: the same per frame class, without alignment:
held vowel, vowel onset (60 ms after a consonant), vowel offset (60 ms before one), low voiced (nasals, l r w), noise
(fricatives, bursts). Real: LM-SSD woman 4F, men 1M 2M (close mic, no guitar bleed; CC BY 4.0), AlbumDB lead (man,
raw; CC BY 4.0). Ours: the 16 suite lines at the real singers' median pitch (man 192 Hz, woman 242 Hz).

**Tunnel check.** 1. Timbre by band and situation, both voices. 2. Source, tract, radiation, noise. 3. Real singers
singing words. 4. Every voiced class. 5. "more muffled".

**Evidence.** Whole voiced (`real.json`, `ours.json`; presence / ring / air, dB; tilt dB/oct):
| voice | presence | ring | air | tilt |
|---|---|---|---|---|
| real man 1M | -22.0 | -27.3 | -33.7 | -8.7 |
| real man 2M | -10.2 | -14.0 | -23.3 | -7.1 |
| real man AlbumDB | -12.5 | -21.0 | -27.3 | -6.8 |
| **our man** | -15.4 | -24.8 | **-38.4** | -9.5 |
| real woman 4F | -19.5 | -23.9 | -28.6 | -7.2 |
| **our woman** | -13.1 | -19.9 | -28.5 | -8.1 |

By situation (`situ_real.json`, `situ_ours.json`; ring / air): held vowels: men 1M -30.5 / -36.6, 2M -13.8 / -23.8, AlbumDB
-20.1 / -27.0, ours -24.4 / **-39.4**; woman 4F -23.1 / -28.3, ours -19.6 / -27.5. Onsets, offsets, low voiced and noise
are within the real singers' spread for both (noise: air -1 dB in all).

**Reading.** The man's muffle is the air band (4-8 kHz) in held vowels: 12-15 dB under AlbumDB and 2M, below even the
darkest real man (1M). His weight and ring sit inside the real men's spread. Her balance is close to 4F's, a little bright
in presence / ring (+4-6 dB; one real woman only). The consonant situations are not where they differ.

**Heard.** Not a listening item (a measure).

**Trace.** `d102_ltas.py real / ours`; `d102_situ.py real / ours`.
