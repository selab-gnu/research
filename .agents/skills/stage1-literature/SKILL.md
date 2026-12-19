---
name: stage1-literature
description: Stage 1 of 6. Search, read and compare papers, then describe the research gap.
disable-model-invocation: true
argument-hint: "[topic]"
---
# stage1-literature
Topic or focus from the researcher: $ARGUMENTS

Goal: a verified reading list and a gap the researcher can defend. If no topic was given, use `literature.keywords` in research.yaml.

1. Run `python tools/status.py` and read research.yaml. Propose search queries and inclusion and exclusion criteria. Wait for the researcher to confirm them.
2. Follow `.claude/skills/literature-review/SKILL.md`.
3. When at least the core papers are read, follow `.claude/skills/research-gap/SKILL.md`.

The researcher decides: the selection criteria, what the key papers mean.

Finish with: what was found, what could not be read in full, and the commands the researcher must run to add references. Then suggest `/stage2-question`.
