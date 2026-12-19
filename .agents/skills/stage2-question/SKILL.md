---
name: stage2-question
description: Stage 2 of 6. Develop, test and rank research questions, then write the plan for the best one. Runs on its own and ends with a report.
disable-model-invocation: true
argument-hint: "[focus] or redo: [what to change]"
---
# stage2-question
Focus, or redo with instructions: $ARGUMENTS

Goal: one recommended question with a testable hypothesis, and the runners-up kept so the researcher can choose differently.

Follow `.claude/skills/stage-loop/SKILL.md` with N = 2. Do not stop to ask between steps.

## Before
The stage1 approval must be current.

## Produce
1. Write five candidate questions that differ in kind, not only in wording. Use these angles: a limitation several papers share, two findings that conflict, an assumption nobody tested, something that recently changed, and a method from another field.
2. Develop each candidate for at least two rounds. Search for work that already answers it (`python tools/search.py`), then sharpen, change or drop it. Record what each round changed.
3. Ask of each: is there a simpler way to answer it? What result would refute it? Would a negative result still be worth publishing? Can a student do it with the data, time and compute in research.yaml?
4. Compare them in research/candidates.md under `## Candidates` with one row each: question, closest existing work (keys), what is new, refuted if, effort, main risk, rank. Add `## How they changed` and `## Why this one`.
5. Follow `.claude/skills/research-planning/SKILL.md` for the top candidate.

## Rubric for the reviewer (score each 1 to 5)
- Novelty: the closest work is named and the difference is real
- Significance: someone outside the lab would care about either answer
- Testability: hypothesis, metric, direction, smallest difference that matters and refuting result are all stated
- Feasibility: fits the data, time and compute
- Simplicity: no simpler study would answer the same question

## Decision for the researcher
The question is theirs. In the report ask them to say, without AI, why the question matters and which answer they expect. To take another candidate: `/stage2-question redo: use candidate 3`. Go on: `python tools/approve.py stage2`, with their supervisor. Then `/stage3-method`.
