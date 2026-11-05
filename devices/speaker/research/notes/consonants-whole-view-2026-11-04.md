# Consonants — the whole picture (2026-11-04 evening)

User: "feels like youre tunnel visioning again. instead of tunnel visioning take the whole parts into account, think of
the consonant reproduction and see where it's coming from. and think how we proceed and what else needs building".

## How a real singer makes a consonant (the chain), and what our body has
| # | Link | What it does in a person | Ours | Status |
|---|---|---|---|---|
| 1 | Timing / coordination | gestures overlap, jaw + tongue + lips + velum + glottis timed together; sung timing differs from speech | tissue-speed gestures (rtMRI, speech); singers' closure times (NUS) | partial: speech kinematics, overlay rules |
| 2 | Jaw | carries tongue and lower lip; a large share of every closure movement | none | **missing** |
| 3 | Tongue / lips shape | contact forms over an area and peels off progressively | geometric tongue, lips; contact via area -> 0 (M14 seal, off) | partial |
| 4 | Tissue at the contact | soft tissue yields, contact area grows / shrinks smoothly | rigid geometry; contact is a switch at a cell | **missing** (abrupt edges) |
| 5 | Cavity during voiced stops | walls yield and the singer actively expands (larynx down, cheeks / pharynx) so voicing continues | yielding walls only | **missing** (b / d lose voicing or leak) |
| 6 | Velum | raised and pressed on the pharyngeal wall for oral sounds; drum-head vibration carries the voice bar | Dang drum-head with no static support (bulges 2-14 cm^3 under a seal) | broken under pressure |
| 7 | Side channels | /l/ air flows round the tongue sides; sublingual / interdental spaces shape s / sh | /l/ = narrow midline gap; no side cavities | missing |
| 8 | Glottis at consonants | abducts for voiceless sounds, voicing stops by pressure, glottal jet makes aspiration | abduction timing (fitted); aspiration = filtered-noise stand-in | partial / stand-in |
| 9 | Turbulence (frication) | jet through the constriction hits teeth / walls; level ~ v^3 sqrt(A); colour by place | statistical source, speed from 5 Hz mean flow (published 500 Hz), no sqrt(A), no place colour | stand-in, wrong speed |
| 10 | Burst | pressure release excites the front cavity; noise follows at once | physics, but release shaped by 10 ms control and no noise after | partial |
| 11 | Voice bar | voicing radiates through walls / neck / nose during closures | wall radiation off (needs tissue data) | missing: closures fall silent |
| 12 | Nasal murmur | nasal tract resonances | built; N1 too high | partial |
| 13 | Acoustics > 5 kHz | 3D modes, heavy damping above ~8 kHz | 1D tube rings 14-18 kHz (20-35 dB excess) | missing (S5) |
| 14 | Listener's test | words | word judge not run since 11-03 | not measured |

## Where the clicks come from (all of it, not one link)
A real consonant edge is soft because several things happen together: the voice keeps sounding through the closure
(voice bar, cavity expansion), contact forms and peels gradually (tissue, jaw), and the release is followed at once by
hiss and aspiration that mask the burst. **In our body most of these are missing at the same time**: closures go silent
(no voice bar, rigid contact), contact switches at a cell, the hiss arrives late (5 Hz speed) and the aspiration is a
stand-in, and the tube adds a 14-18 kHz ring. Each patch so far fixed one link and exposed the next. The click is the sum
of missing body parts, so it will not go away by tuning any single one.

## How to proceed: build the consonant body as one stage, in dependency order, judged as a whole
**Stage K — consonant body** (replaces the "consonant releases" stage; needs a plan with criteria for approval):
1. **Shape:** jaw (rtMRI positions and speeds, carries tongue and lower lip); contact with tissue (contact area grows and
   peels continuously, building on the M14 seal); /l/ side channels; the velum held against the pharyngeal wall when raised.
2. **Air:** cavity compliance and active expansion during voiced stops (data: intraoral pressure / voicing in voiced stops).
3. **Sources:** one published turbulence law for every jet (Birkholz / Stevens: flow at 500 Hz, v^3 sqrt(A), colour by
   place), including the glottal jet (aspiration from the body, replacing the filtered-noise stand-in); burst from physics
   with the release at tissue rate (built); voice bar through the walls / neck (needs skin-vibration data).
4. **Above 5 kHz:** the minimum S5 piece that stops the ringing (decide after 1-3; VocalTractLab-style handling is option 0).
**Judging the whole, from the start of the stage:** word judge (singers / VocalTractLab / ours), per-consonant spectrograms
against singers, release shape and level, edge steepness, click count, voicing in voiced stops; the user listens at the
end of each group (shape / air / sources), not after each part. VocalTractLab as yardstick throughout.

## What else needs building (whole project, for orientation)
- Stage B remainder (now inside K): jaw, vowel tongue rests (rtMRI), nasal N1, side cavities.
- Stage C remainder: S5 3D / high-frequency layer for vowels and sibilants.
- Stage D: styles, registers, fry / growl (S6, S7); female / child / older voices (body scaling).
- Text: arbitrary lyrics -> phonemes (partial, CMU dict); sung timing per phone class from singers.
- UI mockup: dropped for now (user, 2026-11-04 20:45: sound quality first).
- Stage E: real-time C++ engine and the Max for Live device; real-time cost has to be checked early (the 1D core runs at
  176.4 kHz; the offline prototype is ~40x slower than real time in numba).
