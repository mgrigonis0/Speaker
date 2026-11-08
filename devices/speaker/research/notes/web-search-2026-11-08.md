# Web search 2026-11-08 — who made a 1D articulatory voice sing / speak consonants cleanly, and how

Asked by the user (17:53) after R29-R35b: the modelling has not moved. Sources and what each gives us.

## Systems that work
- **VocalTractLab (Birkholz, TU Dresden; GPL, source on GitHub `TUD-STKS/VocalTractLabBackend-dev`, read-only reference,
  cloned to `/home/claude/ref/vtlsrc`, never into Speaker).** 1D transmission line, 44.1 kHz, implicit theta scheme
  (THETA 0.505). Sang "Dona nobis pacem" (Birkholz 2007, Interspeech, Synthesis of Singing Challenge, 2nd place).
  Intelligibility ≈ non-commercial TTS (Krug et al. 2021). Our plan through its physics has ~5 × fewer clicks (R31, R33).
- **TubeTalker (Story, Arizona):** area-function model, VCV and phrase-level synthesis; no public code found.
- **Maeda (1982 simulator; 1987 ICPhS unvoiced-stop study):** "smooth rise was necessary to prevent multiple excitation at
  vicinity of the occlusion" — the same lesson as VTL's.
- **Risse, Hélie & Silva (IRCAM, 2025 Frontiers; FA 2026; thesis 2025):** power-balanced (port-Hamiltonian) quasi-1D tract with
  time-varying geometry, ~100 × real time, Max/MSP demo; vowels and diphthongs only, no consonants yet; code for the FA 2026
  paper in a public repository (not located). Voisembert, Hélie, Wetzel & Silva 2025: conservative propagation in horns with
  moving walls (HAL blocked our fetch).
- Mullen, Howard & Murphy 2007 (2D waveguide mesh): changing the area by geometry gave discontinuities; an impedance map
  on a fixed mesh allowed stable shape changes. Gully et al. (3D DWM): diphthongs and voiced stops.

## What VTL's time-domain code does that ours does not (TdsModel.cpp, read)
1. **Closure / opening speed limit near contact** (`setTube`, pharynx + mouth sections only, every sample):
   the change of A^(1/4) per 44.1 kHz sample is limited to −0.001 (closing) and +0.002 (opening). Comment in the code:
   without it "we will get a kind of chirp or ringing right after oral closures (as in /udu/), because the front cavity
   is excited too strongly"; the opening value was raised because a smaller one made the /utu/ burst too strong.
   **Checked on our moon plan (per 10 ms chunk, linear inside): our areas already move within that limit almost everywhere
   (4 of 372 chunks exceed it, worst 1.3 ×)** → at chunk level this is not the difference; inside the chunk (solver
   interpolation, per-sample release) not checked yet.
2. **Floor 1e-4 cm² (0.01 mm²)** — "seems to be a very good value"; ours `A_CLOSED` 0.01 cm² (100 × larger, leaks, M13).
3. **Viscous resistance near closure:** below radius 0.6 cm (area < 1.1 cm²) the section becomes an ellipse with the long
   half-axis fixed at 0.6 cm, R = 2 μ l (a² + b²) / (π a³ b³) — a slit-like resistance, ~11 × a circle at 0.05 cm². Applied to
   pharynx / mouth / nose sections, not the trachea. (Our R17 slit was applied everywhere incl. trachea and made it worse.)
4. **Kinetic (Bernoulli) term only for flow from wide into narrow**, as a flow-dependent resistance, and **skipped at
   sections with a branch** — comment: "to avoid click artifacts due to the coupling of the sinus piriformis and the
   nasal cavity". Narrow → wide: full loss of the kinetic pressure.
5. Velum port area interpolated linearly per sample between frames (no limiter); velum membrane after Dang 2016.
Birkholz & Jackèl 2004 (DAGA): with the Bernoulli term linearised, "numeric instabilities ... immediately preceding or
following alveolar or labial closure", gone with the nonlinear resistances off — the term that R33 found ~20 % of our clicks.

## Reading for Speaker
Two working systems (VTL, Maeda) report clicks / ringing at closures from the tube's own physics and both handle the
closing area near contact. The likely differences to test on the physics bench, one at a time, against VTL's tube:
(a) the floor (1e-4 vs 1e-2); (b) slit-like viscous resistance in narrow tract sections only; (c) the kinetic term's form
(wide → narrow only, none at branch sections — our velum / piriform junctions); (d) per-sample area path inside a chunk.
