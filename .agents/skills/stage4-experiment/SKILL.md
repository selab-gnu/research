---
name: stage4-experiment
description: Stage 4 of 6. Run and improve the approved experiments on validation data. Runs on its own and ends with a report.
disable-model-invocation: true
argument-hint: "[experiment IDs] or redo: [what to change]"
---
# stage4-experiment
Experiment IDs, or redo with instructions: $ARGUMENTS

Goal: complete, repeatable validation results with every attempt kept. The test set stays untouched.

Follow `.claude/skills/stage-loop/SKILL.md` with N = 4. Do not stop to ask between steps.

## Before
The stage3 approval must be current. If results call for a different method, finish the report and recommend going back to stage 3. Do not change the protocol here.

## Produce
Follow `.claude/skills/experiment-execution/SKILL.md`. Run only configs with `split` validation. The test run waits until the researcher has seen these results.

## Rubric for the reviewer (score each 1 to 5)
- Completeness: every planned experiment and seed ran, or the reason is given
- Trust: baselines reach roughly the published level, and suspicious results were investigated
- Fair search: the baselines got the same number of tries as the method
- Honesty: failures, discarded ideas and the number of attempts are reported
- Insight: the report says why changes helped or not, with examples

## Decision for the researcher
Show the table of results and a verdict for each prediction. Make clear that going on uses the test set once, so redo first if anything is wrong. Go on: `python tools/approve.py stage4`. Then `/stage5-analysis`.
