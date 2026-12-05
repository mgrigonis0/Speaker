# d98: the artifact after "sing" (d97's larynx lowering jumped)

**Question.** The user 00:42 on d97's B: "there's an intersting artifact right after g in sing, check it."

**Prediction.** A step in the tract at the ng -> a join.

**Mechanism.** `d98_len.py` / `d98_prot.py` / `d98_track.py`: her tract length, the plan's lip protrusion and F0 / F1-F3
every 10 ms around the ng release of "would sing a song". d97 lowered the larynx by moving the posterior wall's bottom
(g_tract `low`); the wall is resampled every 0.25 cm, so a tiny protrusion change (0.011 cm) flipped the length by a cell.
Fix: the lower 3 cm of the tube (epilarynx and hypopharynx) is stretched by SPEAKER_RNDLAR x protrusion, continuously.
uu / oo refitted for both voices under it (`../d97/d97_fit.py`, damped correction, best pass kept; the held male u's
measure jumps 350-450 Hz pass to pass). d97's first fit kept in `../d97/v1/`.

**Tunnel check.** 1. Every protrusion change, both voices. 2. Wall resampling, the cache, the cut at the epilarynx.
3. A larynx moving smoothly. 4. Every frame. 5. "artifact right after g in sing".

**Evidence.** Her length at -30 / -20 ms re the ng release: 15.29 -> 15.67 cm in one frame (d97) vs 15.29 -> 15.31
(fixed); RNDLAR 0: 15.29 -> 15.30. Her F2 after the release dipped 1913 -> 1040 -> 1909 at +30-50 ms (d97); fixed:
1995, 1919, 1880, 1881. Refit: his uu 347/960, oo 487/903 (targets 378/997, 497/910); hers uu 461/1111, oo 552/1039
(459/1105, 555/1035).

**Reading.** The artifact was the length jump; gone. (Her "a" after ng sits at F2 ~1900: an eh-like a, older than d97.)

**Heard.** Pending: `listen/man_woman_fixed.wav` (man | woman, same notes, today's defaults).

**Trace.** `d98_len.py`, `d98_prot.py`, `d98_track.py`; `D97_PASSES=4 D97_STEP=0.6 SPEAKER_RNDLAR=1 ../d97/d97_fit.py male / female`; `d98_listen.py`.
