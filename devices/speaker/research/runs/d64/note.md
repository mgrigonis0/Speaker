# d64 — is our tongue tip curled back? (2026-12-01 02:42-, Opus 5.5)

**Evidence.** User 02:42: "for consonants, still sounds too smooth and buttery. In trying to replicate it on my own I
think it has to do with how the tip of the tongue is pressed against the ceiling of the mouth. Its almost as if the tip
of the tongue is pressed against the ceiling, but curved backwards a bit which gives a deeper harder tone."

**Question.** Do our t d n l show a curled-back (retroflex-like) tip?

**Prediction.** Retroflexion's signatures (Stevens 1998; Hamann 2003): F3 dips toward the consonant against its own
vowel (independent of the long tract, d62), and the release burst is lower / darker.

## Measured (`d64_retro.py`; V C V; GT tenor speech and sung, NUS men sung, ours = the 289 phrases, lines:L62)
| | dF3 into t / d / n (Hz) | out of t / d / n | burst centroid t / d (Hz) |
|---|---|---|---|
| GT speech | +14 / +11 / +17 | +22 / -16 / +1 | 2305 / 2415 |
| GT sung | +22 / +5 / +23 | +24 / -14 / +60 | 2180 / 2155 |
| NUS sung | +26 / +11 / +23 | +30 / -67 / 0 | 2266 / 2154 |
| ours | **-113 / -85 / -68** | +85 / +30 / -5 | **2000 / 1708** |
l: ours +33 in / +62 out, singers +17..+46 / -16..+24: not curled.
Geometry at the holds (22 suite plans): t d n narrowest 2.4 cm behind the lips, a 1.6 cm contact, the space in front of
it 1.6 cm long and 3.6-4.9 cm^3 (s: 0.8 cm, 1.1 cm^3).

## The hard / soft axis (user 02:53: Russian's hardness and softness signs)
Russian's contrast is the tongue body under the same tip (Padgett et al. 2024, ultrasound; Padgett & Tabain 2005):
hard = velarized, the body raised and backed toward the soft palate (F2 at the consonant low, ~1000 Hz into [i]);
soft = palatalized, the body raised and fronted toward the hard palate (F2 high, ~1550-2400 Hz); similar height, the
difference is backness. English t d n sit between (tenor d F2 1590-1644). Ours: d 1417, n 873, l 1393 (d62): on the
hard (velarized) side, with the tip curled (above). The "space" control of d62 is this axis: soft - English - hard.

**Mechanism.** (to trace) Going into t d n our F3 falls 70-110 Hz while real speakers' and singers' stays level or
rises, and our bursts are 300-700 Hz darker: the signature of a tip curled back with a cavity under / in front of it.
Only on the way in: the tip's approach (a virtual target past the palate, KIN_MRI) seems to curl it on its way up.

**Tunnel check.**
1. A shape fault in the tip's gesture, found from the user's own articulation, measured against three references.
2. Places: the tip's approach path and its virtual target, the front cavity, the tongue model's tip (curl) parameter.
   Not yet: the tongue contour itself at the approach.
3. Complete: an apical-laminal alveolar contact (tip up and forward, no curl, small front cavity), approached without
   curling, as real English t d n.
4. Every t d n (and the bursts' colour, d57).
5. User's own diagnosis; nothing changed yet.

**Reading.** Prediction right: our t d n carry a retroflex-like F3 dip on the way in (-70..-110 Hz vs +5..+26) and darker
bursts (-300..-700 Hz). The user's "tip curved backwards" is in the data.

**Heard.** The user's description is the evidence; no new render yet.

**Trace.** Plan geometry at the holds; the tongue's contour along the approach is next.
