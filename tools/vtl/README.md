# VocalTractLab reference benches (GPL-3.0; comparison only, never linked into or copied into Speaker)

Read its source to understand methods; Speaker's code is written from the published papers.

## Build (2026-11-04; the CMake route fetches googletest, which is blocked here)
```
git clone --depth 1 https://github.com/TUD-STKS/VocalTractLabBackend-dev /home/claude/ref/vtl
cd /home/claude/ref/vtl && mkdir -p lib && g++ -O2 -std=c++17 -fPIC -shared -D_USE_MATH_DEFINES \
  -Iinclude -Iinclude/VocalTractLabBackend -Iinclude/VocalTractLabApi \
  src/VocalTractLabBackend/*.cpp src/VocalTractLabApi/*.cpp -o lib/libVocalTractLabApi.so
```
Speaker file in that repo: `resources/JD3.speaker` (German male; uvular r only; spoken pitch, not sung).

## Render
`python3 -I vtl_render.py /home/claude/ref/vtl/lib/libVocalTractLabApi.so /home/claude/ref/vtl/resources/JD3.speaker row_full.seg out.wav`
- `row_full.seg`: the whole row line, segment durations following our score's notes (7.21 s).
- `row_full_stops.json`: the stop segments [phone, start, end] for `m14_contact_check.py --wav` / `m15_release_hf.py --vtl`.

## What it showed (2026-11-04)
- Its noise source follows the flow low-passed at 500 Hz (`TdsModel.cpp` NOISE_CUTOFF_FREQ), level gain |v|^3 sqrt(A),
  outgoing flow only, gain tapered below 0.15 and above 0.5 cm^2, place-dependent shaping; closures min 1e-4 cm^2.
- Full line: release share in the first 4 ms b .50 / d .24 / t .00, levels -22 / -18 / -10 dB re vowel; click counter 0;
  energy 10-20 kHz re 2-10 kHz at releases -10 .. -34 dB (singers -13.5 .. -18.6; ours 0 .. +20).

## Benches (PLAN §5b, 2026-11-07)
- **Plan bench** `our_plan_in_vtl.py LINE` (row / sells / moon): OUR score (open areas per cell, velum, adduction,
  incisors, notes) drives VTL's tube every 5 ms (`vtlSynthesisAddTube`); seconds per line → `renders/vtlplan_<LINE><tag>`
  (`VTLPLAN_TAG` env names a variant; `--no-noise / --no-turb / --no-walls` switch VTL parts). A plan change is heard
  through VTL's clean physics. NB release steepness / spikes on this bench are VTL's physics, not the plan (R27).
- **VTL's own plan** `line_to_seg.py LINE` → `<LINE>_own.seg` (ARPAbet → nearest JD3 phone on our timing), then
  `vtl_render.py` → `renders/vtlown_<LINE>`: understood by the user on moon and sells (R22).
- `compare_plans.py`: narrowest area per consonant, near-closed time, closing / opening times, VTL plan vs ours (row).
- Physics bench (VTL's plan through our physics, "ada"): **not built yet**.

## TADA (Haskins, non-commercial, no redistribution): reference only
User-attached zip unpacked at `/home/claude/ref/tada/TADAver0.982` (NOT in git; re-attach after a container reset).
Read: `gest/english/gparams.txt`, `seg2gest.txt`, `coupling.ph`, `doc/Appendix I.pdf`, `make_osc.m` (activation ramps).
Values used are cited (DATA D14); no TADA files or code go into Speaker.
