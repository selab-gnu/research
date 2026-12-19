---
name: experiment-execution
description: Run approved experiments through the runner and keep every attempt. Use when executing or repeating experiments.
---
# experiment-execution
## Inputs
Approved experiments/protocol.md, experiments/<ID>.json.
## Procedure
1. Run `python tools/run_experiment.py experiments/<ID>.json --check`. If anything blocks it, report that and stop. Never bypass the runner by calling the script directly for reported results.
2. Run the baselines first and compare them with published numbers. If they are far off, fix the setup before anything else.
3. Improve on validation data with the development configs, inside the limits of the protocol. Change one thing at a time and write a prediction first. Keep the change only if the gain is larger than the variation between seeds. When two versions do equally well, keep the simpler one. Choose the next change from the errors you see, not at random.
4. Log every try in results/dev-log.md: number, change, prediction, result, kept or discarded, what was learned, run folder. Give baselines the same number of tries.
5. When a run fails, read stderr.txt and name the cause: code, dependency, memory, time, data or settings. Fix the cause and run again, at most three times for the same problem. Keep the failed attempt. A changed config needs a new stage3 approval.
6. Distrust good news. If a result is surprisingly high, identical to another or the same for every seed, look for leakage, unused settings or invented fallback data before going on.
7. Freeze the code, then run every planned config with all seeds. Finish with `python tools/analyze_runs.py summary` and the validation comparisons.
8. Never edit metrics, logs or the evaluation code to improve a number.
## Output
`results/runs/`, `results/run-log.md`, `results/dev-log.md`
## Checks
Number of attempts equals the rows in the log. The test set was not touched in stage 4.
