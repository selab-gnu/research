---
name: stage2-question
description: Stage 2 of 6. Turn the research gap into testable questions and hypotheses for approval.
disable-model-invocation: true
argument-hint: "[focus]"
---
# stage2-question
Focus from the researcher: $ARGUMENTS

Goal: a research plan ready for approval.

1. Run `python tools/status.py`. If literature/related-work.md or research/gap.md is not filled in, say so and recommend `/stage1-literature` first. Continue only if the researcher chooses to.
2. Offer three to five candidate questions. For each, give the gap it addresses with citation keys, what result would answer it, what result would refute it, and what data and effort it needs.
3. Ask the researcher to choose or rewrite. Do not choose for them.
4. Follow `.claude/skills/research-planning/SKILL.md` for the chosen questions.

Approval gate: ask the researcher, with their supervisor, to read research/plan.md and run `python tools/approve.py rq` in their own terminal. Never run or imitate it yourself.

Then suggest `/stage3-method`.
