---
name: stage4-experiment
description: Stage 4 of 6. Run approved experiments and keep a record of every attempt.
disable-model-invocation: true
argument-hint: "[experiment-id]"
---
# stage4-experiment
Experiment ID or request: $ARGUMENTS

Goal: complete, repeatable runs, with failures kept.

1. Run `python tools/status.py`. The `rq` and `method` approvals must be current. If not, stop and explain.
2. Follow `.claude/skills/experiment-execution/SKILL.md`.

Approval gate for each experiment: show the config, expected time and cost, then ask the researcher to run `python tools/approve.py experiment:<ID>` in their own terminal.

Develop on the validation split only. The test split is run once, after the method is final.

The researcher decides: metric, budget, stopping rule. If results suggest changing the method, stop and return to `/stage3-method`. A changed protocol needs a new approval and a note in logs/decisions.md.

Then suggest `/stage5-analysis`.
