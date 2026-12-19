---
name: stage5-analysis
description: Stage 5 of 6. Run the final test, analyze the results and challenge the interpretation. Runs on its own and ends with a report.
disable-model-invocation: true
argument-hint: "[comparison] or redo: [what to change]"
---
# stage5-analysis
Comparison, or redo with instructions: $ARGUMENTS

Goal: conclusions no stronger than the evidence, tested against the best counter-arguments.

Follow `.claude/skills/stage-loop/SKILL.md` with N = 5. Do not stop to ask between steps.

## Before
The stage4 approval must be current.

## Produce
1. Run the approved test configs once with `python tools/run_experiment.py`. Skip this when results already exist. Change nothing afterwards to improve them.
2. Follow `.claude/skills/result-analysis/SKILL.md`.
3. Follow `.claude/skills/research-validation/SKILL.md`.

## Rubric for the reviewer (score each 1 to 5)
- Correctness: numbers come from files and the planned statistics were used
- Restraint: wording matches the size and certainty of the effect
- Alternatives: the strongest other explanations were tested or stated
- Error analysis: causes are grouped, counted and shown with examples
- Limits: threats to validity are specific to this study

## Decision for the researcher
Recommend one: go on to writing, refine (stage 3 or 4) or change direction (stage 2). Give the evidence that would change your mind. The meaning of the results is theirs to decide. Go on: `python tools/approve.py stage5`, then `/stage6-writing`. Record changes of direction in logs/decisions.md.
