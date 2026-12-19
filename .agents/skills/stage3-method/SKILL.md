---
name: stage3-method
description: Stage 3 of 6. Design the method, data, baselines and experiment protocol for approval.
disable-model-invocation: true
argument-hint: "[focus]"
---
# stage3-method
Focus from the researcher: $ARGUMENTS

Goal: a protocol someone else could run, fixed before any result is seen.

1. Run `python tools/status.py`. The `rq` approval must be current. If it is missing or stale, stop and explain what to approve.
2. Follow these in order, pausing for the researcher's choices after each:
   - `.claude/skills/method-design/SKILL.md`
   - `.claude/skills/dataset-discovery/SKILL.md`
   - `.claude/skills/baseline-implementation/SKILL.md`
   - `.claude/skills/experiment-design/SKILL.md`
3. Ask the independent-reviewer subagent to examine the plan for leakage, unfair baselines and untestable hypotheses. Show its findings unedited, then propose fixes.

The researcher decides: baselines, metrics, data splits.

Approval gate: ask the researcher to read research/method.md, datasets/catalog.md and experiments/protocol.md, then run `python tools/approve.py method` in their own terminal. Never run or imitate it yourself.

Then suggest `/stage4-experiment`.
