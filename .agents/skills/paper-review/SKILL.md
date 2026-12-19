---
name: paper-review
description: Review a draft as an independent referee and list problems by severity. Use before supervisor review or submission.
---
# paper-review
## Inputs
paper/manuscript.tex, results, research/evidence.json.
## Procedure
1. Run `python tools/check_paper.py --online`. Fix every error. Trace each number it could not find.
2. Ask the independent-reviewer subagent to review the draft as a referee for the target venue: summary, strengths, weaknesses, questions for the authors, scores. Do not tell it what you think of the paper. Copy its findings without softening them.
3. Add your own check of clarity, venue format, anonymity and the AI-use disclosure.
4. Fix what can be fixed from existing evidence. When a fix needs a new experiment or a weaker claim, weaken the claim and list the experiment.
5. Record each problem, the fix and what stays open. Never upload someone else's confidential manuscript to an outside service.
## Output
`paper/review.md`
## Checks
Problems are ordered by severity, each with a location. Open problems are listed at the top.
