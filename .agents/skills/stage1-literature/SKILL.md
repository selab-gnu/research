---
name: stage1-literature
description: Stage 1 of 6. Search, read and compare papers, then describe the research gap. Runs on its own and ends with a report.
disable-model-invocation: true
argument-hint: "[topic], redo: [what to change] or update [numbers]"
---
# stage1-literature
Topic, or redo with instructions: $ARGUMENTS

Goal: a reading list with checked records, the evidence compared by theme, and a gap that survived attempts to disprove it.

Follow `.claude/skills/stage-loop/SKILL.md` with N = 1. Do not stop to ask between steps.

## Before
Use the topic, or `literature.keywords` in research.yaml. If a PDF is missing, work from what is available, mark the paper abstract-only and list it in the report.

## Produce
1. Follow `.claude/skills/literature-review/SKILL.md`.
2. Follow `.claude/skills/research-gap/SKILL.md`.

### When the request is `update` with numbers
The weekly search suggested a few papers and the researcher chose these. Read only them.
1. Open the latest literature/weekly/<date>.json, or the date they name. The numbers match the list in the .md file. Without numbers, show the list briefly and stop, so they can choose.
2. Follow steps 5 to 8 of literature-review for these papers. Do not search for more.
3. Check whether they weaken the gap, the question or a baseline choice. If a gap is now filled, say so first and recommend which stage to go back to. Do not change approved files of later stages.
4. One check and one review round is enough. In the report, give three sentences per paper: what it found, how it relates to this project, what to read closely.
5. Run `python tools/weekly.py done`. The stage 1 approval is now stale, so end with `python tools/approve.py stage1`.

## Rubric for the reviewer (score each 1 to 5)
- Coverage: several search terms, citation chasing, recent work and the well-known papers
- Accuracy: each finding matches the page it names
- Synthesis: themes compare studies, including those that disagree
- Gap: specific, and searches that could have refuted it are recorded
- Usefulness: filling the gap would change what people know or do

## Decision for the researcher
Go on: `python tools/approve.py stage1` in their own terminal. It also moves the candidate references to literature/references.bib. They must open every paper they finally cite. The command also offers a weekly search for new papers. Then `/stage2-question`.
