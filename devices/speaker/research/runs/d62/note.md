# d62 — the tongue body in consonants (2026-11-30 22:26-, Opus 5.5)

**Evidence.** User 22:06: "all of the pronunciation is made very smooth and buttery. there's no edge"; 22:14: "Its about
how much space there is in the mouth when producing the consonant ... the l: the tip is pressed upwards, but the back of
the tongue can be pressed downwards or upwards. if its pressed upwards - the l comes out smoother and more buttery, if
it is downwards, its more edgy and hard".

**Question.** Is our tongue body pressed up (little space) during tip consonants, compared with real English?

**Prediction.** Our t d n l are darker (lower F2 / F3) than the same men speaking and singing, and the tract behind
the tip's contact is narrow.

## 1. Locus equations (`d62_locus.py`; F2 at the vowel's onset vs its middle)
| C | speech k / locus | sung k / locus | ours k / locus (n) |
|---|---|---|---|
| t | 0.71 / 1685 | 0.25 / 1607 | 0.67 / 1616 (9) |
| d | 0.48 / 1646 | 0.31 / 1620 | 0.56 / 1484 (14) |
| l | 0.61 / 1403 | 0.38 / 1446 | 0.14 / 1358 (24) |
| r | 0.71 / 1412 | 0.42 / 1484 | 0.12 / 1135 (19) |
The sung fits are loose (r 0.3-0.5: LPC on long sung vowels), so their slopes are diluted; this meter does not separate
the three cleanly. l's middle F2: speech 1351, sung 1354, ours 1392: the same.

## 2. Formants in the consonant (`d62_cform.py`; l, n middle; t, d 8 ms after the release), medians
| | speech F1 / F2 / F3 | sung | ours (n) |
|---|---|---|---|
| d | 425 / 1644 / 2465 | 442 / 1590 / 2657 | 404 / **1298** / **2074** (11) |
| n | 259 / 1519 / 2269 | 337 / 1445 / 2284 | 291 / **847** / **2037** (7; a nasal pole may sit in F2) |
| l | 344 / 1364 / 2433 | 396 / 1354 / 2644 | 404 / 1392 / **2367** (23) |
Ours d, n 300-700 Hz lower in F2 and 200-600 Hz lower in F3; l's F3 280 Hz under the sung.

## 3. The tract at the hold (m5, m3, n1 plans)
The narrow stretch (< 0.5 cm^2) of t d n l is 1.6-2.5 cm, sometimes 4.6-5.7 cm (the whole front of the tongue up:
m5 d 2.71, l 4.81; m3 l 1.61; n1 t 4.45). The six cells just behind it are 0.3-0.7 cm^2: the tongue body sits high
right behind the contact. (EPG / MRI: an alveolar contact is ~1 cm.)

## 4. On 289 phrases (renders/lines/L62: the GTSinger tenor's own words and notes, today's default; n 80-130)
| | speech F2 / F3 | sung | ours (289 phrases) |
|---|---|---|---|
| d | 1644 / 2465 | 1590 / 2657 | 1417 / 2201 |
| n | 1519 / 2269 | 1445 / 2284 | 873 / 2054 |
| l | 1364 / 2433 | 1354 / 2644 | 1393 / 2342 |
Locus slopes: ours like the sung (loose fits everywhere; the meter does not separate).
**The vowels too** (`d62_vform.py`, middles, F1 / F2 / F3): ours F3 2088-2408 against the tenor sung 2530-2735,
speech 2251-2591, NUS's six men sung 2381-2688; front vowels' F2 low too (iy 1804 vs 1988 / 2155, ih 1660 vs 1850 /
1836, ae 1427 vs 1598 / 1523). F1 alike. **The low F3 is the whole tract's, not the consonants'.**
Our vowels' tract length (frame_areas): 17.7-19.0 cm with the singer's posture (V2_SING: larynx 0.8 cm down, the
hypopharynx widened), 16.5-17.8 cm without; a uniform tube with the singers' F3 (2550-2700) is ~16.2-16.9 cm.
Even the speech posture leaves F3 at 2140-2460: the body is a larger man than these singers, and the singer's posture
adds 1.2 cm. Pack renders/listen_d62/all.mp3 (ours | the tenor, 12 phrases).

**Mechanism.** g_cons.target lays only the tip's constriction on the vowel's tongue body; the body behind the contact
is the vowel's (and the tip's virtual target past the wall drags the blade up with it). Nothing sets how much space
the consonant leaves behind its contact: there is no tongue-body gesture of the consonant's own.

**Tunnel check.**
1. A missing degree of freedom (the consonant's own body), not a setting.
2. Places: the tip's target (virtual target past the wall), the body's carry-over from the vowel, the contact length.
   Not yet: the lateral opening of l (the model has one area per cell: an l is a slit, not two side channels).
3. Complete: each tip consonant has its own body posture (how far the back is down) and contact length, blended with
   the vowel's by a measured weight; a "space" control moves it from sung to spoken values and beyond.
4. Every t d n l s z r, every line.
5. The user's description led straight here; nothing changed yet.

**Reading.** On 22 lines our tip consonants looked darker; on 289 phrases the darkness is the whole voice: every vowel's
F3 300-500 Hz under the singers', from a tract 1-2.5 cm longer than theirs (body size + the singer's lowered larynx).
The buttery sound is first the whole tract's length and shape; the consonants' own tongue body comes after.

**Heard.** Pending.

**Trace.** Plan frames at the holds (above); the per-sample trace adds nothing for a held posture.
