---
name: stage5-analysis
description: Stage 5 of 6. Analyze all runs, test robustness and draft conclusions for approval.
disable-model-invocation: true
argument-hint: "[comparison]"
---
# stage5-analysis
Question or comparison: $ARGUMENTS

Goal: conclusions no stronger than the evidence.

1. Run `python tools/status.py` and `python tools/analyze_runs.py summary`.
2. Follow `.claude/skills/result-analysis/SKILL.md`, then `.claude/skills/research-validation/SKILL.md`.
3. Present the result to the researcher as one of: supported, not supported, or unclear. Give the strongest argument against your reading.

The researcher decides: what the results mean, and whether to proceed, refine or change direction. Record the decision and the number of changes of direction in logs/decisions.md.

Approval gate: ask the researcher to read results/analysis.md, then run `python tools/approve.py conclusion` in their own terminal. Never run or imitate it yourself.

Then suggest `/stage6-writing`.
