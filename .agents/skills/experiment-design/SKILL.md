---
name: experiment-design
description: Define variables, splits, seeds, metrics, statistics, budget and stopping rule before results are seen. Use when planning experiments.
---
# experiment-design
## Inputs
research/plan.md, research/method.md, datasets/catalog.md, `experiments` in research.yaml.
## Procedure
1. For each hypothesis list what changes, what stays fixed, the primary metric and the secondary metrics.
2. Fix seeds, the number of runs, the statistical comparison, the correction for multiple comparisons and the stopping rule.
3. Plan ablations and one check that could prove the method does not work.
4. Say what may be tuned in stage 4, within which limits, and how many tries each method gets. Baselines get as many as the proposed method.
5. Write one config per experiment as experiments/<ID>.json with: id, rq, split, command, seeds, timeout_hours, inputs, max_runs. `max_runs` caps all runs of that config. For tuning use separate configs with `"development": true` and one seed. Copy examples/traceability/BM25-DEMO.json. `command` must use {out} and, where randomness matters, {seed}. A final test run is a separate config.
6. Run `python tools/run_experiment.py experiments/<ID>.json --check` to find mistakes. Missing approvals are expected at this point.
## Output
`experiments/protocol.md`, `experiments/<ID>.json`
## Checks
The protocol names one primary metric and waits for the stage3 approval before any run.
