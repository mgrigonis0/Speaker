# The knowledge map — how it works

User (2026-11-04 20:53): "construct a map of all the information that gets added and that every time something new gets
added or you make a discovery when building something, the map gets populated, which brings you closer and closer to
understanding how to build the model so it starts working and replicating the way a human sings."

- `../PLAN.md` (vision, plan, run rule), `../DATA.md` (data sets), `../RUNS.md` (run log) — the live documents around the map.
- `../BODY-MAP.md` — the overview: the chain, the couplings between nodes, which nodes make each audible feature.
- One file per body node (below). Each has the same sections:
  1. **Human** — how this part works in a person, with numbers and sources.
  2. **Data we hold** — every dataset, scan, recording and published number for this node: what it is, the numbers, where
     it lives (repo path / data dir), status (**verified** = read in the primary / measured by us; **summary** = read
     through a summariser or secondary source; **not read**).
  3. **Our model** — what the code does now (file, switch, status: built / stand-in / missing / off).
  4. **Discoveries** — dated log, newest last: what was found while building or measuring, how, and what it implies.
  5. **Couplings** — which other nodes it reads / drives, with the evidence.
  6. **Open questions** — what we do not know yet and what would answer it.

**Rule:** every source read, measurement, test or listening note goes into the node(s) it concerns **in the same commit**
as the work (a line in Data or Discoveries; Our model updated when the code changes). Before proposing a step, read the
nodes it touches and their couplings. Routine 1 / 2 check that the map is current.

**Stamp rule (added 2026-11-08, after the map was found 23 runs behind):** `../BODY-MAP.md` and every node carry a line
`Map synced through: R<n> (date)`. Every closed run in `../RUNS.md` ends with a `- Map:` line naming what it changed in the
overview, nodes and register (or "none, because …"). `prototype/map_check.py` fails when the overview's stamp lags the newest closed run or a node named in a `Map:` line lags that run,
and `prototype/gate.py` runs it. A run is not closed until that line is written. Where the map and the code disagree, the code wins.

| Node | File |
|---|---|
| Control: score, timing, gestures | `01-control.md` |
| Ear and reflexes | `02-ear.md` |
| Breath: lungs and subglottal tract | `03-breath.md` |
| Vocal folds and laryngeal posture | `04-folds.md` |
| Lower tract: epilarynx, pharynx, piriform, larynx height | `05-lower-tract.md` |
| Tract acoustics: 1D network, losses, radiation, > 5 kHz | `06-acoustics.md` |
| Walls (yielding tissue) and the voice bar | `07-walls.md` |
| Articulators: tongue, jaw, lips, teeth (geometry) | `08-articulators.md` |
| Closures: contact, pressure, release | `09-closures.md` |
| Velum and nose | `10-velum-nose.md` |
| Turbulence: frication, aspiration, burst noise | `11-turbulence.md` |
| Measures, references, yardsticks | `12-measures.md` |
| **Listening log (the user's ear)** | `13-listening.md` |
| **Parameter register (every number, kind, source)** | `parameters.md` |
| **Code literals (every bare number in the shipping code, classified; rerun `prototype/code_literals.py`)** | `code-literals.md` |
| **Open-items register (planned / unmet / compromised / unverified)** | `open-items.md` |
