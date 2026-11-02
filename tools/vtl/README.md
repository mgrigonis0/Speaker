# VocalTractLab yardstick (GPL-3.0; comparison only, never linked into Speaker)
Build (user OK 2026-11-03): `git clone --depth 1 https://github.com/TUD-STKS/VocalTractLabBackend-dev`, cut the
googletest part of its CMakeLists.txt (lines 63+; the zip download is blocked here), `cmake -DCMAKE_BUILD_TYPE=Release`,
`make VocalTractLabApi` → `lib/Release/libVocalTractLabApi.so`. Speaker in that repo: `resources/JD3.speaker` (German
male; no English /r/: only uvular). M01 / W02 (female) ship in the full VTL zip from vocaltractlab.de (blocked here).
Render: `python3 -I vtl_render.py <lib.so> <JD3.speaker> row.seg out.wav` (segment file → gestural score → audio;
spoken pitch, not sung).
