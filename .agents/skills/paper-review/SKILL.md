---
name: paper-review
description: Review a draft as an independent referee and list problems by severity. Use before supervisor review or submission.
---
# paper-review
## Inputs
paper/manuscript.tex, results, research/evidence.json.
## Procedure
1. Run `python tools/check_paper.py --online` and report every error.
2. Ask the independent-reviewer subagent to review the draft. Do not tell it what you think of the paper. Copy its findings without softening them.
3. Add your own check of clarity, venue format, anonymity and the AI-use disclosure.
4. For each problem propose a fix. The researcher decides which to accept. Record the decision.
5. Never upload someone else's confidential manuscript to an outside service.
## Output
`paper/review.md`
## Checks
Problems are ordered by severity, each with a location. Open problems are listed at the top.
