---
name: stage3-method
description: Stage 3 of 6. Design the method and experiments, write the code and configs, and test the plan for flaws. Runs on its own and ends with a report.
disable-model-invocation: true
argument-hint: "[focus] or redo: [what to change]"
---
# stage3-method
Focus, or redo with instructions: $ARGUMENTS

Goal: a plan someone else could run, working code and configs, all fixed before any result is seen.

Follow `.claude/skills/stage-loop/SKILL.md` with N = 3. Do not stop to ask between steps.

## Before
The stage2 approval must be current.

## Produce
1. Follow these in order: `.claude/skills/method-design/SKILL.md`, `dataset-discovery`, `baseline-implementation` and `experiment-design` in the same folder.
2. Start from the simplest experiment that could answer the question. Add a part only when you can say what would be missed without it.
3. Plan in two voices before settling: one proposes, the other looks for a cheaper, fairer or more decisive design. Keep the objections that changed the plan in research/method.md.
4. Write in experiments/protocol.md what you predict for each experiment and why. This is the proof that the plan came first.
5. Write the code with unit tests. Try it on a few invented items, never on the real validation or test data, and run `python tools/run_experiment.py experiments/<ID>.json --check` for every config. Missing approvals are expected.

## Rubric for the reviewer (score each 1 to 5)
- Validity: the design answers the question and not a neighboring one
- Fairness: strong baselines, same data and same tuning effort
- No leakage: splits, tuning and model training data are separated
- Decisiveness: ablations and one check that could show the method does not work
- Repeatability: versions, prompts, seeds, statistics and stopping rule are fixed, and the code runs

## Decision for the researcher
Show expected time, cost and number of runs. Go on: `python tools/approve.py stage3`. One approval covers the method and every config in experiments/. Then `/stage4-experiment`, which runs on validation data without further questions.
