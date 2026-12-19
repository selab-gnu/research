---
name: stage6-writing
description: Stage 6 of 6. Write the full draft, check it against the evidence and improve it through review. Runs on its own and ends with a report.
disable-model-invocation: true
argument-hint: "[section] or redo: [what to change]"
---
# stage6-writing
Section, or redo with instructions. Without one, write the whole paper: $ARGUMENTS

Goal: a complete draft where each claim has evidence a reader can check.

Follow `.claude/skills/stage-loop/SKILL.md` with N = 6. Do not stop to ask between steps.

## Before
The stage5 approval must be current.

## Produce
1. Follow `.claude/skills/paper-writing/SKILL.md`.
2. Follow `.claude/skills/paper-review/SKILL.md`.

## Rubric for the reviewer (score each 1 to 5)
- Contribution: one clear point, carried from the title to the conclusion
- Support: every claim, number and citation can be traced
- Positioning: the closest work is treated fairly
- Clarity: a reader gets the idea from the abstract, introduction and first figure
- Honesty: limits, negative results, attempts and AI use are reported
- Format: follows the venue's current rules

## Decision for the researcher
The draft is a starting point, not a paper. They rewrite it from their own point of view, open every cited paper and complete ETHICS.md. No approval command here. Never submit, upload or publish.
