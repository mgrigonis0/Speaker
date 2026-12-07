# Plan: fitting the voices' whole spectral envelope to real singers (2026-12-08)

User 00:38: "construct a thorough plan, try to take a high level to top down view so it's a good plan". Written, not
started: it waits for the user's "go".

## 1. The goal, from the top

**What the user hears.** The timbre is "un-organic". It gave away the voice first (2026-12-07). The man sounds muffled
next to the woman.

**What the measures say** (the Row bench, ours against 20 real singers on the same song):
- The vowels' first two resonances (F1, F2) are mostly right: they were fitted (d84-d97).
- Everything above about 2 kHz is not fitted: it is whatever the mouth shapes happen to give. That is where the gaps are:
  - the man: no ring at 2.5 kHz (−9 dB overall, −14 in o), and 4-5 kHz +6;
  - the woman: a strong peak at 2.6-2.9 kHz where real women are empty, and nothing at 3.0-3.2 kHz.
- One-knob changes have run out (d109-d113): each moves one resonance and breaks another.

**The aim.** Each voice's whole envelope (the shape the tube gives the partials, from the lowest resonance to about
4.5 kHz) inside the real singers' range, vowel by vowel and across pitch, while each vowel stays the same vowel.

## 2. The system, top down

The sound at a moment = **source** (the folds' pulse) × **tube** (the resonances of the shape) × **radiation**.

| Level | What sets it | State today | In this plan |
|---|---|---|---|
| Anatomy, shared by all vowels | Pharynx and mouth lengths, epilarynx size, wall and loss physics | Set from the literature (Story 2018 for her; the d110 losses) | Fitted as a few shared numbers, only if the envelope demands it (stage C) |
| Posture, per vowel | 9 numbers (tongue, jaw, lips, and so on) | Fitted to F1 / F2 only | Fitted to the whole envelope (stage D) |
| Source, per pitch | Skew, closure, shimmer (d107-d112) | Pitch-aware for him | Kept fixed; checked that its tilt is not what the fit is compensating for (stage B) |
| Moments between vowels | Joins, consonants | Separate work (d108, d111) | Out of scope; guarded so nothing gets worse |

**Order.** Fix the shared levels before the per-vowel ones: a posture fit on a wrong anatomy learns to compensate, and
the result does not carry over to other vowels or pitches.

## 3. The method: a fit to the envelope, with the engine in the loop

### Stage A: targets from real singers (about 45 min)

- **Per voice, per vowel, per pitch band:** the real singers' envelope (partial levels re the strongest, read on a
  1/12-octave grid, d105 / d110 method). Kept as a median and a middle half across singers, not one singer (RULEBOOK
  5b).
- **Sources, commercially safe only:** VocalSet (20 singers), LM-SSD (1M, 2M, 4F), AlbumDB. Ghosthack stays analysis
  only (its licence is unclear for fitting), so it is used only as a check.
- **Fit and check sets kept apart:** about two thirds of the singers per voice give the targets, the rest only check
  the result. A fit that matches the singers it never saw is learning voices, not singers.
- **Style.** VocalSet is classically trained (a strong ring); LM-SSD and AlbumDB are pop. The targets are built per
  style, so the user can choose which the voices aim at (a decision at the go).
- **Done when:** a target table and figure per vowel and voice, with the spread and the number of singers behind each
  point. Thin cells (under 4 singers) are flagged, not filled in.

### Stage B: a fast forward model and its calibration against the engine (about 1 h 30)

A fit needs thousands of evaluations; the full engine takes seconds each. So:
- **Fast model:** the tube's transfer from the posture (the d37 tube code), times our source's spectrum at that pitch
  (from the engine's own glottal flow, as d107 measured), times radiation, read at the partials.
- **Calibration.** The fast model is checked against the engine on all held vowels at three pitches per voice. Its
  error per band is recorded and corrected, like d97's engine correction.
  - This is where d109 went wrong: the tube said F3 1911 Hz, the engine 1651.
  - If the correction is unstable in any band, that band is not fitted, and the report says so.
- **Source check.** If the real singers' envelope differs from ours by a smooth tilt across all vowels, that is the
  source, not the tube. It is reported, and not fitted into the postures.
- **Done when:** the fast model is within 2 dB of the engine at 0.3-4.5 kHz on held vowels (or the bands where it is
  not are named).

### Stage C: shared anatomy, only if needed (about 1 h)

- First a check: can postures alone reach the targets? A few vowels are fitted with today's anatomy.
- If one shared number blocks all vowels the same way (her pharynx length or mouth length, the epilarynx), it is fitted
  once across every vowel. The literature bounds the range (Story 2018 for her; Fitch & Giedd and others for him).
- **Done when:** a yes / no answer with numbers. Any shared change stays inside published human ranges.

### Stage D: the per-vowel posture fit (about 2 h)

- **Cost per vowel:**
  - the envelope error, 0.3-4.5 kHz, at two or three pitches, each band weighted by the real spread (a band where
    singers disagree counts less);
  - plus anchors that keep F1 / F2 near today's (the vowel must stay that vowel: user lessons d86-d88);
  - plus the posture prior and the physical limits (d37).
- **Order:** the vowels the songs use most (o, ah, eh, ee, oo, and the diphthongs' ends), man and woman.
- **Engine in the loop:** two or three passes of fit, then render, measure and correct, keeping the best pass (as d97).
- **Done when:** per vowel, its envelope against the real range before and after, at each pitch; F1 / F2 shift reported.

### Stage E: checks on what was never fitted (about 1 h)

- **The Row bench:** all 224 measures, the man and the woman. The held-out singers' range is the judge.
- **Clarity:** Whisper on the Row song and on the d89 bench. No loss allowed beyond its noise.
- **Pitch spread:** low and high notes (the d112 lesson: a fix at one pitch can miss another).
- **Gate and cpp_check:** both green.

### Stage F: the listening files and the report (about 30 min)

- One pair per voice on the whole song, same notes, today against the fitted vowels.
- If both voices changed, also one combined pair.
- **The report:** what moved, where it now sits against the held-out singers, what was not reachable and why.

## 4. Decisions and stop rules

- **Nothing becomes a default overnight.** The user's ear decides in the morning.
- **Stop and report, not push on:**
  - if stage B's model cannot match the engine;
  - if stage D can only reach the envelope by moving F1 / F2 out of the vowel;
  - if clarity drops.
  - A clear "not possible with this tube, because ..." is a result.
- **Time check:** at about 4 h, if stage D has not started, it is reduced to the three most-sung vowels per voice.
- **Commit and push after every stage.** Each run gets a note with its required parts.

## 5. Risks and how they are handled

| Risk | Handling |
|---|---|
| Fast model and engine disagree | Stage B correction and the engine in the loop; bands that will not agree are left out |
| Fitting singers instead of voices | Held-out singers judge; targets are medians across singers |
| Learning the source's tilt into the postures | Stage B source check; the tilt is reported separately |
| Vowel identity drifts | F1 / F2 anchors, Whisper guard, the user's ear |
| Thin women's data (9 VocalSet women + 4F) | Thin cells flagged; her targets use only cells with 4 or more singers |
| Style mismatch (classical ring vs pop) | Targets per style; the user chooses |

## 6. The user's choice at the go

**Which singing should the voices aim at?** Pop (LM-SSD, AlbumDB: a softer ring), classical (VocalSet: a strong ring),
or a blend (the median over all). The default if unanswered: the blend, with the pop / classical difference reported.

**Chosen** (user 2026-12-08 01:45): "blend".

## 7. Deliverables

- Targets: a table and figure.
- The calibrated fast model.
- Fitted vowel files for each voice (options, off by default).
- The bench and clarity results.
- Listening pairs.
- One run note per stage.
- A morning report, in the repo and the project.
