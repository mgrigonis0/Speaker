# Batches (from 2026-11-10)

One folder per batch, named by its tag. Method: `../PLAN.md` §3.
- `note.md` — by hand, three parts: **Question** (and the stage it serves), **Prediction** (one, numeric, written before
  the batch runs), **Reading** (after: what the numbers say, what is kept, what the ear said if it was asked).
- `scoreboard.json`, `table.json`, `diff.txt` — by `prototype/bench.py run <tag>`: the numbers, the settings in force,
  the commit, the difference from the baseline.
- `BASELINE` names the run every other is compared with (`bench.py baseline <tag>`); it moves when a change is kept.
- `r41`, `r43`: the full runs of R41 and R43, read in from their stored tables (`bench.py board`), so the history of
  `../RUNS.md` and the new records meet.
A fitted value is fitted on songs 05 / 11 and judged on songs 15 / 20 (`bench.py`: fit songs / test songs).
