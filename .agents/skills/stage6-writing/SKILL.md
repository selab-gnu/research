---
name: stage6-writing
description: Stage 6 of 6. Draft the paper from approved evidence, check it and get an independent review.
disable-model-invocation: true
argument-hint: "[section]"
---
# stage6-writing
Section or task: $ARGUMENTS

Goal: a draft where each claim has evidence a reader can check.

1. Run `python tools/status.py`. The `conclusion` approval must be current before writing results, discussion or the abstract. Other sections may be drafted earlier.
2. Follow `.claude/skills/paper-writing/SKILL.md`.
3. Run `python tools/check_paper.py`, then follow `.claude/skills/paper-review/SKILL.md`.

The researcher decides: the contribution, the scope of claims, the final wording, authorship and submission.

Never submit, upload or publish. Finish with the problems still open.
