---
name: experiment-execution
description: Run approved experiments through the runner and keep every attempt. Use when executing or repeating experiments.
---
# experiment-execution
## Inputs
Approved experiments/protocol.md, experiments/<ID>.json.
## Procedure
1. Run `python tools/run_experiment.py experiments/<ID>.json --check`. If anything blocks it, report that and stop. Never bypass the runner by calling the script directly for reported results.
2. Run `python tools/run_experiment.py experiments/<ID>.json`. For long runs use a background command and report progress.
3. Each attempt is kept in results/runs/<ID>/ with command, seed, input hashes, git commit, environment, output and metrics. results/run-log.md gets a row for failures too.
4. When a run fails, diagnose from stderr.txt, fix the code, describe the fix and run again. Keep the failed attempt. A changed config needs a new approval.
5. Never edit metrics, logs or the evaluation code to improve a number. If a result looks too good, look for leakage first.
## Output
`results/runs/`, `results/run-log.md`
## Checks
Number of attempts equals the rows in the log. Test data was used once, or the reason for reuse is recorded.
