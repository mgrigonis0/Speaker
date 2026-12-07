# Overnight plan, 2026-12-07 (user: "sure, and let me know your aims for the run")

**Rules.**
- Nothing becomes a default overnight: every candidate waits for the user's ear in the morning.
- Commit and push after every step.
- The gate stays green.
- Each run note has its required parts.
- The standard procedure applies (RULEBOOK): over time, same material, judged against the range of all real singers.

## Aim 1: the Row bench (d108)

Ours sings the same song as 20 real singers, and is measured exactly like them.
- **Material.** VocalSet "Row, row, row your boat": 9 men and 11 women, straight takes, already aligned (d105).
- **Ours.** The man and the woman sing the song's melody in each real singer's own key and tempo: key from the
  singer's median pitch, tempo from the singer's length. The rhythm is the song's, set as plain notes. No copied pitch
  line or fine timing (the d104 lesson: that jumbled the consonants).
- **Measure.** The d105 pipeline (align, features, events) on ours, as on the real singers.
- **Compare.** Per d105 point:
  - held-vowel envelopes and rings;
  - noise between the partials;
  - vowel entry and exit by sound class;
  - consonant lengths and spectra;
  - pitch changes and vibrato.
- **Done when:** the bench runs end to end in one command, and every point reports ours against the real range
  (inside or outside the middle half of the singers, and by how much).

## Aim 2: a ranked list of faults

- Every fault ranked by how far outside the real singers' range it falls, for each voice.
- Word clarity (Whisper) on the same song: ours against the 20 real singers. This also tracks the user's "pronunciation
  could be more human-like overall".
- **Done when:** a table and one over-time figure per top fault, each fault named by sound, moment, band and size.

## Aim 3: the top faults traced, with one candidate change each

Expected top faults, from d107: the woman's ring and the man's oo / oh. Aim 2 may reorder them.

| Fault | Today | Target |
|---|---|---|
| **The woman's ring** | At 2.0-2.9 kHz; 3.2-4.5 kHz 3-12 dB weak | Ring at 3.0-3.4 kHz; 3.2-4.5 kHz inside the women's middle half; no other band pushed out of range |
| **The man's oo** | Nothing at 2.2-4.5 kHz (−23 dB); 0.7-1 kHz +17 dB | Both inside the men's middle half |
| **The man's oh** | 1-1.6 kHz +13 dB | Inside the men's range |

For each:
- First trace the cause in the tube: which cavity or constriction sets that ring, and its damping.
- Then one change, scored on the Row bench and the held vowels.
- Then a same-notes man|woman A/B on "bright jungle voices".

**Done when:** each has a measured candidate and a listening pair, or a written reason why not.

## Aim 4: the morning report

What was found and what is waiting for the ear: one pair per decision, with a one-line reason each. It is also saved to
the project.
